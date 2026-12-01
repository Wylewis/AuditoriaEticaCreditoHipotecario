"""Índice de estabilidad poblacional (src/s07_robustness.py)."""
import numpy as np
import pandas as pd
import pytest

from s07_robustness import psi_cat, psi_numeric


def test_psi_numerico_cero_si_las_distribuciones_son_identicas():
    a = pd.Series(np.random.default_rng(0).normal(0, 1, 20_000))
    assert psi_numeric(a, a.copy()) == pytest.approx(0.0, abs=1e-12)


def test_psi_numerico_positivo_y_creciente_con_el_desplazamiento():
    rng = np.random.default_rng(1)
    a = pd.Series(rng.normal(0, 1, 20_000))
    leve = psi_numeric(a, pd.Series(rng.normal(0.2, 1, 20_000)))
    fuerte = psi_numeric(a, pd.Series(rng.normal(1.0, 1, 20_000)))
    assert 0 < leve < fuerte
    assert fuerte > 0.25  # umbral convencional de cambio significativo


def test_psi_categorico():
    a = pd.Series(["x"] * 700 + ["y"] * 300)
    assert psi_cat(a, a.copy()) == pytest.approx(0.0, abs=1e-12)
    b = pd.Series(["x"] * 300 + ["y"] * 600 + ["z"] * 100)
    assert psi_cat(a, b) > 0.1
