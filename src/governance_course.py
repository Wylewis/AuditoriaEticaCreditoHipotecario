"""Documentos de gobernanza alineados con el marco ético del curso "Aspectos
Éticos y Sociales de la Inteligencia Artificial" (capítulos 1 a 8 y rúbrica del
proyecto final). Todas las cifras provienen de results/tables.

El objeto auditado es un modelo que reproduce la DECISIÓN HISTÓRICA de
aprobación. "Rechazo discordante" = la práctica aprobó y el modelo rechazaría;
"aprobación discordante" = la práctica rechazó y el modelo aprobaría. Sin datos
de pago no se sabe si una discordancia es un error o una corrección.
"""
from __future__ import annotations

import json

import pandas as pd

from config import TABLES


def load_course():
    C = json.loads((TABLES / "course_audit_summary.json").read_text())
    C["fm"] = pd.read_csv(TABLES / "fairness_metric_matrix.csv")
    C["wg"] = pd.read_csv(TABLES / "worst_group_performance.csv")
    C["sweep"] = pd.read_csv(TABLES / "threshold_sweep.csv")
    C["em"] = pd.read_csv(TABLES / "error_matrix_by_group.csv")
    return C


def _ent(x):
    return f"{int(round(x)):,}".replace(",", ".").replace("-", "−")


def _ci(n, lo, hi, d=3):
    return f"{n(lo, d)} a {n(hi, d)}"


def doc_course_framework(R, K, C, n, pct):
    p = R["perf"].set_index(["model", "split"])
    principles = [
        ("Beneficencia", "Consistencia y trazabilidad de la evaluación", "No hay evidencia de beneficio para solicitantes: el sistema no observa el pago",
         "Con la no maleficencia: reproducir con más consistencia una práctica sesgada puede escalar el daño", "No desplegar; usar como herramienta de auditoría"),
        ("No maleficencia", "Evitar exclusión injusta y endeudamiento excesivo",
         f"El sistema no puede distinguir ninguno de los dos; a igual capacidad discrepa de la práctica en {_ent(K['cap_base'].rechazos_discordantes)} aprobaciones",
         "Con la utilidad técnica (AUC alto)", "Prioridad a la validez de constructo sobre el desempeño"),
        ("Autonomía", "El solicitante puede pedir revisión, aportar información y apelar", "Carta y canal diseñados, no probados", "Con la eficiencia", "Ninguna decisión adversa sería automática"),
        ("Justicia", "No escalar la desigualdad histórica", f"OR histórico {n(K['or_hist'])}; el modelo hereda la brecha bruta (DIR {n(K['dir_h'])})",
         "Con la precisión: la desigualdad está también en variables legítimas", "Documentar y derivar medidas sociales fuera del modelo"),
        ("Equidad", "Paridad de selección a igual capacidad, por grupo, interseccional y en el peor subgrupo",
         f"DIR mínimo {n(K['min_dir'])}; peor AUC {n(C['worst_group']['auc'])}", "Teorema de imposibilidad",
         "Métrica principal: DIR a igual capacidad, que no depende de etiquetas sesgadas; 0,80 como alerta heurística"),
        ("Transparencia", "Fichas, registros, código y pruebas públicas", "Anexo de verificación, CI y registro de cambios", "Con la seguridad (extracción del modelo)",
         "Transparencia sobre el procedimiento; acceso al sistema autenticado y con límite de consultas"),
        ("Seguridad", "Validación de entradas, OOD, integridad, modelo de amenazas",
         f"AUROC OOD extremos {n(C['ood']['auroc_extreme'])}; un sustituto replica el {pct(C['extraction']['solo_recomendacion']['concordancia_recomendacion'])} de las recomendaciones solo con la decisión",
         "Con la transparencia", "Escalamiento humano ante dudas; límite de consultas (ocultar la probabilidad no basta)"),
        ("Privacidad", "Minimización y datos sensibles solo para auditar", "Registros individuales retirados del repositorio público e historial purgado",
         "Con la equidad (hacen falta datos sensibles para auditar)", "Excepción del art. 4 bis RIA con salvaguardas reales"),
        ("Responsabilidad", "Responsabilidades asignadas a 9 actores", "Matriz de responsabilidad; doble función autor-auditor declarada", "—",
         "Verificación independiente posible con código y registros"),
        ("Supervisión humana", "HITL en franjas B, C y casos OOD",
         f"Revisión completa del {pct(K['review_share'])}; ≈ {n(K['hours_1000'], 0)} h por 1.000 solicitudes (supuestos)", "Con la eficiencia",
         "No validado: se exige estudio con analistas antes de cualquier piloto"),
    ]
    tbl = "\n".join(f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in principles)
    return f"""
# 09. Marco ético del curso aplicado al sistema

Este documento aplica el marco del curso *Aspectos Éticos y Sociales de la Inteligencia Artificial* a un modelo que **reproduce decisiones históricas de aprobación hipotecaria**.

## 1. Moral, ética y legalidad
- **Legalidad:** es el piso (Reglamento de IA, RGPD, Directiva 2014/17/UE, Carta de Derechos Fundamentales). Aquí revela algo decisivo: la Directiva exige evaluar la **solvencia**, y este sistema no la mide.
- **Ética:** se cuestiona qué se optimiza. El modelo optimiza el parecido con la práctica pasada, no el bienestar del solicitante ni la capacidad de pago.
- **Moral:** valores sociales sobre el acceso a la vivienda, que la auditoría explicita.

## 2. ¿Todo lo que técnicamente podemos hacer, deberíamos hacerlo?
- **Técnicamente:** se puede automatizar la decisión con un AUC de {n(K['auc_dep'])} para reproducir decisiones.
- **Éticamente:** no se debe. Ese AUC mide imitación, no mérito crediticio. Además, el {pct(C['asymmetry']['fnr_hisp'])} de las solicitudes hispanas aprobadas por la práctica serían rechazadas por el modelo, frente al {pct(C['asymmetry']['fnr_nohisp'])} de las no hispanas.
- **Conclusión:** *técnicamente correcto ≠ éticamente aceptable*. El sistema **no se despliega**.

## 3. Paradigma sociotécnico
- **Valores:** se eligió no ser más ni menos permisivo que la práctica histórica, porque sin datos de pago no hay base para otra elección.
- **Estructura social:** la desigualdad de ingreso, ahorro y deuda aparece en las variables financieras.
- **Tecnología:** modelo monótono, caja negra restringida, comparado con un GAM interpretable.

## 4. Ecosistema de la IA responsable
| Esfera | Pregunta | Herramienta del curso | Evidencia |
|---|---|---|---|
| Principios éticos | ¿Por qué? | Evaluación de impacto ético (UNESCO) | Documentos 05, 09 y 14 |
| Gobernanza y ley | ¿Qué? | Reglamento de IA | Matriz 00, documentos 01 a 08 |
| Ingeniería y riesgo | ¿Cómo? | NIST AI RMF | Pipeline, pruebas automáticas e integración continua |

## 5. Marco de decisión basado en el riesgo
El curso ubica el *scoring* crediticio en **riesgo alto**, con equidad e interpretabilidad como principios privilegiados y auditorías regulares y métricas de paridad como mitigación.
- **Equidad:** paridad a igual capacidad con IC; sensibilidad con efectos fijos.
- **Interpretabilidad:** comparación con un GAM intrínsecamente interpretable. El modelo elegido no lo es.
- **Riesgo inaceptable:** ninguna práctica prohibida aplica. El sistema no es desplegable por validez de constructo.

## 6. Los diez principios como equilibrio dinámico
| Principio | Aplicación | Evidencia | Tensión | Decisión tomada |
|---|---|---|---|---|
{tbl}

## 7. Recomendación de la UNESCO (2021): cuatro pilares
| Pilar | Evaluación |
|---|---|
| Derechos humanos y dignidad | No se automatiza una decisión que el sistema no puede fundamentar en la capacidad de pago |
| Sociedades pacíficas y justas | El riesgo principal es escalar decisiones históricas desiguales con apariencia técnica |
| Diversidad e inclusión | Auditoría por etnia, raza, sexo, edad e intersecciones; amplificación detectada en mujeres y mayores |
| Sostenibilidad ambiental | {n(K['energy_wh'], 1)} Wh ({n(K['co2_g'], 1)} g CO₂e) |

## 8. NIST AI RMF
| Función | Qué se hizo |
|---|---|
| Gobernar (Govern) | Roles (documento 10), regla de selección documentada, veredicto de no despliegue, registro de cambios tras la revisión |
| Mapear (Map) | Contexto, stakeholders, procedencia, **validez de constructo de la etiqueta**, proxies |
| Medir (Measure) | Desempeño, validación agrupada, equidad con IC, efectos fijos, E-value, calibración por grupo, deriva, OOD, membresía, extracción, XAI |
| Gestionar (Manage) | Prohibición de uso real; condiciones para un piloto futuro; eliminación de datos |

## 9. Dilemas (trade-offs) documentados
- **Precisión frente a interpretabilidad:**
  - AUC 2025: regresión logística {n(p.loc[('M1_LR','deploy_2025'),'auc'])}, GAM {n(K['auc_gam_dep'])}, boosting monótono {n(K['auc_dep'])} y sin restricciones {n(p.loc[('M3_HGB','deploy_2025'),'auc'])}.
  - Con el mismo número de aprobaciones ({_ent(K['k_obs'])}), el GAM discrepa de la práctica en {_ent(K['cap_gam'].rechazos_discordantes - K['cap_base'].rechazos_discordantes)} rechazos más que el modelo monótono. Como la referencia es la decisión histórica, eso significa *menor parecido* con la práctica, no más personas perjudicadas.
  - Para cualquier uso con una etiqueta real de desempeño debe preferirse el modelo interpretable, salvo que la caja negra demuestre una ventaja sustantiva en esa etiqueta.
- **Utilidad frente a privacidad:** las variables geográficas permiten inferir la etnia (AUC {n(K['proxy_geo'])}) sin mejorar la predicción, así que se excluyen.
- **Automatización frente a autonomía:** revisar el {pct(K['review_share'])} de los casos es costoso; el análisis de capacidad muestra alternativas.
- **Equidad frente a equidad:** el teorema de imposibilidad obliga a elegir una métrica (documento 12).
"""


def doc_stakeholders(R, K, C, n, pct):
    return f"""
# 10. Stakeholders, responsabilidad, rendición de cuentas y responsabilidad legal

## 1. Mapa de partes interesadas
| Parte interesada | Interés | Impacto que recibe | Influencia | Cómo se considera |
|---|---|---|---|---|
| Solicitantes de crédito | Acceso justo a la vivienda y trato digno | Muy alto | Baja | No despliegue; explicación y apelación en el diseño |
| Grupos protegidos (hispanos, indígenas, afroamericanos, mujeres, mayores) | No ser discriminados | Alto | Baja | Auditoría por grupo, interseccional y del peor subgrupo |
| Co-solicitantes | Evaluación conjunta correcta | Medio | Baja | Variable de co-solicitante sin atributos protegidos |
| Personas analistas de crédito | Herramienta útil sin perder criterio | Alto | Media | Diseño HITL; estudio de capacidad y de sesgo de automatización exigido |
| Entidad financiera | Riesgo controlado y cumplimiento | Alto | Alta | Advertencia: el modelo no mide solvencia ni satisface la Directiva 2014/17/UE |
| Comité de ética y cumplimiento | Rendición de cuentas | Medio | Alta | Responsable de autorizar o vetar un piloto |
| Reguladores | Cumplimiento normativo | Medio | Muy alta | Matriz de trazabilidad con niveles de evidencia |
| Equipo de desarrollo | Modelo sólido | Medio | Alta | Pipeline reproducible, pruebas e integración continua |
| Proveedor de datos (CFPB) | Uso legítimo de los datos | Bajo | Media | Uso conforme a la finalidad HMDA; no se redistribuyen registros |
| Comunidades y barrios | Evitar el *redlining* algorítmico | Alto colectivo | Baja | Exclusión de variables geográficas; prueba de proxies |
| Organizaciones de consumidores | Transparencia y defensa | Medio | Media | **Consulta no realizada**; protocolo definido abajo |

## 2. Protocolo de consulta (no ejecutado; condición previa a cualquier piloto)
| Grupo | Método | Preguntas clave | Uso del resultado |
|---|---|---|---|
| Solicitantes, con sobrerrepresentación de grupos afectados | Entrevistas y prueba de comprensión de la carta de explicación | ¿Se entiende el motivo? ¿Sabe cómo impugnar? ¿Le parece justo el criterio? | Rediseño de la explicación y del canal de apelación |
| Asociaciones de consumidores y vivienda | Taller con los resultados de equidad | ¿Qué brechas son inaceptables? ¿Qué métrica priorizar? | Umbrales de alerta y métrica rectora |
| Analistas de crédito | Prueba piloto en simulación con casos de control | Tiempo por caso, anulaciones, confianza en la recomendación | Dimensionamiento de franjas y medición del sesgo de automatización |
| Expertos legales | Revisión documental | Base legal de cualquier mitigación y del uso de datos | Ajuste del diseño y de la DPIA |

## 3. Tres dimensiones de la responsabilidad
- **Responsibility (obligación):** quien ejecuta la tarea técnica.
- **Accountability (rendición de cuentas):** quien responde por el resultado.
- **Liability (responsabilidad legal):** quien asume las sanciones.

| Actor (capa) | Responsibility | Accountability | Liability |
|---|---|---|---|
| Proveedor de datos: CFPB (origen) | Procedencia y modificación de los datos públicos para proteger la privacidad | Calidad del conjunto publicado | Limitada |
| *Data scientist* (origen) | Validez de la etiqueta, auditoría y mitigación de sesgos | Ante el comité de ética | — |
| Desarrollador (origen) | Código robusto, validación de entradas, integridad, pruebas | Ante el responsable técnico | — |
| Bibliotecas abiertas (origen) | Corrección de scikit-learn y Fairlearn | Comunidad de código abierto | No aplica |
| Infraestructura (integración) | Seguridad del entorno | Proveedor de la nube o centro de datos | Según contrato |
| Entidad financiera (integración) | No usar el sistema fuera de su finalidad | Dirección y comité de ética (ISO/IEC 42001) | **Sí** |
| Institución supervisora (integración) | Vigilancia del mercado | Ante la ciudadanía | — |
| Persona analista (aplicación) | Revisar cada caso con criterio propio | **Sí** | Disciplinaria |
| Solicitante (aplicación) | Aportar información veraz | Usar los mecanismos de apelación | — |

**Doble función:** en este proyecto, la misma persona diseñó y auditó el sistema. Se mitiga publicando el código, la procedencia de los datos, los registros y las pruebas, para que un tercero pueda repetir la auditoría.

## 4. Caso forense: "un algoritmo deniega un préstamo injustamente"
Supongamos una solicitante hispana con un perfil financiero sólido que recibe una propuesta de rechazo (franja C), y que el rechazo se confirma sin revisión real.

| Dimensión | Actor | Fallo |
|---|---|---|
| Responsibility | *Data scientist* | Entrenar con una etiqueta de decisión histórica sesgada y presentarla como mérito crediticio |
| Accountability | Persona analista | Confirmar sin revisión significativa (*rubber-stamping*) |
| Liability | Entidad financiera | Usar un sistema que no mide solvencia para decidir créditos |

## 5. Trazabilidad: quién, qué, cuándo, por qué y resultado
| Pregunta | Campo del registro |
|---|---|
| ¿Quién? | `analista` y `modelo` + `modelo_sha256` |
| ¿Qué? | `entrada_sha256`, `factores_principales` |
| ¿Cuándo? | `timestamp_utc` |
| ¿Por qué? | `franja`, `recomendacion`, `motivo_de_la_decision_humana` |
| ¿Resultado? | `probabilidad_aprobacion`, `decision_final` |
"""


def doc_security(R, K, C, n, pct):
    o, d, mm, ex = C["ood"], C["domain"], C["memorization"], C["extraction"]
    return f"""
# 11. Seguridad, privacidad y robustez

## 1. Clasificar y minimizar antes de modelar
| Capa de identidad | Datos del proyecto | Control aplicado |
|---|---|---|
| Cuasi-identificadores | Entidad, tramo censal, condado, montos | El tramo censal no se usa. La entidad y el condado son claves locales de auditoría. Los montos los redondea el CFPB. No se publican registros individuales |
| Datos sensibles (art. 9 RGPD) | Origen étnico y racial, sexo, edad | Solo para auditar (art. 4 bis RIA); tratamiento local; nunca en el modelo ni en el registro de decisiones |
| Datos biométricos | Ninguno | No aplica |

**Incidente corregido.** La versión pública anterior del repositorio contenía los CSV brutos y los datos procesados. Se retiraron y se purgó el historial (documento 06). Una huella SHA-256 protege la integridad, no la confidencialidad.

## 2. Anonimización frente a seudonimización
- **Datos de la fuente:** HMDA es un *modified LAR*, modificado por el CFPB para proteger la privacidad. No es anonimización completa, por eso se trata como dato seudonimizado.
- **En un sistema real:** seudonimizar con un identificador de solicitud permite explicar, rectificar y auditar decisiones.

## 3. Modelo de amenazas (STRIDE adaptado)
| Amenaza | Vector | Control propuesto | Evidencia en el proyecto |
|---|---|---|---|
| Suplantación | Uso del sistema por personas no autorizadas | Autenticación y control de acceso por rol | Diseño |
| Manipulación de entradas (*gaming*) | Declarar ingresos o valores falsos | Verificación documental; abstención OOD | Ruido del 5 % cambia hasta el {pct(K['pert'].tasa_cambio_decision.max())} de las recomendaciones |
| Manipulación del modelo | Sustitución del archivo del modelo | Huellas SHA-256 verificadas antes de usar | Verificado en la etapa 7 |
| Envenenamiento de datos | Registros alterados en el entrenamiento | Procedencia oficial y huellas de los CSV | Verificado |
| Repudio | Negar una decisión o su motivo | Registro con huellas, analista y motivo | Registro simulado |
| Divulgación: membresía | Saber si alguien estuvo en el entrenamiento | Regularización; no exponer la probabilidad | Dos ataques sin señal (resultado negativo limitado) |
| Divulgación: extracción | Copiar el modelo con consultas | Límite de consultas, autenticación y alertas por volumen; ocultar la probabilidad no basta | Con 20.000 consultas, un sustituto replica el {pct(ex['solo_recomendacion']['concordancia_recomendacion'])} de las recomendaciones viendo solo la decisión ({pct(ex['probabilidad']['concordancia_recomendacion'])} viendo la probabilidad) |
| Denegación de servicio | Saturar la cola de revisión humana | Límite de solicitudes; priorización | Diseño |
| Elevación de privilegios | Registrar una `decision_final` sin autorización | Separación de funciones | Diseño |
| Secretos y registros | Credenciales o datos personales en los logs | Sin secretos en el código; los registros excluyen atributos protegidos | Verificado en el repositorio |
| Respuesta a incidentes | Fuga, sesgo grave o modelo alterado | Suspensión, notificación y análisis forense con los registros | Aplicado al incidente de publicación de datos |

## 4. Validación de entradas y escalamiento humano (fail-safe)
- **Escalamiento en 2025:** el {pct(o['deploy_flag_rate'])} de las solicitudes ({pct(o['deploy_schema_invalid_rate'], 2)} por esquema o rango, {pct(o['deploy_ood_rate'])} por OOD). La proporción es pareja entre grupos étnicos (del {pct(min(o['flag_by_ethnicity'].values()))} al {pct(max(o['flag_by_ethnicity'].values()))}).
- **AUROC del detector:**
  - valores extremos: {n(o['auroc_extreme'])};
  - dependencias rotas (columnas permutadas): {n(o['auroc_permuted'])}.

## 5. Cambio de dominio (evaluación externa final, Nuevo México 2025)
Nuevo México no se usó para ninguna decisión del proyecto.

| Indicador | Resultado |
|---|---|
| AUC para reproducir decisiones locales | {n(d['auc'])} (hispanos {n(d['auc_hisp'])}, no hispanos {n(d['auc_nohisp'])}) |
| ECE | {n(d['ece'])} |
| Aprobaciones con el umbral de Arizona | {_ent(K['nm_thr'].aprobaciones)}, frente a {_ent(K['nm_hist'].aprobaciones)} de la práctica local |
| DIR hispano / no hispano a igual número de aprobaciones | Modelo {n(K['nm_cap'].DIR_hisp)}, práctica {n(K['nm_hist'].DIR_hisp)} |
| AUROC del detector OOD entre Arizona y Nuevo México | {n(d['auroc_az_vs_nm'])}: el detector no advierte el cambio |

**Conclusión:** un buen AUC no garantiza un comportamiento equitativo en otra población, y el detector OOD no basta para advertirlo.

## 6. Privacidad del modelo
- **Brecha de generalización:** AUC {n(mm['auc_train'])} en entrenamiento frente a {n(mm['auc_holdout'])} fuera de la muestra.
- **Ataque de membresía por pérdida (Yeom et al., 2018):** AUC {n(mm['mia_loss_auc'])}.
- **Ataque solo con etiquetas:** AUC {n(mm['mia_label_only_auc'])}.
- **Lectura correcta:** estos dos ataques sencillos no obtuvieron señal. Es un **resultado negativo limitado**: no demuestra que el modelo sea privado frente a adversarios más fuertes (modelos sombra, ataques calibrados por ejemplo). Para un uso real harían falta más adversarios o privacidad diferencial.

## 7. Blueprint del ingeniero de IA ético
| Control | Estado |
|---|---|
| Precisión en el peor subgrupo | Peor AUC {n(C['worst_group']['auc'])} ({C['worst_group']['grupo']}) frente a {n(C['worst_group']['auc_global'])} global |
| Calibrar la certeza para OOD | Hecho, con escalamiento humano; no detecta el cambio de dominio |
| Inmunización de datos (*Outlier Exposure*) | No aplica a este tipo de modelo; se cubre con detector y abstención |
| Auditoría de memorización | Resultado negativo limitado |
| Modelo de amenazas | Hecho (sección 3) |
"""


def doc_bias(R, K, C, n, pct):
    fm = C["fm"]
    rows = "\n".join(f"| {r.grupo} vs {r.referencia} | {pct(r.tasa_base_grupo)} / {pct(r.tasa_base_ref)} | {n(r.DIR_paridad_demografica)} | {n(r.delta_TPR)} | {n(r.delta_FPR)} | {n(r.delta_PPV)} |" for r in fm.itertuples())
    sw = C["sweep"]
    swr = "\n".join(f"| {n(r.umbral, 4) if r.elegido else n(r.umbral, 2)}{' (elegido)' if r.elegido else ''} | {pct(r.tasa_aprobacion)} | {pct(r.fpr_aprob_discordante)} | {pct(r.fnr_rechazo_discordante)} | {pct(r.fnr_hisp)} / {pct(r.fnr_nohisp)} | {n(r.DIR_hisp)} |" for r in sw.itertuples() if (round(r.umbral * 1000) % 50 == 0) or r.elegido)
    a = C["asymmetry"]
    capdf = K["cap"].reset_index()
    capdf = capdf[capdf.politica != "Modelo con su umbral de decisión"]

    def lab(s):
        return s.replace(", igual capacidad", "").replace(" a igual capacidad que la historia", " (base)")
    cap_rows = "\n".join(
        f"| {lab(r.politica)} | {_ent(r.rechazos_discordantes)} | {_ent(r.FN_hisp)} | {_ent(r.FN_nohisp)} | "
        f"{n(r.DIR_hisp)} ({_ci(n, r.DIR_hisp_ic95_inf, r.DIR_hisp_ic95_sup)}) | {n(r.DIR_mujer)} | {n(r.DIR_mayor74)} | "
        f"{'—' if r.politica.startswith('Decisiones') else _ent(r.rechazos_discordantes - K['cap_base'].rechazos_discordantes) + ' (' + _ent(r.d_rechazos_ic95_inf) + ' a ' + _ent(r.d_rechazos_ic95_sup) + ')'} |"
        for r in capdf.itertuples())
    em = C["em"]
    emt = em[em.politica == "Modelo a igual capacidad que la historia"]
    em_rows = "\n".join(f"| {r.grupo} | {_ent(r.n)} | {_ent(r.aprobados_historicos)} | {_ent(r.concordancia_aprobacion_TP)} | {_ent(r.rechazo_discordante_FN)} ({pct(r.FNR)}) | "
                        f"{_ent(r.rechazados_historicos)} | {_ent(r.aprobacion_discordante_FP)} ({pct(r.FPR)}) | {_ent(r.concordancia_rechazo_TN)} |" for r in emt.itertuples())
    wg = C["wg"].head(5)
    wgr = "\n".join(f"| {r.grupo} | {_ent(r.n)} | {n(r.auc)} | {n(r.exactitud_balanceada)} | {n(r.ece)} |" for r in wg.itertuples())
    sens = R["sens"]
    sens_rows = "\n".join(f"| {'Práctica histórica' if r.resultado.startswith('decision_historica') else 'Modelo'} | {r.especificacion} | {n(r.coef_hispano_pp, 2)} | "
                          f"{_ci(n, r.ic95_inf_pp, r.ic95_sup_pp, 2)} | {_ent(r.n_entidades)} / {_ent(r.n_condados)} |" for r in sens.itertuples())
    cal = K["cal"]
    cal_rows = "\n".join(f"| {r.grupo} | {pct(r.tasa_obs)} | {pct(r.p_media)} | {n(r.sesgo_calibracion)} | {n(r.ece)} |" for r in cal.itertuples())
    return f"""
# 12. Sesgos, métricas de equidad y asimetría del error

**Advertencia de lectura.** La etiqueta es la decisión histórica del prestamista. Toda métrica que la usa como verdad (TPR, FPR, PPV, exactitud) mide **concordancia con una práctica que puede estar sesgada**, no mérito crediticio. Un "rechazo discordante" es una persona que la práctica aprobó y el modelo rechazaría: puede ser un error del modelo o una corrección de la práctica, y sin datos de pago no se puede saber.

## 1. Taxonomía del sesgo aplicada
| Tipo de sesgo | ¿Presente? | Evidencia | Tratamiento |
|---|---|---|---|
| De etiqueta | **Sí, crítico** | La etiqueta es la decisión humana, no el pago | Objetivo reformulado; no se infiere solvencia; DIR como métrica principal |
| Histórico | Sí | Brecha observada {n(K['dir_h_obs'])}; asociación condicionada OR {n(K['or_hist'])} | Sensibilidad con efectos fijos y E-value |
| De representación | Sí | Grupos pequeños (Hawái, indígenas) | IC y peor subgrupo |
| De medición | Sí | Deuda/ingreso en rangos; ingreso declarado; sin puntaje | Limitación declarada |
| De selección | Sí | Solo solicitudes decididas; un estado | Validación en Nuevo México |
| Algorítmico | Medio | Amplificación para mujeres y mayores a igual capacidad | Seguimiento por grupo |
| Por proxies | Sí | Variables del modelo infieren la etnia (AUC {n(K['proxy_auc'])}); geografía ({n(K['proxy_geo'])}) | Geografía excluida; la información étnica persiste |

## 2. La falacia de la ceguera
Quitar la etnia del modelo no elimina el sesgo: P(etnia | X) sigue siendo informativa (AUC {n(K['proxy_auc'])}). Por eso la etnia se conserva para auditar.

## 3. Matriz de métricas y teorema de imposibilidad
| Contraste | Tasa base (grupo / referencia) | DIR | ΔTPR | ΔFPR | ΔPPV |
|---|---|---|---|---|---|
{rows}

Las tasas base difieren, así que no se pueden igualar las tres familias de métricas a la vez (Kleinberg et al., 2017). La incompatibilidad depende de esas tasas base y de que la predicción no sea perfecta.

**Elección explícita:**
- **Métrica principal: paridad de selección (DIR) a igual número de aprobaciones.** Es la única que no depende de la etiqueta potencialmente sesgada y no se ve afectada por el volumen.
- **ΔTPR y ΔFPR:** se reportan como diferencias de concordancia con la práctica, no como "igualdad de oportunidades" en sentido sustantivo.
- **Umbral de 0,80:** solo alerta heurística. Proviene de la regla de cuatro quintos del empleo en EE. UU. (29 CFR 1607.4(D)); no es un piso legal europeo, donde la evaluación es contextual (Wachter et al., 2021), ni una prueba de ausencia de discriminación.

## 4. Asociación condicionada y sensibilidad
- **Logit de la práctica histórica:** OR hispano {n(K['or_hist'])} (IC 95 % {_ci(n, K['or_hist_lo'], K['or_hist_hi'])}).
- **Logit de las decisiones del modelo:** OR {n(K['or_mod'])} (IC 95 % {_ci(n, K['or_mod_lo'], K['or_mod_hi'])}).

El modelo no reproduce la asociación negativa de la práctica: su OR es levemente mayor que 1. Esto es en buena parte una propiedad del diseño, porque el modelo decide solo con las variables que la regresión usa como control. **No prueba ausencia de discriminación**: la información étnica está en esas mismas variables.

**Sensibilidad.** Modelos de probabilidad lineal, coeficiente hispano en puntos porcentuales, con errores agrupados por entidad:

| Resultado | Especificación | Coeficiente (pp) | IC 95 % | Entidades / condados |
|---|---|---|---|---|
{sens_rows}

- **E-value** (VanderWeele y Ding, 2017): {n(K['ev_hist']['e_value'], 2)} para el OR histórico (límite del IC: {n(K['ev_hist']['e_value_limite_ic'], 2)}). Un factor omitido asociado con la etnia y con la aprobación con un riesgo relativo de {n(K['ev_hist']['e_value'], 2)} bastaría para explicar la brecha. El puntaje crediticio es un candidato plausible.
- **Lectura:** la brecha histórica es una **asociación robusta a entidad y territorio, no una prueba causal de discriminación**.

## 5. Matriz de errores por grupo frente a la decisión histórica
Modelo a igual número de aprobaciones que la práctica, población de 2025.

| Grupo | n | Aprobados por la práctica | Concordancia en aprobación | Rechazos discordantes (FNR) | Rechazados por la práctica | Aprobaciones discordantes (FPR) | Concordancia en rechazo |
|---|---|---|---|---|---|---|---|
{em_rows}

## 6. Calibración por grupo (2025)
| Grupo | Tasa observada | Probabilidad media | Sesgo (p − tasa) | ECE |
|---|---|---|---|---|
{cal_rows}

## 7. Desempeño en el peor subgrupo
| Grupo (5 peores por AUC) | n | AUC | Exactitud balanceada | ECE |
|---|---|---|---|---|
{wgr}

## 8. Asimetría del error respecto de la práctica
- **Aprobación discordante:** el modelo aprobaría a quien la práctica rechazó. Puede corregir un rechazo injusto o aprobar a alguien sin capacidad de pago; el sistema no puede distinguirlo.
- **Rechazo discordante:** el modelo rechazaría a quien la práctica aprobó. Puede excluir a alguien o corregir una aprobación laxa; tampoco puede distinguirlo.

En el umbral elegido ({n(a['threshold'], 3)}) hay {_ent(a['fp'])} aprobaciones discordantes y {_ent(a['fn'])} rechazos discordantes. Los rechazos discordantes son más frecuentes entre solicitudes hispanas aprobadas por la práctica (FNR {pct(a['fnr_hisp'])} frente a {pct(a['fnr_nohisp'])}).

| Umbral | Tasa de aprobación | FPR (aprob. discordante) | FNR (rechazo discordante) | FNR hispano / no hispano | DIR hispano |
|---|---|---|---|---|---|
{swr}

Elegir el umbral es una decisión de valores. Sin datos de pago, la única opción defendible es **preservar el volumen histórico**, no optimizar un riesgo que no se observa.

## 9. Comparación a igual capacidad: el mismo número de aprobaciones
Una política solo puede compararse con otra concediendo **exactamente el mismo número de créditos**. Aquí se usan los {_ent(K['k_obs'])} de 2025, con conteos absolutos e IC bootstrap.

| Política (todas con {_ent(K['k_obs'])} aprobaciones) | Rechazos discordantes | Hispanos | No hispanos | DIR hispano (IC 95 %) | DIR mujer | DIR mayor de 74 | Δ rechazos discordantes vs base (IC 95 %) |
|---|---|---|---|---|---|---|---|
{cap_rows}

A igual capacidad, cada rechazo discordante se compensa con una aprobación discordante. La referencia es la práctica histórica, que puede estar sesgada: una diferencia de conteos significa **redistribución de discordancias**, no personas solventes excluidas.

**Lectura:**
- **Modelo base:** no amplía la brecha étnica, pero sí la de mujeres y la de mayores de 74 años.
- **Reponderación:** cambia la distribución de forma marginal ({_ent(K['cap_rw'].rechazos_discordantes - K['cap_base'].rechazos_discordantes)} rechazos discordantes respecto del base).
- **Gradiente exponenciado:**
  - sube el DIR a {n(K['cap_eg'].DIR_hisp)};
  - aumenta las discordancias en {_ent(K['cap_eg'].rechazos_discordantes - K['cap_base'].rechazos_discordantes)};
  - reduce {_ent(K['cap_base'].FN_hisp - K['cap_eg'].FN_hisp)} discordancias hispanas y añade {_ent(K['cap_eg'].FN_nohisp - K['cap_base'].FN_nohisp)} no hispanas.
- **Umbrales por grupo:** logran la paridad ({n(K['cap_gt'].DIR_hisp)}) usando la etnia en cada decisión. Su licitud depende de la jurisdicción, la finalidad y la base legal, por lo que aquí son solo un experimento. Además empeoran el DIR de mayores de 74 años ({n(K['cap_gt'].DIR_mayor74)}).
- **Con su umbral:** el modelo concede {_ent(K['k_gap'])} créditos menos que la práctica de 2025, lo que infla las brechas medidas.

*Estas comparaciones usan 2025 después de congelar el modelo: son un análisis exploratorio, no una evaluación confirmatoria.*
"""


def doc_transparency_oversight(R, K, C, n, pct):
    x = C["xai_quality"]
    b = K["bands"]
    capx = K["capx"]
    cap_rows = "\n".join(f"| {pct(r.precision_franja_A, 0)}{' (elegida)' if r.elegida else ''} | {pct(r.revision_completa)} | "
                         f"{pct(r.desacuerdos_en_revision)} | {n(r.horas_analista_por_1000, 0)} |"
                         for r in capx.drop_duplicates("precision_franja_A").itertuples())
    return f"""
# 13. Transparencia, explicabilidad y supervisión humana

## 1. Los cinco niveles de transparencia
| Nivel | Objetivo | Artefacto | Audiencia |
|---|---|---|---|
| Trazabilidad | Reconstruir la historia | `logs/runs.jsonl`, huellas SHA-256, registro de cambios | Ingeniería y cumplimiento |
| Auditabilidad | Verificar | Anexo, matriz 00, pruebas automáticas e integración continua | Auditores y reguladores |
| Transparencia | Informar la naturaleza del sistema | Fichas del modelo y de los datos: qué predice y qué no | Público y solicitantes |
| Interpretabilidad | Entender la mecánica | GAM de referencia (intrínseco); el modelo elegido es una caja negra restringida | Ciencia de datos |
| Explicabilidad | Justificar casos | SHAP local post hoc, contrafactual indicativo, carta | Solicitantes y analistas |

## 2. Interpretabilidad intrínseca frente a explicación post hoc
- **Modelo elegido:** suma cientos de árboles con interacciones. Las restricciones monótonas garantizan el sentido de cuatro variables, pero no hacen legible el modelo.
- **SHAP:** describe lo que el modelo hace, con aditividad verificada; no lo vuelve interpretable ni revela causas.
- **GAM:** una curva por variable, intrínsecamente interpretable. Reproduce las decisiones con AUC {n(K['auc_gam_dep'])}, frente a {n(K['auc_dep'])}.
- **Recomendación** (Rudin, 2019): con una etiqueta real de desempeño, preferir el GAM salvo ventaja sustantiva de la caja negra.

## 3. Calidad de las explicaciones
| Criterio | Prueba | Resultado |
|---|---|---|
| Concisión | Influencia explicada por 3 factores | {pct(x['concision_top3_share'])} |
| Robustez | Spearman de SHAP con dos fondos distintos | {n(x['robustness_spearman'])}; top-3 idéntico en el {pct(x['robustness_top3_identical'])} |
| Fidelidad | Δ log-odds al reemplazar los 3 factores principales frente a 3 al azar | {n(x['fidelity_delta_top3'])} frente a {n(x['fidelity_delta_random3'])} (×{n(x['fidelity_ratio'], 1)}) |
| Aditividad | Base + suma de SHAP = salida | Error < 10⁻¹³ |
| Comprensión humana | Estudio con solicitantes | **No realizado** |

La fidelidad y la aditividad muestran consistencia matemática, no comprensibilidad ni causalidad.

**Contrafactuales:**
- Recorren una cuadrícula de reducción del monto y de la deuda/ingreso.
- Existe un cambio que modifica la recomendación en el {pct(K['cf_feasible'])} de los rechazos propuestos, pero solo en el {pct(K['cf_moderate'])} el cambio es moderado (monto ≤ 20 % y deuda/ingreso ≤ 6 puntos).
- No consideran factibilidad, tiempo, costos ni causalidad (Wachter et al., 2018): son **indicativos** y no garantizan la aprobación.

## 4. Posición del humano frente al algoritmo
| Configuración | ¿Se usa? | Motivo |
|---|---|---|
| Human-in-the-loop (HITL) | Diseño propuesto | El crédito exige HITL; no validado con analistas |
| Human-on-the-loop (HOTL) | Seguimiento agregado | Suspensión por el comité |
| Human-out-of-the-loop (HOOTL) | **No** | Prohibido por diseño |

## 5. Condiciones de una revisión humana significativa
"Una persona confirma" no basta. Una revisión significativa exige:

| Condición | Medida propuesta | Estado |
|---|---|---|
| Autoridad real | Puede cambiar la recomendación sin penalización | Diseño |
| Información independiente | Documentación verificada y entrevista, no solo la salida del modelo | Diseño |
| Tiempo suficiente | Dimensionado con el análisis de capacidad | Estimación con supuestos |
| Capacitación | Sesgo de automatización y limitaciones de la etiqueta | Diseño |
| Registro de razones | `motivo_de_la_decision_humana` obligatorio | Campo en el registro simulado |
| Medición del sesgo de automatización | Revisión a ciegas en B, casos de control, tasa de anulación por grupo y analista | Protocolo; no medido |

## 6. Análisis de capacidad (estudio de escritorio)
Supuestos ilustrativos, no medidos: 10 minutos para confirmar un caso de la franja A y 45 minutos para una revisión completa (B y C). Las franjas se calibran en la validación de 2024.

| Precisión exigida a la franja A | Revisión completa (B + C) | Discrepancias capturadas | Horas de analista por 1.000 solicitudes |
|---|---|---|---|
{cap_rows}

**Lectura:**
- La configuración elegida envía a revisión completa el {pct(K['review_share'])} de los casos y captura el {pct(K['routed'])} de las discrepancias con la práctica.
- Reducir la carga captura menos discrepancias.
- Sin un estudio con analistas no se puede afirmar que la revisión sea viable ni que evite el sesgo de automatización.
- Reparto actual: A {pct(b.loc['A','participacion'])}, B {pct(b.loc['B','participacion'])}, C {pct(b.loc['C','participacion'])}, más un {pct(C['ood']['deploy_flag_rate'])} escalado por validación u OOD.
"""


def doc_social(R, K, C, n, pct):
    return f"""
# 14. Impacto social y riesgos

## 1. Impacto en las personas y en la sociedad
- **Escalar la práctica histórica:**
  - el sistema reproduce con alta consistencia (AUC {n(K['auc_dep'])}) decisiones que el propio análisis considera posiblemente sesgadas (OR {n(K['or_hist'])});
  - automatizarlas puede consolidar esa desigualdad con apariencia técnica;
  - es el riesgo social principal.
- **Sin evidencia sobre el pago:** el sistema no sabe si un rechazo protege o excluye, ni si una aprobación ayuda o endeuda. Por eso no puede afirmarse ningún beneficio para los solicitantes.
- **Proxies:** excluir la geografía reduce la exposición, pero las 16 variables restantes permiten inferir la etnia (AUC {n(K['proxy_auc'])}).
- **Personas mayores y mujeres:** la brecha se amplía a igual capacidad ({n(K['cap_base'].DIR_mayor74)} y {n(K['cap_base'].DIR_mujer)}, frente a {n(K['cap_hist'].DIR_mayor74)} y {n(K['cap_hist'].DIR_mujer)}).
- **Riesgo territorial:** en Nuevo México la brecha étnica se amplía ({n(K['nm_cap'].DIR_hisp)} frente a {n(K['nm_hist'].DIR_hisp)}).
- **Transferencia a otros mercados:** lo transferible es el **procedimiento de auditoría**, no el modelo. Aplicarlo en mercados latinoamericanos requeriría datos, normas y validación locales.

## 2. Impacto en el trabajo
Revisar el {pct(K['review_share'])} de las solicitudes requiere ≈ {n(K['hours_1000'], 0)} horas de analista por cada 1.000 solicitudes, con los supuestos del documento 13. Un sistema que reduzca esa carga a costa de confirmar recomendaciones sin revisión (*rubber-stamping*) trasladaría el riesgo a los solicitantes. Compromisos para un piloto:
- formación continua;
- medición del desplazamiento de tareas;
- no reducir la contratación de analistas junior sin evaluar su efecto.

## 3. Impacto ambiental
El pipeline consumió **{n(K['energy_wh'], 1)} Wh** ({n(K['co2_g'], 1)} g CO₂e, estimación de codecarbon con la red de Bolivia).

## 4. Riesgos principales (resumen del documento 04)
| Riesgo | Nivel residual |
|---|---|
| Validez de constructo (etiqueta = decisión histórica) | **Alto: impide el despliegue** |
| Reproducción y escalado del sesgo histórico | Alto |
| Amplificación para mujeres y mayores | Medio |
| Rechazos discordantes más frecuentes en hispanos (FNR {pct(C['asymmetry']['fnr_hisp'])} frente a {pct(C['asymmetry']['fnr_nohisp'])}) | Medio |
| Uso fuera del dominio | Alto, mitigado con prohibición expresa |
| Sesgo de automatización y capacidad de revisión | Medio-alto (no medido) |
| Difusión de registros individuales | Medio-bajo (incidente corregido) |
| Extracción del modelo y membresía | Medio |
"""


def doc_verdict(R, K, C, n, pct):
    q = R["sqs"]
    sq = R["sq"].set_index(["atributo", "grupo"])

    def rate(attr, g, col):
        return pct(sq.loc[(attr, g), col])
    return f"""
# 15. Conclusión: ¿debería desplegarse el sistema?

**Veredicto: no se puede desplegar para decidir créditos en su estado actual, pero sí se puede usar hoy en tareas que no deciden sobre nadie: la segunda revisión humana de rechazos y la auditoría de equidad. Además tiene una hoja de ruta clara hacia un apoyo a la decisión responsable.**

| Modalidad de uso | Veredicto | Motivo |
|---|---|---|
| Decisión totalmente automatizada | **No** | Alto riesgo; art. 22 RGPD; no mide capacidad de pago |
| Apoyo a analistas para aprobar o rechazar (HITL) | **No, en su estado actual** | La etiqueta es la decisión histórica: no satisface la evaluación de solvencia (Directiva 2014/17/UE, art. 18). Sin validación prospectiva, humana ni legal |
| Uso en otra población | **No** | En Nuevo México la brecha étnica se amplía ({n(K['nm_cap'].DIR_hisp)} frente a {n(K['nm_hist'].DIR_hisp)}) |
| **Segunda revisión de rechazos** | **Sí, con condiciones** | Solo señala rechazos ya tomados para que una persona los revise otra vez; nunca aprueba ni rechaza |
| **Auditoría de equidad y cumplimiento** | **Sí** | Mide brechas y discrepancias de la práctica sin decidir sobre personas |

## Por qué no puede decidir créditos hoy
1. **Mide lo que no debe:** aprende la decisión del banco, no el pago, así que no evalúa la capacidad de pago.
2. **Hereda el sesgo de la práctica:** a igual perfil financiero, la práctica aprobaba menos a personas hispanas (OR {n(K['or_hist'])}).
3. **Amplía brechas en otros grupos:** mujeres ({n(K['cap_base'].DIR_mujer)} frente a {n(K['cap_hist'].DIR_mujer)}) y mayores de 74 años ({n(K['cap_base'].DIR_mayor74)} frente a {n(K['cap_hist'].DIR_mayor74)}), con el mismo número de créditos.
4. **No se traslada a otra población** sin que el detector lo advierta.
5. **La supervisión humana completa no está probada** y costaría ≈ {n(K['hours_1000'], 0)} horas por cada 1.000 solicitudes.

## Qué sí se puede hacer hoy: solución propuesta
El valor del sistema en su estado actual no está en decidir, sino en **dar dirección a la revisión humana y a la vigilancia de la equidad**.

**1. Segunda revisión de rechazos (operaciones de crédito).**
- **Qué hace:** de los {_ent(q['rechazos_2025'])} rechazos de 2025, señala los {_ent(q['cola_puntaje'])} ({pct(q['share_rechazos'])}) cuyo perfil la práctica aprueba el {pct(q['aprobacion_historica_franja_A'])} de las veces, para que otra persona los revise. Son los rechazos con más probabilidad de ser injustos o inconsistentes.
- **Qué no hace:** nunca aprueba ni rechaza. La decisión sigue siendo humana y el solicitante solo puede ganar una segunda mirada.
- **Costo:** ≈ {n(q['horas_por_1000_solicitudes'], 0)} horas de analista por cada 1.000 solicitudes, frente a ≈ {n(K['hours_1000'], 0)} de una revisión humana completa (supuesto: 45 minutos por caso).
- **Riesgo detectado y corregido:** una cola solo por puntaje hereda el sesgo del modelo. Revisaría el {rate('sex', 'Mujer', 'tasa_revision_puntaje')} de los rechazos de mujeres frente al {rate('sex', 'Hombre', 'tasa_revision_puntaje')} de los de hombres, y el {rate('age_group', '>74', 'tasa_revision_puntaje')} de los mayores de 74 años frente al {rate('age_group', '35-44', 'tasa_revision_puntaje')} de las personas de 35 a 44.
- **Corrección:** un complemento de {_ent(q['complemento'])} revisiones ({_ent(q['cola_con_complemento'])} en total; ≈ {n(q['horas_por_1000_con_complemento'], 0)} horas por 1.000 solicitudes) iguala la tasa de revisión de cada grupo en torno al {pct(q['share_rechazos'])}.
  - Mujeres: {rate('sex', 'Mujer', 'tasa_revision_con_complemento')}.
  - Mayores de 74 años: {rate('age_group', '>74', 'tasa_revision_con_complemento')}.
  - Usa el atributo protegido solo para asignar una revisión adicional, nunca para decidir; aun así requiere validación jurídica (art. 4 bis RIA).

**2. Tablero de equidad y cumplimiento (comité de cumplimiento y auditoría interna).**
- Cada mes mide la razón de impacto dispar con el mismo número de créditos, la asociación condicionada con efectos fijos y las discrepancias por grupo.
- Alertas activas hoy: mujeres y mayores de 74 años.
- Sirve como evidencia ante el supervisor y para corregir políticas de crédito.

**3. Supervisión de la práctica por entidad y territorio (regulador).**
- Es el fin para el que la ley HMDA recoge estos datos: priorizar inspecciones donde la brecha condicionada persiste con efectos fijos.
- Requiere un informe por entidad como extensión.

En los tres usos el sistema no evalúa la solvencia de nadie ni produce decisiones sobre personas. Aun así, por precaución, la segunda revisión se trata con las salvaguardas de un sistema de alto riesgo, porque interviene en el proceso de crédito.

## Hoja de ruta hacia un apoyo a la decisión
| Fase | Plazo | Qué se hace | Criterio para avanzar |
|---|---|---|---|
| 1. Usos sin decisión | 0 a 3 meses | Segunda revisión de rechazos con complemento por grupo; tablero mensual de equidad | Tasa de rechazos revocados en la segunda revisión; tasas de revisión iguales entre grupos |
| 2. Piloto en sombra | 3 a 12 meses | Con un banco socio: el modelo corre en paralelo sin afectar decisiones; se recogen datos de pago con base legal; estudio con analistas y consulta con solicitantes | Etiqueta de pago disponible; protocolo de supervisión validado |
| 3. Apoyo a la decisión | 12 a 24 meses | Reentrenar con la etiqueta de pago, con un GAM interpretable como primera opción; validación prospectiva y externa; evaluación de conformidad del RIA | Las 8 condiciones de abajo cumplidas |

## Condiciones para pasar a la fase 3
1. **Etiqueta de desempeño real** (mora, impago o pago a 24 meses), obtenida con base legal, y reentrenamiento con ella.
2. **Validación prospectiva** y validación externa por entidad y por territorio.
3. **Modelo intrínsecamente interpretable** (GAM o *scorecard*) como primera opción, salvo ventaja sustantiva demostrada de una caja negra.
4. **Estudio con analistas** (capacidad, tiempos, anulaciones, sesgo de automatización) y **estudio de comprensión** de las explicaciones con solicitantes.
5. **Consulta documentada** con solicitantes, asociaciones de consumidores y analistas (protocolo del documento 10).
6. **Revisión jurídica** del uso de datos sensibles, de cualquier técnica de mitigación y de la clasificación de riesgo.
7. **Seguimiento de equidad** a igual capacidad, con IC y alertas por grupo, incluidas mujeres, mayores de 74 años y grupos pequeños.
8. **Seguridad:** modelo de amenazas implementado, control de acceso y límite de consultas. La prueba de extracción muestra que ocultar la probabilidad no basta.

## Valor para el negocio
- **Menos riesgo regulatorio:** se evita usar un sistema de alto riesgo que no cumple la evaluación de solvencia. El Reglamento de IA prevé multas de hasta 15 millones de euros o el 3 % de la facturación mundial por incumplir las obligaciones de alto riesgo (art. 99).
- **Menos riesgo reputacional y legal:** se detectan y corrigen rechazos posiblemente injustos antes de que lleguen a un reclamo.
- **Clientes recuperados:** cada rechazo revocado en la segunda revisión es un crédito que la entidad habría perdido.
- **Base para el futuro:** el piloto en sombra genera los datos de pago que hoy faltan para un modelo de riesgo legítimo.

**Síntesis:** un modelo puede tener buen AUC, no usar atributos protegidos y no heredar la asociación negativa entre etnia y aprobación, y aun así no estar listo para decidir créditos, porque mide lo que hacía la práctica y no lo que merece cada solicitante. Bien orientado, ese mismo modelo sirve hoy para revisar mejor y vigilar la equidad, y para construir el camino hacia un sistema que sí pueda apoyar decisiones. *La equidad no es un plugin estadístico; empieza por preguntar qué mide la etiqueta.*
"""
