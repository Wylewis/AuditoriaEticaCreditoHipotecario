"""Etapa 6. Explicabilidad (art. 13 y 86 RIA; art. 15.1.h y 22 RGPD).

  1. Explicación global del modelo interpretable: odds ratios de la regresión
     logística.
  2. Explicación global del modelo seleccionado: valores SHAP medios absolutos.
     SHAP es una explicación POST HOC de una caja negra restringida: verifica
     consistencia matemática (aditividad), no causalidad ni comprensión humana.
  3. Descomposición de la brecha hispano / no hispano: qué variables explican
     la diferencia en el puntaje medio.
  4. Explicaciones locales para casos concretos, con una carta modelo de
     explicación al solicitante.
  5. Explicaciones contrafactuales INDICATIVAS ("qué cambio en monto o
     deuda/ingreso cambiaría la recomendación") y carga por grupo. Recorren
     una cuadrícula sin restricciones de factibilidad, tiempo, costo ni
     causalidad: no son recomendaciones de acción garantizadas. Se reporta qué
     parte requiere solo cambios moderados (monto ≤ 20 % y deuda/ingreso ≤ 6 pts).
  6. Verificación de monotonía (coherencia económica).
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import configure_warnings, load_data, shap_explain  # noqa: E402
from config import DATA_PROCESSED, FEATURES, MODELS, NUMERIC_FEATURES, SEED, TABLES  # noqa: E402
from tracking import Run, save_json  # noqa: E402

NOMBRES = {
    "loan_amount": "Monto solicitado", "loan_to_value_ratio": "Relación préstamo/valor",
    "loan_term": "Plazo", "property_value": "Valor de la propiedad", "income": "Ingreso anual",
    "dti": "Relación deuda/ingreso", "lti": "Relación préstamo/ingreso", "loan_type": "Tipo de préstamo",
    "loan_purpose": "Propósito del préstamo", "lien_status": "Prelación del gravamen",
    "open_end_line_of_credit": "Línea de crédito abierta", "occupancy_type": "Tipo de ocupación",
    "construction_method": "Método de construcción", "total_units": "Número de unidades",
    "has_coapplicant": "Existencia de co-solicitante", "conforming_loan_limit": "Límite de préstamo conforme",
}


def lr_odds(model) -> pd.DataFrame:
    prep, clf = model.named_steps["prep"], model.named_steps["clf"]
    names = prep.get_feature_names_out()
    coef = clf.coef_[0]
    out = pd.DataFrame({"variable": names, "coeficiente": coef, "odds_ratio": np.exp(coef)})
    out["abs"] = out.coeficiente.abs()
    return out.sort_values("abs", ascending=False).drop(columns="abs")


def main():
    reg = json.loads((MODELS / "model_registry.json").read_text())
    sel = reg["_selected"]
    tree_name = sel if sel != "M1_LR" else "M2_HGB_mono"
    thr = reg[tree_name]["threshold"]
    run = Run("06_explain", {"selected_model": sel, "shap_model": tree_name, "shap_sample": 3000, "shap_method": "permutation", "shap_background": 200, "cf_sample": 2000})
    configure_warnings(run)
    df = load_data()
    dep = df[df.split == "deploy"].reset_index(drop=True)

    # 1. Regresión logística
    lr = joblib.load(MODELS / "M1_LR.joblib")
    odds = lr_odds(lr)
    odds.round(4).to_csv(TABLES / "lr_odds_ratios.csv", index=False)
    run.add_output(TABLES / "lr_odds_ratios.csv")
    for _, r in odds.head(8).iterrows():
        run.log(f"LR | {r.variable}: coef={r.coeficiente:.3f} OR={r.odds_ratio:.3f}")

    # 2. SHAP del modelo de árboles
    model = joblib.load(MODELS / f"{tree_name}.joblib")
    prep, clf = model.named_steps["prep"], model.named_steps["clf"]
    sample = dep.sample(3000, random_state=SEED)
    background = df[df.split == "train"].sample(200, random_state=SEED)
    Xs = prep.transform(sample[FEATURES])
    sv, base, _, err = shap_explain(model, sample[FEATURES], background[FEATURES], seed=SEED)
    feat_names = list(prep.get_feature_names_out())
    imp = pd.DataFrame({"variable": feat_names, "nombre": [NOMBRES[f] for f in feat_names],
                        "shap_medio_abs": np.abs(sv).mean(0)}).sort_values("shap_medio_abs", ascending=False)
    imp["participacion"] = imp.shap_medio_abs / imp.shap_medio_abs.sum()
    imp.round(5).to_csv(TABLES / "shap_global.csv", index=False)
    run.add_output(TABLES / "shap_global.csv")
    for _, r in imp.iterrows():
        run.log(f"SHAP | {r.nombre}: {r.shap_medio_abs:.4f} ({r.participacion:.1%})")
    # Verificación de aditividad SHAP: base + suma = margen del modelo (log-odds)
    run.metric("shap_additivity_max_error", float(err))

    # 3. Descomposición de la brecha por etnia
    gap_rows = []
    sh = pd.DataFrame(sv, columns=feat_names, index=sample.index)
    for g in ["Hispano o latino", "No hispano"]:
        m = sample.ethnicity == g
        gap_rows.append(sh[m].mean().rename(g))
    gap = pd.concat(gap_rows, axis=1)
    gap["diferencia"] = gap["Hispano o latino"] - gap["No hispano"]
    gap["nombre"] = [NOMBRES[f] for f in gap.index]
    gap = gap.sort_values("diferencia")
    gap.round(5).to_csv(TABLES / "shap_gap_ethnicity.csv")
    run.add_output(TABLES / "shap_gap_ethnicity.csv")
    run.log(f"Brecha total en log-odds (hispano - no hispano) = {gap['diferencia'].sum():.4f}")
    for f, r in gap.head(5).iterrows():
        run.log(f"  Contribución a la brecha | {r.nombre}: {r.diferencia:+.4f}")

    # 3b. Descomposición de las brechas amplificadas (sexo y edad)
    amp = {}
    for attr, g, ref in [("sex", "Mujer", "Hombre"), ("age_group", ">74", "35-44")]:
        a, b = sh[sample[attr] == g].mean(), sh[sample[attr] == ref].mean()
        dif = (a - b).rename("diferencia").to_frame()
        dif["nombre"] = [NOMBRES[f] for f in dif.index]
        dif["comparacion"] = f"{g} vs {ref}"
        amp[f"{attr}"] = dif.sort_values("diferencia")
        run.log(f"Brecha SHAP {g} vs {ref} = {dif.diferencia.sum():.4f}; principales: " +
                "; ".join(f"{r.nombre} {r.diferencia:+.3f}" for _, r in dif.sort_values('diferencia').head(3).iterrows()))
    pd.concat(amp.values()).round(5).to_csv(TABLES / "shap_gap_sex_age.csv")
    run.add_output(TABLES / "shap_gap_sex_age.csv")

    # 4. Explicaciones locales (tres casos de rechazo propuesto)
    p_s = clf.predict_proba(Xs)[:, 1]
    denied = np.where(p_s < thr)[0]
    rng = np.random.default_rng(SEED)
    cases = []
    for g in ["Hispano o latino", "No hispano", "Hispano o latino"]:
        pool = [i for i in denied if sample.iloc[i].ethnicity == g and i not in [c["_i"] for c in cases]]
        i = int(rng.choice(pool))
        contrib = pd.Series(sv[i], index=feat_names).sort_values()
        row = sample.iloc[i]
        factors = [{"variable": f, "nombre": NOMBRES[f], "valor": (None if pd.isna(row[f]) else row[f]),
                    "contribucion_logodds": round(float(v), 4)} for f, v in contrib.head(4).items()]
        cases.append({"_i": i, "caso": f"C{len(cases) + 1}", "probabilidad_aprobacion": round(float(p_s[i]), 4),
                      "umbral": round(thr, 4), "factores_desfavorables": factors,
                      "factores_favorables": [{"nombre": NOMBRES[f], "contribucion_logodds": round(float(v), 4)}
                                              for f, v in contrib.tail(2).items()]})

    # 5. Contrafactuales indicativos
    cf_pool = dep[(model.predict_proba(dep[FEATURES])[:, 1] < thr)].sample(2000, random_state=SEED)
    reds = np.arange(0, 55, 5)        # reducción del monto (%)
    dtis = np.arange(0, 33, 3)        # reducción de deuda/ingreso (puntos)
    best_cost = np.full(len(cf_pool), np.inf)
    best_r = np.full(len(cf_pool), np.nan)
    best_d = np.full(len(cf_pool), np.nan)
    for r in reds:
        for dd in dtis:
            X = cf_pool[FEATURES].copy()
            f = 1 - r / 100
            X["loan_amount"] *= f
            X["loan_to_value_ratio"] *= f
            X["lti"] *= f
            X["dti"] = np.maximum(X["dti"] - dd, 5)
            ok = model.predict_proba(X)[:, 1] >= thr
            cost = r / 50 + dd / 30
            upd = ok & (cost < best_cost)
            best_cost[upd], best_r[upd], best_d[upd] = cost, r, dd
    cf = cf_pool[["ethnicity", "race", "sex"]].copy()
    cf["factible"] = np.isfinite(best_cost)
    cf["reduccion_monto_pct"], cf["reduccion_dti_pts"], cf["costo"] = best_r, best_d, best_cost
    cf["cambio_moderado"] = cf.factible & (cf.reduccion_monto_pct <= 20) & (cf.reduccion_dti_pts <= 6)
    # El detalle por registro incluye atributos protegidos: se guarda solo en la copia local (no se publica)
    cf.to_csv(DATA_PROCESSED / "counterfactuals_sample.csv", index=False)
    burden = (cf.groupby("ethnicity").agg(n=("factible", "size"), factible=("factible", "mean"),
                                          cambio_moderado=("cambio_moderado", "mean"),
                                          costo_mediano=("costo", lambda s: s[np.isfinite(s)].median()),
                                          reduccion_monto_mediana=("reduccion_monto_pct", "median"),
                                          reduccion_dti_mediana=("reduccion_dti_pts", "median")).round(4))
    burden.to_csv(TABLES / "counterfactual_burden_ethnicity.csv")
    run.add_output(DATA_PROCESSED / "counterfactuals_sample.csv"); run.add_output(TABLES / "counterfactual_burden_ethnicity.csv")
    run.metric("cf_feasible_rate", round(float(cf.factible.mean()), 4))
    run.metric("cf_moderate_change_rate", round(float(cf.cambio_moderado.mean()), 4))
    for g, r in burden.iterrows():
        run.log(f"Contrafactual | {g}: n={r.n} factible={r.factible:.3f} costo_mediano={r.costo_mediano:.3f} "
                f"monto-{r.reduccion_monto_mediana}% dti-{r.reduccion_dti_mediana}pts")

    # contrafactual para los casos locales
    for c in cases:
        row = sample.iloc[[c["_i"]]]
        idx = row.index[0]
        found = None
        for r in reds:
            for dd in dtis:
                X = row[FEATURES].copy()
                f = 1 - r / 100
                X["loan_amount"] *= f; X["loan_to_value_ratio"] *= f; X["lti"] *= f
                X["dti"] = np.maximum(X["dti"] - dd, 5)
                if model.predict_proba(X)[:, 1][0] >= thr:
                    cost = r / 50 + dd / 30
                    if found is None or cost < found[2]:
                        found = (int(r), int(dd), cost)
        c["contrafactual"] = ({"reduccion_monto_pct": found[0], "reduccion_dti_pts": found[1]} if found else None)
        del c["_i"]  # el JSON publicado no incluye atributos protegidos ni identificadores
    save_json(cases, TABLES / "local_explanations.json")
    run.add_output(TABLES / "local_explanations.json")

    # 6. Verificación de monotonía
    chk = dep.sample(5000, random_state=SEED + 1)
    base_p = model.predict_proba(chk[FEATURES])[:, 1]
    viol = {}
    for f, delta, sign in [("dti", 5, -1), ("loan_to_value_ratio", 10, -1), ("lti", 0.5, -1), ("income", 20, +1)]:
        X = chk[FEATURES].copy()
        X[f] = X[f] + delta
        newp = model.predict_proba(X)[:, 1]
        bad = ((newp - base_p) * sign < -1e-9) & X[f].notna()
        viol[f] = int(bad.sum())
        run.log(f"Monotonía {f} (+{delta}, signo esperado {sign:+d}): violaciones={viol[f]} de {len(chk)}")
    run.metric("monotonicity_violations_total", int(sum(viol.values())))
    save_json(viol, TABLES / "monotonicity_check.json")
    run.add_output(TABLES / "monotonicity_check.json")
    run.close()


if __name__ == "__main__":
    main()
