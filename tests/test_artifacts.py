"""Integridad de artefactos generados por el pipeline.

En integración continua no hay datos ni modelos (no se versionan): estas pruebas
se omiten allí y se ejecutan localmente después de ./run_all.sh.
"""
import json

import pytest

import config
from tracking import sha256

REGISTRY = config.MODELS / "model_registry.json"
PROCESSED = config.DATA_PROCESSED / "hmda_az_model_ready.parquet"


def _modelos():
    if not REGISTRY.exists():
        return []
    reg = json.loads(REGISTRY.read_text())
    return [(k, v) for k, v in reg.items() if not k.startswith("_") and isinstance(v, dict) and "sha256" in v]


def test_registro_tiene_modelo_seleccionado():
    if not REGISTRY.exists():
        pytest.skip("model_registry.json no existe (ejecutar ./run_all.sh)")
    reg = json.loads(REGISTRY.read_text())
    assert reg["_selected"] in reg


@pytest.mark.parametrize("nombre,info", _modelos() or [pytest.param(None, None, marks=pytest.mark.skip(
    reason="sin modelos entrenados (ejecutar ./run_all.sh)"))])
def test_huella_sha256_de_cada_modelo(nombre, info):
    path = config.MODELS / info["file"]
    if not path.exists():
        pytest.skip(f"{path.name} no está presente (p. ej., excluido de git por tamaño)")
    assert sha256(path) == info["sha256"], nombre


def test_modelos_no_usan_atributos_protegidos():
    modelos = _modelos()
    if not modelos:
        pytest.skip("sin modelos entrenados")
    for nombre, info in modelos:
        assert not set(info.get("features", [])) & set(config.PROTECTED), nombre


def test_esquema_de_datos_procesados():
    if not PROCESSED.exists():
        pytest.skip("datos procesados no presentes (no se versionan; ejecutar ./run_all.sh)")
    import pandas as pd
    df = pd.read_parquet(PROCESSED)
    requeridas = set(config.FEATURES) | {"approved", "split"} | set(config.PROTECTED)
    assert requeridas <= set(df.columns), requeridas - set(df.columns)
    assert set(df["approved"].unique()) <= {0, 1}
    assert set(df["split"].unique()) <= {"train", "valid", "test", "deploy"}
    assert len(df) > 0
