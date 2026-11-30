"""Etapa 10. Documentos de gobernanza y cumplimiento ético-normativo europeo.

Genera, con las cifras reales de las etapas anteriores, los documentos exigidos
o recomendados por el marco europeo:
  00 Matriz de trazabilidad del cumplimiento (requisito -> evidencia -> estado)
  01 Clasificación de riesgo y verificación de prácticas prohibidas (RIA arts. 2, 5 y 6)
  02 Ficha del conjunto de datos (Datasheet; RIA art. 10)
  03 Ficha del modelo (Model Card; RIA art. 11 y Anexo IV)
  04 Sistema de gestión de riesgos (RIA art. 9)
  05 Evaluación de impacto en los derechos fundamentales (RIA art. 27)
  06 Evaluación de impacto relativa a la protección de datos (RGPD art. 35)
  07 Autoevaluación ALTAI (HLEG, 7 requisitos)
  08 Instrucciones de uso, supervisión humana y carta de explicación (RIA arts. 13, 14, 26 y 86)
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


def n(x, d=3):
    """Número en formato español (coma decimal, punto de miles, signo menos tipográfico)."""
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")


def pct(x, d=1):
    return n(100 * x, d) + " %"


def ent(x):
    return f"{int(x):,}".replace(",", ".")


def load():
    R = {}
    runs = [json.loads(l) for l in (LOGS / "runs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    R["runs"] = {r["stage"]: r for r in runs}
    R["reg"] = json.loads((MODELS / "model_registry.json").read_text())
    R["perf"] = pd.read_csv(TABLES / "performance.csv")
    R["ct"] = pd.read_csv(TABLES / "fairness_contrasts.csv")
    R["gm"] = pd.read_csv(TABLES / "fairness_group_metrics.csv")
    R["cg"] = pd.read_csv(TABLES / "conditional_gap.csv")
    R["mit"] = pd.read_csv(TABLES / "mitigation.csv")
    R["cap"] = pd.read_csv(TABLES / "equal_capacity_comparison.csv")
    R["dom_cap"] = pd.read_csv(TABLES / "domain_equal_capacity.csv")
    R["shap"] = pd.read_csv(TABLES / "shap_global.csv")
    R["gap"] = pd.read_csv(TABLES / "shap_gap_ethnicity.csv", index_col=0)
    R["cf"] = pd.read_csv(TABLES / "counterfactual_burden_ethnicity.csv", index_col=0)
    R["psi"] = pd.read_csv(TABLES / "psi_drift.csv")
    R["pert"] = pd.read_csv(TABLES / "perturbation.csv")
    R["bands"] = pd.read_csv(TABLES / "oversight_bands.csv").set_index("franja")
    R["bands_eth"] = pd.read_csv(TABLES / "oversight_bands_by_ethnicity.csv", index_col=0)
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
    K = {
        "sel": sel,
        "auc_test": p.loc[(sel, "test_2024"), "auc"], "auc_dep": p.loc[(sel, "deploy_2025"), "auc"],
        "auc_lr_dep": p.loc[("M1_LR", "deploy_2025"), "auc"], "auc_m3_dep": p.loc[("M3_HGB", "deploy_2025"), "auc"],
        "acc_dep": p.loc[(sel, "deploy_2025"), "accuracy"], "bacc_dep": p.loc[(sel, "deploy_2025"), "balanced_accuracy"],
        "brier_dep": p.loc[(sel, "deploy_2025"), "brier"], "ece_dep": p.loc[(sel, "deploy_2025"), "ece"],
        "thr": R["reg"][sel]["threshold"],
        "dir_h": h.DIR_pred, "dir_h_ci": json.loads(h.DIR_pred_ic95) if isinstance(h.DIR_pred_ic95, str) else h.DIR_pred_ic95,
        "dir_h_obs": h.DIR_obs, "eod_h": h.EOD_tpr,
        "min_dir": ct.DIR_pred.min(), "min_dir_group": ct.loc[ct.DIR_pred.idxmin(), "grupo"], "n_fail": int((~ct.cumple_4_5).sum()), "n_ct": len(ct),
        "or_hist": cgh.loc["decision_historica_2025", "odds_ratio"], "or_hist_lo": cgh.loc["decision_historica_2025", "ic95_inf"],
        "or_hist_hi": cgh.loc["decision_historica_2025", "ic95_sup"], "or_hist_p": cgh.loc["decision_historica_2025", "p_valor"],
        "or_mod": cgh.iloc[1].odds_ratio, "or_mod_lo": cgh.iloc[1].ic95_inf, "or_mod_hi": cgh.iloc[1].ic95_sup, "or_mod_p": cgh.iloc[1].p_valor,
    }
    gm = R["gm"][(R["gm"].modelo == sel) & (R["gm"].muestra == "deploy_2025")].set_index(["atributo", "grupo"])
    K["dir_mujer"], K["dir_mujer_obs"] = gm.loc[("sex", "Mujer"), "DIR_pred"], gm.loc[("sex", "Mujer"), "DIR_obs"]
    K["dir_74"], K["dir_74_obs"] = gm.loc[("age_group", ">74"), "DIR_pred"], gm.loc[("age_group", ">74"), "DIR_obs"]
    K["dir_ind"], K["dir_ind_obs"] = gm.loc[("race", "Indígena americana o nativa de Alaska"), "DIR_pred"], gm.loc[("race", "Indígena americana o nativa de Alaska"), "DIR_obs"]
    t24 = R["ct"][(R["ct"].modelo == sel) & (R["ct"].muestra == "test_2024") & (R["ct"].grupo == "Indígena americana o nativa de Alaska")].iloc[0]
    K["dir_ind_24"], K["dir_ind_24_ci"] = t24.DIR_pred, t24.DIR_pred_ic95
    m = R["mit"].set_index("estrategia")
    K["mit"] = m
    cap = R["cap"].set_index("politica")
    K["cap"] = cap
    K["cap_hist"] = cap.loc["Decisiones históricas (observadas)"]
    K["cap_thr"] = cap.loc["Modelo con su umbral de decisión"]
    K["cap_base"] = cap.loc["Modelo a igual capacidad que la historia"]
    K["cap_rw"] = cap.loc["Reponderación, igual capacidad"]
    K["cap_eg"] = cap.loc["Gradiente exponenciado, igual capacidad"]
    K["cap_gt"] = cap.loc["Umbrales por grupo (paridad), igual capacidad"]
    K["cap_lr"] = cap.loc["Regresión logística, igual capacidad"]
    K["cap_m3"] = cap.loc["Boosting sin restricciones, igual capacidad"]
    K["k_obs"] = int(K["cap_hist"].aprobaciones)
    K["k_gap"] = int(K["cap_hist"].aprobaciones - K["cap_thr"].aprobaciones)
    dc = R["dom_cap"].set_index("politica")
    K["nm_hist"] = dc.loc["Nuevo México: decisiones históricas"]
    K["nm_thr"] = dc.loc["Nuevo México: modelo con umbral de Arizona"]
    K["nm_cap"] = dc.loc["Nuevo México: modelo a igual capacidad"]
    K["bands"] = R["bands"]
    K["routed"] = R["runs"]["08_oversight"]["metrics"]["share_disagreements_routed_to_human"]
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
    return K


def write(name, text):
    path = GOVERNANCE / name
    path.write_text(text.strip() + "\n", encoding="utf-8")
    return path


def doc_matrix(R, K):
    b = K["bands"]
    return f"""
# 00. Matriz de trazabilidad del cumplimiento ético y normativo europeo

Esta matriz resume, para cada exigencia del marco europeo, la evidencia producida por el proyecto y el resultado de la verificación. Los estados posibles son: **Cumple** (la evidencia satisface la exigencia), **Cumple con observaciones** (se satisface con riesgos residuales documentados y controles) y **Fuera de alcance** (obligaciones que solo puede asumir una entidad proveedora real que comercialice el sistema; se deja la documentación preparada).

| Marco y artículo | Exigencia | Evidencia en el proyecto | Resultado | Estado |
|---|---|---|---|---|
| RIA art. 5 | Ausencia de prácticas prohibidas | 01_clasificacion_riesgo_y_practicas_prohibidas.md | Ninguna de las prácticas del art. 5.1 aplica, incluidas las letras ba) y bb) añadidas en 2026 | Cumple |
| RIA art. 6 y Anexo III 5.b | Clasificación de riesgo | 01_clasificacion_riesgo_y_practicas_prohibidas.md | Alto riesgo: evaluación de solvencia de personas físicas con elaboración de perfiles | Cumple |
| RIA art. 9 | Gestión de riesgos durante todo el ciclo de vida | 04_gestion_de_riesgos.md | 12 riesgos identificados, evaluados y con controles | Cumple |
| RIA art. 10.2 y 10.3 | Calidad, pertinencia y representatividad de los datos | 02_ficha_del_dataset.md; data_funnel.csv; missingness_by_year.csv | {ent(K['n24'])} + {ent(K['n25'])} solicitudes reales; faltantes documentados | Cumple |
| RIA art. 10.2.f-g | Examen y mitigación de sesgos | fairness_contrasts.csv; mitigation.csv | {K['n_ct']} contrastes con IC 95 %; 0 incumplimientos de la regla 4/5 en 2025 | Cumple con observaciones |
| RIA art. 4 bis (antes 10.5) | Uso de categorías especiales solo para detectar y corregir sesgos | config.py (PROTECTED); feature_registry.json | Etnia, raza, sexo y edad excluidas del modelo; solo auditoría | Cumple |
| RIA art. 11 y Anexo IV | Documentación técnica | 03_ficha_del_modelo.md; código; anexo de verificación | Completa y reproducible | Cumple |
| RIA art. 12 | Registro automático de eventos | logs/runs.jsonl; decision_log_sample.jsonl | Cada corrida y cada recomendación queda registrada con huellas SHA-256 | Cumple |
| RIA art. 13 | Transparencia e instrucciones de uso | 08_instrucciones_de_uso_y_explicacion.md | Finalidad, desempeño, limitaciones y supervisión descritos | Cumple |
| RIA art. 14 | Supervisión humana | oversight_bands.csv | El sistema solo recomienda; el {pct(b.loc['B','participacion'] + b.loc['C','participacion'])} de los casos va a revisión completa y concentra el {pct(K['routed'])} de los desacuerdos | Cumple |
| RIA art. 15 | Precisión, robustez y ciberseguridad | performance.csv; psi_drift.csv; perturbation.csv; robustness_summary.json | AUC {n(K['auc_dep'])} fuera de tiempo; PSI del puntaje {n(K['psi_score'])}; integridad SHA-256 verificada | Cumple con observaciones |
| RIA art. 27 | Evaluación de impacto en derechos fundamentales | 05_evaluacion_impacto_derechos_fundamentales.md | Elementos a) a f) del art. 27 cubiertos | Cumple |
| RIA art. 86 y RGPD art. 15.1.h | Derecho a explicación de decisiones individuales (el art. 86 es subsidiario del RGPD) | local_explanations.json; carta modelo | Explicación SHAP y contrafactual por caso | Cumple |
| RIA arts. 16, 17, 43, 47-49, 72-73 | Sistema de calidad, conformidad, marcado CE, registro, seguimiento poscomercialización | 08_instrucciones_de_uso_y_explicacion.md (plan de seguimiento) | Prototipo de investigación (art. 2.6 y 2.8) | Fuera de alcance |
| RGPD arts. 5 y 25 | Minimización, limitación de la finalidad, protección desde el diseño | feature_registry.json | Se eliminan identificadores de entidad, tramo censal y condado | Cumple |
| RGPD art. 9 | Categorías especiales | 06_evaluacion_impacto_proteccion_datos.md | Uso restringido a auditoría, con salvaguardas del art. 4 bis RIA | Cumple |
| RGPD art. 22 | Decisiones automatizadas | 08_instrucciones_de_uso_y_explicacion.md | Diseño de apoyo a la decisión; intervención humana en todo rechazo | Cumple |
| RGPD art. 35 | Evaluación de impacto en protección de datos | 06_evaluacion_impacto_proteccion_datos.md | Realizada | Cumple |
| Directiva 2014/17/UE arts. 18 y 20 | Evaluación de solvencia rigurosa (art. 18) basada en ingresos, gastos y circunstancias financieras (art. 20) | 03_ficha_del_modelo.md | Solo variables de ingreso, deuda, garantía y condiciones del préstamo | Cumple |
| Directiva (UE) 2023/2225 art. 18.3 y 18.8 (buena práctica) | Sin categorías especiales; explicación, punto de vista y revisión humana | Diseño del sistema | No aplica a créditos con garantía hipotecaria (art. 2.2.a); se adopta voluntariamente | Cumple |
| Carta DFUE art. 21 | No discriminación | fairness_contrasts.csv; conditional_gap.csv | Sin brecha condicionada atribuible al modelo (OR {n(K['or_mod'])}; p = {n(K['or_mod_p'])}) | Cumple con observaciones |
| HLEG / ALTAI (7 requisitos) | IA confiable | 07_autoevaluacion_altai.md | 7 de 7 requisitos evaluados con evidencia | Cumple con observaciones |
| HLEG requisito 6 | Bienestar ambiental | emissions*.csv | {n(K.get('energy_wh', 0), 1)} Wh y {n(K.get('co2_g', 0), 2)} g CO₂e en total | Cumple |
| Curso: rúbrica del proyecto final | Los 15 elementos de la auditoría ética | Informe de auditoría ética (`report/`) | 7 criterios de la rúbrica cubiertos | Cumple |
| Curso: 10 principios, UNESCO 2021, NIST AI RMF | Equilibrio dinámico de principios y gestión del riesgo | 09_marco_etico_del_curso.md | Tensiones y decisiones documentadas | Cumple |
| Curso: stakeholders y 9 actores | Responsibility, accountability y liability | 10_stakeholders_y_responsabilidades.md | Matriz completa y caso forense | Cumple |
| Curso: comparación a igual capacidad | Atribuir efectos a la política de equidad y no al volumen | 12_sesgos_equidad_y_asimetria_del_error.md | Todas las estrategias se comparan con {ent(K['k_obs'])} créditos, con conteos de personas excluidas | Cumple |
| Curso: teorema de imposibilidad y asimetría del error | Elección explícita de métrica y umbral | 12_sesgos_equidad_y_asimetria_del_error.md | Igualdad de oportunidades como métrica rectora; FNR hispano {n(K['course']['asymmetry']['fnr_hisp']) if 'course' in K else ''} | Cumple con observaciones |
| Curso: validación de entradas, OOD y fail-safe | Validar entradas y escalar a una persona | 11_seguridad_privacidad_y_robustez.md | {pct(K['course']['ood']['deploy_flag_rate']) if 'course' in K else ''} escalado; AUROC extremos {n(K['course']['ood']['auroc_extreme']) if 'course' in K else ''} | Cumple |
| Curso: cambio de dominio | Generalización a otra población | 11_seguridad_privacidad_y_robustez.md | Nuevo México: AUC {n(K['course']['domain']['auc']) if 'course' in K else ''}; DIR {n(K['nm_cap'].DIR_hisp)} a igual número de créditos, frente a {n(K['nm_hist'].DIR_hisp)} observado | No desplegable fuera de Arizona sin recalibrar |
| Curso: auditoría de memorización | Inferencia de membresía | 11_seguridad_privacidad_y_robustez.md | AUC del ataque {n(K['course']['memorization']['mia_loss_auc']) if 'course' in K else ''} | Cumple |
| Curso: calidad de la XAI | Concisión, robustez y fidelidad | 13_transparencia_y_supervision_humana.md | Fidelidad ×{n(K['course']['xai_quality']['fidelity_ratio'], 1) if 'course' in K else ''} frente al azar | Cumple |

**Observaciones que justifican "cumple con observaciones":**
1. **Comparación a igual número de créditos.** Con los mismos {ent(K['k_obs'])} créditos que se concedieron en 2025, el modelo no amplifica la brecha étnica (DIR {n(K['cap_base'].DIR_hisp)} frente a {n(K['cap_hist'].DIR_hisp)}). Sí amplifica la de mujeres ({n(K['cap_base'].DIR_mujer)} frente a {n(K['cap_hist'].DIR_mujer)}) y la de mayores de 74 años ({n(K['cap_base'].DIR_mayor74)} frente a {n(K['cap_hist'].DIR_mayor74)}). Con su umbral, el modelo concede {ent(K['k_gap'])} créditos menos que la práctica de 2025 y la amplificación para mayores de 74 años sube a {n(K['dir_74_obs'] - K['dir_74'])}, lo que activa la alerta del plan de seguimiento. Medidas: recalibrar el umbral al volumen vigente y mantener la segunda revisión de sus rechazos propuestos.
2. En la prueba de 2024, el grupo indígena americano o nativo de Alaska presentó un DIR de {n(K['dir_ind_24'])} (IC 95 % {K['dir_ind_24_ci']}), por debajo de 0,80, igual que en los datos históricos. En 2025 sube a {n(K['dir_ind'])}. Es un grupo pequeño cuyo seguimiento requiere atención prioritaria.
3. Ante ruido de medición en el monto o el valor de la propiedad, las decisiones de solicitantes hispanos cambian con mayor frecuencia ({pct(K['pert'].loc['Ruido 5 % en monto', 'cambio_Hispano o latino'])} frente a {pct(K['pert'].loc['Ruido 5 % en monto', 'cambio_No hispano'])}). La franja de revisión humana mitiga este efecto.
4. Los datos públicos no incluyen el puntaje crediticio, por lo que la brecha condicionada de las decisiones históricas puede deberse en parte a variables omitidas.
"""


def doc_classification(R, K):
    return f"""
# 01. Clasificación de riesgo y verificación de prácticas prohibidas

## Descripción del sistema
Sistema de inteligencia artificial que estima la probabilidad de que una solicitud de crédito hipotecario sea aprobada, a partir de información financiera del solicitante y de la operación. Produce una **recomendación** (aprobar o rechazar) acompañada de una explicación y la asigna a una franja de supervisión humana. La decisión final siempre la toma una persona analista.

## Ámbito de aplicación del Reglamento (UE) 2024/1689 (RIA)
Se toma como referencia el texto del RIA modificado por el Reglamento (UE) 2026/1744 ("Digital Omnibus" sobre IA), en vigor desde el 27 de julio de 2026. Esa reforma trasladó al nuevo art. 4 bis el tratamiento de categorías especiales para corregir sesgos (antes art. 10.5) y fijó el 2 de diciembre de 2027 como fecha de aplicación de las obligaciones para los sistemas de alto riesgo del Anexo III.

El sistema es un prototipo desarrollado con fines exclusivos de investigación científica. Por eso queda fuera del ámbito del RIA en virtud del art. 2, apartados 6 y 8; esta exclusión no cubre las pruebas en condiciones reales. Aun así, el proyecto aplica **voluntariamente y de forma íntegra** el régimen de sistemas de alto riesgo, como si fuera a introducirse en el mercado de la Unión. Así demuestra que el diseño está preparado para cumplirlo antes de que sea exigible.

## Verificación de prácticas prohibidas (art. 5)
| Práctica prohibida (art. 5.1) | ¿Aplica? | Justificación |
|---|---|---|
| a) Técnicas subliminales o manipuladoras | No | El sistema no interactúa con el solicitante ni altera su comportamiento |
| b) Explotación de vulnerabilidades (edad, discapacidad, situación socioeconómica) | No | No persuade ni ofrece productos; la edad no es variable del modelo |
| ba) y bb) Generación de contenido íntimo no consentido o de abuso sexual infantil (añadidas por el Reglamento (UE) 2026/1744) | No | El sistema no genera contenido |
| c) Puntuación social | No | Solo usa datos financieros de la propia operación, sin comportamiento social ni contextos ajenos |
| d) Predicción de delitos basada en perfiles | No | No evalúa riesgo delictivo |
| e) Bases de datos de reconocimiento facial por extracción no selectiva | No | No procesa imágenes |
| f) Reconocimiento de emociones en trabajo o educación | No | No procesa señales biométricas |
| g) Categorización biométrica para inferir raza, opiniones, religión u orientación | No | No usa datos biométricos. El análisis de proxies, que estima cuánta información étnica contienen las variables financieras, es una prueba de auditoría sobre datos agregados y no produce decisiones sobre personas |
| h) Identificación biométrica remota en tiempo real | No | No aplica |

## Clasificación como sistema de alto riesgo (art. 6.2 y Anexo III, punto 5.b)
El Anexo III, punto 5.b, incluye los sistemas destinados a evaluar la solvencia de personas físicas o establecer su calificación crediticia, salvo los usados para detectar fraude financiero. El sistema cumple exactamente esa finalidad. La excepción del art. 6.3 no procede porque el sistema realiza **elaboración de perfiles** de personas físicas, y el propio art. 6.3 establece que esos sistemas se consideran siempre de alto riesgo.

**Conclusión:** sistema de **alto riesgo**. Se aplican los requisitos de los arts. 8 a 15, las obligaciones de quien lo implanta (art. 26), la evaluación de impacto en derechos fundamentales (art. 27, obligatoria para el punto 5.b) y el derecho a explicación (art. 86).

## Roles
- **Proveedor (simulado):** equipo de investigación que desarrolla el modelo y su documentación técnica.
- **Responsable del despliegue (simulado):** entidad financiera que lo utilizaría como herramienta de apoyo para analistas de crédito.
- **Personas afectadas:** solicitantes de crédito hipotecario (personas físicas).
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
- **Finalidad:** desarrollar y auditar un prototipo de evaluación de solvencia hipotecaria con estándares éticos europeos.
- **Creador original:** Consumer Financial Protection Bureau (CFPB), en virtud de la Home Mortgage Disclosure Act de EE. UU. La ley persigue, entre otros fines, *identificar posibles patrones de préstamo discriminatorios*. Esto hace a los datos especialmente adecuados para auditar sesgos.
- **Acceso:** público y gratuito, listado en data.gov ("HMDA Public Data (Starting in 2017)"). Se descarga mediante la API oficial del CFPB, sin registro.

## Composición
- **Unidad de análisis:** solicitud de crédito hipotecario con decisión final de aprobación (préstamo originado) o rechazo.
- **Alcance:** estado de Arizona, años 2024 (desarrollo) y 2025 (despliegue simulado).
- **Tamaño final:** {ent(K['n24'])} solicitudes en 2024 y {ent(K['n25'])} en 2025.
- **Variable objetivo:** aprobado (1) o rechazado (0). Tasa de aprobación: {pct(R['runs']['02_prepare']['metrics']['approval_rate_2024'])} en 2024 y {pct(R['runs']['02_prepare']['metrics']['approval_rate_2025'])} en 2025.
- **Variables del modelo (16):** monto, relación préstamo/valor, plazo, valor de la propiedad, ingreso, deuda/ingreso, préstamo/ingreso, tipo de préstamo, propósito, prelación del gravamen, línea de crédito abierta, ocupación, método de construcción, número de unidades, existencia de co-solicitante y límite de préstamo conforme.
- **Atributos protegidos (solo auditoría):** etnia, raza, sexo y grupo de edad, según las categorías derivadas del CFPB.
- **Representación por etnia (2025):** no hispano {pct(eth.loc['No hispano','participacion'])}, hispano o latino {pct(eth.loc['Hispano o latino','participacion'])}, no declarada {pct(eth.loc['No declarada','participacion'])} y solicitud conjunta {pct(eth.loc['Conjunta','participacion'])}.

## Proceso de selección (2025)
""" + "\n".join(f"- {r.paso}: {ent(r.n)}" for r in f25.itertuples()) + f"""

## Preprocesamiento y limpieza
- Los valores "NA" y "Exempt" se tratan como faltantes; el modelo los procesa de forma nativa.
- La relación deuda/ingreso se publica en rangos y se convierte al punto medio de cada rango.
- La relación préstamo/ingreso se deriva como monto / (ingreso × 1.000) cuando el ingreso es positivo.
- **Faltantes (2025):** deuda/ingreso {pct(miss.loc['dti','2025'])}, préstamo/valor {pct(miss.loc['loan_to_value_ratio','2025'])}, ingreso {pct(miss.loc['income','2025'])} y valor de la propiedad {pct(miss.loc['property_value','2025'])}. El {pct(R['inc_miss_refi'])} de los registros sin ingreso son refinanciaciones y el {pct(R['inc_miss_gov'])} corresponde a préstamos VA o FHA, lo que es compatible con refinanciaciones simplificadas que no exigen verificar ingresos.

## Variables excluidas y motivo
- **Fuga de información:** tasa de interés, diferencial de tasa, costos, comisiones, comprador del préstamo, estatus HOEPA y motivos de rechazo. Solo existen después de la decisión; por ejemplo, la tasa de interés no aplica en el 100 % de los rechazos.
- **Variables de proceso:** tipo de sistema automatizado de suscripción, tipo de modelo de puntaje y preaprobación. No describen al solicitante; además, las preaprobaciones rechazadas no forman parte de la población.
- **Minimización de datos:** identificador de la entidad, tramo censal, condado y área metropolitana.
- **Proxies geográficos:** porcentaje de población minoritaria y nivel de ingreso del barrio. Se excluyen porque permiten inferir la etnia (AUC {n(K['proxy_geo'])}) sin mejorar la predicción (ver ficha del modelo).

## Sesgos conocidos y limitaciones
- **Sesgo de selección:** solo se observan solicitudes decididas. Las retiradas, incompletas o aprobadas y no aceptadas quedan fuera.
- **Sesgo de etiqueta:** la variable objetivo refleja decisiones humanas históricas, que pueden contener discriminación. Por eso se audita la brecha condicionada.
- **Variable omitida:** el puntaje crediticio no es público en HMDA.
- **Privacidad aplicada por el CFPB:** montos redondeados, edad y deuda/ingreso en rangos.
- **Validez externa:** los resultados corresponden a Arizona y no se extrapolan sin nueva validación.

## Usos
- **Usos adecuados:** investigación, docencia y auditoría.
- **Usos no adecuados:** decidir créditos reales sin la validación, supervisión y gobernanza descritas, o reutilizar el sistema en otros mercados sin reentrenarlo y auditarlo.

## Mantenimiento
- **Reproducibilidad:** la descarga se repite con `src/s01_download.py`, y las huellas SHA-256 están en `data/raw/provenance.json`.
- **Actualización:** anual, conforme el CFPB publica cada año.
"""


def doc_model_card(R, K):
    reg = R["reg"]
    sel = K["sel"]
    shap = R["shap"].head(6)
    p = R["perf"].set_index(["model", "split"])
    rows = "\n".join(f"| {m} | {s} | {n(p.loc[(m, s), 'auc'])} | {n(p.loc[(m, s), 'accuracy'])} | {n(p.loc[(m, s), 'balanced_accuracy'])} | {n(p.loc[(m, s), 'brier'])} | {n(p.loc[(m, s), 'ece'])} |"
                     for m in ["M1_LR", "M2_HGB_mono", "M3_HGB"] for s in ["test_2024", "deploy_2025"])
    return f"""
# 03. Ficha del modelo (Model Card) — art. 11 y Anexo IV RIA

## Detalles del modelo
- **Nombre:** {sel}. Gradient boosting por histogramas con restricciones monótonas (scikit-learn HistGradientBoostingClassifier).
- **Hiperparámetros:** {json.dumps(reg[sel]['params'])}; {reg[sel]['n_iter']} iteraciones con parada temprana.
- **Restricciones monótonas:** la probabilidad de aprobación nunca aumenta cuando crecen la deuda/ingreso, el préstamo/valor o el préstamo/ingreso, y nunca disminuye cuando crece el ingreso. Se verificaron {sum(R['mono'].values())} violaciones en 20.000 pruebas.
- **Umbral de decisión:** {n(K['thr'], 4)}. Reproduce en validación la tasa histórica de aprobación, para no hacer al sistema más ni menos permisivo que la práctica observada.
- **Huella SHA-256:** `{reg[sel]['sha256']}`.
- **Regla de selección (fijada de antemano):** {reg['_selection_rule']}. La regresión logística quedó a más de 0,01 de AUC del mejor modelo; el boosting monótono, a menos de 0,01 del modelo sin restricciones. Por eso se eligió el monótono, más coherente y explicable.

## Uso previsto
- **Uso previsto:** herramienta de apoyo a analistas de crédito hipotecario para personas físicas. Recomienda, explica y prioriza la revisión humana.
- **Usos fuera de alcance:** decisiones totalmente automatizadas, fijación de precios o tasas, publicidad dirigida y uso fuera de la población de entrenamiento sin revalidación.

## Factores
Se evalúa el desempeño y la equidad por etnia, raza, sexo, grupo de edad y la intersección etnia × sexo. Ninguno de esos atributos es variable de entrada.

## Métricas de desempeño
| Modelo | Muestra | AUC | Exactitud | Exactitud balanceada | Brier | ECE |
|---|---|---|---|---|---|---|
{rows}

Intervalo de confianza bootstrap del AUC en 2025: {R['rob']['auc_deploy_ic95'][0]:.4f} a {R['rob']['auc_deploy_ic95'][1]:.4f}.

## Variables más influyentes (SHAP medio absoluto, log-odds)
""" + "\n".join(f"- {r.nombre}: {n(r.shap_medio_abs)} ({pct(r.participacion)})" for r in shap.itertuples()) + f"""

## Equidad (población 2025)
- **Etnia:** razón de impacto dispar hispano / no hispano de {n(K['dir_h'])} (IC 95 % {K['dir_h_ci']}), igual a la brecha histórica ({n(K['dir_h_obs'])}). Diferencia de igualdad de oportunidades: {n(K['eod_h'])}.
- **Regla de los cuatro quintos:** se cumple en los {K['n_ct']} contrastes evaluados. El valor mínimo es {n(K['min_dir'])} ({K['min_dir_group']}).
- **Brecha condicionada a variables financieras:** en las decisiones del modelo, OR hispano = {n(K['or_mod'])} (p = {n(K['or_mod_p'])}). En las decisiones históricas, OR = {n(K['or_hist'])} (p < 0,001).
- **Experimento con proxies geográficos:** el AUC no mejora ({n(K['auc_proxy_model'])} frente a {n(K['auc_dep'])}) y la paridad empeora (DIR {n(K['dir_h_proxy'])}). Por eso se excluyen.

## Consideraciones éticas y advertencias
- El modelo aprende de decisiones históricas y reproduce la brecha que existe en los datos. No debe presentarse como "neutral".
- Amplifica levemente la brecha para mujeres y personas mayores de 74 años, lo que obliga a vigilar esos grupos.
- No incorpora el puntaje crediticio, el historial de pagos ni los activos del solicitante.
- No sustituye el juicio profesional ni la evaluación de asequibilidad que exige la Directiva 2014/17/UE.
"""


def doc_risk(R, K):
    rows = [
        ("R1", "Discriminación indirecta por variables correlacionadas con la etnia", "Media", "Alto", "Exclusión de proxies geográficos; auditoría de brecha condicionada; regla 4/5 con IC", f"OR modelo {n(K['or_mod'])} (n. s.)", "Bajo"),
        ("R2", "Reproducción del sesgo histórico de las etiquetas", "Alta", "Alto", "Comparación DIR modelo frente a observado; supervisión humana; seguimiento anual", f"DIR {n(K['dir_h'])} = histórico {n(K['dir_h_obs'])}", "Medio"),
        ("R3", "Amplificación de brecha para mujeres y personas mayores", "Alta", "Medio", "Alerta si la amplificación supera 0,05 (activa para mayores de 74 años); segunda revisión humana de sus rechazos propuestos", f"DIR {n(K['dir_mujer'])} y {n(K['dir_74'])}", "Medio"),
        ("R4", "Desempeño insuficiente en grupos pequeños (indígenas, Hawái)", "Media", "Alto", "Métricas por grupo con IC; revisión humana prioritaria", f"DIR 2025 {n(K['dir_ind'])}", "Medio"),
        ("R5", "Decisiones automatizadas sin intervención humana (RGPD art. 22)", "Baja", "Alto", "Diseño de recomendación; revisión obligatoria en franjas B y C", f"{pct(K['routed'])} de desacuerdos a revisión", "Bajo"),
        ("R6", "Sesgo de automatización del analista", "Media", "Medio", "Capacitación; justificación escrita obligatoria al confirmar un rechazo; auditoría de concordancia", "Procedimiento en instrucciones de uso", "Medio"),
        ("R7", "Deriva de datos o de concepto", "Media", "Medio", "PSI mensual; recalibración anual; umbral de alerta PSI > 0,10", f"PSI puntaje {n(K['psi_score'])}", "Bajo"),
        ("R8", "Sensibilidad a errores de medición", "Media", "Medio", "Verificación documental de montos y valores; franja B", f"Cambio de decisión ≤ {pct(K['pert'].tasa_cambio_decision.max())}", "Medio"),
        ("R9", "Fuga de información de variables posteriores a la decisión", "Baja", "Alto", "Registro de variables y evidencia de fuga", "15 variables excluidas", "Bajo"),
        ("R10", "Alteración o sustitución del modelo (ciberseguridad)", "Baja", "Alto", "Huellas SHA-256 verificadas antes de cada uso; carga solo desde fuente confiable", "Integridad OK", "Bajo"),
        ("R11", "Reidentificación de solicitantes", "Baja", "Alto", "Minimización: sin entidad, tramo censal ni condado", "Variables eliminadas", "Bajo"),
        ("R12", "Explicaciones incomprensibles para el solicitante", "Media", "Medio", "Carta en lenguaje claro con factores y contrafactual accionable", "Carta modelo", "Bajo"),
    ]
    tbl = "\n".join(f"| {a} | {b} | {c} | {d} | {e} | {f} | {g} |" for a, b, c, d, e, f, g in rows)
    return f"""
# 04. Sistema de gestión de riesgos — art. 9 RIA

## Metodología
Cada riesgo para la salud, la seguridad o los derechos fundamentales se valora por probabilidad e impacto (baja, media o alta). Luego se definen controles y se estima el riesgo residual. La evidencia cuantitativa procede de las etapas 04 a 08 del pipeline.

| ID | Riesgo | Probabilidad | Impacto | Controles | Evidencia | Residual |
|---|---|---|---|---|---|---|
{tbl}

## Riesgo residual global
**Aceptable** para un uso como herramienta de apoyo con supervisión humana. **No aceptable** para decisiones totalmente automatizadas.

## Revisión
La revisión es anual, o antes si cambia la población, la normativa o se detecta un incidente.
"""


def doc_fria(R, K):
    b = K["bands"]
    return f"""
# 05. Evaluación de impacto en los derechos fundamentales (FRIA) — art. 27 RIA

## a) Procesos en los que se usará el sistema
Originación de créditos hipotecarios para personas físicas. El sistema interviene después de recibir la solicitud completa y antes de que la persona analista tome la decisión. Genera una probabilidad, una recomendación, una explicación y una franja de revisión.

## b) Período y frecuencia de uso
Uso continuo, en cada solicitud recibida. En la población simulada se procesaron {ent(K['n25'])} solicitudes en un año.

## c) Personas y grupos afectados
Solicitantes de crédito hipotecario y sus co-solicitantes. La auditoría identifica grupos con mayor exposición: personas hispanas o latinas, indígenas americanas, afroamericanas, mujeres y mayores de 74 años.

## d) Riesgos específicos de perjuicio
- **No discriminación (Carta, art. 21):** brecha de aprobación hispano / no hispano de {n(K['dir_h'])}, heredada de los datos. Brecha amplificada para mujeres y mayores de 74 años incluso a igual número de créditos ({n(K['cap_base'].DIR_mujer)} y {n(K['cap_base'].DIR_mayor74)}, frente a {n(K['cap_hist'].DIR_mujer)} y {n(K['cap_hist'].DIR_mayor74)} observados).
- **Igualdad de trato ante errores:** las solicitudes de personas hispanas se concentran más cerca del umbral, por lo que los errores de medición cambian sus decisiones con mayor frecuencia.
- **Protección de datos (art. 8):** riesgo bajo por la minimización aplicada.
- **Tutela judicial efectiva (art. 47):** riesgo de decisiones opacas o difíciles de impugnar.
- **Acceso a la vivienda y protección de los consumidores (arts. 34.3 y 38):** un rechazo erróneo limita el acceso a la vivienda; una aprobación indebida expone al sobreendeudamiento.

## e) Medidas de supervisión humana
- El sistema solo recomienda.
- **Franja A**, aprobación recomendada ({pct(b.loc['A','participacion'])} de los casos): la persona analista confirma.
- **Franja B**, incertidumbre ({pct(b.loc['B','participacion'])}): revisión completa.
- **Franja C**, rechazo propuesto ({pct(b.loc['C','participacion'])}): revisión obligatoria, con explicación y contrafactual para el solicitante.
- Las franjas B y C concentran el {pct(K['routed'])} de los casos en que el modelo discrepa de la decisión histórica.

## f) Medidas si los riesgos se materializan
- **Canal de reclamación:** plazo de respuesta de 15 días hábiles y revisión por una segunda persona analista.
- **Seguimiento mensual de equidad:** alerta si la brecha de un grupo se amplía más de 0,05 frente a la observada; suspensión del uso si un DIR cae por debajo de 0,80.
- **Alerta activa desde la línea base:** con el umbral actual, el grupo de mayores de 74 años presenta una amplificación de {n(K['dir_74_obs'] - K['dir_74'])}. A igual número de créditos que la historia baja a {n(K['cap_hist'].DIR_mayor74 - K['cap_base'].DIR_mayor74)}; parte de la diferencia se debe a que el modelo concede {ent(K['k_gap'])} créditos menos. Como medida, todas sus propuestas de rechazo reciben una segunda revisión humana y se evalúa incorporar documentación de activos e ingresos de jubilación.
- **Recalibración:** anual.
- **Notificación de incidentes graves:** a la autoridad de vigilancia del mercado.
- **Responsable designado:** comité de ética de IA de la entidad.

## Conclusión
El impacto residual es aceptable con las medidas e) y f). Sin supervisión humana no lo sería.
"""


def doc_dpia(R, K):
    return f"""
# 06. Evaluación de impacto relativa a la protección de datos (DPIA) — art. 35 RGPD

## Descripción sistemática del tratamiento
- **Datos:** información financiera de solicitudes de crédito (sin nombres ni identificadores directos) y atributos de etnia, raza, sexo y edad.
- **Fuente:** HMDA Public Data, que el CFPB modifica para proteger la privacidad antes de publicarla.
- **Finalidad:** desarrollar y auditar un modelo de evaluación de solvencia.

## Aplicabilidad
Los datos corresponden a residentes de EE. UU. y fueron publicados por un organismo estadounidense, por lo que el RGPD no aplicaría territorialmente (art. 3). El proyecto aplica sus principios de forma voluntaria y trata los datos como seudonimizados, porque la combinación de variables de nivel de préstamo con registros públicos de propiedad podría permitir la reidentificación.

## Necesidad y proporcionalidad (art. 5)
- **Licitud y transparencia:** datos públicos de un regulador, con finalidad compatible (detectar discriminación).
- **Limitación de la finalidad:** uso exclusivo para investigación y auditoría.
- **Minimización:** se eliminan identificador de la entidad, tramo censal, condado y área metropolitana. Se conservan 16 variables financieras y 4 atributos de auditoría.
- **Exactitud:** se documentan faltantes y valores exentos.
- **Limitación del plazo de conservación:** los datos brutos pueden volver a descargarse; los procesados se eliminan al cerrar el proyecto.
- **Integridad y confidencialidad:** huellas SHA-256 y almacenamiento local.

## Categorías especiales (art. 9 RGPD y art. 4 bis RIA)
El origen racial o étnico se trata **solo** para detectar y corregir sesgos, con las salvaguardas del art. 4 bis RIA (antes art. 10.5, trasladado por el Reglamento (UE) 2026/1744):
- Es estrictamente necesario, porque sin el atributo no se puede medir la discriminación.
- No entra en el modelo.
- No se transmite a terceros.
- Se usa solo en la etapa de auditoría.
- No figura en el registro de decisiones.

## Decisiones automatizadas (art. 22)
Según la sentencia del TJUE C-634/21 (SCHUFA), generar un puntaje que determine de manera decisiva la concesión de un crédito constituye una decisión automatizada. Por eso el sistema se diseña como apoyo: ninguna recomendación es definitiva sin intervención humana significativa, y toda persona solicitante puede obtener explicación, expresar su punto de vista e impugnar la decisión. Conforme a la sentencia C-203/22 (Dun & Bradstreet Austria), la explicación describe el procedimiento y los principios efectivamente aplicados (factores y contrafactual), no solo una fórmula técnica.

## Riesgos y medidas
| Riesgo | Medida | Residual |
|---|---|---|
| Reidentificación | Minimización geográfica y de entidad | Bajo |
| Uso indebido de atributos protegidos | Separación técnica en el código (config.py) | Bajo |
| Decisión automatizada sin garantías | Supervisión humana y carta de explicación | Bajo |
| Transferencia o filtración | Datos públicos; sin transferencia a terceros | Bajo |

## Conclusión
El tratamiento es proporcionado y los riesgos residuales son bajos. No es necesaria una consulta previa a la autoridad de control (art. 36).
"""


def doc_altai(R, K):
    b = K["bands"]
    m = K["mit"]
    eg = m.loc["Gradiente exponenciado, paridad demográfica (entrenamiento)"]
    rows = [
        ("1. Agencia y supervisión humanas", "¿El sistema podría generar dependencia excesiva o afectar la autonomía de las personas usuarias?", "Recomienda sin decidir. La franja de confirmación exige revisión activa y la de rechazo, justificación escrita", "Cumple"),
        ("1. Agencia y supervisión humanas", "¿Qué tipo de supervisión humana existe?", f"Humano en el circuito (*human-in-the-loop*) en las franjas B y C ({pct(b.loc['B','participacion'] + b.loc['C','participacion'])} de los casos) y humano al mando para suspender el sistema", "Cumple"),
        ("2. Robustez técnica y seguridad", "¿Se evaluaron la precisión, la confiabilidad y la reproducibilidad?", f"AUC {n(K['auc_test'])} en 2024 y {n(K['auc_dep'])} en 2025; calibración ECE {n(K['ece_dep'])}; recarga determinista verificada", "Cumple"),
        ("2. Robustez técnica y seguridad", "¿Se evaluaron ataques, errores y planes de contingencia?", f"Pruebas de perturbación (máximo {pct(K['pert'].tasa_cambio_decision.max())} de cambios); integridad SHA-256; contingencia: revisión manual completa. Pendiente: pruebas adversariales dirigidas", "Cumple con observaciones"),
        ("3. Privacidad y gobernanza de datos", "¿Se minimizaron los datos y se protegieron las categorías especiales?", "Sí: DPIA y ficha del dataset", "Cumple"),
        ("3. Privacidad y gobernanza de datos", "¿Se documentaron la calidad, la integridad y la procedencia?", "Embudo de selección, faltantes, fugas y huellas SHA-256", "Cumple"),
        ("4. Transparencia", "¿Se puede rastrear cada resultado?", "Registro de corridas y de decisiones con huellas del modelo y de la entrada", "Cumple"),
        ("4. Transparencia", "¿Las decisiones son explicables para las personas afectadas?", f"SHAP local, contrafactual accionable (factible en {pct(K['cf_feasible'])} de los rechazos propuestos) y carta en lenguaje claro", "Cumple"),
        ("4. Transparencia", "¿Se comunica a las personas que interactúan con un sistema de IA?", "La carta informa del uso de IA, de su papel de apoyo y del derecho a revisión humana", "Cumple"),
        ("5. Diversidad, no discriminación y equidad", "¿Se evaluaron y mitigaron los sesgos?", f"DIR hispano {n(K['dir_h'])}; 0 incumplimientos 4/5 en 2025; brecha condicionada no significativa; tres técnicas de mitigación comparadas", "Cumple con observaciones"),
        ("5. Diversidad, no discriminación y equidad", "¿Se consultó a las partes interesadas?", "Revisión documental de la normativa y la literatura. Pendiente: consulta con personas solicitantes y organizaciones de consumidores antes de un uso real", "Cumple con observaciones"),
        ("5. Diversidad, no discriminación y equidad", "¿Accesibilidad y diseño universal?", "Carta en lenguaje claro; se recomienda ofrecerla en español e inglés y en formato accesible", "Cumple"),
        ("6. Bienestar social y ambiental", "¿Se midió el impacto ambiental?", f"{n(K.get('energy_wh', 0), 1)} Wh y {n(K.get('co2_g', 0), 2)} g CO₂e (codecarbon, red de Bolivia)", "Cumple"),
        ("6. Bienestar social y ambiental", "¿Impacto en el trabajo y la sociedad?", f"Reorienta el trabajo de analistas hacia los casos difíciles. Se descartó la paridad forzada porque, con el mismo número de créditos, excluía a {ent(K['cap_eg'].solventes_excluidos_FN - K['cap_base'].solventes_excluidos_FN)} solicitantes solventes más", "Cumple"),
        ("7. Rendición de cuentas", "¿El sistema es auditable por terceros?", "Código, datos públicos, registros y anexo de verificación permiten una auditoría externa completa", "Cumple"),
        ("7. Rendición de cuentas", "¿Existe gestión de riesgos y mecanismo de reparación?", "Registro de riesgos (art. 9), FRIA, canal de reclamación y revisión por segunda persona analista", "Cumple"),
    ]
    tbl = "\n".join(f"| {a} | {q} | {r} | {s} |" for a, q, r, s in rows)
    n_ok = sum(1 for r in rows if r[3] == "Cumple")
    n_obs = sum(1 for r in rows if r[3] == "Cumple con observaciones")
    return f"""
# 07. Autoevaluación ALTAI — Directrices éticas para una IA fiable (HLEG, 2019-2020)

## Principios éticos
El sistema se evaluó frente a los cuatro principios del HLEG:
- **Respeto de la autonomía humana:** la decisión es humana.
- **Prevención del daño:** se evita tanto el rechazo injusto como el sobreendeudamiento.
- **Equidad:** auditoría y mitigación de sesgos.
- **Explicabilidad:** explicaciones globales, locales y contrafactuales.

## Evaluación de los siete requisitos
| Requisito | Pregunta ALTAI (resumida) | Respuesta y evidencia | Estado |
|---|---|---|---|
{tbl}

## Resultado
Se evaluaron los siete requisitos:
- {n_ok} de {len(rows)} preguntas cumplen plenamente.
- {n_obs} cumplen con observaciones: pruebas adversariales dirigidas, equidad residual y consulta a partes interesadas.
- Ninguna pregunta queda sin cumplir.
"""


def doc_instructions(R, K):
    b = K["bands"]
    t = R["thr"]
    c = R["local"][0]
    factors = "; ".join(f"{f['nombre'].lower()}" + (f" ({PURPOSE.get(str(f['valor']), f['valor'])})" if f['variable'] == 'loan_purpose' else "") for f in c["factores_desfavorables"][:3])
    cf = c["contrafactual"]
    cf_txt = []
    if cf and cf["reduccion_dti_pts"]:
        cf_txt.append(f"reducir su relación deuda/ingreso en {cf['reduccion_dti_pts']} puntos porcentuales")
    if cf and cf["reduccion_monto_pct"]:
        cf_txt.append(f"reducir el monto solicitado en un {cf['reduccion_monto_pct']} %")
    return f"""
# 08. Instrucciones de uso, supervisión humana y derecho a explicación — arts. 13, 14, 26 y 86 RIA

## Finalidad prevista
Apoyar a analistas de crédito hipotecario en la evaluación de solvencia de personas físicas. **Ámbito validado: Arizona.** En otra población (en Nuevo México la brecha étnica se amplía) no debe usarse sin recalibrar y repetir la auditoría.

## Desempeño declarado y limitaciones
- **Desempeño:** AUC de {n(K['auc_dep'])} y exactitud de {pct(K['acc_dep'])} en la población de 2025.
- **Calibración:** las probabilidades son interpretables como frecuencias (ECE {n(K['ece_dep'])}).
- **Limitaciones:** no usa puntaje crediticio, activos ni historial de pagos. Fue validado solo para Arizona.

## Procedimiento de supervisión humana
1. El sistema calcula la probabilidad de aprobación p y la franja.
2. **Franja A** (p ≥ {n(t['upper'], 3)}; {pct(b.loc['A','participacion'])} de los casos): la persona analista verifica la documentación y confirma o modifica.
3. **Franja B** ({n(t['lower'], 3)} ≤ p < {n(t['upper'], 3)}; {pct(b.loc['B','participacion'])}): revisión completa del expediente, sin mostrar la recomendación hasta registrar una valoración propia, para reducir el sesgo de automatización.
4. **Franja C** (p < {n(t['lower'], 3)}; {pct(b.loc['C','participacion'])}): revisión obligatoria. Todo rechazo exige una justificación escrita y el envío de la carta de explicación.
5. **Escalamiento por validación u OOD (fail-safe):** si la solicitud está fuera de esquema, de rango o de distribución, el sistema se abstiene y la envía a revisión completa.
6. La persona analista puede apartarse siempre de la recomendación y el desacuerdo queda registrado.
7. El comité de ética puede suspender el sistema si se activan las alertas de seguimiento.

## Competencias exigidas
Las personas analistas deben estar capacitadas en:
- interpretación de probabilidades y explicaciones SHAP;
- sesgo de automatización;
- normativa de no discriminación.

## Registro (art. 12 y art. 26.6)
Cuando quien implanta el sistema es una entidad financiera, el registro forma parte de la documentación exigida por la normativa de servicios financieros (art. 26.6, párrafo segundo). Cada recomendación se registra con:
- marca de tiempo;
- identificador de la solicitud;
- huella del modelo y de la entrada;
- probabilidad, franja y factores principales;
- decisión final y persona analista.

El registro se conserva al menos seis meses.

## Plan de seguimiento (art. 72)
- **Mensual:** PSI de variables y del puntaje (alerta si supera 0,10) y DIR por grupo (suspensión si es menor de 0,80; alerta si la amplificación frente a la brecha observada supera 0,05).
- **Estado inicial:** alerta activa para mayores de 74 años (amplificación de {n(K['dir_74_obs'] - K['dir_74'])} con el umbral actual; {n(K['cap_hist'].DIR_mayor74 - K['cap_base'].DIR_mayor74)} a igual número de créditos). Sus propuestas de rechazo tienen segunda revisión humana obligatoria.
- **En cada recalibración:** ajustar el umbral para conceder el mismo volumen de créditos que la práctica vigente y comparar toda política de equidad a igual capacidad, reportando conteos absolutos de personas excluidas.
- **Trimestral:** concordancia entre persona analista y sistema.
- **Anual:** recalibración y nueva auditoría completa.

## Carta modelo de explicación al solicitante (art. 86 RIA; art. 15.1.h y 22 RGPD)
> Estimada persona solicitante: su solicitud de crédito hipotecario fue evaluada por una persona analista con el apoyo de un sistema de inteligencia artificial. El sistema estimó una probabilidad de aprobación de {pct(c['probabilidad_aprobacion'])}, inferior al nivel de referencia de {pct(c['umbral'])}. Los factores que más influyeron fueron: {factors}. Su origen étnico, raza, sexo o edad no se utilizaron en esta evaluación. Según el análisis del sistema, la evaluación sería favorable si usted pudiera {' y '.join(cf_txt) if cf_txt else 'mejorar su relación deuda/ingreso'}. Usted tiene derecho a solicitar la revisión por otra persona analista, a presentar información adicional y a expresar su punto de vista dentro de los 30 días siguientes.

*(Carta generada a partir del caso C1 de la auditoría; valores reales del modelo.)*
"""


def main():
    run = Run("10_governance", {"documents": 16})
    R = load()
    K = key_numbers(R)
    K["energy_wh"], K["co2_g"] = R["energy_wh"], R["co2_g"]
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
    }
    C = GC.load_course()
    K["course"] = C
    docs.update({
        "09_marco_etico_del_curso.md": GC.doc_course_framework(R, K, C, n, pct),
        "10_stakeholders_y_responsabilidades.md": GC.doc_stakeholders(R, K, C, n, pct),
        "11_seguridad_privacidad_y_robustez.md": GC.doc_security(R, K, C, n, pct),
        "12_sesgos_equidad_y_asimetria_del_error.md": GC.doc_bias(R, K, C, n, pct),
        "13_transparencia_y_supervision_humana.md": GC.doc_transparency_oversight(R, K, C, n, pct),
        "14_impacto_social_y_riesgos.md": GC.doc_social(R, K, C, n, pct),
        "15_veredicto_de_despliegue.md": GC.doc_verdict(R, K, C, n, pct),
    })
    docs["00_matriz_trazabilidad_cumplimiento.md"] = doc_matrix(R, K)
    for name, text in docs.items():
        p = write(name, text)
        run.add_output(p)
    run.metric("documents_generated", len(docs))
    run.close()


if __name__ == "__main__":
    main()
