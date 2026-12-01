"""Etapa 3. Entrenamiento, validación cruzada y selección del modelo.

Qué aprende el modelo: la DECISIÓN HISTÓRICA de aprobación del prestamista
(originado = 1, rechazado = 0). No estima pago, mora ni solvencia, porque HMDA no
contiene el desempeño posterior del crédito. Un AUC alto significa que el modelo
reproduce bien las decisiones pasadas, no que identifique a quien pagará.

Candidatos, ordenados por interpretabilidad (criterio operativo):
  M1  Regresión logística (LR): un coeficiente por variable; intrínsecamente
      interpretable.
  M4  Modelo aditivo generalizado (GAM, splines + logística): una curva por
      variable, sin interacciones; intrínsecamente interpretable (se lee
      graficando cada curva).
  M2  Gradient boosting con restricciones monótonas: ensamble de cientos de
      árboles con interacciones. Es una CAJA NEGRA RESTRINGIDA: la monotonía
      se verifica, pero el razonamiento solo se ve con explicaciones post hoc.
  M3  Gradient boosting sin restricciones: caja negra.

Regla de selección (documentada en este código antes de evaluar los datos de
2025; no hubo preregistro independiente): se elige el candidato más
interpretable cuyo AUC de validación 2024 esté a no más de 0,01 del mejor. El
umbral de decisión iguala la tasa histórica de aprobación de entrenamiento:
sin etiquetas de pago no se puede optimizar utilidad ni riesgo, así que solo se
preserva el volumen histórico.

Experimento adicional (no candidato): M2 + proxies geográficos, para medir la
discriminación indirecta que introduciría la composición del barrio.

Todos los pliegues, iteraciones y métricas se registran en logs/.
"""
import itertools
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, SplineTransformer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import LOG_FEATURES, Winsorize, configure_warnings, hgb_preprocessor, load_data, lr_preprocessor, perf  # noqa: E402
from config import (CATEGORICAL_FEATURES, DATA_PROCESSED, FEATURES, LOGS, MODELS,  # noqa: E402
                    NUMERIC_FEATURES, PROXIES, SEED, TABLES)
from tracking import Run, save_json, sha256  # noqa: E402

SELECTION_TOLERANCE_AUC = 0.01
# Orden de interpretabilidad (de más a menos): define la regla de selección
INTERPRETABILITY_ORDER = ["M1_LR", "M4_GAM", "M2_HGB_mono", "M3_HGB"]
# Restricciones monótonas sobre la probabilidad de APROBACIÓN
MONO = {"loan_to_value_ratio": -1, "income": 1, "dti": -1, "lti": -1}
N_FOLDS = 5


def make_lr(C: float) -> Pipeline:
    return Pipeline([("prep", lr_preprocessor()),
                     ("clf", LogisticRegression(C=C, max_iter=3000, solver="lbfgs"))])


def make_gam(n_knots: int, C: float) -> Pipeline:
    """GAM logístico: B-splines cúbicos por variable numérica + one-hot de las categóricas,
    combinados de forma ADITIVA (sin interacciones) en una regresión logística penalizada."""
    num = Pipeline([("winsor", Winsorize(log_cols=LOG_FEATURES, columns=NUMERIC_FEATURES)),
                    ("impute", SimpleImputer(strategy="median", add_indicator=True)),
                    ("spline", SplineTransformer(n_knots=n_knots, degree=3, knots="quantile", extrapolation="constant"))])
    cat = OneHotEncoder(handle_unknown="ignore", min_frequency=50, sparse_output=False)
    prep = ColumnTransformer([("num", num, NUMERIC_FEATURES), ("cat", cat, CATEGORICAL_FEATURES)])
    return Pipeline([("prep", prep), ("clf", LogisticRegression(C=C, max_iter=5000, solver="lbfgs"))])


def make_hgb(params: dict, monotonic: bool, extra_numeric=None) -> Pipeline:
    extra_numeric = extra_numeric or []
    num = NUMERIC_FEATURES + extra_numeric
    if extra_numeric:
        prep = ColumnTransformer(
            [("num", "passthrough", num),
             ("cat", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1,
                                    encoded_missing_value=-2), CATEGORICAL_FEATURES)],
            verbose_feature_names_out=False)
    else:
        prep = hgb_preprocessor()
    cat_mask = [False] * len(num) + [True] * len(CATEGORICAL_FEATURES)
    mono = [MONO.get(f, 0) for f in num] + [0] * len(CATEGORICAL_FEATURES) if monotonic else None
    clf = HistGradientBoostingClassifier(
        learning_rate=params["learning_rate"], max_leaf_nodes=params["max_leaf_nodes"],
        l2_regularization=params["l2_regularization"], min_samples_leaf=params.get("min_samples_leaf", 40),
        max_iter=1000, early_stopping=True, validation_fraction=0.1, n_iter_no_change=25,
        scoring="loss", categorical_features=cat_mask, monotonic_cst=mono, random_state=SEED)
    return Pipeline([("prep", prep), ("clf", clf)])


def cv_eval(name, builder, X, y, run, cv_rows, cols):
    skf = StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=SEED)
    aucs, lls, iters = [], [], []
    for k, (tr, va) in enumerate(skf.split(X, y), 1):
        m = builder()
        m.fit(X.iloc[tr][cols], y.iloc[tr])
        p = m.predict_proba(X.iloc[va][cols])[:, 1]
        auc, ll = roc_auc_score(y.iloc[va], p), log_loss(y.iloc[va], p)
        clf = m.named_steps["clf"]
        it = int(np.ravel(getattr(clf, "n_iter_", 0))[0])
        aucs.append(auc); lls.append(ll); iters.append(it)
        run.log(f"CV {name} | pliegue {k}/{N_FOLDS} | AUC={auc:.4f} | logloss={ll:.4f} | iteraciones={it}")
        cv_rows.append({"config": name, "fold": k, "auc": round(auc, 5), "log_loss": round(ll, 5), "n_iter": it})
    run.log(f"CV {name} | AUC medio={np.mean(aucs):.4f} ± {np.std(aucs):.4f}")
    return float(np.mean(aucs)), float(np.std(aucs)), float(np.mean(lls))


def main():
    from codecarbon import OfflineEmissionsTracker
    df = load_data()
    tr, va, te, de = (df[df.split == s] for s in ("train", "valid", "test", "deploy"))
    X, y = tr, tr["approved"]
    run = Run("03_train", {"n_train": len(tr), "n_valid": len(va), "n_test": len(te), "n_deploy": len(de),
                           "features": FEATURES, "cv_folds": N_FOLDS, "selection_tolerance_auc": SELECTION_TOLERANCE_AUC,
                           "monotonic_constraints": MONO})
    run.add_input(DATA_PROCESSED / "hmda_az_model_ready.parquet")
    tracker = OfflineEmissionsTracker(country_iso_code="BOL", output_dir=str(LOGS), project_name="03_train",
                                      log_level="error", save_to_file=True)
    tracker.start()
    configure_warnings(run)
    cv_rows, summary = [], []

    # ---------------- M1: regresión logística ------------------------------
    for C in [0.01, 0.1, 1.0, 10.0]:
        name = f"LR_C={C}"
        m, s, ll = cv_eval(name, lambda C=C: make_lr(C), X, y, run, cv_rows, FEATURES)
        summary.append({"model": "M1_LR", "config": name, "params": {"C": C}, "cv_auc": m, "cv_auc_sd": s, "cv_logloss": ll})
    # ---------------- M4: GAM aditivo (intrínsecamente interpretable) -------
    for nk, C in itertools.product([6, 10], [0.1, 1.0]):
        name = f"GAM_knots={nk}_C={C}"
        m, s, ll = cv_eval(name, lambda nk=nk, C=C: make_gam(nk, C), X, y, run, cv_rows, FEATURES)
        summary.append({"model": "M4_GAM", "config": name, "params": {"n_knots": nk, "C": C}, "cv_auc": m, "cv_auc_sd": s, "cv_logloss": ll})
    # ---------------- M3: boosting sin restricciones -----------------------
    grid = list(itertools.product([0.05, 0.1], [15, 31, 63], [0.0, 1.0]))
    for lr_, leaves, l2 in grid:
        params = {"learning_rate": lr_, "max_leaf_nodes": leaves, "l2_regularization": l2}
        name = f"HGB_lr={lr_}_leaves={leaves}_l2={l2}"
        m, s, ll = cv_eval(name, lambda p=params: make_hgb(p, False), X, y, run, cv_rows, FEATURES)
        summary.append({"model": "M3_HGB", "config": name, "params": params, "cv_auc": m, "cv_auc_sd": s, "cv_logloss": ll})
    # ---------------- M2: boosting monótono (mismos hiperparámetros) --------
    for lr_, leaves, l2 in grid:
        params = {"learning_rate": lr_, "max_leaf_nodes": leaves, "l2_regularization": l2}
        name = f"HGBmono_lr={lr_}_leaves={leaves}_l2={l2}"
        m, s, ll = cv_eval(name, lambda p=params: make_hgb(p, True), X, y, run, cv_rows, FEATURES)
        summary.append({"model": "M2_HGB_mono", "config": name, "params": params, "cv_auc": m, "cv_auc_sd": s, "cv_logloss": ll})

    pd.DataFrame(cv_rows).to_csv(TABLES / "cv_folds.csv", index=False)
    sm = pd.DataFrame(summary)
    sm.to_csv(TABLES / "cv_summary.csv", index=False)
    run.add_output(TABLES / "cv_folds.csv"); run.add_output(TABLES / "cv_summary.csv")

    # Mejor configuración por familia
    best = {fam: sm[sm.model == fam].sort_values("cv_auc", ascending=False).iloc[0] for fam in INTERPRETABILITY_ORDER}
    for fam, row in best.items():
        run.log(f"Mejor configuración {fam}: {row['config']} (AUC CV={row['cv_auc']:.4f})")

    # ---------------- Reentrenamiento final y evaluación -------------------
    builders = {"M1_LR": lambda: make_lr(best["M1_LR"]["params"]["C"]),
                "M4_GAM": lambda: make_gam(best["M4_GAM"]["params"]["n_knots"], best["M4_GAM"]["params"]["C"]),
                "M2_HGB_mono": lambda: make_hgb(best["M2_HGB_mono"]["params"], True),
                "M3_HGB": lambda: make_hgb(best["M3_HGB"]["params"], False),
                "X_HGB_mono_proxies": lambda: make_hgb(best["M2_HGB_mono"]["params"], True, PROXIES)}
    preds = df[["split", "year", "approved", "ethnicity", "race", "sex", "age_group"] + PROXIES].copy()
    registry, perf_rows, curves = {}, [], []
    hist_rate = float(y.mean())
    for name, b in builders.items():
        cols = FEATURES + (PROXIES if "proxies" in name else [])
        model = b()
        model.fit(X[cols], y)
        clf = model.named_steps["clf"]
        if hasattr(clf, "train_score_"):
            for i, (a, v) in enumerate(zip(clf.train_score_, clf.validation_score_)):
                curves.append({"model": name, "iteration": i, "train_neg_logloss": a, "val_neg_logloss": v})
            run.log(f"{name}: {clf.n_iter_} iteraciones de boosting (parada temprana); "
                    f"logloss final entrenamiento={-clf.train_score_[-1]:.4f}, validación interna={-clf.validation_score_[-1]:.4f}")
            for i in range(0, len(clf.train_score_), 25):
                run.log(f"  {name} iter {i:4d} | train_logloss={-clf.train_score_[i]:.5f} | val_logloss={-clf.validation_score_[i]:.5f}")
        else:
            run.log(f"{name}: convergencia LBFGS en {int(clf.n_iter_[0])} iteraciones")
        p_va = model.predict_proba(va[cols])[:, 1]
        thr = float(np.quantile(p_va, 1 - hist_rate))
        run.log(f"{name}: umbral de decisión={thr:.4f} (iguala tasa histórica de aprobación {hist_rate:.4f})")
        for split_name, d in (("valid_2024", va), ("test_2024", te), ("deploy_2025", de)):
            p = model.predict_proba(d[cols])[:, 1]
            preds.loc[d.index, f"p_{name}"] = p
            r = perf(d["approved"], p, thr)
            r.update({"model": name, "split": split_name, "threshold": round(thr, 4)})
            perf_rows.append(r)
            run.log(f"{name} | {split_name} | " + " | ".join(f"{k}={v}" for k, v in r.items() if k not in ("model", "split")))
        path = MODELS / f"{name}.joblib"
        joblib.dump(model, path)
        run.add_output(path)
        registry[name] = {"file": path.name, "sha256": sha256(path), "threshold": thr,
                          "features": cols,
                          "params": dict(best[name]["params"] if name in best else best["M2_HGB_mono"]["params"]),
                          "n_iter": int(np.ravel(clf.n_iter_)[0]),
                          "interpretability": {"M1_LR": "intrínseca (lineal)", "M4_GAM": "intrínseca (aditivo, sin interacciones)",
                                               "M2_HGB_mono": "caja negra restringida (monótona) + explicación post hoc",
                                               "M3_HGB": "caja negra + explicación post hoc"}.get(name, "experimento"),
                          "candidate_model": "proxies" not in name}

    perf_df = pd.DataFrame(perf_rows)
    perf_df.to_csv(TABLES / "performance.csv", index=False)
    pd.DataFrame(curves).to_csv(TABLES / "training_curves.csv", index=False)
    run.add_output(TABLES / "performance.csv"); run.add_output(TABLES / "training_curves.csv")

    # ---------------- Selección según la regla documentada -----------------
    vauc = perf_df[perf_df.split == "valid_2024"].set_index("model")["auc"]
    best_auc = vauc[INTERPRETABILITY_ORDER].max()
    selected = next(m for m in INTERPRETABILITY_ORDER if vauc[m] >= best_auc - SELECTION_TOLERANCE_AUC)
    for m in INTERPRETABILITY_ORDER:
        run.log(f"Regla de selección | {m}: AUC validación={vauc[m]:.4f} | distancia al mejor={best_auc - vauc[m]:.4f} | "
                f"{'dentro' if vauc[m] >= best_auc - SELECTION_TOLERANCE_AUC else 'fuera'} de la tolerancia")
    run.log(f"AUC validación: {vauc.to_dict()} | mejor={best_auc:.4f} | tolerancia={SELECTION_TOLERANCE_AUC}")
    run.log(f"MODELO SELECCIONADO: {selected}")
    run.metric("selected_model", selected)
    for m in vauc.index:
        run.metric(f"valid_auc_{m}", float(vauc[m]))
    dep = perf_df[perf_df.split == "deploy_2025"].set_index("model")["auc"]
    for m in dep.index:
        run.metric(f"deploy_auc_{m}", float(dep[m]))

    preds.to_parquet(DATA_PROCESSED / "predictions.parquet", index=False)
    run.add_output(DATA_PROCESSED / "predictions.parquet")
    emissions = tracker.stop()
    e = tracker.final_emissions_data
    run.metric("energy_kwh", round(float(e.energy_consumed), 6))
    run.metric("emissions_kgco2e", round(float(emissions), 6))
    registry["_selected"] = selected
    registry["_selection_rule"] = (f"modelo más interpretable (orden {' > '.join(INTERPRETABILITY_ORDER)}) con AUC de "
                                   f"validación 2024 >= mejor - {SELECTION_TOLERANCE_AUC}; regla documentada en el código, sin preregistro independiente")
    registry["_target"] = "decisión histórica de aprobación (originado=1, rechazado=0); no pago ni solvencia"
    registry["_historical_approval_rate_train"] = hist_rate
    registry["_training_data_sha256"] = sha256(DATA_PROCESSED / "hmda_az_model_ready.parquet")
    registry["_train_run_id"] = run.run_id
    save_json(registry, MODELS / "model_registry.json")
    run.add_output(MODELS / "model_registry.json")
    run.close()


if __name__ == "__main__":
    main()
