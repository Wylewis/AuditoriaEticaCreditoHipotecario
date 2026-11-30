"""Etapa 1. Descarga reproducible de los datos HMDA (data.gov / CFPB).

Fuente listada en data.gov: "HMDA Public Data (Starting in 2017)", publicada por
el Consumer Financial Protection Bureau. Los datos se descargan de la API oficial
del Data Browser del CFPB, filtrados por estado, año y tipo de decisión.

Gobernanza de datos (art. 10 RIA): se registra la URL exacta, la fecha, el tamaño
y la huella SHA-256 de cada archivo para garantizar la trazabilidad.
"""
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import ACTIONS, API_CSV, DATA_RAW, DATAGOV_URL, DOMAIN_STATE, STATE, YEAR_DEPLOY, YEAR_TRAIN  # noqa: E402
from tracking import Run, save_json, sha256  # noqa: E402


def download(year: int, run: Run, state: str = STATE) -> dict:
    url = f"{API_CSV}?states={state}&years={year}&actions_taken={ACTIONS}"
    out = DATA_RAW / f"hmda_{state}_{year}_actions_{ACTIONS.replace(',', '-')}.csv"
    if out.exists() and out.stat().st_size > 1_000_000:
        run.log(f"Archivo ya presente, no se vuelve a descargar: {out.name}")
    else:
        run.log(f"Descargando {url}")
        # Se usa el agente HTTP por defecto de Python: el firewall del CFPB
        # rechaza (403) agentes desconocidos. Descarga por bloques con
        # reintentos para tolerar cortes de red.
        tmp = out.with_suffix(".part")
        for attempt in range(1, 6):
            try:
                with urllib.request.urlopen(url, timeout=60) as r, open(tmp, "wb") as f:
                    final_url = r.geturl()
                    while True:
                        chunk = r.read(1 << 20)
                        if not chunk:
                            break
                        f.write(chunk)
                tmp.replace(out)
                run.log(f"URL final (snapshot CFPB): {final_url} | intento {attempt}")
                break
            except Exception as exc:  # noqa: BLE001
                run.log(f"Intento {attempt} fallido: {exc!r}")
                time.sleep(5 * attempt)
        else:
            raise RuntimeError(f"No se pudo descargar {url}")
    info = {
        "year": year,
        "state": state,
        "actions_taken": ACTIONS,
        "api_url": url,
        "file": out.name,
        "bytes": out.stat().st_size,
        "sha256": sha256(out),
        "file_mtime_utc": datetime.fromtimestamp(out.stat().st_mtime, timezone.utc).isoformat(),
    }
    with open(out, "r", encoding="utf-8") as f:
        header = f.readline().strip().split(",")
        n = sum(1 for _ in f)
    info["rows"] = n
    info["columns"] = len(header)
    run.metric(f"rows_{state}_{year}", n)
    run.metric(f"columns_{state}_{year}", len(header))
    run.add_output(out)
    return info


def main():
    run = Run("01_download", {"state": STATE, "years": [YEAR_TRAIN, YEAR_DEPLOY], "domain_shift_state": DOMAIN_STATE,
                              "actions_taken": ACTIONS})
    prov = {
        "dataset": "Home Mortgage Disclosure Act (HMDA) Public Data",
        "publisher": "Consumer Financial Protection Bureau (CFPB)",
        "catalog_entry": DATAGOV_URL,
        "license_note": "Datos públicos del Gobierno de EE. UU. (dominio público); el CFPB los modifica para proteger la privacidad antes de publicarlos.",
        "files": [download(YEAR_TRAIN, run), download(YEAR_DEPLOY, run),
                  download(YEAR_DEPLOY, run, DOMAIN_STATE)],  # prueba de cambio de dominio
    }
    p = save_json(prov, DATA_RAW / "provenance.json")
    run.add_output(p)
    run.close()


if __name__ == "__main__":
    main()
