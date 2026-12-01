"""Utilidades compartidas: carga de datos, preprocesamiento y métricas."""
from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, brier_score_loss, f1_score,
                             log_loss, precision_score, recall_score, roc_auc_score)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

from config import CATEGORICAL_FEATURES, DATA_PROCESSED, NUMERIC_FEATURES

LOG_FEATURES = ["loan_amount", "property_value", "income", "lti"]

# Advertencias que se silencian de forma explícita (y solo estas). Son avisos de obsolescencia
# de bibliotecas de terceros cuyas versiones están fijadas en requirements.txt: no cambian
# ningún resultado. Cualquier otra advertencia se muestra y queda escrita en el log de la etapa.
KNOWN_WARNINGS = [
    ("ignore", FutureWarning, r"(sklearn|fairlearn|shap|pandas|codecarbon)(\..*)?"),
    ("ignore", DeprecationWarning, r"(sklearn|fairlearn|shap|pandas|codecarbon|numba|pkg_resources)(\..*)?"),
]


def configure_warnings(run=None) -> list[str]:
    """Silencia solo KNOWN_WARNINGS y registra en el log cualquier otra advertencia."""
    warnings.resetwarnings()
    warnings.simplefilter("default")
    for action, cat, module in KNOWN_WARNINGS:
        warnings.filterwarnings(action, category=cat, module=module)
    if run is not None:
        def _log(message, category, filename, lineno, file=None, line=None):
            run.log(f"ADVERTENCIA {category.__name__}: {str(message)[:300]} ({Path(filename).name}:{lineno})")
        warnings.showwarning = _log
        run.log("Advertencias silenciadas (lista cerrada): " +
                "; ".join(f"{c.__name__} de {m}" for _, c, m in KNOWN_WARNINGS))
    return [f"{c.__name__}:{m}" for _, c, m in KNOWN_WARNINGS]


def load_data() -> pd.DataFrame:
    df = pd.read_parquet(DATA_PROCESSED / "hmda_az_model_ready.parquet")
    for c in CATEGORICAL_FEATURES:
        df[c] = df[c].astype(str)
    return df


class Winsorize(BaseEstimator, TransformerMixin):
    """Recorta valores extremos a los percentiles aprendidos en entrenamiento
    y aplica log1p a montos (robustez ante valores atípicos, art. 15 RIA)."""

    def __init__(self, lower=0.005, upper=0.995, log_cols=None, columns=None):
        self.lower, self.upper, self.log_cols, self.columns = lower, upper, log_cols, columns

    def fit(self, X, y=None):
        X = pd.DataFrame(X, columns=self.columns)
        self.lo_ = X.quantile(self.lower)
        self.hi_ = X.quantile(self.upper)
        return self

    def transform(self, X):
        X = pd.DataFrame(X, columns=self.columns).clip(self.lo_, self.hi_, axis=1)
        for c in (self.log_cols or []):
            if c in X:
                X[c] = np.log1p(X[c].clip(lower=0))
        return X.values

    def get_feature_names_out(self, input_features=None):
        return np.array(self.columns)


def lr_preprocessor() -> ColumnTransformer:
    num = Pipeline([
        ("winsor", Winsorize(log_cols=LOG_FEATURES, columns=NUMERIC_FEATURES)),
        ("impute", SimpleImputer(strategy="median", add_indicator=True)),
        ("scale", StandardScaler()),
    ])
    cat = OneHotEncoder(handle_unknown="ignore", min_frequency=50, sparse_output=False)
    return ColumnTransformer([("num", num, NUMERIC_FEATURES), ("cat", cat, CATEGORICAL_FEATURES)])


def hgb_preprocessor() -> ColumnTransformer:
    cat = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1, encoded_missing_value=-2)
    return ColumnTransformer([("num", "passthrough", NUMERIC_FEATURES), ("cat", cat, CATEGORICAL_FEATURES)],
                             verbose_feature_names_out=False)


def ece(y, p, bins=10) -> float:
    """Error de calibración esperado (Expected Calibration Error)."""
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(p, edges) - 1, 0, bins - 1)
    e = 0.0
    for b in range(bins):
        m = idx == b
        if m.any():
            e += m.mean() * abs(y[m].mean() - p[m].mean())
    return float(e)


def perf(y, p, thr) -> dict:
    y = np.asarray(y)
    p = np.asarray(p)
    yhat = (p >= thr).astype(int)
    return {
        "n": int(len(y)),
        "auc": round(roc_auc_score(y, p), 4),
        "accuracy": round(accuracy_score(y, yhat), 4),
        "balanced_accuracy": round(balanced_accuracy_score(y, yhat), 4),
        "precision_approve": round(precision_score(y, yhat, zero_division=0), 4),
        "recall_approve": round(recall_score(y, yhat, zero_division=0), 4),
        "f1_approve": round(f1_score(y, yhat, zero_division=0), 4),
        "brier": round(brier_score_loss(y, p), 4),
        "log_loss": round(log_loss(y, np.clip(p, 1e-6, 1 - 1e-6)), 4),
        "ece": round(ece(y, p), 4),
        "pred_approval_rate": round(yhat.mean(), 4),
        "obs_approval_rate": round(y.mean(), 4),
    }


def shap_explain(model, X_df, background_df, seed=0):
    """Valores SHAP por permutación (agnósticos del modelo) en escala log-odds.

    Se usa en lugar de TreeExplainer porque este no interpreta correctamente las
    divisiones categóricas nativas de HistGradientBoosting (falla la prueba de
    aditividad). El método por permutaciones satisface la aditividad por
    construcción: base + suma(SHAP) = log-odds del modelo.
    """
    import shap
    prep, clf = model.named_steps["prep"], model.named_steps["clf"]
    names = list(prep.get_feature_names_out())
    Xt = prep.transform(X_df)
    bg = prep.transform(background_df)
    masker = shap.maskers.Independent(bg, max_samples=len(bg))
    f = clf.decision_function
    expl = shap.PermutationExplainer(f, masker, seed=seed)
    ex = expl(Xt, max_evals=2 * len(names) + 1, silent=True)
    vals = ex.values
    base = ex.base_values
    err = float(np.abs(base + vals.sum(1) - f(Xt)).max())
    return vals, base, names, err
