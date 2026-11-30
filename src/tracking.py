"""Registro de corridas (art. 12 del Reglamento (UE) 2024/1689: registro de eventos).

Cada script abre una corrida con un identificador único. Se guardan:
  * un log de texto legible por humanos   -> logs/<run_id>__<etapa>.log
  * un registro estructurado (JSON Lines) -> logs/runs.jsonl
con parámetros, métricas, huellas SHA-256 de entradas y salidas y el entorno de
software, para que una tercera persona pueda verificar y reproducir cada paso.
"""
from __future__ import annotations

import hashlib
import json
import logging
import platform
import sys
import time
import uuid
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

from config import LOGS, ROOT, SEED

PACKAGES = ["pandas", "numpy", "scikit-learn", "fairlearn", "shap", "codecarbon",
            "scipy", "joblib", "matplotlib", "python-docx", "python-pptx"]


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def env_info() -> dict:
    pk = {}
    for p in PACKAGES:
        try:
            pk[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            pk[p] = None
    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "packages": pk,
    }


def _rel(p: Path) -> str:
    try:
        return str(Path(p).resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


class Run:
    """Corrida trazable de una etapa del pipeline."""

    def __init__(self, stage: str, params: dict | None = None):
        self.stage = stage
        self.started = datetime.now(timezone.utc)
        self.run_id = self.started.strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:6]
        self.params = dict(params or {})
        self.params.setdefault("seed", SEED)
        self.metrics: dict = {}
        self.inputs: dict = {}
        self.outputs: dict = {}
        self.notes: list[str] = []
        self._t0 = time.perf_counter()
        self.log_path = LOGS / f"{self.run_id}__{stage}.log"
        self.logger = logging.getLogger(f"{stage}.{self.run_id}")
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False
        fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", "%Y-%m-%d %H:%M:%S")
        for h in (logging.FileHandler(self.log_path, encoding="utf-8"), logging.StreamHandler(sys.stdout)):
            h.setFormatter(fmt)
            self.logger.addHandler(h)
        self.log(f"=== Inicio de corrida {self.run_id} | etapa: {stage} ===")
        self.log(f"Parámetros: {json.dumps(self.params, ensure_ascii=False, default=str)}")
        env = env_info()
        self.log(f"Entorno: Python {env['python']} | {env['platform']}")
        self.log(f"Paquetes: {json.dumps(env['packages'])}")
        self.env = env

    # ------------------------------------------------------------------
    def log(self, msg: str, level: int = logging.INFO) -> None:
        self.logger.log(level, msg)

    def metric(self, key: str, value) -> None:
        self.metrics[key] = value
        self.log(f"MÉTRICA {key} = {value}")

    def add_input(self, path: Path) -> None:
        h = sha256(path)
        self.inputs[_rel(path)] = h
        self.log(f"ENTRADA {_rel(path)} sha256={h}")

    def add_output(self, path: Path) -> None:
        h = sha256(path)
        self.outputs[_rel(path)] = h
        self.log(f"SALIDA  {_rel(path)} sha256={h}")

    def note(self, text: str) -> None:
        self.notes.append(text)
        self.log(f"NOTA {text}")

    def close(self, status: str = "ok") -> dict:
        dur = round(time.perf_counter() - self._t0, 2)
        rec = {
            "run_id": self.run_id,
            "stage": self.stage,
            "status": status,
            "started_utc": self.started.isoformat(),
            "duration_s": dur,
            "params": self.params,
            "metrics": self.metrics,
            "inputs": self.inputs,
            "outputs": self.outputs,
            "notes": self.notes,
            "env": self.env,
            "log_file": _rel(self.log_path),
        }
        with open(LOGS / "runs.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
        self.log(f"=== Fin de corrida {self.run_id} | estado={status} | duración={dur}s ===")
        for h in list(self.logger.handlers):
            h.close()
            self.logger.removeHandler(h)
        return rec


def save_json(obj, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str)
    return path
