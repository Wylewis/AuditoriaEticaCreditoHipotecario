#!/usr/bin/env bash
# Elimina las copias locales de datos de solicitantes (retención mínima, DPIA).
# Borra solo los CSV brutos y los parquet procesados; conserva provenance.json
# (huellas SHA-256) para poder verificar una nueva descarga con ./run_all.sh.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
shopt -s nullglob
borrados=0
for f in data/raw/*.csv data/processed/*.parquet; do
  rm -f -- "$f"
  echo "borrado: $f"
  borrados=$((borrados + 1))
done
echo "Archivos de datos borrados: $borrados"
