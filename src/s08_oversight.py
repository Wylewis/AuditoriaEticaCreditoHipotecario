"""Etapa 8. Supervisión humana y registro de decisiones (arts. 12, 14 y 26 RIA;
art. 22 RGPD).

El sistema NO decide: recomienda. Las probabilidades se agrupan en tres franjas
calibradas en la validación de 2024 (nunca en los datos de despliegue):

  A  Aprobación recomendada (confirmación rápida por analista)
     -> p >= u, donde u es la menor probabilidad a partir de la cual al menos
        el 95 % de las solicitudes fueron aprobadas históricamente.
  B  Revisión humana completa (zona de incertidumbre)
  C  Rechazo propuesto: revisión humana obligatoria, explicación y
     contrafactual al solicitante; el sistema nunca emite un rechazo final.
     -> p < l, donde l es la mayor probabilidad por debajo de la cual al
        menos el 60 % de las solicitudes fueron rechazadas históricamente.

Se mide la carga de trabajo, el acuerdo con las decisiones históricas por
franja, el porcentaje de desacuerdos que caen en revisión humana y la
equidad del enrutamiento entre grupos. También se genera un registro de
decisiones de muestra con huella del modelo, huella de la entrada,
probabilidad, franja y principales factores.
"""
import hashlib
import json
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_data, shap_explain  # noqa: E402
from config import FEATURES, LOGS, MODELS, SEED, TABLES  # noqa: E402
from s06_explain import NOMBRES  # noqa: E402
from tracking import Run, save_json  # noqa: E402

warnings.filterwarnings("ignore")
APPROVE_PRECISION = 0.95
DENY_PRECISION = 0.60


def band(p, lo, hi):
    return np.where(p >= hi, "A", np.where(p < lo, "C", "B"))


def main():
    reg = json.loads((MODELS / "model_registry.json").read_text())
    sel = reg["_selected"]
    thr = reg[sel]["threshold"]
    run = Run("08_oversight", {"selected_model": sel, "threshold": thr, "approve_precision": APPROVE_PRECISION,
                               "deny_precision": DENY_PRECISION})
    df = load_data()
    va, de = df[df.split == "valid"], df[df.split == "deploy"].reset_index(drop=True)
    model = joblib.load(MODELS / f"{sel}.joblib")
    pv = model.predict_proba(va[FEATURES])[:, 1]
    yv = va.approved.values

    # Calibración de franjas en validación 2024
    order = np.argsort(-pv)
    cum_prec = np.cumsum(yv[order]) / np.arange(1, len(yv) + 1)
    ok = np.where(cum_prec >= APPROVE_PRECISION)[0]
    hi = float(pv[order][ok.max()])
    order_a = np.argsort(pv)
    cum_den = np.cumsum(1 - yv[order_a]) / np.arange(1, len(yv) + 1)
    ok2 = np.where(cum_den >= DENY_PRECISION)[0]
    lo = float(pv[order_a][ok2.max()])
    lo = min(lo, thr)
    hi = max(hi, thr)
    run.log(f"Franjas calibradas en validación 2024: C si p<{lo:.4f}; B si {lo:.4f}<=p<{hi:.4f}; A si p>={hi:.4f} (umbral={thr:.4f})")
    run.metric("band_lower", round(lo, 4)); run.metric("band_upper", round(hi, 4))

    p = model.predict_proba(de[FEATURES])[:, 1]
    de["p"] = p
    de["franja"] = band(p, lo, hi)
    de["pred"] = (p >= thr).astype(int)
    de["desacuerdo"] = de.pred != de.approved

    rows = []
    for b, g in de.groupby("franja"):
        rows.append({"franja": b, "n": len(g), "participacion": len(g) / len(de),
                     "aprobacion_historica": g.approved.mean(),
                     "acuerdo_con_historico": 1 - g.desacuerdo.mean(),
                     "desacuerdos": int(g.desacuerdo.sum())})
    bands = pd.DataFrame(rows)
    bands["share_desacuerdos"] = bands.desacuerdos / bands.desacuerdos.sum()
    bands.round(4).to_csv(TABLES / "oversight_bands.csv", index=False)
    run.add_output(TABLES / "oversight_bands.csv")
    for _, r in bands.iterrows():
        run.log(f"Franja {r.franja}: {r.n} ({r.participacion:.1%}) | aprobación histórica={r.aprobacion_historica:.3f} | "
                f"acuerdo={r.acuerdo_con_historico:.3f} | desacuerdos={r.desacuerdos} ({r.share_desacuerdos:.1%})")
    in_review = bands.set_index("franja").loc[["B", "C"], "desacuerdos"].sum() / bands.desacuerdos.sum()
    run.metric("share_disagreements_routed_to_human", round(float(in_review), 4))
    run.metric("share_full_review_B", round(float(bands.set_index("franja").loc["B", "participacion"]), 4))

    eq = (de.groupby("ethnicity")["franja"].value_counts(normalize=True).unstack().fillna(0).round(4))
    eq.to_csv(TABLES / "oversight_bands_by_ethnicity.csv")
    run.add_output(TABLES / "oversight_bands_by_ethnicity.csv")
    for g, r in eq.iterrows():
        run.log(f"Enrutamiento {g}: A={r.get('A', 0):.3f} B={r.get('B', 0):.3f} C={r.get('C', 0):.3f}")

    # Registro de decisiones de muestra (art. 12)
    smp = de.sample(500, random_state=SEED)
    background = df[df.split == "train"].sample(200, random_state=SEED)
    sv, _, names, err = shap_explain(model, smp[FEATURES], background[FEATURES], seed=SEED)
    run.metric("shap_additivity_max_error_log", err)
    now = datetime.now(timezone.utc).isoformat()
    path = LOGS / "decision_log_sample.jsonl"
    with open(path, "w", encoding="utf-8") as f:
        for k, (idx, r) in enumerate(smp.iterrows()):
            feats = {c: (None if pd.isna(r[c]) else (float(r[c]) if not isinstance(r[c], str) else r[c])) for c in FEATURES}
            payload = json.dumps(feats, sort_keys=True)
            top = np.argsort(sv[k])[:3] if r.p < thr else np.argsort(-sv[k])[:3]
            rec = {
                "timestamp_utc": now, "solicitud_id": f"AZ2025-{idx:06d}",
                "modelo": sel, "modelo_sha256": reg[sel]["sha256"], "entrada_sha256": hashlib.sha256(payload.encode()).hexdigest(),
                "probabilidad_aprobacion": round(float(r.p), 4), "umbral": round(thr, 4),
                "recomendacion": "aprobar" if r.p >= thr else "rechazar", "franja": r.franja,
                "revision_humana": "confirmación" if r.franja == "A" else "completa y obligatoria",
                "factores_principales": [{"variable": NOMBRES[names[j]], "contribucion": round(float(sv[k][j]), 4)} for j in top],
                "decision_final": None, "analista": None,
                "nota": "La decisión final la registra una persona analista; los atributos protegidos no se registran ni se usan.",
            }
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    run.add_output(path)
    save_json({"lower": lo, "upper": hi, "threshold": thr}, TABLES / "oversight_thresholds.json")
    run.add_output(TABLES / "oversight_thresholds.json")
    run.close()


if __name__ == "__main__":
    main()
