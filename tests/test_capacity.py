"""Comparación a igual capacidad: top_k y group_top_k (src/s09_course_audit.py)."""
import numpy as np
import pytest

from s09_course_audit import group_top_k, top_k


@pytest.fixture
def datos():
    rng = np.random.default_rng(7)
    n = 10_007
    score = rng.uniform(0, 1, n)
    score[:500] = 0.5  # empates deliberados
    groups = rng.choice(["A", "B", "C"], size=n, p=[0.6, 0.3, 0.1])
    return score, groups


@pytest.mark.parametrize("k", [0, 1, 500, 7_321, 10_007])
def test_top_k_aprueba_exactamente_k(datos, k):
    score, _ = datos
    yh = top_k(score, k)
    assert yh.sum() == k
    assert set(np.unique(yh)) <= {0, 1}


def test_top_k_elige_los_mayores_puntajes(datos):
    score, _ = datos
    k = 3_000
    yh = top_k(score, k)
    assert score[yh == 1].min() >= score[yh == 0].max() - 1e-8


def test_top_k_determinista_con_la_misma_semilla(datos):
    score, _ = datos
    assert np.array_equal(top_k(score, 2_000, seed=11), top_k(score, 2_000, seed=11))


@pytest.mark.parametrize("k", [1_000, 5_003, 8_888])
def test_group_top_k_total_exacto_y_cuotas_proporcionales(datos, k):
    score, groups = datos
    yh = group_top_k(score, groups, k)
    assert yh.sum() == k
    n = len(score)
    for g in np.unique(groups):
        m = groups == g
        esperado = k / n * m.sum()
        assert abs(yh[m].sum() - esperado) <= 1.5, g


def test_group_top_k_paridad_de_tasas(datos):
    score, groups = datos
    yh = group_top_k(score, groups, 6_000)
    tasas = [yh[groups == g].mean() for g in np.unique(groups)]
    assert max(tasas) - min(tasas) < 0.01


def test_group_top_k_determinista(datos):
    score, groups = datos
    assert np.array_equal(group_top_k(score, groups, 4_000, seed=3), group_top_k(score, groups, 4_000, seed=3))
