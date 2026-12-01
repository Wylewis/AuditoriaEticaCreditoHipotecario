"""Etapa 9. Pruebas exigidas por el marco ético del curso "Aspectos Éticos y
Sociales de la IA" (capítulos 1 a 8).

  A. Matriz de métricas de fairness y teorema de imposibilidad: paridad
     demográfica, igualdad de oportunidades (TPR y FPR, equalized odds) y
     paridad de valor predictivo (PPV), con las tasas base de cada grupo.
  B. Desempeño en el peor subgrupo ("medir la precisión en el peor subgrupo
     demográfico, no solo el promedio global").
  C. Asimetría del error respecto de la DECISIÓN HISTÓRICA: barrido del umbral
     con aprobaciones discordantes (el modelo aprueba a quien la práctica
     rechazó) y rechazos discordantes (rechaza a quien la práctica aprobó).
     Sin datos de pago no se sabe si una discordancia es un error o una
     corrección de la práctica: no se habla de solvencia ni de impago.
  D. Validación de entradas y detección fuera de distribución (OOD) con
     escalamiento humano (fail-safe): esquema, rangos y detector de anomalías,
     medido con AUROC.
  E. Cambio de dominio: el modelo de Arizona aplicado a Nuevo México.
  F. Auditoría de memorización: brecha entrenamiento–prueba y dos ataques
     simples de inferencia de membresía (por pérdida, Yeom et al., 2018, y solo
     con etiquetas). Un AUC ≈ 0,5 es un resultado negativo LIMITADO: esos
     ataques no obtuvieron señal; no demuestra privacidad del modelo.
  G. Calidad de las explicaciones (XAI): concisión, robustez y fidelidad.
  H. Comparación a igual capacidad (mismo número de aprobaciones), con conteos
     absolutos, matriz de errores por grupo con denominadores e IC bootstrap.
  I. Extracción del modelo: un atacante con consultas entrena un sustituto.
  J. Validación agrupada por entidad (GroupKFold por LEI) frente a la
     partición aleatoria, para medir la dependencia por prestamista.

Partición de las evidencias: prueba 2024 (selección cerrada), evaluación
temporal 2025 del modelo congelado (confirmatoria para desempeño y equidad del
modelo seleccionado) y análisis exploratorios posteriores sobre 2025
(mitigación, franjas, umbrales). Nuevo México 2025 no se usó para ninguna
decisión: es la evaluación externa final.
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingClassifier, IsolationForest
from sklearn.model_selection import GroupKFold, StratifiedKFold
from sklearn.metrics import balanced_accuracy_score, roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import configure_warnings, ece, hgb_preprocessor, load_data, shap_explain  # noqa: E402
from config import (CATEGORICAL_FEATURES, DATA_PROCESSED, DOMAIN_STATE, FEATURES, MODELS,  # noqa: E402
                    NUMERIC_FEATURES, REFERENCE, SEED, TABLES)
from tracking import Run, save_json  # noqa: E402

RNG = np.random.default_rng(SEED)
B_CAP = 300  # remuestreos bootstrap para los IC a igual capacidad
CONTRASTS = [("ethnicity", "Hispano o latino"), ("race", "Negra o afroamericana"),
             ("race", "Indígena americana o nativa de Alaska"), ("sex", "Mujer"), ("age_group", ">74")]


def rates(y, yhat):
    y, yhat = np.asarray(y), np.asarray(yhat)
    return {"tasa_base": y.mean(), "seleccion": yhat.mean(), "tpr": yhat[y == 1].mean(),
            "fpr": yhat[y == 0].mean(), "ppv": y[yhat == 1].mean()}


# ------------------------------------------------------------------------------
# Comparación a IGUAL CAPACIDAD (mismo número de créditos aprobados).
# Una política "más equitativa" solo se puede atribuir a la equidad si se compara
# con la línea base concediendo exactamente el mismo número de aprobaciones; si
# no, la mejora de una brecha puede esconder más exclusiones totales (o venir de
# aprobar de más). Se reportan conteos absolutos, no solo tasas.
# ------------------------------------------------------------------------------
def top_k(score, k, seed=SEED):
    """Aprueba exactamente k casos por mayor puntaje (empates rotos al azar con semilla)."""
    jitter = np.random.default_rng(seed).random(len(score)) * 1e-9
    idx = np.argsort(-(np.asarray(score, float) + jitter))[:k]
    yh = np.zeros(len(score), dtype=int)
    yh[idx] = 1
    return yh


def group_top_k(score, groups, k, seed=SEED):
    """Umbrales por grupo con la MISMA capacidad total: cada grupo aprueba la misma
    proporción k/N de sus solicitudes (paridad demográfica a igual volumen)."""
    score, groups = np.asarray(score, float), np.asarray(groups)
    yh = np.zeros(len(score), dtype=int)
    r = k / len(score)
    order = pd.Series(groups).value_counts().index
    quota = {g: int(round(r * (groups == g).sum())) for g in order}
    diff = k - sum(quota.values())
    quota[order[0]] += diff  # ajuste de redondeo para que el total sea exactamente k
    for g in order:
        m = np.where(groups == g)[0]
        chosen = top_k(score[m], quota[g], seed)
        yh[m[chosen == 1]] = 1
    return yh


def capacity_report(label, y, yh, d, attrs=(("ethnicity", "Hispano o latino", "No hispano"),
                                            ("sex", "Mujer", "Hombre"), ("age_group", ">74", "35-44"),
                                            ("race", "Indígena americana o nativa de Alaska", "Blanca"),
                                            ("race", "Negra o afroamericana", "Blanca"))):
    y, yh = np.asarray(y), np.asarray(yh)
    rec = {"politica": label, "aprobaciones": int(yh.sum()), "tasa_aprobacion": float(yh.mean()),
           "rechazos_discordantes": int(((yh == 0) & (y == 1)).sum()),      # aprobados por la práctica, rechazados por la política
           "aprobaciones_discordantes": int(((yh == 1) & (y == 0)).sum()),  # rechazados por la práctica, aprobados por la política
           "exactitud_balanceada": float(balanced_accuracy_score(y, yh))}
    for attr, g, ref in attrs:
        a, b = (d[attr] == g).values, (d[attr] == ref).values
        key = {"ethnicity": "hisp", "sex": "mujer", "age_group": "mayor74"}.get(attr, "indig" if "Indígena" in g else "afro")
        rec[f"DIR_{key}"] = float(yh[a].mean() / yh[b].mean())
        if attr == "ethnicity":
            rec["aprob_hisp"] = int(yh[a].sum())
            rec["aprob_nohisp"] = int(yh[b].sum())
            rec["FN_hisp"] = int(((yh == 0) & (y == 1) & a).sum())
            rec["FN_nohisp"] = int(((yh == 0) & (y == 1) & b).sum())
            rec["FNR_hisp"] = float(1 - yh[a & (y == 1)].mean())
            rec["FNR_nohisp"] = float(1 - yh[b & (y == 1)].mean())
            rec["dTPR_hisp"] = float(yh[a & (y == 1)].mean() - yh[b & (y == 1)].mean())
    return rec


ERR_GROUPS = [("ethnicity", "Hispano o latino"), ("ethnicity", "No hispano"), ("sex", "Mujer"), ("sex", "Hombre"),
              ("age_group", ">74"), ("age_group", "35-44"), ("race", "Negra o afroamericana"),
              ("race", "Indígena americana o nativa de Alaska"), ("race", "Blanca")]


def error_matrix(label, y, yh, d) -> list[dict]:
    """Matriz de confusión por grupo FRENTE A LA DECISIÓN HISTÓRICA, con conteos y denominadores."""
    y, yh = np.asarray(y), np.asarray(yh)
    rows = []
    for attr, g in ERR_GROUPS:
        m = (d[attr] == g).values
        yy, hh = y[m], yh[m]
        tp, fn = int(((hh == 1) & (yy == 1)).sum()), int(((hh == 0) & (yy == 1)).sum())
        fp, tn = int(((hh == 1) & (yy == 0)).sum()), int(((hh == 0) & (yy == 0)).sum())
        rows.append({"politica": label, "atributo": attr, "grupo": g, "n": int(m.sum()),
                     "aprobados_historicos": tp + fn, "rechazados_historicos": fp + tn,
                     "concordancia_aprobacion_TP": tp, "rechazo_discordante_FN": fn,
                     "aprobacion_discordante_FP": fp, "concordancia_rechazo_TN": tn,
                     "TPR": tp / max(tp + fn, 1), "FNR": fn / max(tp + fn, 1), "FPR": fp / max(fp + tn, 1),
                     "tasa_seleccion": hh.mean()})
    return rows


def bootstrap_capacity(policies: dict, y, d, B=B_CAP, seed=SEED) -> pd.DataFrame:
    """IC 95 % bootstrap (pesos multinomiales comunes a todas las políticas, para comparar en pares)."""
    y = np.asarray(y)
    N = len(y)
    masks = {"hisp": ((d.ethnicity == "Hispano o latino").values, (d.ethnicity == "No hispano").values),
             "mujer": ((d.sex == "Mujer").values, (d.sex == "Hombre").values),
             "mayor74": ((d.age_group == ">74").values, (d.age_group == "35-44").values)}
    rng = np.random.default_rng(seed)
    base_name = "Modelo a igual capacidad que la historia"
    stats = {k: {m: [] for m in ["DIR_hisp", "DIR_mujer", "DIR_mayor74", "d_rechazos"]} for k in policies}
    for _ in range(B):
        w = np.bincount(rng.integers(0, N, N), minlength=N).astype(float)
        fn_base = (w * ((policies[base_name] == 0) & (y == 1))).sum()
        for k, yh in policies.items():
            for key, (a, b) in masks.items():
                ra = (w * yh * a).sum() / (w * a).sum()
                rb = (w * yh * b).sum() / (w * b).sum()
                stats[k][f"DIR_{key}"].append(ra / rb)
            stats[k]["d_rechazos"].append((w * ((yh == 0) & (y == 1))).sum() - fn_base)
    rows = []
    for k, st in stats.items():
        rec = {"politica": k}
        for m_, v in st.items():
            lo, hi = np.percentile(v, [2.5, 97.5])
            rec[f"{m_}_ic95_inf"], rec[f"{m_}_ic95_sup"] = float(lo), float(hi)
        rows.append(rec)
    return pd.DataFrame(rows)


class InputGuard:
    """Validación de entradas (esquema y rangos) + detector OOD (Isolation Forest).
    Cualquier solicitud inválida u OOD no recibe recomendación automática: se
    escala a revisión humana completa (fail-safe)."""

    def fit(self, X: pd.DataFrame, X_valid: pd.DataFrame, expected_flag_rate=0.01):
        self.cats = {c: set(X[c].astype(str).unique()) for c in CATEGORICAL_FEATURES}
        self.lo = X[NUMERIC_FEATURES].quantile(0.001)
        self.hi = X[NUMERIC_FEATURES].quantile(0.999)
        Z = self._z(X)
        self.iso = IsolationForest(n_estimators=200, max_samples=4096, random_state=SEED).fit(Z)
        sv = self.iso.score_samples(self._z(X_valid))
        self.thr = float(np.quantile(sv, expected_flag_rate))
        return self

    def _z(self, X):
        Z = X[NUMERIC_FEATURES].copy()
        for c in ["loan_amount", "property_value", "income", "lti"]:
            Z[c] = np.log1p(Z[c].clip(lower=0))
        miss = Z.isna().astype(float).add_suffix("_na")
        if not hasattr(self, "zmed"):
            self.zmed = Z.median()
        return pd.concat([Z.fillna(self.zmed), miss], axis=1).values

    def schema_check(self, X):
        reasons = pd.Series("", index=X.index)
        for c in CATEGORICAL_FEATURES:
            bad = ~X[c].astype(str).isin(self.cats[c])
            reasons[bad] += f"{c}:categoría_desconocida;"
        for c in NUMERIC_FEATURES:
            v = X[c]
            rng = self.hi[c] - self.lo[c]
            bad = v.notna() & ((v < self.lo[c] - 0.5 * rng) | (v > self.hi[c] + rng))
            reasons[bad] += f"{c}:fuera_de_rango;"
        bad = X["loan_amount"].isna()
        reasons[bad] += "loan_amount:faltante;"
        return reasons

    def ood_score(self, X):
        return -self.iso.score_samples(self._z(X))  # mayor = más anómalo

    def flag(self, X):
        sch = self.schema_check(X)
        ood = -self.ood_score(X) < self.thr
        return (sch != "") | ood, sch, ood


def main():
    reg = json.loads((MODELS / "model_registry.json").read_text())
    sel = reg["_selected"]
    thr = reg[sel]["threshold"]
    run = Run("09_course_audit", {"selected_model": sel, "threshold": thr, "domain_state": DOMAIN_STATE,
                                  "ood_expected_flag_rate": 0.01, "mia_sample": 20000, "xai_sample": 400,
                                  "bootstrap_equal_capacity": B_CAP, "extraction_queries": 20000, "group_cv_folds": 5})
    configure_warnings(run)
    df = load_data()
    preds = pd.read_parquet(DATA_PROCESSED / "predictions.parquet")
    model = joblib.load(MODELS / f"{sel}.joblib")
    tr, va, te, de = (df[df.split == s] for s in ("train", "valid", "test", "deploy"))
    dep = preds[preds.split == "deploy"].copy()
    dep["yhat"] = (dep[f"p_{sel}"] >= thr).astype(int)
    out = {}

    # ---------------- A. Matriz de fairness e imposibilidad ----------------
    rows = []
    for attr, g in CONTRASTS:
        ref = REFERENCE[attr]
        a, b = dep[dep[attr] == g], dep[dep[attr] == ref]
        ra, rb = rates(a.approved, a.yhat), rates(b.approved, b.yhat)
        rows.append({"atributo": attr, "grupo": g, "referencia": ref, "n": len(a),
                     **{f"{k}_grupo": v for k, v in ra.items()}, **{f"{k}_ref": v for k, v in rb.items()},
                     "dif_tasa_base": ra["tasa_base"] - rb["tasa_base"],
                     "DIR_paridad_demografica": ra["seleccion"] / rb["seleccion"],
                     "delta_TPR": ra["tpr"] - rb["tpr"], "delta_FPR": ra["fpr"] - rb["fpr"],
                     "delta_PPV": ra["ppv"] - rb["ppv"]})
    fm = pd.DataFrame(rows)
    fm.round(4).to_csv(TABLES / "fairness_metric_matrix.csv", index=False)
    run.add_output(TABLES / "fairness_metric_matrix.csv")
    for r in fm.itertuples():
        run.log(f"Matriz fairness {r.grupo} vs {r.referencia}: tasa base {r.tasa_base_grupo:.3f}/{r.tasa_base_ref:.3f} | "
                f"DIR={r.DIR_paridad_demografica:.3f} | ΔTPR={r.delta_TPR:+.3f} | ΔFPR={r.delta_FPR:+.3f} | ΔPPV={r.delta_PPV:+.3f}")
    h = fm.iloc[0]
    out["impossibility"] = {"base_rate_gap_hisp": h.dif_tasa_base, "DIR": h.DIR_paridad_demografica,
                            "delta_TPR": h.delta_TPR, "delta_FPR": h.delta_FPR, "delta_PPV": h.delta_PPV}

    # ---------------- B. Peor subgrupo --------------------------------------
    wg = []
    for attr in ["ethnicity", "race", "sex", "age_group"]:
        for g, d in dep.groupby(attr):
            if len(d) < 300 or g in {"No declarada", "No declarado", "Conjunta"}:
                continue
            wg.append({"atributo": attr, "grupo": g, "n": len(d), "auc": roc_auc_score(d.approved, d[f"p_{sel}"]),
                       "exactitud_balanceada": balanced_accuracy_score(d.approved, d.yhat),
                       "ece": ece(d.approved.values, d[f"p_{sel}"].values)})
    wg = pd.DataFrame(wg).sort_values("auc")
    wg.round(4).to_csv(TABLES / "worst_group_performance.csv", index=False)
    run.add_output(TABLES / "worst_group_performance.csv")
    w = wg.iloc[0]
    run.log(f"Peor subgrupo por AUC: {w.grupo} ({w.atributo}) AUC={w.auc:.4f}; global={roc_auc_score(dep.approved, dep[f'p_{sel}']):.4f}")
    run.metric("worst_group_auc", round(float(w.auc), 4))
    run.metric("worst_group_name", w.grupo)
    run.metric("worst_group_bal_acc", round(float(wg.exactitud_balanceada.min()), 4))
    out["worst_group"] = {"grupo": w.grupo, "auc": float(w.auc), "auc_global": float(roc_auc_score(dep.approved, dep[f"p_{sel}"])),
                          "min_bal_acc": float(wg.exactitud_balanceada.min()),
                          "min_bal_acc_group": wg.sort_values("exactitud_balanceada").iloc[0].grupo}

    # ---------------- C. Asimetría del error (barrido de umbral) -----------
    sweep = []
    y = dep.approved.values
    p = dep[f"p_{sel}"].values
    hm, nh = (dep.ethnicity == "Hispano o latino").values, (dep.ethnicity == "No hispano").values
    for t in sorted(set(np.round(np.arange(0.50, 0.925, 0.025), 3).tolist()) | {thr}):
        yh = (p >= t).astype(int)
        fp = ((yh == 1) & (y == 0)).sum()
        fn = ((yh == 0) & (y == 1)).sum()
        sweep.append({"umbral": t, "tasa_aprobacion": yh.mean(),
                      "falsos_positivos": int(fp), "falsos_negativos": int(fn),
                      "fpr_aprob_discordante": yh[y == 0].mean(), "fnr_rechazo_discordante": 1 - yh[y == 1].mean(),
                      "DIR_hisp": yh[hm].mean() / yh[nh].mean(),
                      "fnr_hisp": 1 - yh[hm & (y == 1)].mean(), "fnr_nohisp": 1 - yh[nh & (y == 1)].mean(),
                      "elegido": t == thr})
    sw = pd.DataFrame(sweep)
    sw.round(4).to_csv(TABLES / "threshold_sweep.csv", index=False)
    run.add_output(TABLES / "threshold_sweep.csv")
    yh = (p >= thr).astype(int)
    out["asymmetry"] = {"threshold": thr, "fp": int(((yh == 1) & (y == 0)).sum()), "fn": int(((yh == 0) & (y == 1)).sum()),
                        "fpr": float(yh[y == 0].mean()), "fnr": float(1 - yh[y == 1].mean()),
                        "fnr_hisp": float(1 - yh[hm & (y == 1)].mean()), "fnr_nohisp": float(1 - yh[nh & (y == 1)].mean())}
    run.log(f"Discordancias con la decisión histórica en el umbral {thr:.4f}: FP={out['asymmetry']['fp']} (FPR={out['asymmetry']['fpr']:.3f}) | "
            f"FN={out['asymmetry']['fn']} (FNR={out['asymmetry']['fnr']:.3f}) | FNR hispano={out['asymmetry']['fnr_hisp']:.3f} "
            f"vs no hispano={out['asymmetry']['fnr_nohisp']:.3f}")

    # ---------------- D. Validación de entradas y OOD -----------------------
    guard = InputGuard().fit(tr[FEATURES].sample(80000, random_state=SEED), va[FEATURES])
    joblib.dump(guard, MODELS / "input_guard.joblib")
    run.add_output(MODELS / "input_guard.joblib")
    flag, sch, ood = guard.flag(de[FEATURES])
    run.metric("deploy_flag_rate", round(float(flag.mean()), 4))
    run.metric("deploy_schema_invalid_rate", round(float((sch != "").mean()), 4))
    run.metric("deploy_ood_rate", round(float(ood.mean()), 4))
    fl_eth = pd.Series(flag.values, index=de.index).groupby(de.ethnicity).mean()
    run.log("Escalamiento por validación/OOD según etnia: " + "; ".join(f"{k}={v:.3%}" for k, v in fl_eth.items()))
    # Pruebas sintéticas OOD: dependencias rotas y valores extremos
    base = de[FEATURES].sample(5000, random_state=SEED).reset_index(drop=True)
    perm = base.copy()
    for c in NUMERIC_FEATURES:
        perm[c] = RNG.permutation(perm[c].values)
    extreme = base.copy()
    for c in ["loan_amount", "property_value", "income"]:
        extreme[c] = extreme[c] * RNG.choice([0.05, 20], len(extreme))
    s_in = guard.ood_score(base)
    auc_perm = roc_auc_score(np.r_[np.zeros(len(base)), np.ones(len(perm))], np.r_[s_in, guard.ood_score(perm)])
    auc_ext = roc_auc_score(np.r_[np.zeros(len(base)), np.ones(len(extreme))], np.r_[s_in, guard.ood_score(extreme)])
    ext_flag = guard.flag(extreme)[0].mean()
    run.metric("ood_auroc_permuted", round(float(auc_perm), 4))
    run.metric("ood_auroc_extreme", round(float(auc_ext), 4))
    run.metric("extreme_flag_rate", round(float(ext_flag), 4))
    out["ood"] = {"deploy_flag_rate": float(flag.mean()), "deploy_schema_invalid_rate": float((sch != "").mean()),
                  "deploy_ood_rate": float(ood.mean()), "auroc_permuted": float(auc_perm), "auroc_extreme": float(auc_ext),
                  "extreme_flag_rate": float(ext_flag), "flag_by_ethnicity": {k: float(v) for k, v in fl_eth.items()}}

    # ---------------- E. Cambio de dominio (Nuevo México) -------------------
    nm = pd.read_parquet(DATA_PROCESSED / "hmda_domain_shift.parquet")
    for c in CATEGORICAL_FEATURES:
        nm[c] = nm[c].astype(str)
    pn = model.predict_proba(nm[FEATURES])[:, 1]
    yn = nm.approved.values
    yhn = (pn >= thr).astype(int)
    hmn, nhn = (nm.ethnicity == "Hispano o latino").values, (nm.ethnicity == "No hispano").values
    s_nm = guard.ood_score(nm[FEATURES])
    s_az = guard.ood_score(de[FEATURES].sample(len(nm), random_state=SEED))
    dom = {"n": int(len(nm)), "auc": float(roc_auc_score(yn, pn)), "ece": float(ece(yn, pn)),
           "tasa_obs": float(yn.mean()), "tasa_pred": float(yhn.mean()),
           "DIR_hisp_obs": float(yn[hmn].mean() / yn[nhn].mean()), "DIR_hisp_pred": float(yhn[hmn].mean() / yhn[nhn].mean()),
           "share_hisp": float(hmn.mean()),
           "auc_hisp": float(roc_auc_score(yn[hmn], pn[hmn])), "auc_nohisp": float(roc_auc_score(yn[nhn], pn[nhn])),
           "ood_flag_rate": float(guard.flag(nm[FEATURES])[0].mean()),
           "auroc_az_vs_nm": float(roc_auc_score(np.r_[np.zeros(len(s_az)), np.ones(len(s_nm))], np.r_[s_az, s_nm]))}
    out["domain"] = dom
    for k, v in dom.items():
        run.metric(f"domain_{k}", round(v, 4) if isinstance(v, float) else v)

    # ---------------- F. Auditoría de memorización --------------------------
    def logits_loss(X, yv):
        pp = np.clip(model.predict_proba(X[FEATURES])[:, 1], 1e-6, 1 - 1e-6)
        return -(yv * np.log(pp) + (1 - yv) * np.log(1 - pp)), pp
    mem = tr.sample(20000, random_state=SEED)
    non = pd.concat([va, te]).sample(20000, random_state=SEED)
    lm, pm = logits_loss(mem, mem.approved.values)
    ln, pnn = logits_loss(non, non.approved.values)
    lab = np.r_[np.ones(len(mem)), np.zeros(len(non))]
    mia_loss = roc_auc_score(lab, -np.r_[lm, ln])
    auc_tr, auc_te = roc_auc_score(mem.approved, pm), roc_auc_score(non.approved, pnn)

    def label_robustness(X, k=10):
        base_lab = model.predict(X[FEATURES])
        same = np.zeros(len(X))
        for _ in range(k):
            Xp = X[FEATURES].copy()
            for c in ["loan_amount", "property_value", "income", "loan_to_value_ratio", "dti"]:
                Xp[c] = Xp[c] * RNG.normal(1, 0.05, len(Xp))
            same += model.predict(Xp) == base_lab
        return same / k
    ms, ns = mem.sample(4000, random_state=SEED), non.sample(4000, random_state=SEED)
    mia_label = roc_auc_score(np.r_[np.ones(len(ms)), np.zeros(len(ns))], np.r_[label_robustness(ms), label_robustness(ns)])
    out["memorization"] = {"auc_train": float(auc_tr), "auc_holdout": float(auc_te), "gap_auc": float(auc_tr - auc_te),
                           "logloss_train": float(lm.mean()), "logloss_holdout": float(ln.mean()),
                           "mia_loss_auc": float(mia_loss), "mia_label_only_auc": float(mia_label)}
    for k, v in out["memorization"].items():
        run.metric(f"mem_{k}", round(v, 4))
    run.log(f"Memorización: brecha AUC train-holdout={auc_tr - auc_te:+.4f}; ataque por pérdida AUC={mia_loss:.4f}; "
            f"ataque solo-etiquetas AUC={mia_label:.4f} (≈0,5: estos dos ataques no obtuvieron señal; resultado negativo limitado)")

    # ---------------- G. Calidad de las explicaciones -----------------------
    smp = de.sample(400, random_state=SEED + 7)
    bg1 = tr.sample(200, random_state=SEED + 1)
    bg2 = tr.sample(200, random_state=SEED + 2)
    sv1, base1, names, _ = shap_explain(model, smp[FEATURES], bg1[FEATURES], seed=SEED)
    sv2, _, _, _ = shap_explain(model, smp[FEATURES], bg2[FEATURES], seed=SEED + 5)
    absv = np.abs(sv1)
    concision = float(np.mean(np.sort(absv, 1)[:, -3:].sum(1) / absv.sum(1)))
    rho = float(np.nanmean([spearmanr(a, b).statistic for a, b in zip(sv1, sv2)]))
    top3_same = float(np.mean([set(np.argsort(-np.abs(a))[:3]) == set(np.argsort(-np.abs(b))[:3]) for a, b in zip(sv1, sv2)]))
    prep, clf = model.named_steps["prep"], model.named_steps["clf"]
    Xt = prep.transform(smp[FEATURES])
    bgt = prep.transform(bg1[FEATURES])
    margin = clf.decision_function(Xt)

    def deletion(idx_fn):
        Xd = Xt.copy()
        for i in range(len(Xd)):
            for j in idx_fn(i):
                Xd[i, j] = bgt[RNG.integers(0, len(bgt)), j]
        return np.abs(clf.decision_function(Xd) - margin).mean()
    d_top = deletion(lambda i: np.argsort(-absv[i])[:3])
    d_rand = deletion(lambda i: RNG.choice(len(names), 3, replace=False))
    out["xai_quality"] = {"concision_top3_share": concision, "robustness_spearman": rho, "robustness_top3_identical": top3_same,
                          "fidelity_delta_top3": float(d_top), "fidelity_delta_random3": float(d_rand),
                          "fidelity_ratio": float(d_top / d_rand)}
    for k, v in out["xai_quality"].items():
        run.metric(f"xai_{k}", round(v, 4))
    run.log(f"Calidad XAI: concisión top-3={concision:.1%}; robustez Spearman={rho:.3f}, top-3 idéntico={top3_same:.1%}; "
            f"fidelidad: Δlogit al quitar top-3={d_top:.3f} vs 3 al azar={d_rand:.3f} (×{d_top / d_rand:.1f})")

    # ---------------- H. Comparación a igual capacidad ----------------------
    y25 = dep.approved.values
    k_obs = int(y25.sum())                 # créditos aprobados realmente en 2025
    k_mod = int(dep.yhat.sum())            # créditos que aprueba el modelo con su umbral
    p25 = dep[f"p_{sel}"].values
    cap_rows = [capacity_report("Decisiones históricas (observadas)", y25, y25, dep),
                capacity_report("Modelo con su umbral de decisión", y25, dep.yhat.values, dep),
                capacity_report("Modelo a igual capacidad que la historia", y25, top_k(p25, k_obs), dep)]
    # Mitigación a igual capacidad (mismo número de aprobaciones que la historia)
    rw = joblib.load(MODELS / "MIT_reweighing.joblib")
    p_rw = rw["clf"].predict_proba(rw["prep"].transform(de[FEATURES]))[:, 1]
    eg = joblib.load(MODELS / "MIT_expgrad_dp.joblib")
    p_eg = eg["eg"]._pmf_predict(eg["prep"].transform(de[FEATURES]))[:, 1]
    cap_rows += [capacity_report("Reponderación, igual capacidad", y25, top_k(p_rw, k_obs), dep),
                 capacity_report("Gradiente exponenciado, igual capacidad", y25, top_k(p_eg, k_obs), dep),
                 capacity_report("Umbrales por grupo (paridad), igual capacidad", y25, group_top_k(p25, dep.ethnicity.values, k_obs), dep)]
    # Modelos candidatos a igual capacidad (para comparar su brecha sin efecto de volumen)
    policies = {"Decisiones históricas (observadas)": y25, "Modelo con su umbral de decisión": dep.yhat.values,
                "Modelo a igual capacidad que la historia": top_k(p25, k_obs),
                "Reponderación, igual capacidad": top_k(p_rw, k_obs), "Gradiente exponenciado, igual capacidad": top_k(p_eg, k_obs),
                "Umbrales por grupo (paridad), igual capacidad": group_top_k(p25, dep.ethnicity.values, k_obs)}
    for mname, lab in [("M1_LR", "Regresión logística, igual capacidad"), ("M4_GAM", "GAM aditivo interpretable, igual capacidad"),
                       ("M3_HGB", "Boosting sin restricciones, igual capacidad")]:
        policies[lab] = top_k(dep[f"p_{mname}"].values, k_obs)
        cap_rows.append(capacity_report(lab, y25, policies[lab], dep))
    cap = pd.DataFrame(cap_rows)
    ci = bootstrap_capacity(policies, y25, dep)
    cap = cap.merge(ci, on="politica", how="left")
    cap.round(4).to_csv(TABLES / "equal_capacity_comparison.csv", index=False)
    run.add_output(TABLES / "equal_capacity_comparison.csv")
    for r in cap.itertuples():
        run.log(f"Igual capacidad | {r.politica}: aprobaciones={r.aprobaciones} | rechazos discordantes={r.rechazos_discordantes} "
                f"(hisp {r.FN_hisp}, no hisp {r.FN_nohisp}; Δ vs modelo base IC95 {r.d_rechazos_ic95_inf:+.0f} a {r.d_rechazos_ic95_sup:+.0f}) | "
                f"aprobaciones discordantes={r.aprobaciones_discordantes} | DIR hisp={r.DIR_hisp:.3f} "
                f"(IC95 {r.DIR_hisp_ic95_inf:.3f}-{r.DIR_hisp_ic95_sup:.3f}) mujer={r.DIR_mujer:.3f} >74={r.DIR_mayor74:.3f} | "
                f"exact. bal.={r.exactitud_balanceada:.3f}")
    # Matriz de errores por grupo frente a la decisión histórica (conteos y denominadores)
    em = pd.DataFrame(error_matrix("Modelo con su umbral de decisión", y25, policies["Modelo con su umbral de decisión"], dep) +
                      error_matrix("Modelo a igual capacidad que la historia", y25, policies["Modelo a igual capacidad que la historia"], dep))
    em.round(4).to_csv(TABLES / "error_matrix_by_group.csv", index=False)
    run.add_output(TABLES / "error_matrix_by_group.csv")
    out["equal_capacity"] = {"k_obs": k_obs, "k_model": k_mod, "rows": cap.to_dict(orient="records")}
    # Cambio de dominio a igual capacidad: mismo número de aprobaciones que la historia en Nuevo México
    k_nm = int(yn.sum())
    yh_nm_cap = top_k(pn, k_nm)
    dom_cap = capacity_report("Nuevo México: modelo a igual capacidad", yn, yh_nm_cap, nm)
    dom_hist = capacity_report("Nuevo México: decisiones históricas", yn, yn, nm)
    dom_thr = capacity_report("Nuevo México: modelo con umbral de Arizona", yn, yhn, nm)
    pd.DataFrame([dom_hist, dom_thr, dom_cap]).round(4).to_csv(TABLES / "domain_equal_capacity.csv", index=False)
    run.add_output(TABLES / "domain_equal_capacity.csv")
    out["domain_equal_capacity"] = {"hist": dom_hist, "umbral_az": dom_thr, "igual_capacidad": dom_cap}
    run.log(f"Nuevo México a igual capacidad ({k_nm} aprobaciones): DIR hisp modelo={dom_cap['DIR_hisp']:.3f} vs histórico "
            f"{dom_hist['DIR_hisp']:.3f}; con umbral de Arizona={dom_thr['DIR_hisp']:.3f} ({dom_thr['aprobaciones']} aprobaciones)")
    for k_, v_ in [("cap_DIR_hisp_model_eqcap", cap_rows[2]["DIR_hisp"]), ("cap_DIR_mujer_model_eqcap", cap_rows[2]["DIR_mujer"]),
                   ("cap_DIR_74_model_eqcap", cap_rows[2]["DIR_mayor74"]), ("cap_DIR_hisp_nm_eqcap", dom_cap["DIR_hisp"])]:
        run.metric(k_, round(v_, 4))

    # ---------------- I. Extracción del modelo por consultas ---------------
    # Un atacante con 20.000 consultas entrena un modelo sustituto. Se compara qué
    # filtra la salida: solo la recomendación (aprobar/rechazar) o la probabilidad.
    pool = de.sample(40000, random_state=SEED + 11)
    q, ev_ = pool.iloc[:20000], pool.iloc[20000:]
    p_q = model.predict_proba(q[FEATURES])[:, 1]
    p_ev = model.predict_proba(ev_[FEATURES])[:, 1]
    yh_ev = (p_ev >= thr).astype(int)
    cat_mask = [False] * len(NUMERIC_FEATURES) + [True] * len(CATEGORICAL_FEATURES)
    ext = {}
    for mode, target in [("solo_recomendacion", (p_q >= thr).astype(int)), ("probabilidad", p_q)]:
        from sklearn.ensemble import HistGradientBoostingRegressor
        from sklearn.pipeline import Pipeline as _Pipe
        if mode == "probabilidad":
            sur = _Pipe([("prep", hgb_preprocessor()), ("m", HistGradientBoostingRegressor(max_iter=300, categorical_features=cat_mask, random_state=SEED))])
            sur.fit(q[FEATURES], target)
            s_ev = np.clip(sur.predict(ev_[FEATURES]), 0, 1)
        else:
            sur = _Pipe([("prep", hgb_preprocessor()), ("m", HistGradientBoostingClassifier(max_iter=300, categorical_features=cat_mask, random_state=SEED))])
            sur.fit(q[FEATURES], target)
            s_ev = sur.predict_proba(ev_[FEATURES])[:, 1]
        agree = float(((s_ev >= (thr if mode == "probabilidad" else 0.5)).astype(int) == yh_ev).mean())
        ext[mode] = {"concordancia_recomendacion": agree, "auc_sustituto_vs_historia": float(roc_auc_score(ev_.approved, s_ev)),
                     "auc_modelo_vs_historia": float(roc_auc_score(ev_.approved, p_ev))}
        run.log(f"Extracción ({mode}): el sustituto replica la recomendación en {agree:.1%} de 20.000 casos nuevos; "
                f"AUC sustituto={ext[mode]['auc_sustituto_vs_historia']:.4f} vs modelo={ext[mode]['auc_modelo_vs_historia']:.4f}")
        run.metric(f"extraction_agreement_{mode}", round(agree, 4))
    out["extraction"] = ext

    # ---------------- J. Validación agrupada por entidad -------------------
    d24 = df[df.split.isin(["train", "valid", "test"])].reset_index(drop=True)
    params = reg["M2_HGB_mono"]["params"]
    from s03_train import make_hgb
    gcv = []
    for scheme, splitter, groups in [("Aleatoria estratificada", StratifiedKFold(5, shuffle=True, random_state=SEED), None),
                                     ("Agrupada por entidad (LEI)", GroupKFold(5), d24["lei"].values)]:
        for k, (a_, b_) in enumerate(splitter.split(d24[FEATURES], d24.approved, groups), 1):
            mdl = make_hgb(params, True)
            mdl.fit(d24.iloc[a_][FEATURES], d24.approved.iloc[a_])
            auc = roc_auc_score(d24.approved.iloc[b_], mdl.predict_proba(d24.iloc[b_][FEATURES])[:, 1])
            gcv.append({"esquema": scheme, "pliegue": k, "auc": auc, "n_prueba": len(b_),
                        "entidades_en_prueba": int(d24.iloc[b_]["lei"].nunique())})
            run.log(f"Validación {scheme} | pliegue {k}: AUC={auc:.4f} (n={len(b_)})")
    gcv = pd.DataFrame(gcv)
    gcv.round(4).to_csv(TABLES / "grouped_validation.csv", index=False)
    run.add_output(TABLES / "grouped_validation.csv")
    gs = gcv.groupby("esquema").auc.agg(["mean", "std", "min"])
    out["grouped_validation"] = {k: {"auc_media": float(v["mean"]), "auc_sd": float(v["std"]), "auc_min": float(v["min"])}
                                 for k, v in gs.iterrows()}
    out["grouped_validation"]["n_entidades_2024"] = int(d24["lei"].nunique())
    run.metric("grouped_cv_auc_random", round(float(gs.loc["Aleatoria estratificada", "mean"]), 4))
    run.metric("grouped_cv_auc_by_lender", round(float(gs.loc["Agrupada por entidad (LEI)", "mean"]), 4))

    save_json(out, TABLES / "course_audit_summary.json")
    run.add_output(TABLES / "course_audit_summary.json")
    run.close()


if __name__ == "__main__":
    main()
