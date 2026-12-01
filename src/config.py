"""Configuración central del proyecto.

Todos los scripts importan desde aquí las rutas, la semilla y las decisiones de
diseño, de modo que una sola fuente de verdad gobierna la reproducibilidad
(Reglamento (UE) 2024/1689, art. 11 y Anexo IV: documentación técnica).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"
LOGS = ROOT / "logs"
RESULTS = ROOT / "results"
TABLES = RESULTS / "tables"
FIGURES = RESULTS / "figures"
GOVERNANCE = ROOT / "governance"

for _p in (DATA_RAW, DATA_PROCESSED, MODELS, LOGS, TABLES, FIGURES, GOVERNANCE):
    _p.mkdir(parents=True, exist_ok=True)

SEED = 20251130

# --- Fuente de datos (data.gov -> CFPB HMDA Data Browser API) ---------------
DATAGOV_URL = "https://catalog.data.gov/dataset/hmda-public-data-starting-in-2017"
API_CSV = "https://ffiec.cfpb.gov/v2/data-browser-api/view/csv"
STATE = "AZ"
YEAR_TRAIN = 2024   # año de desarrollo del modelo
YEAR_DEPLOY = 2025  # evaluación temporal fuera de tiempo del modelo congelado
DOMAIN_STATE = "NM"  # población distinta para la prueba de cambio de dominio (robustez)
ACTIONS = "1,3"     # 1 = préstamo originado (aprobado), 3 = solicitud rechazada
# Variable objetivo: DECISIÓN HISTÓRICA del prestamista (1 = originado, 0 = rechazado).
# No es pago, mora ni solvencia: HMDA no contiene el desempeño posterior del crédito.

# --- Diseño del modelo -------------------------------------------------------
# Variables financieras que el modelo SÍ puede usar (minimización de datos).
NUMERIC_FEATURES = [
    "loan_amount",          # monto solicitado (USD, redondeado por el CFPB)
    "loan_to_value_ratio",  # relación préstamo/valor combinada (%)
    "loan_term",            # plazo (meses)
    "property_value",       # valor de la propiedad (USD, redondeado)
    "income",               # ingreso anual (miles de USD)
    "dti",                  # deuda/ingreso (%), punto medio del rango publicado
    "lti",                  # préstamo/ingreso (derivada)
]
CATEGORICAL_FEATURES = [
    "loan_type",                 # convencional, FHA, VA, USDA
    "loan_purpose",              # compra, refinanciación, mejora, etc.
    "lien_status",               # primer o segundo gravamen
    "open_end_line_of_credit",
    "occupancy_type",            # vivienda principal, secundaria, inversión
    "construction_method",       # construida en sitio / prefabricada
    "total_units",
    "has_coapplicant",           # existe co-solicitante (ingreso conjunto)
    "conforming_loan_limit",
]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

# Atributos protegidos: se usan SOLO para auditar sesgos (art. 4 bis RIA, antes art. 10.5;
# modificado por el Reglamento (UE) 2026/1744),
# nunca como entrada del modelo en producción.
PROTECTED = ["ethnicity", "race", "sex", "age_group"]

# Claves solo de auditoría (no entran al modelo ni se publican): identificador de la
# entidad (LEI) y condado. Se usan para la validación agrupada por entidad y para el
# análisis de sensibilidad de la brecha condicionada con efectos fijos.
AUDIT_KEYS = ["lei", "county_code"]

# Variables proxy de origen geográfico: se excluyen del modelo y se usan en un
# experimento controlado de discriminación indirecta.
PROXIES = ["tract_minority_population_percent", "tract_to_msa_income_percentage"]

# Variables con fuga de información (solo existen o cambian después de la
# decisión). Se excluyen y su exclusión queda documentada.
LEAKAGE = [
    "purchaser_type", "interest_rate", "rate_spread", "hoepa_status",
    "total_loan_costs", "total_points_and_fees", "origination_charges",
    "discount_points", "lender_credits", "prepayment_penalty_term",
    "intro_rate_period", "denial_reason-1", "denial_reason-2",
    "denial_reason-3", "denial_reason-4",
]

# Grupos de referencia para las métricas de equidad
REFERENCE = {
    "ethnicity": "No hispano",
    "race": "Blanca",
    "sex": "Hombre",
    "age_group": "35-44",
}

# Supervisión humana (art. 14): zona gris de probabilidades que obliga a
# revisión por una persona analista.
GRAY_ZONE = (0.35, 0.75)
FOUR_FIFTHS = 0.80
N_BOOTSTRAP = 500
