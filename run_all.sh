#!/usr/bin/env bash
# Reproduce el proyecto completo de punta a punta.
# Uso:  ./run_all.sh            (usa los CSV ya descargados si existen)
#       ./run_all.sh --fresh    (borra datos y vuelve a descargarlos de la API del CFPB)
set -euo pipefail
cd "$(dirname "$0")"
PY=".venv/bin/python"
if [ ! -x "$PY" ]; then
  echo "Creando entorno virtual (Python 3.12) e instalando dependencias exactas..."
  if command -v uv >/dev/null 2>&1; then
    uv venv --python 3.12 .venv
    uv pip install --python "$PY" -r requirements.txt -r requirements-dev.txt
  else
    # Sin uv: se requiere Python 3.12 instalado en el sistema (python3.12 en el PATH).
    if ! command -v python3.12 >/dev/null 2>&1; then
      echo "ERROR: instale uv (https://docs.astral.sh/uv/) o Python 3.12 (python3.12 en el PATH)." >&2
      exit 1
    fi
    python3.12 -m venv .venv
    "$PY" -m pip install --upgrade pip
    "$PY" -m pip install -r requirements.txt -r requirements-dev.txt
  fi
fi
if ! "$PY" -c "import pytest" >/dev/null 2>&1; then
  if command -v uv >/dev/null 2>&1; then uv pip install --python "$PY" -r requirements-dev.txt
  else "$PY" -m pip install -r requirements-dev.txt; fi
fi
if [ "${1:-}" = "--fresh" ]; then rm -f data/raw/*.csv; fi
# Registros y resultados se regeneran desde cero para que sean coherentes entre sí
rm -rf logs results models data/processed
mkdir -p logs results/tables results/figures models data/processed
for s in s01_download s02_prepare s03_train s04_fairness s05_mitigation s06_explain s07_robustness s08_oversight s09_course_audit s10_governance; do
  echo ">>> Etapa $s"
  "$PY" -I "src/$s.py"
done
echo ">>> Artículo (plantilla Revista 3i)"
"$PY" -I article/build_article.py
echo ">>> Anexo de verificación"
"$PY" -I annex/build_annex.py
echo ">>> Informe de auditoría ética (proyecto final del curso)"
"$PY" -I report/build_audit_report.py
echo ">>> Respuesta a la revisión SIRA (mismo formato del informe de revisión)"
"$PY" -I report/build_review_response.py
echo ">>> Pruebas automáticas (invariantes, métricas, igual capacidad, huellas y esquema)"
"$PY" -m pytest -q -rs tests
echo "Listo. Ver report/, article/, annex/, governance/, logs/ y results/."
