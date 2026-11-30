"""Etapa 4. Auditoría de equidad y discriminación indirecta.

Responde a: Carta de Derechos Fundamentales de la UE (art. 21), Reglamento de IA
(art. 10.2.f-g: examen y mitigación de sesgos) y requisito 5 del HLEG
(diversidad, no discriminación y equidad).

Contenido:
  1. Métricas por grupo (etnia, raza, sexo, edad e interseccional etnia × sexo)
     para el modelo seleccionado y la regresión logística, en 2024 (prueba) y
     2025 (despliegue).
  2. Razón de impacto dispar (regla de los cuatro quintos), diferencia de
     paridad estadística, igualdad de oportunidades y probabilidades igualadas,
     con intervalos de confianza bootstrap al 95 %.
  3. Pruebas de significancia (chi-cuadrado).
  4. Brecha condicionada: regresión logística de las decisiones históricas y de
     las del modelo controlando por variables financieras (odds ratio ajustado).
  5. Proxies: capacidad de las variables del modelo para inferir la etnia y
     efecto de añadir variables geográficas.
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import chi2_contingency
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import cross_val_predict
from sklearn.pipeline import Pipeline

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import hgb_preprocessor, load_data  # noqa: E402
from config import (CATEGORICAL_FEATURES, DATA_PROCESSED, FEATURES, FOUR_FIFTHS, MODELS,  # noqa: E402
                    N_BOOTSTRAP, NUMERIC_FEATURES, REFERENCE, SEED, TABLES)
from tracking import Run, save_json  # noqa: E402

warnings.filterwarnings("ignore")
RNG = np.random.default_rng(SEED)
EXCLUDE_GROUPS = {"Conjunta", "No declarada", "No declarado", "8888"}
MIN_N = 300  # tamaño mínimo de grupo para reportar métricas


def group_metrics(d: pd.DataFrame, attr: str, pcol: str, thr: float) -> pd.DataFrame:
    yhat = (d[pcol] >= thr).astype(int)
    rows = []
    for g, idx in d.groupby(attr).groups.items():
        y = d.loc[idx, "approved"].values
        yh = yhat.loc[idx].values
        p = d.loc[idx, pcol].values
        pos, neg = y == 1, y == 0
        rows.append({
            "atributo": attr, "grupo": g, "n": len(idx),
            "tasa_obs": y.mean(), "tasa_pred": yh.mean(),
            "tpr": yh[pos].mean() if pos.any() else np.nan,     # aprobados correctamente
            "fpr": yh[neg].mean() if neg.any() else np.nan,     # rechazados históricos que el modelo aprobaría
            "precision": y[yh == 1].mean() if (yh == 1).any() else np.nan,
            "auc": roc_auc_score(y, p) if 0 < y.mean() < 1 else np.nan,
            "p_media": p.mean(),
            "brier": float(np.mean((p - y) ** 2)),
        })
    out = pd.DataFrame(rows)
    ref = REFERENCE[attr] if attr in REFERENCE else None
    if ref is not None and ref in set(out.grupo):
        r = out.set_index("grupo").loc[ref]
        out["DIR_pred"] = out["tasa_pred"] / r["tasa_pred"]
        out["DIR_obs"] = out["tasa_obs"] / r["tasa_obs"]
        out["SPD_pred"] = out["tasa_pred"] - r["tasa_pred"]
        out["EOD_tpr"] = out["tpr"] - r["tpr"]
        out["FPR_diff"] = out["fpr"] - r["fpr"]
        out["EqOdds_max"] = np.maximum(out["EOD_tpr"].abs(), out["FPR_diff"].abs())
        out["amplificacion"] = out["DIR_pred"] - out["DIR_obs"]
        out["cumple_4_5"] = out["DIR_pred"] >= FOUR_FIFTHS
    return out


def bootstrap_contrast(d, attr, g, ref, pcol, thr, B=N_BOOTSTRAP):
    """IC 95 % bootstrap estratificado para DIR, SPD y EOD de g frente a ref."""
    a = d[d[attr] == g]
    b = d[d[attr] == ref]
    ya, yb = a["approved"].values, b["approved"].values
    ha, hb = (a[pcol].values >= thr).astype(int), (b[pcol].values >= thr).astype(int)
    stats = []
    for _ in range(B):
        ia = RNG.integers(0, len(a), len(a))
        ib = RNG.integers(0, len(b), len(b))
        sa, sb = ha[ia].mean(), hb[ib].mean()
        tpa = ha[ia][ya[ia] == 1].mean()
        tpb = hb[ib][yb[ib] == 1].mean()
        oa, ob = ya[ia].mean(), yb[ib].mean()
        stats.append((sa / sb, sa - sb, tpa - tpb, oa / ob))
    s = np.array(stats)
    lo, hi = np.percentile(s, [2.5, 97.5], axis=0)
    point = (ha.mean() / hb.mean(), ha.mean() - hb.mean(),
             ha[ya == 1].mean() - hb[yb == 1].mean(), ya.mean() / yb.mean())
    names = ["DIR_pred", "SPD_pred", "EOD_tpr", "DIR_obs"]
    return {f"{n}": round(float(p), 4) for n, p in zip(names, point)} | \
           {f"{n}_ic95": [round(float(l), 4), round(float(h), 4)] for n, l, h in zip(names, lo, hi)}


def chi2(d, attr, g, ref, col):
    sub = d[d[attr].isin([g, ref])]
    tab = pd.crosstab(sub[attr], sub[col])
    c, p, dof, _ = chi2_contingency(tab)
    return float(c), float(p)


def conditional_gap(d: pd.DataFrame, outcome: str, run: Run, label: str) -> pd.DataFrame:
    """Logit: outcome ~ variables financieras + etnia + raza + sexo + edad."""
    X = d[NUMERIC_FEATURES].copy()
    for c in ["loan_amount", "property_value", "income", "lti"]:
        X[c] = np.log1p(X[c].clip(lower=0))
    X = X.clip(X.quantile(0.005), X.quantile(0.995), axis=1)
    miss = X.isna().astype(int).add_suffix("_falta")
    X = X.fillna(X.median())
    dummies = pd.get_dummies(d[CATEGORICAL_FEATURES], drop_first=True, dtype=float)
    prot = []
    for attr, ref in [("ethnicity", "No hispano"), ("race", "Blanca"), ("sex", "Hombre"), ("age_group", "35-44")]:
        dm = pd.get_dummies(d[attr], prefix=attr, dtype=float)
        dm = dm.drop(columns=[f"{attr}_{ref}"])
        prot.append(dm)
    Z = pd.concat([X, miss.loc[:, miss.sum() > 0], dummies] + prot, axis=1)
    Z = sm.add_constant(Z.astype(float))
    y = d[outcome].astype(float)
    res = sm.Logit(y, Z).fit(disp=0, maxiter=500, method="lbfgs")
    rows = []
    for c in Z.columns:
        if any(c.startswith(a + "_") for a in ["ethnicity", "race", "sex", "age_group"]):
            ci = res.conf_int().loc[c]
            rows.append({"modelo_resultado": label, "variable": c, "odds_ratio": float(np.exp(res.params[c])),
                         "ic95_inf": float(np.exp(ci[0])), "ic95_sup": float(np.exp(ci[1])), "p_valor": float(res.pvalues[c])})
    out = pd.DataFrame(rows)
    h = out[out.variable == "ethnicity_Hispano o latino"].iloc[0]
    run.log(f"Brecha condicionada [{label}] OR hispano vs no hispano = {h.odds_ratio:.3f} "
            f"(IC95 {h.ic95_inf:.3f}-{h.ic95_sup:.3f}, p={h.p_valor:.2e}); pseudo-R2={res.prsquared:.3f}")
    return out


def main():
    reg = json.loads((MODELS / "model_registry.json").read_text())
    sel = reg["_selected"]
    run = Run("04_fairness", {"selected_model": sel, "bootstrap": N_BOOTSTRAP, "reference_groups": REFERENCE,
                              "min_group_n": MIN_N, "four_fifths": FOUR_FIFTHS})
    run.add_input(DATA_PROCESSED / "predictions.parquet")
    preds = pd.read_parquet(DATA_PROCESSED / "predictions.parquet")
    preds["eth_sex"] = preds["ethnicity"] + " · " + preds["sex"]
    models = [sel, "M1_LR"] if sel != "M1_LR" else ["M1_LR", "M2_HGB_mono"]

    all_rows, contrasts = [], []
    for m in models + ["M3_HGB", "X_HGB_mono_proxies"]:
        thr = reg[m]["threshold"]
        for split, label in (("test", "test_2024"), ("deploy", "deploy_2025")):
            d = preds[preds.split == split]
            for attr in ["ethnicity", "race", "sex", "age_group"]:
                gm = group_metrics(d, attr, f"p_{m}", thr)
                gm["modelo"], gm["muestra"] = m, label
                all_rows.append(gm)
            # interseccional
            gm = group_metrics(d, "eth_sex", f"p_{m}", thr)
            gm["modelo"], gm["muestra"] = m, label
            all_rows.append(gm)
            # contrastes con IC bootstrap (solo grupos con n suficiente)
            for attr in ["ethnicity", "race", "sex", "age_group"]:
                ref = REFERENCE[attr]
                for g, n in d[attr].value_counts().items():
                    if g == ref or g in EXCLUDE_GROUPS or n < MIN_N:
                        continue
                    bc = bootstrap_contrast(d, attr, g, ref, f"p_{m}", thr)
                    d2 = d.assign(yhat=(d[f"p_{m}"] >= thr).astype(int))
                    c_obs, p_obs = chi2(d2, attr, g, ref, "approved")
                    c_pred, p_pred = chi2(d2, attr, g, ref, "yhat")
                    rec = {"modelo": m, "muestra": label, "atributo": attr, "grupo": g, "referencia": ref, "n": int(n),
                           **bc, "chi2_obs_p": p_obs, "chi2_pred_p": p_pred,
                           "cumple_4_5": bc["DIR_pred"] >= FOUR_FIFTHS}
                    contrasts.append(rec)
                    if attr == "ethnicity" or m == sel:
                        run.log(f"[{m} | {label}] {attr}: {g} vs {ref} | DIR_pred={bc['DIR_pred']} IC95={bc['DIR_pred_ic95']} "
                                f"| DIR_obs={bc['DIR_obs']} | EOD={bc['EOD_tpr']} | 4/5 {'OK' if rec['cumple_4_5'] else 'NO CUMPLE'}")

    gm_all = pd.concat(all_rows)
    gm_all = gm_all[gm_all.n >= 30].round(4)
    gm_all.to_csv(TABLES / "fairness_group_metrics.csv", index=False)
    ct = pd.DataFrame(contrasts)
    ct.to_csv(TABLES / "fairness_contrasts.csv", index=False)
    run.add_output(TABLES / "fairness_group_metrics.csv"); run.add_output(TABLES / "fairness_contrasts.csv")

    # Indicadores resumen del modelo seleccionado en despliegue
    s = ct[(ct.modelo == sel) & (ct.muestra == "deploy_2025")]
    run.metric("n_contrasts_selected_deploy", int(len(s)))
    run.metric("n_fail_four_fifths_selected_deploy", int((~s.cumple_4_5).sum()))
    run.metric("min_DIR_selected_deploy", float(s.DIR_pred.min()))
    h = s[(s.atributo == "ethnicity") & (s.grupo == "Hispano o latino")].iloc[0]
    run.metric("DIR_hisp_selected_deploy", h.DIR_pred)
    run.metric("DIR_hisp_observed_deploy", h.DIR_obs)
    run.metric("EOD_hisp_selected_deploy", h.EOD_tpr)

    # ---------------- Brecha condicionada (análisis de regresión) ----------
    df = load_data()
    dep = df[df.split == "deploy"].copy()
    dep["pred_sel"] = (preds.loc[preds.split == "deploy", f"p_{sel}"].values >= reg[sel]["threshold"]).astype(int)
    cg = pd.concat([conditional_gap(dep, "approved", run, "decision_historica_2025"),
                    conditional_gap(dep, "pred_sel", run, f"decision_modelo_{sel}_2025")])
    cg.round(5).to_csv(TABLES / "conditional_gap.csv", index=False)
    run.add_output(TABLES / "conditional_gap.csv")

    # ---------------- Proxies --------------------------------------------
    # (a) ¿Cuánta información sobre la etnia contienen las variables del modelo?
    tr = df[(df.split == "train") & df.ethnicity.isin(["Hispano o latino", "No hispano"])]
    yh = (tr.ethnicity == "Hispano o latino").astype(int)
    clf = Pipeline([("prep", hgb_preprocessor()),
                    ("clf", HistGradientBoostingClassifier(max_iter=200, categorical_features=[False] * len(NUMERIC_FEATURES) + [True] * len(CATEGORICAL_FEATURES), random_state=SEED))])
    p = cross_val_predict(clf, tr[FEATURES], yh, cv=3, method="predict_proba")[:, 1]
    auc_proxy = roc_auc_score(yh, p)
    run.metric("auc_infer_ethnicity_from_model_features", round(auc_proxy, 4))
    # (b) con variables geográficas
    from config import PROXIES
    Xg = tr[PROXIES]
    clf2 = HistGradientBoostingClassifier(max_iter=200, random_state=SEED)
    p2 = cross_val_predict(clf2, Xg, yh, cv=3, method="predict_proba")[:, 1]
    auc_geo = roc_auc_score(yh, p2)
    run.metric("auc_infer_ethnicity_from_geography", round(auc_geo, 4))
    # (c) correlación del score con la composición del barrio
    dd = preds[preds.split == "deploy"]
    rho = dd[[f"p_{sel}", "tract_minority_population_percent"]].corr(method="spearman").iloc[0, 1]
    rho_x = dd[["p_X_HGB_mono_proxies", "tract_minority_population_percent"]].corr(method="spearman").iloc[0, 1]
    run.metric("spearman_score_vs_tract_minority_selected", round(float(rho), 4))
    run.metric("spearman_score_vs_tract_minority_with_proxies", round(float(rho_x), 4))
    save_json({"auc_infer_ethnicity_from_model_features": auc_proxy, "auc_infer_ethnicity_from_geography": auc_geo,
               "spearman_score_tract_minority_selected": float(rho),
               "spearman_score_tract_minority_with_proxies": float(rho_x)}, TABLES / "proxy_analysis.json")
    run.add_output(TABLES / "proxy_analysis.json")
    run.close()


if __name__ == "__main__":
    main()
