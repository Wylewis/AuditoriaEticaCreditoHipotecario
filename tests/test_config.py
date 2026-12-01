"""Invariantes de diseño fijados en src/config.py."""
import config


def test_features_son_numericas_mas_categoricas_sin_duplicados():
    assert config.FEATURES == config.NUMERIC_FEATURES + config.CATEGORICAL_FEATURES
    assert len(config.FEATURES) == len(set(config.FEATURES))


def test_atributos_protegidos_fuera_del_modelo():
    assert not set(config.PROTECTED) & set(config.FEATURES)


def test_proxies_geograficos_fuera_del_modelo():
    assert not set(config.PROXIES) & set(config.FEATURES)


def test_variables_con_fuga_fuera_del_modelo():
    assert not set(config.LEAKAGE) & set(config.FEATURES)


def test_grupos_de_referencia_definidos_para_cada_atributo_protegido():
    assert set(config.REFERENCE) <= set(config.PROTECTED)


def test_zona_gris_valida():
    bajo, alto = config.GRAY_ZONE
    assert 0 < bajo < alto < 1


def test_semilla_y_parametros():
    assert isinstance(config.SEED, int)
    assert 0 < config.FOUR_FIFTHS <= 1
    assert config.N_BOOTSTRAP >= 100
