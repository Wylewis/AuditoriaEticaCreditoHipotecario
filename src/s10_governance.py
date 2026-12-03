"""Etapa 10. Documentos de gobernanza y verificación ético-normativa europea.

Genera, con las cifras reales de las etapas anteriores, los documentos exigidos
o recomendados por el marco europeo:
  00 Matriz de trazabilidad (exigencia -> evidencia -> nivel de evidencia)
  01 Clasificación de riesgo y verificación de prácticas prohibidas (RIA arts. 2, 5 y 6)
  02 Ficha del conjunto de datos (Datasheet; RIA art. 10)
  03 Ficha del modelo (Model Card; RIA art. 11 y Anexo IV)
  04 Sistema de gestión de riesgos (RIA art. 9)
  05 Evaluación de impacto en los derechos fundamentales (RIA art. 27)
  06 Evaluación de impacto relativa a la protección de datos (RGPD art. 35)
  07 Autoevaluación ALTAI (HLEG, 7 requisitos)
  08 Instrucciones de uso, supervisión humana y carta de explicación (RIA arts. 13, 14, 26 y 86)

Principio de redacción: el objeto auditado es un modelo que REPRODUCE la decisión
histórica de aprobación del prestamista. Ninguna afirmación se refiere a
solvencia, pago o impago, porque HMDA no los observa. Los estados de la matriz
distinguen evidencia verificable, evidencia parcial, diseño no verificado en
operación y aspectos fuera de alcance; no se usa "cumple".
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import GOVERNANCE, LOGS, MODELS, TABLES  # noqa: E402
from tracking import Run  # noqa: E402
import governance_course as GC  # noqa: E402

PURPOSE = {"1": "compra de vivienda", "2": "mejora de vivienda", "31": "refinanciación", "32": "refinanciación con retiro de efectivo",
           "4": "otro propósito", "5": "no aplica"}
LTYPE = {"1": "convencional", "2": "FHA", "3": "VA", "4": "USDA"}
EV_OK = "Evidencia verificable"
EV_PART = "Evidencia parcial"
EV_DESIGN = "Diseñado, no verificado en operación"
EV_OUT = "Fuera de alcance"
EV_NO = "No satisfecho"


def n(x, d=3):
    """Número en formato español (coma decimal, punto de miles, signo menos tipográfico)."""
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")


def pct(x, d=1):
    return n(100 * x, d) + " %"


def ent(x):
    s = f"{int(round(x)):,}".replace(",", ".")
    return s.replace("-", "−")


def ci(lo, hi, d=3):
    return f"{n(lo, d)} a {n(hi, d)}"


def load():
    R = {}
    runs = [json.loads(l) for l in (LOGS / "runs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    R["runs"] = {r["stage"]: r for r in runs}
    R["reg"] = json.loads((MODELS / "model_registry.json").read_text())
    R["perf"] = pd.read_csv(TABLES / "performance.csv")
    R["cvs"] = pd.read_csv(TABLES / "cv_summary.csv")
    R["ct"] = pd.read_csv(TABLES / "fairness_contrasts.csv")
    R["gm"] = pd.read_csv(TABLES / "fairness_group_metrics.csv")
    R["cg"] = pd.read_csv(TABLES / "conditional_gap.csv")
    R["sens"] = pd.read_csv(TABLES / "conditional_gap_sensitivity.csv")
    R["ev"] = json.loads((TABLES / "conditional_gap_evalue.json").read_text())
    R["cal"] = pd.read_csv(TABLES / "calibration_by_group.csv")
    R["mit"] = pd.read_csv(TABLES / "mitigation.csv")
    R["cap"] = pd.read_csv(TABLES / "equal_capacity_comparison.csv")
    R["em"] = pd.read_csv(TABLES / "error_matrix_by_group.csv")
    R["dom_cap"] = pd.read_csv(TABLES / "domain_equal_capacity.csv")
    R["gcv"] = pd.read_csv(TABLES / "grouped_validation.csv")
    R["shap"] = pd.read_csv(TABLES / "shap_global.csv")
    R["gap"] = pd.read_csv(TABLES / "shap_gap_ethnicity.csv", index_col=0)
    R["cf"] = pd.read_csv(TABLES / "counterfactual_burden_ethnicity.csv", index_col=0)
    R["psi"] = pd.read_csv(TABLES / "psi_drift.csv")
    R["pert"] = pd.read_csv(TABLES / "perturbation.csv")
    R["bands"] = pd.read_csv(TABLES / "oversight_bands.csv").set_index("franja")
    R["bands_eth"] = pd.read_csv(TABLES / "oversight_bands_by_ethnicity.csv", index_col=0)
    R["capx"] = pd.read_csv(TABLES / "oversight_capacity.csv")
    R["sq"] = pd.read_csv(TABLES / "second_review_queue.csv")
    R["sqs"] = json.loads((TABLES / "second_review_summary.json").read_text())
    R["proxy"] = json.loads((TABLES / "proxy_analysis.json").read_text())
    R["mono"] = json.loads((TABLES / "monotonicity_check.json").read_text())
    R["rob"] = json.loads((TABLES / "robustness_summary.json").read_text())
    R["funnel"] = pd.read_csv(TABLES / "data_funnel.csv")
    R["groups"] = pd.read_csv(TABLES / "group_representation.csv")
    R["miss"] = pd.read_csv(TABLES / "missingness_by_year.csv", index_col=0)
    R["thr"] = json.loads((TABLES / "oversight_thresholds.json").read_text())
    em = pd.concat([pd.read_csv(p) for p in sorted(LOGS.glob("emissions*.csv"))])
    R["energy_wh"] = float(em.energy_consumed.sum() * 1000)
    R["co2_g"] = float(em.emissions.sum() * 1000)
    R["local"] = json.loads((TABLES / "local_explanations.json").read_text())
    d = pd.read_parquet(Path(__file__).resolve().parents[1] / "data" / "processed" / "hmda_az_model_ready.parquet",
                        columns=["year", "income", "loan_purpose", "loan_type"])
    d = d[(d.year == 2025) & d.income.isna()]
    R["inc_miss_refi"] = float(d.loan_purpose.astype(str).eq("31").mean())
    R["inc_miss_gov"] = float(d.loan_type.astype(str).isin(["2", "3"]).mean())
    return R


def key_numbers(R):
    sel = R["reg"]["_selected"]
    p = R["perf"].set_index(["model", "split"])
    ct = R["ct"][(R["ct"].modelo == sel) & (R["ct"].muestra == "deploy_2025")]
    h = ct[ct.grupo == "Hispano o latino"].iloc[0]
    cg = R["cg"]
    cgh = cg[(cg.variable == "ethnicity_Hispano o latino")].set_index("modelo_resultado")

    def ci_of(v):
        return json.loads(v) if isinstance(v, str) else v
    K = {
        "sel": sel,
        "auc_test": p.loc[(sel, "test_2024"), "auc"], "auc_dep": p.loc[(sel, "deploy_2025"), "auc"],
        "auc_lr_dep": p.loc[("M1_LR", "deploy_2025"), "auc"], "auc_m3_dep": p.loc[("M3_HGB", "deploy_2025"), "auc"],
        "auc_gam_dep": p.loc[("M4_GAM", "deploy_2025"), "auc"],
        "acc_dep": p.loc[(sel, "deploy_2025"), "accuracy"], "bacc_dep": p.loc[(sel, "deploy_2025"), "balanced_accuracy"],
        "brier_dep": p.loc[(sel, "deploy_2025"), "brier"], "ece_dep": p.loc[(sel, "deploy_2025"), "ece"],
        "thr": R["reg"][sel]["threshold"],
        "dir_h": h.DIR_pred, "dir_h_ci": ci_of(h.DIR_pred_ic95),
        "dir_h_obs": h.DIR_obs, "eod_h": h.EOD_tpr, "amp_h": h.amplificacion, "amp_h_ci": ci_of(h.amplificacion_ic95),
        "min_dir": ct.DIR_pred.min(), "min_dir_group": ct.loc[ct.DIR_pred.idxmin(), "grupo"],
        "n_below": int((~ct.sobre_umbral_4_5).sum()), "n_ct": len(ct),
        "or_hist": cgh.loc["decision_historica_2025", "odds_ratio"], "or_hist_lo": cgh.loc["decision_historica_2025", "ic95_inf"],
        "or_hist_hi": cgh.loc["decision_historica_2025", "ic95_sup"], "or_hist_p": cgh.loc["decision_historica_2025", "p_valor"],
        "or_mod": cgh.iloc[1].odds_ratio, "or_mod_lo": cgh.iloc[1].ic95_inf, "or_mod_hi": cgh.iloc[1].ic95_sup, "or_mod_p": cgh.iloc[1].p_valor,
    }
    vauc = R["perf"][R["perf"].split == "valid_2024"].set_index("model")["auc"]
    K["vauc"] = vauc
    K["vauc_best"] = float(vauc[["M1_LR", "M4_GAM", "M2_HGB_mono", "M3_HGB"]].max())
    K["n_configs"] = len(R["cvs"])
    K["cv_best"] = R["cvs"].groupby("model").cv_auc.max()
    gm = R["gm"][(R["gm"].modelo == sel) & (R["gm"].muestra == "deploy_2025")].set_index(["atributo", "grupo"])
    K["dir_mujer"], K["dir_mujer_obs"] = gm.loc[("sex", "Mujer"), "DIR_pred"], gm.loc[("sex", "Mujer"), "DIR_obs"]
    K["dir_74"], K["dir_74_obs"] = gm.loc[("age_group", ">74"), "DIR_pred"], gm.loc[("age_group", ">74"), "DIR_obs"]
    K["dir_ind"], K["dir_ind_obs"] = gm.loc[("race", "Indígena americana o nativa de Alaska"), "DIR_pred"], gm.loc[("race", "Indígena americana o nativa de Alaska"), "DIR_obs"]
    t24 = R["ct"][(R["ct"].modelo == sel) & (R["ct"].muestra == "test_2024") & (R["ct"].grupo == "Indígena americana o nativa de Alaska")].iloc[0]
    K["dir_ind_24"], K["dir_ind_24_ci"] = t24.DIR_pred, ci_of(t24.DIR_pred_ic95)
    K["mit"] = R["mit"].set_index("estrategia")
    cap = R["cap"].set_index("politica")
    K["cap"] = cap
    K["cap_hist"] = cap.loc["Decisiones históricas (observadas)"]
    K["cap_thr"] = cap.loc["Modelo con su umbral de decisión"]
    K["cap_base"] = cap.loc["Modelo a igual capacidad que la historia"]
    K["cap_rw"] = cap.loc["Reponderación, igual capacidad"]
    K["cap_eg"] = cap.loc["Gradiente exponenciado, igual capacidad"]
    K["cap_gt"] = cap.loc["Umbrales por grupo (paridad), igual capacidad"]
    K["cap_lr"] = cap.loc["Regresión logística, igual capacidad"]
    K["cap_gam"] = cap.loc["GAM aditivo interpretable, igual capacidad"]
    K["cap_m3"] = cap.loc["Boosting sin restricciones, igual capacidad"]
    K["k_obs"] = int(K["cap_hist"].aprobaciones)
    K["k_gap"] = int(K["cap_hist"].aprobaciones - K["cap_thr"].aprobaciones)
    dc = R["dom_cap"].set_index("politica")
    K["nm_hist"] = dc.loc["Nuevo México: decisiones históricas"]
    K["nm_thr"] = dc.loc["Nuevo México: modelo con umbral de Arizona"]
    K["nm_cap"] = dc.loc["Nuevo México: modelo a igual capacidad"]
    K["bands"] = R["bands"]
    K["review_share"] = float(R["bands"].loc["B", "participacion"] + R["bands"].loc["C", "participacion"])
    K["routed"] = R["runs"]["08_oversight"]["metrics"]["share_disagreements_routed_to_human"]
    capx = R["capx"]
    K["capx"] = capx
    K["hours_1000"] = float(capx[capx.elegida].horas_analista_por_1000.iloc[0])
    K["pert"] = R["pert"].set_index("escenario")
    K["psi_score"] = R["runs"]["07_robustness"]["metrics"]["psi_score"]
    K["n24"] = R["runs"]["02_prepare"]["metrics"]["n_final_2024"]
    K["n25"] = R["runs"]["02_prepare"]["metrics"]["n_final_2025"]
    K["ntrain"] = R["runs"]["02_prepare"]["metrics"]["n_train"]
    K["proxy_auc"] = R["proxy"]["auc_infer_ethnicity_from_model_features"]
    K["proxy_geo"] = R["proxy"]["auc_infer_ethnicity_from_geography"]
    xp = R["ct"][(R["ct"].modelo == "X_HGB_mono_proxies") & (R["ct"].muestra == "deploy_2025") & (R["ct"].grupo == "Hispano o latino")].iloc[0]
    K["dir_h_proxy"] = xp.DIR_pred
    K["auc_proxy_model"] = p.loc[("X_HGB_mono_proxies", "deploy_2025"), "auc"]
    K["cf_feasible"] = R["runs"]["06_explain"]["metrics"]["cf_feasible_rate"]
    K["cf_moderate"] = R["runs"]["06_explain"]["metrics"]["cf_moderate_change_rate"]
    sens = R["sens"].set_index(["resultado", "especificacion"])
    K["sens"] = sens
    K["fe_hist"] = sens.loc[("decision_historica_2025", "Efectos fijos de entidad y de condado")]
    K["fe_hist0"] = sens.loc[("decision_historica_2025", "Sin efectos fijos")]
    K["fe_hist1"] = sens.loc[("decision_historica_2025", "Efectos fijos de entidad")]
    K["ev_hist"] = R["ev"]["decision_historica_2025"]
    K["ev_mod"] = [v for k, v in R["ev"].items() if k != "decision_historica_2025"][0]
    cal = R["cal"]
    K["cal"] = cal
    K["cal_max_ece"] = float(cal.ece.max())
    K["cal_max_ece_group"] = cal.loc[cal.ece.idxmax(), "grupo"]
    K["cal_max_bias"] = float(cal.sesgo_calibracion.abs().max())
    gcv = R["gcv"].groupby("esquema").auc.agg(["mean", "std", "min"])
    K["gcv_random"] = float(gcv.loc["Aleatoria estratificada", "mean"])
    K["gcv_lender"] = float(gcv.loc["Agrupada por entidad (LEI)", "mean"])
    K["gcv_lender_min"] = float(gcv.loc["Agrupada por entidad (LEI)", "min"])
    return K


def write(name, text):
    path = GOVERNANCE / name
    path.write_text(text.strip() + "\n", encoding="utf-8")
    return path


def doc_matrix(R, K):
    C = K.get("course", {})
    mm = C.get("memorization", {})
    ex = C.get("extraction", {})
    rows = [
        ("RIA art. 5", "Ausencia de prácticas prohibidas", "01_clasificacion_riesgo_y_practicas_prohibidas.md",
         "Ninguna práctica del art. 5.1 aplica, incluidas las letras ba) y bb) añadidas en 2026 (análisis documental del autor)", EV_PART),
        ("RIA art. 6 y Anexo III 5.b", "Clasificación de riesgo", "01_clasificacion_riesgo_y_practicas_prohibidas.md",
         "Prototipo de investigación (art. 2.6 y 2.8). Si se usara en decisiones de crédito sería de alto riesgo", EV_PART),
        ("RIA art. 9", "Gestión de riesgos", "04_gestion_de_riesgos.md",
         "15 riesgos con controles; riesgo residual global NO aceptable para despliegue", EV_DESIGN),
        ("RIA art. 10.2 y 10.3", "Pertinencia y calidad de los datos para la finalidad", "02_ficha_del_dataset.md",
         f"{ent(K['n24'])} + {ent(K['n25'])} solicitudes reales; faltantes y fugas documentados. La etiqueta es la decisión histórica, "
         "no el pago: los datos NO son pertinentes para evaluar solvencia", EV_PART),
        ("RIA art. 10.2.f-g", "Examen y mitigación de sesgos", "fairness_contrasts.csv; equal_capacity_comparison.csv; conditional_gap_sensitivity.csv",
         f"{K['n_ct']} contrastes con IC 95 %; comparación a igual número de aprobaciones con IC; sensibilidad con efectos fijos y E-value. "
         "Todas las métricas condicionadas a Y miden concordancia con una práctica que puede estar sesgada", EV_PART),
        ("RIA art. 4 bis (antes 10.5)", "Categorías especiales solo para detectar sesgos, sin transmisión, con acceso restringido y eliminación",
         "06_evaluacion_impacto_proteccion_datos.md; .gitignore; scripts/purge_local_data.sh",
         "Atributos fuera del modelo. Los registros individuales ya no se publican y se purgó el historial del repositorio; "
         "tratamiento local con script de eliminación. La versión pública anterior los incluía (incidente documentado)", EV_PART),
        ("RIA art. 11 y Anexo IV", "Documentación técnica", "03_ficha_del_modelo.md; anexo de verificación; tests/; CI",
         "Pipeline reproducible, registros SHA-256, pruebas automáticas e integración continua", EV_OK),
        ("RIA art. 12", "Registro de eventos", "logs/runs.jsonl; decision_log_sample.jsonl",
         "Corridas registradas con huellas; el registro de decisiones es una simulación sin analistas reales", EV_PART),
        ("RIA art. 13", "Transparencia e instrucciones de uso", "08_instrucciones_de_uso_y_explicacion.md",
         "Finalidad limitada a investigación y auditoría; uso para decidir créditos expresamente excluido", EV_DESIGN),
        ("RIA art. 14", "Supervisión humana", "oversight_bands.csv; oversight_capacity.csv",
         f"Franjas diseñadas: revisión completa del {pct(K['review_share'])} de los casos (≈ {n(K['hours_1000'], 0)} horas de analista por "
         "cada 1.000 solicitudes con supuestos explícitos). Sin estudio con analistas ni medición del sesgo de automatización", EV_DESIGN),
        ("RIA art. 15", "Precisión, robustez y ciberseguridad", "performance.csv; psi_drift.csv; perturbation.csv; 11_seguridad_privacidad_y_robustez.md",
         f"AUC {n(K['auc_dep'])} para reproducir decisiones de 2025; PSI {n(K['psi_score'])}; OOD; modelo de amenazas; prueba de extracción", EV_PART),
        ("RIA art. 27", "Evaluación de impacto en derechos fundamentales", "05_evaluacion_impacto_derechos_fundamentales.md",
         "Autoevaluación sin consulta a personas afectadas; concluye que el impacto residual no es aceptable para uso real", EV_PART),
        ("RIA art. 86 y RGPD art. 15.1.h", "Explicación de decisiones individuales", "local_explanations.json; carta modelo",
         "Explicación SHAP post hoc y contrafactual indicativo; sin estudio de comprensión con solicitantes", EV_DESIGN),
        ("RIA arts. 16, 17, 43, 47-49, 72-73", "Calidad, conformidad, marcado CE, registro, seguimiento", "—",
         "Solo aplicable a un proveedor que comercialice el sistema", EV_OUT),
        ("RGPD arts. 5 y 25", "Minimización y protección desde el diseño", "feature_registry.json; .gitignore",
         "16 variables en el modelo; tramo censal y área metropolitana descartados; entidad y condado solo como claves locales de auditoría", EV_PART),
        ("RGPD art. 9", "Categorías especiales", "06_evaluacion_impacto_proteccion_datos.md",
         "Uso restringido a auditoría con salvaguardas del art. 4 bis RIA (aplicación voluntaria)", EV_PART),
        ("RGPD art. 22", "Decisiones automatizadas", "08_instrucciones_de_uso_y_explicacion.md",
         "Diseño de apoyo con intervención humana; no probado en operación", EV_DESIGN),
        ("RGPD art. 35", "Evaluación de impacto en protección de datos", "06_evaluacion_impacto_proteccion_datos.md",
         "Realizada y corregida tras detectar la publicación de registros; RGPD no aplicable territorialmente (aplicación voluntaria)", EV_PART),
        ("Directiva 2014/17/UE arts. 18 y 20", "Evaluación rigurosa de la solvencia del consumidor", "03_ficha_del_modelo.md",
         "El modelo reproduce decisiones históricas y no mide capacidad de pago: no puede sustituir la evaluación de solvencia", EV_NO),
        ("Directiva (UE) 2023/2225 art. 18 (buena práctica)", "Sin categorías especiales; explicación y revisión humana", "Diseño del sistema",
         "No aplica a créditos con garantía hipotecaria (art. 2.2.a); se adopta como referencia", EV_DESIGN),
        ("Carta DFUE art. 21", "No discriminación", "conditional_gap.csv; conditional_gap_sensitivity.csv; equal_capacity_comparison.csv",
         f"La asociación negativa de la práctica (OR {n(K['or_hist'])}) no aparece en el modelo (OR {n(K['or_mod'])}), en parte por diseño; "
         f"no prueba ausencia de discriminación. Amplificación para mujeres y mayores de 74 años; brecha mayor en Nuevo México", EV_PART),
        ("HLEG / ALTAI", "IA fiable (7 requisitos)", "07_autoevaluacion_altai.md", "Autoevaluación, no certificación", EV_PART),
        ("HLEG requisito 6", "Bienestar ambiental", "emissions*.csv", f"{n(K.get('energy_wh', 0), 1)} Wh y {n(K.get('co2_g', 0), 2)} g CO₂e", EV_OK),
        ("Curso: comparación a igual capacidad", "Atribuir efectos a la política y no al volumen", "12_sesgos_equidad_y_asimetria_del_error.md",
         f"Todas las estrategias con {ent(K['k_obs'])} aprobaciones, conteos absolutos e IC bootstrap", EV_OK),
        ("Curso: teorema de imposibilidad y asimetría del error", "Elección explícita de métrica y umbral", "12_sesgos_equidad_y_asimetria_del_error.md",
         "Paridad de selección a igual capacidad como métrica principal (no depende de etiquetas); TPR y FPR como concordancia", EV_OK),
        ("Curso: OOD y fail-safe", "Validar entradas y escalar a una persona", "11_seguridad_privacidad_y_robustez.md",
         f"AUROC frente a valores extremos {n(C['ood']['auroc_extreme']) if C else ''}; no detecta el cambio a Nuevo México", EV_PART),
        ("Curso: cambio de dominio", "Generalización a otra población", "11_seguridad_privacidad_y_robustez.md",
         f"Nuevo México: DIR {n(K['nm_cap'].DIR_hisp)} a igual número de aprobaciones frente a {n(K['nm_hist'].DIR_hisp)} observado", EV_NO),
        ("Curso: memorización y extracción", "Privacidad del modelo", "11_seguridad_privacidad_y_robustez.md",
         f"Dos ataques de membresía sin señal (AUC {n(mm['mia_loss_auc']) if mm else ''}): resultado negativo limitado. "
         f"Un sustituto entrenado con 20.000 consultas replica el {pct(ex['solo_recomendacion']['concordancia_recomendacion']) if ex else ''} de las recomendaciones aun sin ver la probabilidad", EV_PART),
        ("Curso: calidad de la XAI", "Concisión, robustez y fidelidad", "13_transparencia_y_supervision_humana.md",
         f"Fidelidad ×{n(C['xai_quality']['fidelity_ratio'], 1) if C else ''} frente al azar; sin estudio de comprensión humana", EV_PART),
        ("Curso: stakeholders", "Consulta a partes interesadas", "10_stakeholders_y_responsabilidades.md",
         "Mapa y protocolo de consulta definidos; la consulta no se realizó", EV_DESIGN),
    ]
    tbl = "\n".join(f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in rows)
    counts = pd.Series([r[4] for r in rows]).value_counts()
    return f"""
# 00. Matriz de trazabilidad ético-normativa

**Objeto auditado.** Un modelo que reproduce la **decisión histórica de aprobación** de los prestamistas de Arizona (préstamo originado = 1, rechazo = 0). HMDA no contiene pago, mora ni impago, por lo que nada en esta matriz se refiere a solvencia.

**Niveles de evidencia** (no se usa "cumple"):
- **{EV_OK}:** cifra o control reproducible por el pipeline o por pruebas automáticas.
- **{EV_PART}:** verificado con limitaciones declaradas (autoevaluación, etiqueta sesgada, datos simulados).
- **{EV_DESIGN}:** procedimiento documentado que solo puede comprobarse en una operación real.
- **{EV_NO}:** la evidencia muestra que la exigencia no se satisface.
- **{EV_OUT}:** obligación de un proveedor que comercialice el sistema.

| Marco y artículo | Exigencia | Evidencia | Resultado | Nivel |
|---|---|---|---|---|
{tbl}

**Recuento:** {", ".join(f"{v} {k.lower()}" for k, v in counts.items())}.

**Observaciones principales:**
1. **Validez de constructo.** El modelo aprende la decisión histórica. Un AUC de {n(K['auc_dep'])} mide cuánto reproduce esas decisiones, no si identifica a quien pagará. Por eso no satisface la evaluación de solvencia de la Directiva 2014/17/UE y el veredicto es **no desplegable para decidir créditos en su estado actual**. Sí puede usarse hoy, sin decidir sobre nadie, para la segunda revisión humana de rechazos y la auditoría de equidad (documento 15).
2. **Igual número de aprobaciones.** Con los {ent(K['k_obs'])} créditos concedidos en 2025, el modelo no amplía la brecha étnica (DIR {n(K['cap_base'].DIR_hisp)}, IC 95 % {ci(K['cap_base'].DIR_hisp_ic95_inf, K['cap_base'].DIR_hisp_ic95_sup)}, frente a {n(K['cap_hist'].DIR_hisp)}), pero sí la de mujeres ({n(K['cap_base'].DIR_mujer)} frente a {n(K['cap_hist'].DIR_mujer)}) y la de mayores de 74 años ({n(K['cap_base'].DIR_mayor74)} frente a {n(K['cap_hist'].DIR_mayor74)}).
3. **Asociación, no causalidad.** La brecha condicionada histórica (OR {n(K['or_hist'])}) se mantiene con efectos fijos de entidad y de condado ({n(K['fe_hist'].coef_hispano_pp, 2)} puntos porcentuales), pero un factor omitido como el puntaje crediticio con E-value {n(K['ev_hist']['e_value'], 2)} bastaría para explicarla.
4. **Privacidad.** La versión pública anterior del repositorio incluía los CSV brutos y los datos procesados con atributos protegidos. Se retiraron y se reescribió el historial; queda documentado como incidente en la DPIA.
"""


def doc_classification(R, K):
    return f"""
# 01. Clasificación de riesgo y verificación de prácticas prohibidas

## Descripción del sistema
Prototipo de investigación que estima la probabilidad de que un prestamista de Arizona **hubiera aprobado** una solicitud de crédito hipotecario, a partir de 16 variables financieras y de la operación. Aprende de decisiones históricas (préstamo originado o rechazado), **no del pago posterior**. Por eso es un modelo de *imitación de la práctica histórica*, no de evaluación de solvencia. Produce una recomendación, una explicación y una franja de supervisión que se analizan como diseño, no como operación real.

## Ámbito de aplicación del Reglamento (UE) 2024/1689 (RIA)
Se toma como referencia el texto del RIA modificado por el Reglamento (UE) 2026/1744 ("Digital Omnibus" sobre IA), en vigor desde el 27 de julio de 2026. Esa reforma trasladó al nuevo art. 4 bis el tratamiento de categorías especiales para corregir sesgos (antes art. 10.5) y fijó el 2 de diciembre de 2027 como fecha de aplicación de las obligaciones para los sistemas de alto riesgo del Anexo III.

El sistema es un prototipo con fines exclusivos de investigación científica y queda fuera del ámbito del RIA por el art. 2, apartados 6 y 8; esta exclusión no cubre las pruebas en condiciones reales. El proyecto usa el régimen de alto riesgo como **marco de auditoría**: no afirma que el sistema esté preparado para cumplirlo.

## Verificación de prácticas prohibidas (art. 5)
| Práctica prohibida (art. 5.1) | ¿Aplica? | Justificación |
|---|---|---|
| a) Técnicas subliminales o manipuladoras | No | El sistema no interactúa con el solicitante ni altera su comportamiento |
| b) Explotación de vulnerabilidades (edad, discapacidad, situación socioeconómica) | No | No persuade ni ofrece productos; la edad no es variable del modelo |
| ba) y bb) Contenido íntimo no consentido o de abuso sexual infantil (Reglamento (UE) 2026/1744) | No | El sistema no genera contenido |
| c) Puntuación social | No | Solo usa datos financieros de la propia operación |
| d) Predicción de delitos basada en perfiles | No | No evalúa riesgo delictivo |
| e) Bases de datos de reconocimiento facial | No | No procesa imágenes |
| f) Reconocimiento de emociones en trabajo o educación | No | No procesa señales biométricas |
| g) Categorización biométrica | No | No usa datos biométricos. El análisis de proxies es una prueba de auditoría agregada y no produce decisiones sobre personas |
| h) Identificación biométrica remota en tiempo real | No | No aplica |

Este análisis es una autoevaluación documental, sin revisión jurídica profesional.

## Clasificación si se usara en decisiones reales (art. 6.2 y Anexo III, punto 5.b)
El Anexo III, punto 5.b, incluye los sistemas destinados a evaluar la solvencia de personas físicas o establecer su calificación crediticia. Un sistema que recomiende aprobar o rechazar hipotecas entraría en ese punto por su **uso previsto**, aunque su etiqueta no mida solvencia. Además, el art. 6.3 considera siempre de alto riesgo a los sistemas que elaboran perfiles de personas físicas.

**Conclusión:** sería un sistema de **alto riesgo**. Su etiqueta tampoco permitiría satisfacer la exigencia de datos pertinentes para esa finalidad (art. 10.3) ni la evaluación de solvencia de la Directiva 2014/17/UE (art. 18). Por eso el veredicto del proyecto es **no desplegable** en su estado actual.

## Roles (simulados)
- **Proveedor:** el autor, que desarrolla el modelo y su documentación técnica. Es también quien lo audita: doble función declarada en el artículo.
- **Responsable del despliegue:** entidad financiera hipotética.
- **Personas afectadas:** solicitantes de crédito hipotecario.
"""


def doc_datasheet(R, K):
    f = R["funnel"]
    f25 = f[f.year == 2025]
    g = R["groups"]
    eth = g[(g.atributo == "ethnicity") & (g.year == 2025)].set_index("grupo")
    miss = R["miss"]
    return f"""
# 02. Ficha del conjunto de datos (Datasheet) — art. 10 RIA

## Motivación
- **Finalidad en este proyecto:** auditar un modelo que reproduce decisiones históricas de aprobación hipotecaria.
- **Creador original:** Consumer Financial Protection Bureau (CFPB), en virtud de la Home Mortgage Disclosure Act de EE. UU. Entre sus fines está *identificar posibles patrones de préstamo discriminatorios*.
- **Acceso:** público y gratuito, listado en data.gov ("HMDA Public Data (Starting in 2017)"). Se descarga mediante la API oficial del CFPB, sin registro.
- **Privacidad aplicada por la fuente:** el CFPB publica un *modified LAR*: montos redondeados, edad y deuda/ingreso en rangos, sin fechas ni identificadores directos. No es una anonimización completa; aquí se trata como dato **seudonimizado**.

## Composición
- **Unidad de análisis:** solicitud de crédito hipotecario con decisión final.
- **Alcance:** Arizona 2024 (desarrollo) y 2025 (evaluación temporal); Nuevo México 2025 (evaluación externa).
- **Tamaño final:** {ent(K['n24'])} solicitudes en 2024 y {ent(K['n25'])} en 2025.
- **Variable objetivo:** **decisión histórica del prestamista** (`action_taken` = 1, préstamo originado, frente a 3, rechazo). Tasa de aprobación: {pct(R['runs']['02_prepare']['metrics']['approval_rate_2024'])} en 2024 y {pct(R['runs']['02_prepare']['metrics']['approval_rate_2025'])} en 2025. **No** mide pago, mora, impago ni capacidad de pago.
- **Variables del modelo (16):** monto, relación préstamo/valor, plazo, valor de la propiedad, ingreso, deuda/ingreso, préstamo/ingreso, tipo de préstamo, propósito, prelación del gravamen, línea de crédito abierta, ocupación, método de construcción, número de unidades, existencia de co-solicitante y límite de préstamo conforme.
- **Atributos protegidos (solo auditoría):** etnia, raza, sexo y grupo de edad.
- **Claves solo de auditoría (no entran al modelo, no se publican):** identificador de la entidad (LEI) y condado, para la validación agrupada por entidad y los efectos fijos.
- **Representación por etnia (2025):** no hispano {pct(eth.loc['No hispano','participacion'])}, hispano o latino {pct(eth.loc['Hispano o latino','participacion'])}, no declarada {pct(eth.loc['No declarada','participacion'])} y solicitud conjunta {pct(eth.loc['Conjunta','participacion'])}.

## Proceso de selección (2025)
""" + "\n".join(f"- {r.paso}: {ent(r.n)}" for r in f25.itertuples()) + f"""

## Preprocesamiento y limpieza
- Los valores "NA" y "Exempt" se tratan como faltantes.
- La deuda/ingreso se publica en rangos y se convierte al punto medio de cada rango.
- La relación préstamo/ingreso se deriva como monto / (ingreso × 1.000) cuando el ingreso es positivo.
- **Faltantes (2025):** deuda/ingreso {pct(miss.loc['dti','2025'])}, préstamo/valor {pct(miss.loc['loan_to_value_ratio','2025'])}, ingreso {pct(miss.loc['income','2025'])} y valor de la propiedad {pct(miss.loc['property_value','2025'])}. El {pct(R['inc_miss_refi'])} de los registros sin ingreso son refinanciaciones y el {pct(R['inc_miss_gov'])} son préstamos VA o FHA, compatibles con refinanciaciones simplificadas.

## Variables excluidas y motivo
- **Fuga de información:** tasa de interés, diferencial de tasa, costos, comisiones, comprador del préstamo, estatus HOEPA y motivos de rechazo. Solo existen después de la decisión.
- **Variables de proceso:** sistema automatizado de suscripción, tipo de puntaje y preaprobación.
- **Minimización:** tramo censal y área metropolitana.
- **Proxies geográficos:** composición minoritaria e ingreso del barrio. Permiten inferir la etnia (AUC {n(K['proxy_geo'])}) sin mejorar la predicción.

## Sesgos conocidos y limitaciones
- **Sesgo de etiqueta (crítico):** la etiqueta es la decisión humana histórica, que puede contener discriminación. Un modelo que la reproduce bien hereda ese sesgo, y las métricas condicionadas a la etiqueta (TPR, FPR) miden concordancia con esa práctica, no mérito crediticio.
- **Sesgo de selección:** solo se observan solicitudes decididas.
- **Variables omitidas:** puntaje crediticio, historial de pagos, activos y efectos del prestamista no están en el modelo.
- **Dependencia por entidad:** la partición aleatoria mezcla prestamistas. La validación agrupada por entidad da un AUC de {n(K['gcv_lender'])} frente a {n(K['gcv_random'])} con partición aleatoria.
- **Validez externa:** los resultados corresponden a Arizona.

## Usos
- **Adecuados:** investigación, docencia y auditoría de la práctica histórica.
- **No adecuados:** evaluar solvencia o capacidad de pago, decidir créditos o reutilizar el modelo en otros mercados.

## Distribución, conservación y eliminación
- **Datos a nivel de registro:** CSV brutos, parquet procesados y muestras con atributos protegidos se guardan solo en la copia local del autor. Están excluidos del repositorio público (`.gitignore`) y se purgaron del historial de Git.
- **Lo que se publica:** código, resultados agregados, registros de corrida y huellas SHA-256 (`data/raw/provenance.json`). Cualquier persona puede descargar los mismos datos de la fuente oficial y verificar las huellas.
- **Eliminación:** `scripts/purge_local_data.sh` borra los datos locales al cerrar la evaluación del proyecto.
"""


def doc_model_card(R, K):
    reg = R["reg"]
    sel = K["sel"]
    shap = R["shap"].head(6)
    p = R["perf"].set_index(["model", "split"])
    names = {"M1_LR": "Regresión logística", "M4_GAM": "GAM aditivo", "M2_HGB_mono": "Boosting monótono", "M3_HGB": "Boosting sin restricciones"}
    rows = "\n".join(f"| {names[m]} | {s} | {n(p.loc[(m, s), 'auc'])} | {n(p.loc[(m, s), 'balanced_accuracy'])} | {n(p.loc[(m, s), 'brier'])} | {n(p.loc[(m, s), 'ece'])} |"
                     for m in ["M1_LR", "M4_GAM", "M2_HGB_mono", "M3_HGB"] for s in ["test_2024", "deploy_2025"])
    v = K["vauc"]
    cal = K["cal"]
    calr = "\n".join(f"| {r.grupo} | {ent(r.n)} | {pct(r.tasa_obs)} | {pct(r.p_media)} | {n(r.ece)} |"
                     for r in cal[cal.atributo.isin(["ethnicity", "sex", "age_group"])].itertuples())
    return f"""
# 03. Ficha del modelo (Model Card) — art. 11 y Anexo IV RIA

## Qué predice y qué no
- **Predice:** la probabilidad de que el prestamista **hubiera aprobado** la solicitud, según decisiones de 2024.
- **No predice:** pago, mora, impago, capacidad de pago ni solvencia. HMDA no contiene esa información.
- **Consecuencia:** un AUC alto significa que el modelo imita bien la práctica histórica, con sus aciertos y sus sesgos.

## Detalles del modelo
- **Nombre:** {sel}. Gradient boosting por histogramas con restricciones monótonas (scikit-learn).
- **Naturaleza:** caja negra **restringida**. Las restricciones monótonas se verifican ({sum(R['mono'].values())} violaciones en 20.000 pruebas), pero el modelo combina {reg[sel]['n_iter']} iteraciones de árboles con interacciones. Su razonamiento solo se observa con explicaciones **post hoc** (SHAP), que no equivalen a interpretabilidad intrínseca.
- **Hiperparámetros:** {json.dumps(reg[sel]['params'])}.
- **Umbral:** {n(K['thr'], 4)}. Reproduce en validación la tasa histórica de aprobación. Sin etiquetas de pago no se puede optimizar utilidad ni riesgo, así que el umbral solo preserva el volumen histórico.
- **Huella SHA-256:** `{reg[sel]['sha256']}`.

## Selección
- **Regla:** {reg['_selection_rule']}.
- **Aplicación (AUC de validación 2024):** regresión logística {n(v['M1_LR'])}, GAM {n(v['M4_GAM'])}, boosting monótono {n(v['M2_HGB_mono'])} y sin restricciones {n(v['M3_HGB'])}. El mejor es {n(K['vauc_best'])}; los dos modelos intrínsecamente interpretables quedan fuera de la tolerancia de 0,01.
- **Modelo intrínsecamente interpretable de referencia (GAM):** una curva por variable, sin interacciones. Reproduce las decisiones de 2025 con AUC {n(K['auc_gam_dep'])}, frente a {n(K['auc_dep'])} del seleccionado. Como la etiqueta no es el pago, la ventaja del boosting es solo una mejor imitación de la práctica pasada. Para cualquier uso futuro con una etiqueta de desempeño real, el GAM debe preferirse salvo que la caja negra muestre una ventaja sustantiva en esa etiqueta (Rudin, 2019).
- **Evidencia:** se evaluaron {K['n_configs']} configuraciones con validación cruzada de cinco pliegues.

## Uso previsto
- **Previsto:** investigación y auditoría de la práctica histórica de aprobación.
- **Fuera de alcance:** decidir o recomendar créditos reales, evaluar solvencia, fijar precios o usarlo fuera de Arizona.

## Desempeño en la tarea de reproducir decisiones históricas
| Modelo | Muestra | AUC | Exactitud balanceada | Brier | ECE |
|---|---|---|---|---|---|
{rows}

- **IC bootstrap del AUC en 2025:** {R['rob']['auc_deploy_ic95'][0]:.4f} a {R['rob']['auc_deploy_ic95'][1]:.4f}.
- **Validación agrupada por entidad (LEI) en 2024:** AUC medio {n(K['gcv_lender'])} (mínimo {n(K['gcv_lender_min'])}), frente a {n(K['gcv_random'])} con partición aleatoria.

## Calibración por grupo (2025)
| Grupo | n | Tasa observada | Probabilidad media | ECE |
|---|---|---|---|---|
{calr}

El ECE máximo es {n(K['cal_max_ece'])} ({K['cal_max_ece_group']}).

## Variables más influyentes (SHAP medio absoluto, log-odds)
""" + "\n".join(f"- {r.nombre}: {n(r.shap_medio_abs)} ({pct(r.participacion)})" for r in shap.itertuples()) + f"""

## Equidad (2025)
- **Etnia:** DIR hispano / no hispano {n(K['dir_h'])} (IC 95 % {ci(*K['dir_h_ci'])}), frente al {n(K['dir_h_obs'])} observado.
  - Con el mismo número de aprobaciones que la historia: {n(K['cap_base'].DIR_hisp)}.
- **Umbral heurístico de 0,80:** {K['n_ct'] - K['n_below']} de {K['n_ct']} contrastes están por encima; el mínimo es {n(K['min_dir'])} ({K['min_dir_group']}).
  - El umbral proviene de la regla de cuatro quintos del empleo en EE. UU. (29 CFR 1607.4(D)).
  - Es una alerta, no un piso legal europeo ni una prueba de ausencia de discriminación.
- **Asociación condicionada:**
  - Decisiones históricas: OR hispano {n(K['or_hist'])} (IC 95 % {ci(K['or_hist_lo'], K['or_hist_hi'])}).
  - Decisiones del modelo: OR {n(K['or_mod'])} (IC 95 % {ci(K['or_mod_lo'], K['or_mod_hi'])}). No reproduce la asociación negativa de la práctica.
  - Esto es en parte esperable por diseño: el modelo decide solo con las variables que se usan como control.
- **Sensibilidad de la brecha histórica:** se mantiene con efectos fijos de entidad y de condado ({n(K['fe_hist'].coef_hispano_pp, 2)} puntos porcentuales; IC 95 % {ci(K['fe_hist'].ic95_inf_pp, K['fe_hist'].ic95_sup_pp, 2)}).
  - E-value: {n(K['ev_hist']['e_value'], 2)}.
  - Un factor omitido asociado con etnia y aprobación con riesgo relativo de esa magnitud podría explicarla. El puntaje crediticio es un candidato plausible.
- **Proxies:** las variables del modelo permiten inferir la etnia (AUC {n(K['proxy_auc'])}), así que excluir la etnia no elimina la información étnica.

## Advertencias
- Reproduce una práctica histórica que el propio análisis considera posiblemente sesgada; hacerlo con más consistencia puede escalar decisiones injustas.
- Amplía levemente la brecha para mujeres y personas mayores de 74 años.
- No incorpora puntaje crediticio, historial de pagos ni activos.
- No satisface la evaluación de solvencia de la Directiva 2014/17/UE (art. 18).
"""


def doc_risk(R, K):
    C = K.get("course", {})
    ex = C.get("extraction", {})
    rows = [
        ("R0", "Validez de constructo: la etiqueta es la decisión histórica, no el pago", "Alta", "Alto",
         "Objetivo reformulado; uso real prohibido; condición de etiqueta de desempeño para cualquier piloto", "AUC mide imitación", "**Alto: impide el despliegue**"),
        ("R1", "Reproducción y escalado del sesgo histórico", "Alta", "Alto", "Comparación con la práctica a igual capacidad; seguimiento",
         f"OR histórico {n(K['or_hist'])}; DIR {n(K['dir_h'])}", "Alto"),
        ("R2", "Discriminación indirecta por variables correlacionadas con la etnia", "Media", "Alto",
         "Exclusión de geografía; auditoría de proxies", f"AUC etnia desde variables del modelo {n(K['proxy_auc'])}", "Medio"),
        ("R3", "Amplificación de brecha para mujeres y personas mayores", "Alta", "Medio", "Alerta si la amplificación supera 0,05; segunda revisión",
         f"A igual capacidad: {n(K['cap_base'].DIR_mujer)} y {n(K['cap_base'].DIR_mayor74)}", "Medio"),
        ("R4", "Desempeño o equidad insuficientes en grupos pequeños", "Media", "Alto", "Métricas por grupo con IC", f"DIR indígena 2025 {n(K['dir_ind'])}", "Medio"),
        ("R5", "Decisiones automatizadas sin intervención humana significativa", "Media", "Alto", "Diseño de apoyo; revisión obligatoria de rechazos",
         "No probado en operación", "Medio"),
        ("R6", "Sesgo de automatización y fatiga del analista", "Alta", "Medio", "Revisión a ciegas, casos de control, medición de anulaciones",
         f"Revisión completa del {pct(K['review_share'])} de casos", "Medio-alto (no medido)"),
        ("R7", "Capacidad operativa insuficiente para la revisión humana", "Alta", "Medio", "Análisis de capacidad; franjas ajustables",
         f"≈ {n(K['hours_1000'], 0)} horas por 1.000 solicitudes", "Medio"),
        ("R8", "Deriva de datos o de concepto; cambio de dominio", "Media", "Alto", "PSI mensual; prohibición de uso fuera de Arizona",
         f"PSI {n(K['psi_score'])}; Nuevo México no detectado por el OOD", "Medio"),
        ("R9", "Sensibilidad a errores de medición", "Media", "Medio", "Verificación documental", f"Cambio de decisión hasta {pct(K['pert'].tasa_cambio_decision.max())}", "Medio"),
        ("R10", "Fuga de información posterior a la decisión", "Baja", "Alto", "Registro de variables excluidas", "15 variables excluidas", "Bajo"),
        ("R11", "Alteración o sustitución del modelo", "Baja", "Alto", "Huellas SHA-256 verificadas", "Integridad verificada", "Bajo"),
        ("R12", "Reidentificación o difusión de registros individuales", "Media", "Alto",
         "Datos de registro fuera del repositorio; historial purgado; eliminación local", "Incidente corregido", "Medio"),
        ("R13", "Extracción del modelo por consultas", "Alta", "Medio", "Límite de consultas, autenticación y alertas por volumen; ocultar la probabilidad no basta",
         f"Sustituto replica el {pct(ex['solo_recomendacion']['concordancia_recomendacion']) if ex else ''} de las recomendaciones solo con la decisión", "Medio"),
        ("R14", "Explicaciones incomprensibles o contrafactuales no factibles", "Media", "Medio", "Carta en lenguaje claro; contrafactual indicativo",
         f"Cambio moderado solo en el {pct(K['cf_moderate'])} de los casos", "Medio"),
    ]
    tbl = "\n".join(f"| {a} | {b} | {c} | {d} | {e} | {f} | {g} |" for a, b, c, d, e, f, g in rows)
    return f"""
# 04. Sistema de gestión de riesgos — art. 9 RIA

## Metodología
Cada riesgo se valora por probabilidad e impacto (baja, media o alta), con controles y riesgo residual. El riesgo residual se estima de forma conservadora: un control solo documentado, no probado en operación, no reduce el riesgo a "bajo".

| ID | Riesgo | Probabilidad | Impacto | Controles | Evidencia | Residual |
|---|---|---|---|---|---|---|
{tbl}

## Riesgo residual global
**No aceptable para el despliegue** en decisiones de crédito, ni siquiera con supervisión humana. Hay tres razones:
- la validez de constructo (R0);
- el sesgo histórico (R1);
- controles humanos no validados (R5 a R7).

**Aceptable hoy** solo en usos que no deciden sobre personas: auditoría de equidad de la práctica histórica y segunda revisión humana de rechazos ya tomados (documento 15). En ese uso el sistema solo puede pedir una segunda mirada a favor del solicitante.

## Revisión
El registro se revisa ante cualquier cambio de finalidad, de datos o de etiqueta.
"""


def doc_fria(R, K):
    b = K["bands"]
    return f"""
# 05. Evaluación de impacto en los derechos fundamentales (FRIA) — art. 27 RIA

Evaluación **hipotética**: describe el impacto si una entidad usara el sistema en la originación de hipotecas. Es una autoevaluación del autor sin consulta a personas afectadas.

## a) Procesos
El sistema intervendría después de recibir la solicitud y antes de la decisión de la persona analista, con una probabilidad, una recomendación, una explicación y una franja de revisión.

## b) Período y frecuencia
Cada solicitud. En la población simulada, {ent(K['n25'])} solicitudes en un año.

## c) Personas y grupos afectados
- Solicitantes y co-solicitantes.
- Grupos con mayor exposición: personas hispanas o latinas, indígenas americanas, afroamericanas, mujeres y mayores de 74 años.

## d) Riesgos de perjuicio
- **Recomendaciones sin base en la capacidad de pago.** El sistema reproduce decisiones pasadas. No puede saber si un rechazo es injusto o si una aprobación expone a endeudamiento excesivo (Carta, art. 38).
- **No discriminación (art. 21):**
  - brecha de aprobación hispano / no hispano de {n(K['dir_h'])}, heredada de la práctica;
  - brecha ampliada para mujeres y mayores de 74 años incluso a igual número de aprobaciones ({n(K['cap_base'].DIR_mujer)} y {n(K['cap_base'].DIR_mayor74)}, frente a {n(K['cap_hist'].DIR_mujer)} y {n(K['cap_hist'].DIR_mayor74)});
  - la información étnica sigue presente en las variables financieras (AUC {n(K['proxy_auc'])}).
- **Igualdad ante errores de medición:** las solicitudes hispanas están más cerca del umbral y cambian de recomendación con mayor frecuencia.
- **Protección de datos (art. 8):** riesgo medio. Los registros individuales estuvieron publicados en la versión anterior del repositorio (incidente corregido).
- **Tutela judicial efectiva (art. 47):** explicaciones post hoc sin validar con solicitantes.
- **Acceso a la vivienda (art. 34.3):** consistencia mayor en reproducir rechazos históricos.

## e) Supervisión humana (diseño propuesto)
- Franja A ({pct(b.loc['A','participacion'])}): confirmación.
- Franja B ({pct(b.loc['B','participacion'])}): revisión completa a ciegas.
- Franja C ({pct(b.loc['C','participacion'])}): revisión obligatoria con justificación.
- Carga estimada: ≈ {n(K['hours_1000'], 0)} horas de analista por cada 1.000 solicitudes, con supuestos no medidos.

## f) Medidas si los riesgos se materializan
- Canal de reclamación con segunda revisión.
- Suspensión del uso si un DIR cae por debajo de 0,80 (alerta heurística) o si la amplificación supera 0,05.
- Notificación de incidentes y comité de ética responsable.

## Conclusión
Con la etiqueta actual, el impacto residual **no es aceptable** para un uso real. Para reevaluarlo se necesita:
- una etiqueta de desempeño crediticio;
- validación prospectiva;
- consulta con personas afectadas;
- un estudio con analistas.
"""


def doc_dpia(R, K):
    return f"""
# 06. Evaluación de impacto relativa a la protección de datos (DPIA) — art. 35 RGPD

## Descripción sistemática del tratamiento
- **Datos:** solicitudes de crédito a nivel de registro: variables financieras, etnia, raza, sexo y edad, más las claves de auditoría de entidad y condado. No hay nombres ni identificadores directos.
- **Fuente:** HMDA Public Data, que el CFPB **modifica para proteger la privacidad** antes de publicarla (*modified LAR*). No es una anonimización: se trata como **dato seudonimizado**, porque la combinación de variables con registros públicos de propiedad podría permitir la reidentificación.
- **Finalidad:** investigación y auditoría de un modelo que reproduce decisiones históricas de aprobación.

## Aplicabilidad
Los datos corresponden a residentes de EE. UU. y los publica un organismo estadounidense, por lo que el RGPD no aplicaría territorialmente (art. 3). El proyecto aplica sus principios de forma voluntaria.

## Incidente detectado y corrección
La primera versión pública del repositorio (commits del 30-11-2026) incluía:
- los CSV brutos, con 99 columnas: entidad, tramo censal, condado, atributos protegidos y montos;
- el parquet procesado, con atributos protegidos.

Eso contradecía la minimización y las salvaguardas declaradas. Se corrigió así:
1. Se retiraron del repositorio todos los datos a nivel de registro: `data/raw/*.csv`, `data/processed/*` y la muestra de contrafactuales con atributos protegidos.
2. Se reescribió el historial de Git para eliminarlos de los commits anteriores.
3. Se añadió `.gitignore` para que no vuelvan a publicarse.
4. Las huellas SHA-256 de `data/raw/provenance.json` se mantienen: protegen la **integridad** y permiten verificar los datos, pero no la confidencialidad.

**Riesgo remanente.** Pueden persistir copias en clones de terceros o en cachés de la plataforma. Como los mismos datos son públicos en la fuente oficial del CFPB, el riesgo adicional se considera medio-bajo.

## Necesidad y proporcionalidad (art. 5)
- **Licitud y limitación de la finalidad:** datos públicos de un regulador, usados con una finalidad compatible (detectar discriminación).
- **Minimización:**
  - el modelo usa 16 variables financieras;
  - el tramo censal y el área metropolitana se descartan;
  - entidad y condado se conservan solo localmente para la auditoría;
  - el repositorio publica solo resultados agregados.
- **Exactitud:** faltantes y valores exentos documentados.
- **Conservación:** los datos locales se eliminan con `scripts/purge_local_data.sh` al cerrar la evaluación del proyecto y pueden volver a descargarse de la fuente.
- **Integridad y confidencialidad:** tratamiento solo en el equipo del autor, sin transmisión a terceros. SHA-256 verifica la integridad.

## Categorías especiales (art. 9 RGPD y art. 4 bis RIA)
El origen racial o étnico se trata **solo** para detectar sesgos, con estas salvaguardas:

| Salvaguarda del art. 4 bis | Implementación |
|---|---|
| Necesidad estricta | Sin el atributo no se puede medir la discriminación |
| No uso en el modelo | Excluido por diseño (`config.py`, prueba automática) |
| No transmisión a terceros | Tratamiento local; el repositorio público solo contiene agregados |
| Acceso restringido | Solo el autor, en su equipo |
| Eliminación | Script de purga al cierre de la evaluación |
| Registro | Registros de corrida (`logs/`) |

## Decisiones automatizadas (art. 22)
- **Si el sistema se usara en decisiones reales:** según la sentencia del TJUE C-634/21 (SCHUFA), un puntaje que desempeña un papel determinante constituye una decisión automatizada. El diseño exige intervención humana significativa.
- **Explicación:** según la sentencia C-203/22 (Dun & Bradstreet Austria), debe describir el procedimiento y los principios aplicados de forma comprensible e impugnable. Su comprensión no se validó con solicitantes.

## Riesgos y medidas
| Riesgo | Medida | Residual |
|---|---|---|
| Difusión de registros individuales | Retiro del repositorio y purga del historial | Medio-bajo |
| Reidentificación | Datos locales, sin geografía fina en los resultados | Bajo |
| Uso indebido de atributos protegidos | Separación técnica y prueba automática | Bajo |
| Inferencia de membresía o extracción del modelo | Membresía: resultado negativo limitado. Extracción: límite de consultas, porque ocultar la probabilidad no basta | Medio |
| Decisión automatizada sin garantías | Diseño HITL (no probado) | Medio |

## Conclusión
Con las correcciones, el tratamiento es proporcionado para una finalidad de investigación. Un uso real requeriría una nueva DPIA con datos de desempeño crediticio y su base legal.
"""


def doc_altai(R, K):
    b = K["bands"]
    C = K.get("course", {})
    rows = [
        ("1. Agencia y supervisión humanas", "¿Hay supervisión humana significativa?",
         f"Franjas HITL diseñadas (revisión completa del {pct(K['review_share'])}); sin estudio con analistas ni medición del sesgo de automatización", EV_DESIGN),
        ("2. Robustez técnica y seguridad", "¿Precisión, confiabilidad y reproducibilidad?",
         f"AUC {n(K['auc_dep'])} para reproducir decisiones de 2025; pipeline determinista con pruebas automáticas", EV_OK),
        ("2. Robustez técnica y seguridad", "¿Ataques y contingencia?",
         "Perturbaciones, OOD, membresía, extracción y modelo de amenazas; sin pruebas adversariales dirigidas", EV_PART),
        ("3. Privacidad y gobernanza de datos", "¿Minimización y protección de categorías especiales?",
         "Corregido tras publicar registros individuales; ahora solo agregados en el repositorio", EV_PART),
        ("4. Transparencia", "¿Trazabilidad?", "Registros de corrida y de decisiones con huellas", EV_OK),
        ("4. Transparencia", "¿Explicable para las personas afectadas?",
         f"SHAP post hoc y contrafactual indicativo (cambio moderado en el {pct(K['cf_moderate'])}); sin estudio de comprensión", EV_DESIGN),
        ("5. Diversidad, no discriminación y equidad", "¿Sesgos evaluados y mitigados?",
         "Contrastes con IC, igual capacidad, efectos fijos y E-value; la etiqueta es posiblemente sesgada", EV_PART),
        ("5. Diversidad, no discriminación y equidad", "¿Consulta a partes interesadas?", "No realizada; protocolo definido", EV_DESIGN),
        ("6. Bienestar social y ambiental", "¿Impacto ambiental?", f"{n(K.get('energy_wh', 0), 1)} Wh y {n(K.get('co2_g', 0), 2)} g CO₂e", EV_OK),
        ("6. Bienestar social y ambiental", "¿Impacto en el trabajo y la sociedad?",
         "Riesgo de escalar decisiones históricas; carga de revisión estimada con supuestos", EV_PART),
        ("7. Rendición de cuentas", "¿Auditable por terceros?", "Código, procedencia, registros y CI públicos", EV_OK),
        ("7. Rendición de cuentas", "¿Gestión de riesgos y reparación?", "Registro de riesgos y FRIA; canal de reclamación solo diseñado", EV_DESIGN),
    ]
    tbl = "\n".join(f"| {a} | {q} | {r} | {s} |" for a, q, r, s in rows)
    counts = pd.Series([r[3] for r in rows]).value_counts()
    return f"""
# 07. Autoevaluación ALTAI — Directrices éticas para una IA fiable (HLEG, 2019-2020)

ALTAI es una lista de **autoevaluación**, no una certificación. Las respuestas reflejan el nivel de evidencia disponible.

## Principios éticos
- **Respeto de la autonomía humana:** se analiza un diseño con decisión humana.
- **Prevención del daño:** el sistema no observa el pago y no puede prevenir el sobreendeudamiento ni distinguir rechazos injustos; por eso no se despliega.
- **Equidad:** auditoría frente a una práctica posiblemente sesgada.
- **Explicabilidad:** explicaciones post hoc fieles al modelo, no validadas con personas.

## Evaluación de los siete requisitos
| Requisito | Pregunta ALTAI (resumida) | Respuesta y evidencia | Nivel |
|---|---|---|---|
{tbl}

**Recuento:** {", ".join(f"{v} {k.lower()}" for k, v in counts.items())}.
"""


def doc_instructions(R, K):
    b = K["bands"]
    t = R["thr"]
    c = R["local"][0]
    factors = "; ".join(f"{f['nombre'].lower()}" + (f" ({PURPOSE.get(str(f['valor']), f['valor'])})" if f['variable'] == 'loan_purpose' else "") for f in c["factores_desfavorables"][:3])
    cf = c["contrafactual"]
    cf_txt = []
    if cf and cf["reduccion_dti_pts"]:
        cf_txt.append(f"redujera su relación deuda/ingreso en {cf['reduccion_dti_pts']} puntos porcentuales")
    if cf and cf["reduccion_monto_pct"]:
        cf_txt.append(f"redujera el monto solicitado en un {cf['reduccion_monto_pct']} %")
    return f"""
# 08. Instrucciones de uso, supervisión humana y derecho a explicación — arts. 13, 14, 26 y 86 RIA

## Finalidad prevista y prohibiciones
- **Uso permitido:**
  - investigación, docencia y auditoría de la práctica histórica de aprobación hipotecaria en Arizona;
  - segunda revisión humana de rechazos ya tomados: el sistema solo señala casos para revisar y nunca aprueba ni rechaza (documento 15, fase 1).
- **Uso prohibido:**
  - decidir o recomendar créditos reales;
  - evaluar solvencia o capacidad de pago;
  - usarlo fuera de Arizona.
- **Motivo:** el sistema aprende la decisión histórica del prestamista, no el pago, así que una recomendación favorable no indica capacidad de pago y una desfavorable no indica riesgo.

## Desempeño declarado y limitaciones
- **Reproducción de decisiones de 2025:** AUC {n(K['auc_dep'])}, exactitud {pct(K['acc_dep'])}.
- **Validación agrupada por entidad:** AUC {n(K['gcv_lender'])}.
- **Calibración frente a la decisión histórica:** ECE {n(K['ece_dep'])}; máximo por grupo {n(K['cal_max_ece'])}.
- **Limitaciones:** sin puntaje crediticio, activos ni historial de pagos; caja negra restringida con explicaciones post hoc.

## Diseño de supervisión humana (para un piloto futuro, no validado)
1. El sistema calcula la probabilidad p y la franja.
2. **Franja A** (p ≥ {n(t['upper'], 3)}; {pct(b.loc['A','participacion'])} de los casos): la persona analista verifica la documentación y confirma o modifica.
3. **Franja B** ({n(t['lower'], 3)} ≤ p < {n(t['upper'], 3)}; {pct(b.loc['B','participacion'])}): revisión completa. La persona analista registra su valoración **antes** de ver la recomendación.
4. **Franja C** (p < {n(t['lower'], 3)}; {pct(b.loc['C','participacion'])}): revisión obligatoria con justificación escrita y carta de explicación.
5. **Abstención (fail-safe):** las solicitudes fuera de esquema, de rango o de distribución van a revisión completa.
6. La persona analista puede apartarse siempre. Se registran la decisión, el motivo y si vio la recomendación antes de valorar.

## Condiciones para una intervención humana significativa
- **Autoridad** real para cambiar la recomendación, sin penalización por apartarse.
- **Información independiente** del modelo: documentación verificada y entrevista.
- **Tiempo:** según el análisis de capacidad, ≈ {n(K['hours_1000'], 0)} horas por 1.000 solicitudes con los supuestos del documento 13. Hay que ajustarlo antes de cualquier piloto.
- **Capacitación** en sesgo de automatización y en las limitaciones de la etiqueta.
- **Medición del sesgo de automatización:** tasa de anulaciones por grupo, casos de control con respuesta conocida y una muestra revisada sin el sistema.

## Registro (art. 12 y art. 26.6)
Cada recomendación se registraría con:
- marca de tiempo e identificador;
- huellas del modelo y de la entrada;
- probabilidad, franja y factores;
- decisión final, motivo y persona analista.

El registro de este proyecto es una **simulación** sin analistas.

## Carta modelo de explicación (ilustración de diseño)
> Estimada persona solicitante: su solicitud de crédito hipotecario fue evaluada por una persona analista con el apoyo de un sistema de inteligencia artificial que compara su solicitud con decisiones anteriores de los prestamistas. El sistema estimó una probabilidad de aprobación de {pct(c['probabilidad_aprobacion'])}, inferior al nivel de referencia de {pct(c['umbral'])}. Los factores que más influyeron fueron: {factors}. Su origen étnico, raza, sexo o edad no se utilizaron. A modo indicativo, la recomendación del sistema cambiaría si usted {' y '.join(cf_txt) if cf_txt else 'mejorara su relación deuda/ingreso'}; esto no garantiza la aprobación. Usted tiene derecho a solicitar la revisión por otra persona analista, a presentar información adicional y a expresar su punto de vista dentro de los 30 días siguientes.

*(Ilustración generada con el caso C1 de la auditoría; no se envió a ninguna persona.)*
"""


def main():
    run = Run("10_governance", {"documents": 16})
    R = load()
    K = key_numbers(R)
    K["energy_wh"], K["co2_g"] = R["energy_wh"], R["co2_g"]
    C = GC.load_course()
    K["course"] = C
    docs = {
        "00_matriz_trazabilidad_cumplimiento.md": doc_matrix(R, K),
        "01_clasificacion_riesgo_y_practicas_prohibidas.md": doc_classification(R, K),
        "02_ficha_del_dataset.md": doc_datasheet(R, K),
        "03_ficha_del_modelo.md": doc_model_card(R, K),
        "04_gestion_de_riesgos.md": doc_risk(R, K),
        "05_evaluacion_impacto_derechos_fundamentales.md": doc_fria(R, K),
        "06_evaluacion_impacto_proteccion_datos.md": doc_dpia(R, K),
        "07_autoevaluacion_altai.md": doc_altai(R, K),
        "08_instrucciones_de_uso_y_explicacion.md": doc_instructions(R, K),
        "09_marco_etico_del_curso.md": GC.doc_course_framework(R, K, C, n, pct),
        "10_stakeholders_y_responsabilidades.md": GC.doc_stakeholders(R, K, C, n, pct),
        "11_seguridad_privacidad_y_robustez.md": GC.doc_security(R, K, C, n, pct),
        "12_sesgos_equidad_y_asimetria_del_error.md": GC.doc_bias(R, K, C, n, pct),
        "13_transparencia_y_supervision_humana.md": GC.doc_transparency_oversight(R, K, C, n, pct),
        "14_impacto_social_y_riesgos.md": GC.doc_social(R, K, C, n, pct),
        "15_veredicto_de_despliegue.md": GC.doc_verdict(R, K, C, n, pct),
    }
    for name, text in docs.items():
        p = write(name, text)
        run.add_output(p)
    run.metric("documents_generated", len(docs))
    run.close()


if __name__ == "__main__":
    main()
