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
equidad del enrutamiento entre grupos. Un análisis de capacidad compara
configuraciones alternativas de franjas (carga de revisión frente a
desacuerdos capturados) y estima horas de analista con supuestos explícitos.
Es un estudio de escritorio: no hubo analistas reales, por lo que la
viabilidad operativa y el sesgo de automatización quedan sin validar.

Uso en el estado actual (sin decidir sobre nadie): SEGUNDA REVISIÓN DE
RECHAZOS. El sistema solo señala rechazos ya tomados cuyo perfil la práctica
aprueba casi siempre (franja A, p >= límite superior), para que una persona los
revise otra vez. Nunca aprueba ni rechaza. Como la cola por puntaje hereda el
sesgo del modelo, se mide la tasa de revisión por grupo y se calcula un
complemento que iguala esa tasa en cada grupo (mismo criterio de igual
capacidad aplicado a las revisiones). También se genera un registro de
decisiones de muestra con huella del modelo, huella de la entrada,
probabilidad, franja y principales factores.
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import configure_warnings, load_data, shap_explain  # noqa: E402
from config import FEATURES, LOGS, MODELS, SEED, TABLES  # noqa: E402
from s06_explain import NOMBRES  # noqa: E402
from tracking import Run, save_json  # noqa: E402

APPROVE_PRECISION = 0.95
DENY_PRECISION = 0.60
# Supuestos ILUSTRATIVOS del análisis de capacidad (no medidos con analistas reales)
MIN_CONFIRM = 10      # minutos para confirmar un caso de la franja A
MIN_FULL_REVIEW = 45  # minutos para una revisión completa (franjas B y C)


def calibrate_bands(pv, yv, approve_precision, deny_precision, thr):
    order = np.argsort(-pv)
    cum_prec = np.cumsum(yv[order]) / np.arange(1, len(yv) + 1)
    ok = np.where(cum_prec >= approve_precision)[0]
    hi = float(pv[order][ok.max()]) if len(ok) else 1.0
    order_a = np.argsort(pv)
    cum_den = np.cumsum(1 - yv[order_a]) / np.arange(1, len(yv) + 1)
    ok2 = np.where(cum_den >= deny_precision)[0]
    lo = float(pv[order_a][ok2.max()]) if len(ok2) else 0.0
    return min(lo, thr), max(hi, thr)


def band(p, lo, hi):
    return np.where(p >= hi, "A", np.where(p < lo, "C", "B"))


def main():
    reg = json.loads((MODELS / "model_registry.json").read_text())
    sel = reg["_selected"]
    thr = reg[sel]["threshold"]
    run = Run("08_oversight", {"selected_model": sel, "threshold": thr, "approve_precision": APPROVE_PRECISION,
                               "deny_precision": DENY_PRECISION})
    configure_warnings(run)
    df = load_data()
    va, de = df[df.split == "valid"], df[df.split == "deploy"].reset_index(drop=True)
    model = joblib.load(MODELS / f"{sel}.joblib")
    pv = model.predict_proba(va[FEATURES])[:, 1]
    yv = va.approved.values

    # Calibración de franjas en validación 2024
    lo, hi = calibrate_bands(pv, yv, APPROVE_PRECISION, DENY_PRECISION, thr)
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

    # Análisis de capacidad: configuraciones alternativas de franjas (calibradas en validación 2024)
    cap_rows = []
    dis = de.desacuerdo.values
    # El límite inferior de C queda acotado por el umbral de decisión, así que la carga depende
    # sobre todo de la precisión exigida a la franja A; se varía esa precisión.
    for ap in [0.90, 0.93, 0.95, 0.97, 0.99]:
        for dn in [DENY_PRECISION]:
            lo_, hi_ = calibrate_bands(pv, yv, ap, dn, thr)
            fr = band(p, lo_, hi_)
            a_, b_, c_ = (fr == "A").mean(), (fr == "B").mean(), (fr == "C").mean()
            routed = dis[fr != "A"].sum() / dis.sum()
            hours_1000 = 1000 * (a_ * MIN_CONFIRM + (b_ + c_) * MIN_FULL_REVIEW) / 60
            cap_rows.append({"precision_franja_A": ap, "precision_rechazo_C": dn, "limite_inferior": lo_, "limite_superior": hi_,
                             "franja_A": a_, "franja_B": b_, "franja_C": c_, "revision_completa": b_ + c_,
                             "desacuerdos_en_revision": routed, "horas_analista_por_1000": hours_1000,
                             "elegida": ap == APPROVE_PRECISION and dn == DENY_PRECISION})
    capdf = pd.DataFrame(cap_rows)
    capdf.round(4).to_csv(TABLES / "oversight_capacity.csv", index=False)
    run.add_output(TABLES / "oversight_capacity.csv")
    for r in capdf.itertuples():
        run.log(f"Capacidad | A≥{r.precision_franja_A:.2f}, C≥{r.precision_rechazo_C:.2f}: revisión completa={r.revision_completa:.1%} | "
                f"desacuerdos capturados={r.desacuerdos_en_revision:.1%} | horas por 1.000 solicitudes={r.horas_analista_por_1000:.0f}"
                f"{' (elegida)' if r.elegida else ''}")
    run.metric("hours_per_1000_selected", round(float(capdf[capdf.elegida].horas_analista_por_1000.iloc[0]), 1))

    eq = (de.groupby("ethnicity")["franja"].value_counts(normalize=True).unstack().fillna(0).round(4))
    eq.to_csv(TABLES / "oversight_bands_by_ethnicity.csv")
    run.add_output(TABLES / "oversight_bands_by_ethnicity.csv")
    for g, r in eq.iterrows():
        run.log(f"Enrutamiento {g}: A={r.get('A', 0):.3f} B={r.get('B', 0):.3f} C={r.get('C', 0):.3f}")

    # Segunda revisión de rechazos: cola por puntaje y complemento por grupo
    rej = de[de.approved == 0].copy()
    rej["en_cola"] = rej.p >= hi
    r0 = float(rej.en_cola.mean())
    cola2 = rej.en_cola.copy()
    excl = {"Conjunta", "No declarada", "No declarado", "8888"}
    for attr in ["sex", "age_group", "ethnicity", "race"]:
        for g, x in rej.groupby(attr):
            if g in excl or len(x) < 300:
                continue
            falta = int(np.ceil(r0 * len(x))) - int(cola2.loc[x.index].sum())
            if falta > 0:
                cand = x[~cola2.loc[x.index]].sort_values("p", ascending=False).index[:falta]
                cola2.loc[cand] = True
    rows_q = []
    for attr in ["ethnicity", "race", "sex", "age_group"]:
        for g, x in rej.groupby(attr):
            if g in excl or len(x) < 300:
                continue
            rows_q.append({"atributo": attr, "grupo": g, "rechazos": len(x), "en_cola_puntaje": int(x.en_cola.sum()),
                           "tasa_revision_puntaje": float(x.en_cola.mean()), "en_cola_con_complemento": int(cola2.loc[x.index].sum()),
                           "tasa_revision_con_complemento": float(cola2.loc[x.index].mean())})
    qdf = pd.DataFrame(rows_q)
    qdf.round(4).to_csv(TABLES / "second_review_queue.csv", index=False)
    run.add_output(TABLES / "second_review_queue.csv")
    n_q, n_q2 = int(rej.en_cola.sum()), int(cola2.sum())
    h_q = n_q * MIN_FULL_REVIEW / 60
    summ = {"rechazos_2025": int(len(rej)), "limite_probabilidad": hi, "cola_puntaje": n_q, "share_rechazos": n_q / len(rej),
            "aprobacion_historica_franja_A": float(bands.set_index("franja").loc["A", "aprobacion_historica"]),
            "cola_con_complemento": n_q2, "complemento": n_q2 - n_q,
            "prob_minima_complemento": float(rej.loc[cola2 & ~rej.en_cola, "p"].min()) if n_q2 > n_q else None,
            "horas_cola_puntaje": h_q, "horas_por_1000_solicitudes": 1000 * h_q / len(de),
            "horas_por_1000_con_complemento": 1000 * (n_q2 * MIN_FULL_REVIEW / 60) / len(de)}
    save_json(summ, TABLES / "second_review_summary.json")
    run.add_output(TABLES / "second_review_summary.json")
    run.log(f"Segunda revisión de rechazos: {n_q} de {len(rej)} rechazos ({n_q / len(rej):.1%}) con p >= {hi:.4f}; "
            f"complemento por grupo +{n_q2 - n_q} (total {n_q2}); {summ['horas_por_1000_solicitudes']:.1f} h por 1.000 solicitudes")
    for r in qdf.itertuples():
        run.log(f"  Revisión {r.grupo}: {r.tasa_revision_puntaje:.3f} por puntaje -> {r.tasa_revision_con_complemento:.3f} con complemento")
    run.metric("second_review_queue", n_q)
    run.metric("second_review_with_complement", n_q2)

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
                "motivo_de_la_decision_humana": None, "vio_recomendacion_antes_de_valorar": None,
                "nota": "Prototipo: registro simulado. La decisión final la registraría una persona analista con su motivo; los atributos protegidos no se registran ni se usan.",
            }
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    run.add_output(path)
    save_json({"lower": lo, "upper": hi, "threshold": thr}, TABLES / "oversight_thresholds.json")
    run.add_output(TABLES / "oversight_thresholds.json")
    run.close()


if __name__ == "__main__":
    main()
