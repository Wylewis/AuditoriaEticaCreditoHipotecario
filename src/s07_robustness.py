"""Etapa 7. Precisión, robustez y ciberseguridad (art. 15 RIA; requisito 2 HLEG).

  1. Intervalo de confianza bootstrap del AUC en 2025.
  2. Deriva temporal: índice de estabilidad poblacional (PSI) 2024 -> 2025 por
     variable y del puntaje del modelo.
  3. Perturbaciones: ruido de medición en ingreso, monto y valor; error de un
     rango en deuda/ingreso. Se mide la tasa de cambio de decisión, en total y
     por grupo (robustez equitativa).
  4. Estrés por datos faltantes en deuda/ingreso.
  5. Integridad: las huellas SHA-256 de los modelos coinciden con el registro y
     las predicciones son deterministas al recargar.
"""
import json
import sys
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_data  # noqa: E402
from config import CATEGORICAL_FEATURES, DATA_PROCESSED, FEATURES, MODELS, NUMERIC_FEATURES, SEED, TABLES  # noqa: E402
from tracking import Run, save_json, sha256  # noqa: E402

warnings.filterwarnings("ignore")
RNG = np.random.default_rng(SEED)


def psi_numeric(a: pd.Series, b: pd.Series, bins=10) -> float:
    a, b = a.dropna(), b.dropna()
    edges = np.unique(np.quantile(a, np.linspace(0, 1, bins + 1)))
    edges[0], edges[-1] = -np.inf, np.inf
    pa = np.histogram(a, edges)[0] / len(a)
    pb = np.histogram(b, edges)[0] / len(b)
    pa, pb = np.clip(pa, 1e-4, None), np.clip(pb, 1e-4, None)
    return float(np.sum((pb - pa) * np.log(pb / pa)))


def psi_cat(a: pd.Series, b: pd.Series) -> float:
    cats = set(a) | set(b)
    pa = a.value_counts(normalize=True).reindex(cats).fillna(0).clip(1e-4)
    pb = b.value_counts(normalize=True).reindex(cats).fillna(0).clip(1e-4)
    return float(np.sum((pb - pa) * np.log(pb / pa)))


def main():
    reg = json.loads((MODELS / "model_registry.json").read_text())
    sel = reg["_selected"]
    thr = reg[sel]["threshold"]
    run = Run("07_robustness", {"selected_model": sel, "threshold": thr, "noise_sd": 0.05, "bootstrap_auc": 300})
    df = load_data()
    tr, te, de = df[df.split == "train"], df[df.split == "test"], df[df.split == "deploy"]

    # 5. Integridad primero: si falla, no se evalúa nada más
    integ = {}
    for name, info in reg.items():
        if name.startswith("_"):
            continue
        h = sha256(MODELS / info["file"])
        integ[name] = {"registro": info["sha256"], "actual": h, "coincide": h == info["sha256"]}
        run.log(f"Integridad {name}: {'OK' if h == info['sha256'] else 'FALLA'} ({h[:16]}…)")
    assert all(v["coincide"] for v in integ.values()), "Huella de modelo alterada"
    model = joblib.load(MODELS / f"{sel}.joblib")
    model2 = joblib.load(MODELS / f"{sel}.joblib")
    p = model.predict_proba(de[FEATURES])[:, 1]
    det = bool(np.array_equal(p, model2.predict_proba(de[FEATURES])[:, 1]))
    run.metric("deterministic_reload", det)
    preds = pd.read_parquet(DATA_PROCESSED / "predictions.parquet")
    same = bool(np.allclose(p, preds.loc[preds.split == "deploy", f"p_{sel}"].values))
    run.metric("predictions_match_stage3", same)

    # 1. IC bootstrap del AUC
    y = de.approved.values
    aucs = []
    for _ in range(300):
        i = RNG.integers(0, len(y), len(y))
        aucs.append(roc_auc_score(y[i], p[i]))
    lo, hi = np.percentile(aucs, [2.5, 97.5])
    auc = roc_auc_score(y, p)
    run.metric("auc_deploy", round(auc, 4)); run.metric("auc_deploy_ic95", [round(float(lo), 4), round(float(hi), 4)])

    # 2. Deriva (PSI)
    rows = []
    for f in NUMERIC_FEATURES:
        rows.append({"variable": f, "tipo": "numérica", "psi": psi_numeric(tr[f], de[f])})
    for f in CATEGORICAL_FEATURES:
        rows.append({"variable": f, "tipo": "categórica", "psi": psi_cat(tr[f], de[f])})
    p_te = model.predict_proba(te[FEATURES])[:, 1]
    rows.append({"variable": "PUNTAJE_DEL_MODELO", "tipo": "puntaje", "psi": psi_numeric(pd.Series(p_te), pd.Series(p))})
    psi = pd.DataFrame(rows)
    psi["nivel"] = pd.cut(psi.psi, [-1, 0.1, 0.25, 99], labels=["estable", "moderado", "significativo"])
    psi.round(4).to_csv(TABLES / "psi_drift.csv", index=False)
    run.add_output(TABLES / "psi_drift.csv")
    for _, r in psi.iterrows():
        run.log(f"PSI {r.variable}: {r.psi:.4f} ({r.nivel})")
    run.metric("psi_score", round(float(psi.iloc[-1].psi), 4))
    run.metric("psi_max_feature", round(float(psi.iloc[:-1].psi.max()), 4))

    # 3. Perturbaciones
    base_dec = p >= thr
    pert_rows = []
    def noise_income(X):
        k = RNG.normal(1, 0.05, len(X))
        return X.assign(income=X.income * k, lti=X.lti / k)

    def noise_amount(X):
        k = RNG.normal(1, 0.05, len(X))
        return X.assign(loan_amount=X.loan_amount * k, loan_to_value_ratio=X.loan_to_value_ratio * k, lti=X.lti * k)

    def noise_value(X):
        k = RNG.normal(1, 0.05, len(X))
        return X.assign(property_value=X.property_value * k, loan_to_value_ratio=X.loan_to_value_ratio / k)

    scen = {
        "Ruido 5 % en ingreso": noise_income,
        "Ruido 5 % en monto": noise_amount,
        "Ruido 5 % en valor de la propiedad": noise_value,
        "Deuda/ingreso ±1 rango (±5 pts)": lambda X: X.assign(dti=X.dti + RNG.choice([-5, 5], len(X))),
        "Deuda/ingreso faltante en 10 %": lambda X: X.assign(dti=X.dti.mask(RNG.random(len(X)) < 0.10)),
    }
    for name, fn in scen.items():
        Xp = fn(de[FEATURES].copy())
        pp = model.predict_proba(Xp)[:, 1]
        flip = (pp >= thr) != base_dec
        r = {"escenario": name, "auc": roc_auc_score(y, pp), "delta_auc": roc_auc_score(y, pp) - auc,
             "tasa_cambio_decision": flip.mean(), "cambio_medio_prob": np.abs(pp - p).mean()}
        for g in ["Hispano o latino", "No hispano"]:
            r[f"cambio_{g}"] = flip[(de.ethnicity == g).values].mean()
        pert_rows.append(r)
        run.log(f"Perturbación '{name}': ΔAUC={r['delta_auc']:+.4f} | cambio de decisión={r['tasa_cambio_decision']:.3%} | "
                f"hispano={r['cambio_Hispano o latino']:.3%} no hispano={r['cambio_No hispano']:.3%}")
    pert = pd.DataFrame(pert_rows).round(5)
    pert.to_csv(TABLES / "perturbation.csv", index=False)
    run.add_output(TABLES / "perturbation.csv")
    run.metric("max_flip_rate", round(float(pert.tasa_cambio_decision.max()), 4))
    save_json({"integrity": integ, "deterministic_reload": det, "predictions_match_stage3": same,
               "auc_deploy": auc, "auc_deploy_ic95": [lo, hi]}, TABLES / "robustness_summary.json")
    run.add_output(TABLES / "robustness_summary.json")
    run.close()


if __name__ == "__main__":
    main()
