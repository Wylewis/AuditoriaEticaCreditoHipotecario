"""Utilidades de preprocesamiento y métricas (src/common.py)."""
import numpy as np
import pandas as pd
import pytest

from common import Winsorize, ece, perf


def test_winsorize_recorta_a_percentiles_aprendidos_y_aplica_log1p():
    rng = np.random.default_rng(0)
    train = pd.DataFrame({"a": rng.normal(0, 1, 10_000), "b": rng.uniform(0, 100, 10_000)})
    w = Winsorize(lower=0.01, upper=0.99, log_cols=["b"], columns=["a", "b"]).fit(train)
    lo, hi = train.quantile(0.01), train.quantile(0.99)
    test = pd.DataFrame({"a": [-50.0, 0.0, 50.0], "b": [-10.0, 50.0, 1e6]})
    out = w.transform(test)
    # columna sin log: recortada a los percentiles de entrenamiento
    assert out[0, 0] == pytest.approx(lo["a"])
    assert out[1, 0] == pytest.approx(0.0)
    assert out[2, 0] == pytest.approx(hi["a"])
    # columna con log: recorte y luego log1p
    assert out[0, 1] == pytest.approx(np.log1p(lo["b"]))
    assert out[1, 1] == pytest.approx(np.log1p(50.0))
    assert out[2, 1] == pytest.approx(np.log1p(hi["b"]))
    assert list(w.get_feature_names_out()) == ["a", "b"]


def test_ece_cercano_a_cero_si_esta_calibrado():
    rng = np.random.default_rng(1)
    p = rng.uniform(0, 1, 200_000)
    y = (rng.uniform(0, 1, p.size) < p).astype(int)
    assert ece(y, p) < 0.01


def test_ece_positivo_si_esta_descalibrado():
    rng = np.random.default_rng(2)
    p = rng.uniform(0, 1, 50_000)
    y = (rng.uniform(0, 1, p.size) < p).astype(int)
    p_mal = np.clip(p + 0.2, 0, 1)
    assert ece(y, p_mal) > 0.1


def test_perf_claves_y_rangos():
    rng = np.random.default_rng(3)
    p = rng.uniform(0, 1, 5_000)
    y = (rng.uniform(0, 1, p.size) < p).astype(int)
    r = perf(y, p, 0.5)
    esperadas = {"n", "auc", "accuracy", "balanced_accuracy", "precision_approve", "recall_approve",
                 "f1_approve", "brier", "log_loss", "ece", "pred_approval_rate", "obs_approval_rate"}
    assert esperadas <= set(r)
    assert r["n"] == 5_000
    for k in esperadas - {"n", "log_loss"}:
        assert 0.0 <= r[k] <= 1.0, k
    assert r["auc"] > 0.7
    assert r["obs_approval_rate"] == pytest.approx(y.mean(), abs=1e-4)
