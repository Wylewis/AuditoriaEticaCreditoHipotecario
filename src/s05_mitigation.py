"""Etapa 5. Mitigación de sesgos y costo de cada intervención.

Tres familias de técnicas sobre el modelo seleccionado. Se comparan en 2025 en
un análisis EXPLORATORIO posterior a la congelación del modelo (2025 deja de ser
una evaluación independiente para estas decisiones). La comparación válida es a
igual número de aprobaciones (etapa 9, sección H); esta tabla con el umbral
propio de cada técnica queda solo como referencia. Todas las métricas se miden
frente a la decisión histórica, que puede contener sesgo: "error" significa
discrepancia con la práctica pasada, no daño demostrado.

  (a) Pre-procesamiento: reponderación de Kamiran y Calders. El atributo
      protegido se usa SOLO durante el entrenamiento (art. 4 bis RIA, antes 10.5).
  (b) En el entrenamiento: gradiente exponenciado (Agarwal et al.) con
      restricción de paridad demográfica. También usa el atributo protegido
      solo al entrenar.
  (c) Post-procesamiento: umbrales por grupo (Hardt et al.). Necesita el
      atributo protegido EN CADA DECISIÓN, lo que equivale a trato
      diferenciado directo; su licitud depende de la jurisdicción, la finalidad
      y la base legal (Carta, art. 21), por lo que aquí se trata solo como
      experimento de referencia.
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from fairlearn.postprocessing import ThresholdOptimizer
from fairlearn.reductions import DemographicParity, ExponentiatedGradient
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import configure_warnings, hgb_preprocessor, load_data  # noqa: E402
from config import CATEGORICAL_FEATURES, DATA_PROCESSED, FEATURES, LOGS, MODELS, NUMERIC_FEATURES, SEED, TABLES  # noqa: E402
from s03_train import MONO  # noqa: E402
from tracking import Run, save_json, sha256  # noqa: E402

SENS = "ethnicity"


def fairness_summary(d, yhat, score=None) -> dict:
    d = d.assign(yhat=yhat)
    rate = d.groupby(SENS)["yhat"].mean()
    tpr = d[d.approved == 1].groupby(SENS)["yhat"].mean()
    race_rate = d.groupby("race")["yhat"].mean()
    sex_rate = d.groupby("sex")["yhat"].mean()
    age_rate = d.groupby("age_group")["yhat"].mean()
    out = {
        "accuracy": accuracy_score(d.approved, yhat),
        "balanced_accuracy": balanced_accuracy_score(d.approved, yhat),
        "auc": roc_auc_score(d.approved, score) if score is not None else np.nan,
        "tasa_aprob_pred": float(np.mean(yhat)),
        "tasa_hisp": rate["Hispano o latino"], "tasa_nohisp": rate["No hispano"],
        "DIR_hisp": rate["Hispano o latino"] / rate["No hispano"],
        "EOD_hisp": tpr["Hispano o latino"] - tpr["No hispano"],
        "DIR_indigena": race_rate["Indígena americana o nativa de Alaska"] / race_rate["Blanca"],
        "DIR_afro": race_rate["Negra o afroamericana"] / race_rate["Blanca"],
        "DIR_mujer": sex_rate["Mujer"] / sex_rate["Hombre"],
        "DIR_mayor74": age_rate[">74"] / age_rate["35-44"],
    }
    return {k: round(float(v), 4) for k, v in out.items()}


def main():
    from codecarbon import OfflineEmissionsTracker
    reg = json.loads((MODELS / "model_registry.json").read_text())
    sel = reg["_selected"]
    base_params = reg[sel]["params"] if sel != "M1_LR" else reg["M2_HGB_mono"]["params"]
    base_name = sel if sel != "M1_LR" else "M2_HGB_mono"
    n_iter = reg[base_name]["n_iter"]
    run = Run("05_mitigation", {"base_model": base_name, "base_params": base_params, "n_iter_fixed": n_iter,
                                "sensitive_attribute": SENS, "techniques": ["reweighing", "exponentiated_gradient_DP", "threshold_optimizer_DP (referencia)"]})
    configure_warnings(run)
    df = load_data()
    tr, va, de = df[df.split == "train"], df[df.split == "valid"], df[df.split == "deploy"]
    tracker = OfflineEmissionsTracker(country_iso_code="BOL", output_dir=str(LOGS), project_name="05_mitigation",
                                      log_level="error", save_to_file=True)
    tracker.start()
    prep = hgb_preprocessor().fit(tr[FEATURES])
    Xtr, Xva, Xde = prep.transform(tr[FEATURES]), prep.transform(va[FEATURES]), prep.transform(de[FEATURES])
    cat_mask = [False] * len(NUMERIC_FEATURES) + [True] * len(CATEGORICAL_FEATURES)
    mono = [MONO.get(f, 0) for f in NUMERIC_FEATURES] + [0] * len(CATEGORICAL_FEATURES)

    def hgb():
        return HistGradientBoostingClassifier(
            learning_rate=base_params["learning_rate"], max_leaf_nodes=base_params["max_leaf_nodes"],
            l2_regularization=base_params["l2_regularization"], min_samples_leaf=40, max_iter=n_iter,
            early_stopping=False, categorical_features=cat_mask,
            monotonic_cst=mono if "mono" in base_name else None, random_state=SEED)

    rows = []
    hist_rate = tr.approved.mean()

    # Línea base (mismo algoritmo, sin mitigación, iteraciones fijas)
    base = hgb().fit(Xtr, tr.approved)
    thr = float(np.quantile(base.predict_proba(Xva)[:, 1], 1 - hist_rate))
    p = base.predict_proba(Xde)[:, 1]
    r = fairness_summary(de, (p >= thr).astype(int), p)
    rows.append({"estrategia": "Sin mitigación (línea base)", "usa_atributo_en_decision": "No", **r})
    run.log(f"Línea base: {r}")

    # (a) Reponderación
    joint = tr.groupby([SENS, "approved"]).size() / len(tr)
    pa = tr[SENS].value_counts(normalize=True)
    py = tr.approved.value_counts(normalize=True)
    w = tr.apply(lambda r_: pa[r_[SENS]] * py[r_["approved"]] / joint[(r_[SENS], r_["approved"])], axis=1).values
    run.log("Pesos de reponderación por (etnia, decisión): " +
            json.dumps({f"{a}|{y}": round(float(pa[a] * py[y] / joint[(a, y)]), 4) for a, y in joint.index}, ensure_ascii=False))
    rw = hgb().fit(Xtr, tr.approved, sample_weight=w)
    thr_rw = float(np.quantile(rw.predict_proba(Xva)[:, 1], 1 - hist_rate))
    p = rw.predict_proba(Xde)[:, 1]
    r = fairness_summary(de, (p >= thr_rw).astype(int), p)
    rows.append({"estrategia": "Reponderación (pre-procesamiento)", "usa_atributo_en_decision": "No", **r})
    run.log(f"Reponderación: {r}")
    joblib.dump({"prep": prep, "clf": rw, "threshold": thr_rw}, MODELS / "MIT_reweighing.joblib")
    run.add_output(MODELS / "MIT_reweighing.joblib")

    # (b) Gradiente exponenciado con paridad demográfica
    eg = ExponentiatedGradient(hgb(), constraints=DemographicParity(difference_bound=0.02), eps=0.01, max_iter=30,
                               nu=1e-6)
    eg.fit(Xtr, tr.approved, sensitive_features=tr[SENS])
    run.log(f"Gradiente exponenciado: {len(eg.predictors_)} predictores, pesos no nulos={(eg.weights_ > 0).sum()}")
    p = eg._pmf_predict(Xde)[:, 1]
    yhat = eg.predict(Xde, random_state=SEED)
    r = fairness_summary(de, yhat, p)
    rows.append({"estrategia": "Gradiente exponenciado, paridad demográfica (entrenamiento)", "usa_atributo_en_decision": "No", **r})
    run.log(f"Gradiente exponenciado: {r}")
    joblib.dump({"prep": prep, "eg": eg}, MODELS / "MIT_expgrad_dp.joblib")
    run.add_output(MODELS / "MIT_expgrad_dp.joblib")

    # (c) Umbrales por grupo (solo referencia)
    to = ThresholdOptimizer(estimator=base, constraints="demographic_parity", objective="balanced_accuracy_score",
                            prefit=True, predict_method="predict_proba")
    to.fit(Xva, va.approved, sensitive_features=va[SENS])
    yhat = to.predict(Xde, sensitive_features=de[SENS], random_state=SEED)
    r = fairness_summary(de, yhat, None)
    rows.append({"estrategia": "Umbrales por grupo (post-procesamiento)", "usa_atributo_en_decision": "Sí (trato directo diferenciado)", **r})
    run.log(f"Umbrales por grupo (experimento de referencia): {r}")

    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "mitigation.csv", index=False)
    run.add_output(TABLES / "mitigation.csv")
    for _, rr in out.iterrows():
        run.metric(f"DIR_hisp::{rr.estrategia}", rr.DIR_hisp)
        run.metric(f"balanced_accuracy::{rr.estrategia}", rr.balanced_accuracy)
    emissions = tracker.stop()
    run.metric("energy_kwh", round(float(tracker.final_emissions_data.energy_consumed), 6))
    run.metric("emissions_kgco2e", round(float(emissions), 6))
    run.close()


if __name__ == "__main__":
    main()
