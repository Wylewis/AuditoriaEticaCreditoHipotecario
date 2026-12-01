"""Conversión del rango deuda/ingreso publicado por HMDA (src/s02_prepare.py)."""
import numpy as np
import pandas as pd

from s02_prepare import dti_to_num


def test_rangos_a_punto_medio():
    s = pd.Series(["<20%", "20%-<30%", "30%-<36%", "50%-60%", ">60%"])
    assert dti_to_num(s).tolist() == [15.0, 25.0, 33.0, 55.0, 65.0]


def test_valores_exactos_entre_36_y_49():
    s = pd.Series([str(v) for v in range(36, 50)])
    assert dti_to_num(s).tolist() == [float(v) for v in range(36, 50)]


def test_faltantes_y_exentos_a_nan():
    s = pd.Series(["NA", "Exempt", None, np.nan])
    assert dti_to_num(s).isna().all()
