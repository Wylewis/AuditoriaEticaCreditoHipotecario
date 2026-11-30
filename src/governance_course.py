"""Documentos de gobernanza alineados con el marco ético del curso "Aspectos
Éticos y Sociales de la Inteligencia Artificial" (capítulos 1 a 8 y rúbrica del
proyecto final). Todas las cifras provienen de results/tables."""
from __future__ import annotations

import json

import pandas as pd

from config import TABLES


def load_course():
    C = json.loads((TABLES / "course_audit_summary.json").read_text())
    C["fm"] = pd.read_csv(TABLES / "fairness_metric_matrix.csv")
    C["wg"] = pd.read_csv(TABLES / "worst_group_performance.csv")
    C["sweep"] = pd.read_csv(TABLES / "threshold_sweep.csv")
    return C


def doc_course_framework(R, K, C, n, pct):
    m = K["mit"]
    eg = m.loc["Gradiente exponenciado, paridad demográfica (entrenamiento)"]
    p = R["perf"].set_index(["model", "split"])
    principles = [
        ("Beneficencia", "Decisiones más rápidas y consistentes; elimina la brecha condicionada de las decisiones humanas", f"OR hispano {n(K['or_hist'])} (humanos) frente a {n(K['or_mod'])} (modelo)", "Con la no maleficencia: aprobar más no siempre beneficia", "Se mantiene la tasa histórica de aprobación"),
        ("No maleficencia", "Evitar tanto la exclusión injusta como el sobreendeudamiento", f"Con el mismo número de créditos, la paridad forzada excluiría a {n(K['cap_eg'].solventes_excluidos_FN - K['cap_base'].solventes_excluidos_FN, 0)} solicitantes solventes más", "Con la equidad (paridad demográfica)", "Prioridad al daño real sobre la paridad estadística"),
        ("Autonomía", "El solicitante puede pedir revisión, aportar información y apelar", "Carta de explicación y canal de reclamación", "Con la eficiencia de la automatización", "Ninguna decisión adversa es automática"),
        ("Justicia", "Corregir la discriminación no explicada sin ignorar la desigualdad estructural", "Brecha condicionada no significativa en el modelo", "Con la precisión: la desigualdad está en las variables legítimas", "Se documenta y se derivan medidas sociales fuera del modelo"),
        ("Equidad", "Métricas de paridad por grupo, interseccionales y en el peor subgrupo", f"DIR mínimo {n(K['min_dir'])}; peor AUC {n(C['worst_group']['auc'])}", "Teorema de imposibilidad", "Métrica rectora: igualdad de oportunidades más un piso DIR ≥ 0,80"),
        ("Transparencia", "Fichas del modelo y de los datos, registros y explicaciones", "Anexo de verificación y registro de decisiones", "Con la seguridad (riesgo de extracción del modelo)", "La probabilidad exacta solo la ve la persona analista"),
        ("Seguridad", "Validación de entradas, detección OOD, integridad y robustez", f"AUROC OOD extremos {n(C['ood']['auroc_extreme'])}; ataque de membresía AUC {n(C['memorization']['mia_loss_auc'])}", "Con la transparencia", "Escalamiento humano ante dudas (fail-safe)"),
        ("Privacidad", "Minimización, datos sensibles solo para auditar, seudonimización", "DPIA; sin señal de memorización", "Con la equidad (hacen falta datos sensibles para auditar)", "Excepción del art. 4 bis RIA con salvaguardas"),
        ("Responsabilidad", "Responsabilidades asignadas a 9 actores; trazabilidad completa", "Matriz de responsabilidad y registros SHA-256", "—", "Comité de ética como responsable de rendición de cuentas"),
        ("Supervisión humana", "HITL en las franjas B, C y en casos OOD", f"{pct(K['routed'])} de los desacuerdos a revisión", "Con la eficiencia (cuello de botella)", f"Se acepta revisar el {pct(K['bands'].loc['B','participacion'] + K['bands'].loc['C','participacion'])} de los casos"),
    ]
    tbl = "\n".join(f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in principles)
    return f"""
# 09. Marco ético del curso aplicado al sistema

Este documento aplica al sistema de evaluación de solvencia el marco del curso *Aspectos Éticos y Sociales de la Inteligencia Artificial*.

## 1. Moral, ética y legalidad
- **Legalidad.** Es el piso: Reglamento de IA, RGPD y Carta de Derechos Fundamentales. Es estática y va un paso por detrás de la tecnología. Cumplirla no basta.
- **Ética.** Es el análisis crítico que este proyecto agrega por encima de la ley: se cuestiona qué se optimiza, qué errores se toleran y quién los paga.
- **Moral.** Son los valores sociales sobre el acceso al crédito y a la vivienda. La auditoría los hace explícitos, en lugar de esconderlos dentro de una métrica.

## 2. La provocación central: ¿todo lo que técnicamente podemos hacer, deberíamos hacerlo?
- **Técnicamente:** se puede automatizar por completo la decisión con un AUC de {n(K['auc_dep'])}.
- **Éticamente:** no se debe. Un rechazo cambia la trayectoria de vida de una persona y la exactitud global oculta un impacto asimétrico: el {pct(C['asymmetry']['fnr_hisp'])} de los solicitantes hispanos que fueron aprobados históricamente serían rechazados por el modelo, frente al {pct(C['asymmetry']['fnr_nohisp'])} de los no hispanos.
- **Conclusión:** *técnicamente correcto ≠ éticamente aceptable*. El sistema se limita a recomendar.

## 3. Paradigma sociotécnico
El sistema no existe en un vacío matemático:
- **Valores morales:** qué se optimiza. Se eligió no volver al sistema más ni menos permisivo que la práctica histórica.
- **Estructura social:** la desigualdad de ahorro y endeudamiento explica la brecha restante.
- **Desarrollo tecnológico:** un modelo monótono, explicable y supervisado.

## 4. Ecosistema de la IA responsable
| Esfera | Pregunta | Herramienta del curso | Evidencia en el proyecto |
|---|---|---|---|
| Principios éticos | ¿Por qué? | Evaluación de impacto ético (UNESCO) | Documentos 05, 09 y 14 |
| Gobernanza y ley | ¿Qué? | Cumplimiento del Reglamento de IA | Matriz 00, documentos 01 a 08 |
| Ingeniería y riesgo | ¿Cómo? | Ciclo de vida NIST (Map, Measure, Manage) | Etapas 01 a 09 del pipeline |

## 5. Marco de decisión basado en el riesgo
El curso ubica el *scoring* crediticio en **riesgo alto**. Los principios privilegiados son **la equidad y la interpretabilidad**, y la mitigación esperada son **auditorías regulares y métricas de paridad**. El proyecto aplica exactamente eso:
- un modelo monótono interpretable mediante SHAP;
- 13 contrastes de paridad con IC 95 %;
- un plan de seguimiento mensual.

En la pirámide del Reglamento de IA, el sistema está en el nivel **alto riesgo (regulación estricta)**, no en el de riesgo inaceptable (prohibido).

## 6. Los diez principios como equilibrio dinámico
Los principios no son una lista de verificación estática: aplicar uno afecta a los demás. La tabla muestra cómo se gestionó cada tensión.

| Principio | Aplicación | Evidencia | Tensión | Decisión tomada |
|---|---|---|---|---|
{tbl}

## 7. Recomendación de la UNESCO (2021): cuatro pilares
| Pilar | Evaluación |
|---|---|
| Derechos humanos y dignidad | La decisión sigue siendo humana, con derecho a explicación y apelación. Los atributos protegidos no se usan para decidir |
| Sociedades pacíficas, justas e interconectadas | Se elimina la brecha no explicada de las decisiones humanas. No hay vigilancia ni puntuación social |
| Diversidad e inclusión | Auditoría por etnia, raza, sexo, edad e intersecciones. La brecha estructural restante se reporta y no se amplifica para la etnia |
| Sostenibilidad ambiental | El cómputo completo consumió {n(K['energy_wh'], 1)} Wh ({n(K['co2_g'], 1)} g CO₂e) |

## 8. NIST AI RMF
| Función | Qué se hizo |
|---|---|
| Gobernar (Govern) | Roles y responsabilidades (documento 10), comité de ética, regla de selección fijada de antemano, política de suspensión |
| Mapear (Map) | Contexto de uso, stakeholders, procedencia de los datos, proxies, impacto en terceros (documentos 02, 05 y 10) |
| Medir (Measure) | Desempeño, equidad, calibración, deriva, robustez, OOD, memorización y calidad de las explicaciones |
| Gestionar (Manage) | Franjas de supervisión, alertas, recalibración anual, canal de reclamación, prohibición de uso fuera de Arizona sin nueva auditoría |

## 9. Dilemas (trade-offs) deliberados y documentados
- **Precisión frente a interpretabilidad.**
  - Opciones: la regresión logística, una caja de cristal, logra AUC {n(p.loc[('M1_LR','deploy_2025'),'auc'])}; el boosting monótono, {n(K['auc_dep'])}; el boosting sin restricciones, {n(p.loc[('M3_HGB','deploy_2025'),'auc'])}.
  - Costo en personas, con el mismo número de créditos ({n(K['k_obs'], 0)}): el modelo monótono excluye a {n(K['cap_base'].solventes_excluidos_FN - K['cap_m3'].solventes_excluidos_FN, 0)} solicitantes solventes más que el boosting sin restricciones y a {n(K['cap_lr'].solventes_excluidos_FN - K['cap_base'].solventes_excluidos_FN, 0)} menos que la regresión logística.
  - Decisión: el término medio, monotonía verificable más explicaciones SHAP fieles. El costo de la interpretabilidad queda declarado, no oculto.
  - Advertencia del curso: en decisiones críticas conviene priorizar modelos intrínsecamente interpretables. La regresión logística se conserva como modelo de contraste para auditorías.
- **Utilidad frente a privacidad.** Las variables geográficas aumentan la exposición (permiten inferir la etnia con AUC {n(K['proxy_geo'])}) sin mejorar la predicción, por lo que se eliminan.
- **Automatización frente a autonomía humana.** Revisar el {pct(K['bands'].loc['B','participacion'] + K['bands'].loc['C','participacion'])} de los casos crea un cuello de botella, que se acepta porque la decisión altera trayectorias de vida.
- **Equidad frente a equidad.** El teorema de imposibilidad obliga a elegir una métrica (documento 12).

**Conclusión:** la gobernanza es la ingeniería del compromiso ético. Los compromisos elegidos están documentados y son transparentes.
"""


def doc_stakeholders(R, K, C, n, pct):
    return f"""
# 10. Stakeholders, responsabilidad, rendición de cuentas y responsabilidad legal

## 1. Mapa de partes interesadas
| Parte interesada | Interés | Impacto que recibe | Influencia | Cómo se considera |
|---|---|---|---|---|
| Solicitantes de crédito | Acceso justo a la vivienda y trato digno | Muy alto: la decisión altera su trayectoria de vida | Baja | Explicación, contrafactual, apelación, revisión humana |
| Grupos protegidos (hispanos, indígenas, afroamericanos, mujeres, mayores) | No ser discriminados de forma directa ni indirecta | Alto | Baja | Auditoría por grupo, interseccional y del peor subgrupo, con alertas de seguimiento |
| Co-solicitantes | Evaluación conjunta correcta | Medio | Baja | Variable de co-solicitante sin atributos protegidos |
| Personas analistas de crédito | Herramienta útil sin perder criterio ni empleo | Alto: cambia su trabajo | Media | HITL, revisión a ciegas en la franja B, capacitación, prevención de la pérdida de habilidades |
| Entidad financiera | Riesgo controlado, cumplimiento y reputación | Alto | Alta | Umbral que conserva la tasa histórica de aprobación; responsabilidad legal asumida |
| Comité de ética y cumplimiento | Rendición de cuentas | Medio | Alta | Responsable de suspender el sistema y revisar alertas |
| Reguladores (supervisor financiero, protección de datos, vigilancia del mercado) | Cumplimiento normativo | Medio | Muy alta | Matriz de trazabilidad, FRIA, DPIA, registros |
| Equipo de desarrollo (*data scientists*, desarrolladores) | Modelo técnicamente sólido | Medio | Alta | Pipeline reproducible, pruebas y documentación |
| Proveedor de datos (CFPB) | Uso legítimo de los datos públicos | Bajo | Media | Uso conforme a la finalidad de la ley HMDA |
| Comunidades y barrios | Evitar el *redlining* algorítmico | Alto a nivel colectivo | Baja | Exclusión de variables geográficas |
| Organizaciones de consumidores y sociedad civil | Transparencia y defensa | Medio | Media | Pendiente: consulta antes del uso real |

## 2. Tres dimensiones de la responsabilidad
- **Responsibility (obligación):** quien ejecuta la tarea técnica.
- **Accountability (rendición de cuentas):** quien responde por el resultado, lo explica y audita el sistema.
- **Liability (responsabilidad legal):** quien asume las sanciones y el riesgo jurídico.

| Actor (capa) | Responsibility | Accountability | Liability |
|---|---|---|---|
| Proveedor de datos: CFPB (origen) | Procedencia y anonimización de los datos públicos | Calidad del conjunto publicado | Limitada: datos públicos |
| *Data scientist* (origen) | Balancear métricas, auditar y mitigar sesgos | Ante el comité de ética | — |
| Desarrollador (origen) | Código robusto, validación de entradas, integridad | Ante el responsable técnico | — |
| Proveedor del modelo base: bibliotecas abiertas (origen) | Corrección de los algoritmos de scikit-learn y Fairlearn | Comunidad de código abierto | No aplica |
| Fabricante e infraestructura (integración) | Seguridad del entorno de cómputo | Proveedor de la nube o centro de datos | Según contrato |
| Empresa: entidad financiera (integración) | Implantación conforme a las instrucciones de uso (art. 26 RIA) | Dirección y comité de ética (ISO/IEC 42001) | **Sí**: sanciones del RIA y del RGPD, demandas antidiscriminación |
| Institución supervisora (integración) | Vigilancia del mercado | Ante la ciudadanía | — |
| Profesional: persona analista (aplicación) | Revisar cada caso de las franjas B, C y OOD | **Sí**: no confiar ciegamente en la máquina | Disciplinaria, según la política interna |
| Usuario: solicitante (aplicación) | Aportar información veraz | Usar los mecanismos de apelación cuando detecta fallos | — |

## 3. Caso forense: "un algoritmo deniega un préstamo injustamente"
Supongamos una solicitante hispana solvente con propuesta de rechazo (franja C), cuyo rechazo se confirma sin revisión real.

| Dimensión | Actor | Fallo |
|---|---|---|
| Responsibility | *Data scientist* | Si el sesgo provenía de datos no auditados |
| Accountability | Persona analista | Por confirmar sin revisión significativa (*rubber-stamping*) |
| Liability | Entidad financiera | Responde ante el regulador y la persona afectada |

El diseño previene esta cadena de tres formas:
- la franja C exige una justificación escrita;
- se audita la tasa de desacuerdo entre analista y sistema;
- el solicitante recibe una carta con un canal de apelación.

## 4. Trazabilidad: quién, qué, cuándo, por qué y resultado
| Pregunta | Campo del registro de decisiones |
|---|---|
| ¿Quién? | `analista` (persona) y `modelo` + `modelo_sha256` (sistema) |
| ¿Qué? | `entrada_sha256` (huella de los datos), `factores_principales` |
| ¿Cuándo? | `timestamp_utc` y versión del modelo |
| ¿Por qué? | Finalidad: evaluación de solvencia (instrucciones de uso), `franja`, `recomendacion` |
| ¿Resultado? | `probabilidad_aprobacion`, `decision_final` |

**Regla del curso:** que la IA proponga no significa que la IA esté autorizada. El sistema no ejecuta decisiones; solo una persona autorizada puede registrar `decision_final`.
"""


def doc_security(R, K, C, n, pct):
    o, d, mm = C["ood"], C["domain"], C["memorization"]
    return f"""
# 11. Seguridad, privacidad y robustez

## 1. Clasificar y minimizar antes de modelar
| Capa de identidad | Datos del proyecto | Control aplicado |
|---|---|---|
| Datos personales y cuasi-identificadores | No hay nombres ni identificadores directos. Hay cuasi-identificadores: entidad, tramo censal, condado, montos exactos | Se eliminaron la entidad, el tramo censal y el condado. El CFPB redondea los montos y agrupa la edad y la deuda/ingreso en rangos |
| Datos sensibles (art. 9 RGPD) | Origen étnico y racial, sexo, edad | Solo para auditar (art. 4 bis RIA). Nunca entran al modelo ni al registro de decisiones |
| Datos biométricos | Ninguno | No aplica |

**Pregunta de diseño del curso:** ¿este dato mejora materialmente el objetivo o solo aumenta la exposición? Las variables geográficas no mejoran el AUC y empeoran la paridad, por eso se eliminaron.

## 2. Anonimización frente a seudonimización
- **Datos públicos:** HMDA está *modificado* para proteger la privacidad, pero no es anonimización perfecta, por lo que se trata como dato seudonimizado.
- **En producción, seudonimizar y no anonimizar:** el registro de decisiones usa un identificador (`solicitud_id`). Así se pueden explicar decisiones, auditar casos y atender derechos de acceso, rectificación y oposición, cosa que la anonimización completa impediría.

## 3. Arquitectura defensiva del ciclo de vida
| Paso | Estado en el prototipo | Requisito en producción |
|---|---|---|
| Minimizar | Hecho: 16 variables; atributos sensibles separados | Mantener |
| Cifrar | Datos públicos en almacenamiento local | TLS y cifrado en reposo (AES/KMS) del registro de decisiones |
| Aislar | Entorno virtual reproducible | Separar desarrollo y producción; sin datos reales en desarrollo |
| Autorizar | El sistema no decide | Acceso por rol (RBAC); solo analistas registran `decision_final` |
| Validar | **Hecho:** validación de esquema y rangos y detector OOD | Mantener y recalibrar |
| Monitorear | Hecho: PSI, equidad, registros | Tablero mensual y alertas |
| Eliminar | Datos procesados eliminables | Política de retención (mínimo 6 meses de registros, art. 26.6 RIA) |

## 4. Validación de entradas y escalamiento humano (fail-safe)
Toda solicitud con datos fuera de esquema, fuera de rango o fuera de distribución **no recibe recomendación automática**: se escala a revisión humana completa.
- **Despliegue 2025:** se escala el {pct(o['deploy_flag_rate'])} de las solicitudes ({pct(o['deploy_schema_invalid_rate'], 2)} por esquema o rango y {pct(o['deploy_ood_rate'])} por OOD). La proporción es pareja entre grupos étnicos (del {pct(min(o['flag_by_ethnicity'].values()))} al {pct(max(o['flag_by_ethnicity'].values()))}): la abstención no recae sobre un grupo.
- **Calibración de certeza (AUROC del detector):**
  - valores extremos (montos ×20 o ×0,05): {n(o['auroc_extreme'])}, con un {pct(o['extreme_flag_rate'])} de esas solicitudes escaladas;
  - registros con dependencias rotas (columnas permutadas): {n(o['auroc_permuted'])}. Las inconsistencias sutiles entre variables son difíciles de detectar; por eso se mantienen la verificación documental y la revisión humana.

## 5. Cambio de dominio (el pueblo Potemkin estadístico)
El modelo de Arizona se aplicó a {n(d['n'], 0).replace(',000','')} solicitudes de **Nuevo México 2025**, una población con un {pct(d['share_hisp'])} de solicitantes hispanos.

| Indicador | Resultado |
|---|---|
| AUC | {n(d['auc'])}, igual que en Arizona ({n(K['auc_dep'])}). Lo mismo para hispanos ({n(d['auc_hisp'])}) y no hispanos ({n(d['auc_nohisp'])}) |
| ECE | {n(d['ece'])} |
| Tasa de aprobación | Prevista {pct(d['tasa_pred'])}, observada {pct(d['tasa_obs'])}: con el umbral de Arizona el sistema concede {n(K['nm_hist'].aprobaciones - K['nm_thr'].aprobaciones, 0)} créditos menos |
| DIR hispano / no hispano con el umbral de Arizona | Modelo {n(d['DIR_hisp_pred'])}, datos {n(d['DIR_hisp_obs'])} |
| DIR hispano / no hispano **a igual número de créditos** ({n(K['nm_hist'].aprobaciones, 0)}) | Modelo {n(K['nm_cap'].DIR_hisp)}, datos {n(K['nm_hist'].DIR_hisp)}: **amplificación de {n(K['nm_hist'].DIR_hisp - K['nm_cap'].DIR_hisp)} atribuible al modelo** |
| AUROC del detector OOD entre Arizona y Nuevo México | {n(d['auroc_az_vs_nm'])}: la población es parecida y el detector no la distingue |

**Conclusión:** un buen AUC no garantiza un comportamiento justo en otra población. Aun concediendo el mismo número de créditos que la práctica local, el modelo amplía la brecha étnica: recalibrar el umbral al volumen local reduce la amplificación, pero no la elimina. El sistema **no debe usarse fuera de Arizona sin recalibrar y repetir la auditoría**. El detector OOD no basta para advertirlo.

## 6. Auditoría de memorización (privacidad del modelo)
- **Brecha de generalización:** AUC de {n(mm['auc_train'])} en entrenamiento frente a {n(mm['auc_holdout'])} fuera de la muestra (diferencia {n(mm['gap_auc'])}); log-loss de {n(mm['logloss_train'])} frente a {n(mm['logloss_holdout'])}.
- **Ataque de inferencia de membresía por pérdida:** AUC {n(mm['mia_loss_auc'])}.
- **Ataque solo con etiquetas (tipo ALOA, robustez ante ruido):** AUC {n(mm['mia_label_only_auc'])}.
- **Conclusión:** un AUC de 0,5 equivale a adivinar al azar, así que no hay señal de memorización. La regularización (parada temprana, L2 y mínimo de 40 casos por hoja) cumple el requisito ético de regularizar.

## 7. Amenazas del pipeline
| Amenaza | Control |
|---|---|
| Envenenamiento del conjunto de datos | Procedencia oficial, huellas SHA-256 verificadas y revisión de anomalías |
| Extracción o inversión del modelo | La probabilidad exacta solo la ve la persona analista; la carta al solicitante da factores y contrafactual; acceso autenticado y limitado |
| Fuga de datos personales | Las salidas no contienen datos personales; el registro excluye atributos protegidos |
| Manipulación de la solicitud (*gaming*) | Verificación documental de ingresos, montos y valor de la propiedad. Con ruido del 5 % cambia hasta el {pct(K['pert'].tasa_cambio_decision.max())} de las decisiones |
| Inyección de instrucciones (*prompt injection*) | No aplica: el sistema no usa modelos de lenguaje |

## 8. Blueprint del ingeniero de IA ético
| Control | Estado |
|---|---|
| Medir la precisión en el peor subgrupo | Hecho: peor AUC {n(C['worst_group']['auc'])} ({C['worst_group']['grupo']}) frente a {n(C['worst_group']['auc_global'])} global |
| Calibrar la certeza con AUROC para OOD | Hecho, con escalamiento humano |
| Inmunización de datos (*Outlier Exposure*) | No aplica directamente: se formula para redes neuronales con salida *softmax*. El objetivo se cubre con el detector OOD y la abstención |
| Auditoría de memorización | Hecho: sin señal de membresía |
"""


def doc_bias(R, K, C, n, pct):
    fm = C["fm"]
    rows = "\n".join(f"| {r.grupo} vs {r.referencia} | {pct(r.tasa_base_grupo)} / {pct(r.tasa_base_ref)} | {n(r.DIR_paridad_demografica)} | {n(r.delta_TPR)} | {n(r.delta_FPR)} | {n(r.delta_PPV)} |" for r in fm.itertuples())
    sw = C["sweep"]
    swr = "\n".join(f"| {n(r.umbral, 4) if r.elegido else n(r.umbral, 2)}{' (elegido)' if r.elegido else ''} | {pct(r.tasa_aprobacion)} | {pct(r.fpr_sobreendeudamiento)} | {pct(r.fnr_exclusion)} | {pct(r.fnr_hisp)} / {pct(r.fnr_nohisp)} | {n(r.DIR_hisp)} |" for i, r in enumerate(sw.itertuples()) if (round(r.umbral * 1000) % 50 == 0) or r.elegido)
    a = C["asymmetry"]
    capdf = K["cap"].reset_index()
    capdf = capdf[~capdf.politica.isin(["Modelo con su umbral de decisión", "Regresión logística, igual capacidad",
                                         "Boosting sin restricciones, igual capacidad"])]
    cap_rows = "\n".join(f"| {r.politica.replace(', igual capacidad', '').replace(' a igual capacidad que la historia', ' (base)')} | {n(r.solventes_excluidos_FN, 0)} | {n(r.FN_hisp, 0)} | {n(r.FN_nohisp, 0)} | {n(r.aprobados_rechazados_hist_FP, 0)} | {n(r.DIR_hisp)} | {n(r.DIR_mujer)} | {n(r.DIR_mayor74)} | {n(r.exactitud_balanceada)} |" for r in capdf.itertuples())
    wg = C["wg"].head(5)
    wgr = "\n".join(f"| {r.grupo} | {n(r.n, 0)} | {n(r.auc)} | {n(r.exactitud_balanceada)} | {n(r.ece)} |" for r in wg.itertuples())
    return f"""
# 12. Sesgos, métricas de equidad y asimetría del error

## 1. Los algoritmos no son jueces objetivos: taxonomía del sesgo aplicada
| Tipo de sesgo | ¿Presente? | Evidencia | Tratamiento |
|---|---|---|---|
| Histórico | Sí | Brecha observada hispano/no hispano de {n(K['dir_h_obs'])} y brecha condicionada humana OR {n(K['or_hist'])} | El modelo no observa la etnia; se audita la brecha condicionada |
| De representación | Sí | Grupos pequeños (Hawái e islas del Pacífico, n < 700; indígenas, n ≈ 2.900) | Métricas con IC y del peor subgrupo |
| De medición | Sí | Deuda/ingreso publicada en rangos; ingreso declarado; sin puntaje crediticio | Se documenta como limitación |
| De selección y muestreo | Sí | Solo solicitudes decididas; un solo estado | Validación en Nuevo México; advertencia de alcance |
| De etiqueta | **Sí, crítico** | La etiqueta es la *decisión humana*, no el pago efectivo del crédito | La brecha condicionada separa sesgo de etiqueta y diferencias financieras |
| Algorítmico | Bajo | Optimizar la pérdida global podría ignorar minorías | AUC por grupo entre {n(C['wg'].auc.min())} y {n(C['wg'].auc.max())} |
| De datos (proxies) | Sí | Las variables financieras permiten inferir la etnia (AUC {n(K['proxy_auc'])}) y la geografía también ({n(K['proxy_geo'])}) | Geografía excluida; auditoría de proxies |

## 2. La falacia de la ceguera
Eliminar la etnia del modelo (*fairness through unawareness*) **no elimina el sesgo**: el atributo sensible no está en X, pero P(etnia | X) sigue siendo informativa (AUC {n(K['proxy_auc'])}). Por eso la etnia se conserva para auditar y no se oculta.

## 3. Matriz de métricas y teorema de imposibilidad
| Contraste | Tasa base (grupo / referencia) | Paridad demográfica (DIR) | ΔTPR (igualdad de oportunidades) | ΔFPR (*equalized odds*) | ΔPPV (paridad predictiva) |
|---|---|---|---|---|---|
{rows}

Las tasas base difieren (por ejemplo, {pct(fm.iloc[0].tasa_base_grupo)} frente a {pct(fm.iloc[0].tasa_base_ref)}). Por lo tanto, es **matemáticamente imposible** igualar a la vez las tres métricas.

**Elección explícita:**
- **Igualdad de oportunidades (ΔTPR) como métrica rectora**, porque el daño más grave en el crédito es excluir a quien es solvente.
- **Piso legal DIR ≥ 0,80** (regla de los cuatro quintos).
- **Paridad condicionada** a variables financieras.

Se descarta forzar la paridad demográfica porque obligaría a aprobar créditos con riesgo de sobreendeudamiento.

## 4. Desempeño en el peor subgrupo
| Grupo (5 peores por AUC) | n | AUC | Exactitud balanceada | ECE |
|---|---|---|---|---|
{wgr}

## 5. La asimetría del error: no todos los fallos cuestan lo mismo
- **Falso positivo:** recomendar aprobar a quien fue rechazado históricamente. **Costo: sobreendeudamiento** del solicitante y pérdida para la entidad.
- **Falso negativo:** recomendar rechazar a quien fue aprobado históricamente. **Costo: exclusión** del acceso a la vivienda.

En el umbral elegido ({n(a['threshold'], 3)}):
- hay {n(a['fp'], 0).replace(',000','')} falsos positivos (FPR {pct(a['fpr'])}) y {n(a['fn'], 0).replace(',000','')} falsos negativos (FNR {pct(a['fnr'])});
- **la exclusión errónea afecta más a los solicitantes hispanos** (FNR {pct(a['fnr_hisp'])} frente a {pct(a['fnr_nohisp'])}). Por eso toda propuesta de rechazo pasa por revisión humana obligatoria.

| Umbral | Tasa de aprobación | FPR (sobreendeudamiento) | FNR (exclusión) | FNR hispano / no hispano | DIR hispano |
|---|---|---|---|---|---|
{swr}

Elegir el umbral es una **declaración de valores morales**, no un problema de ingeniería. El umbral elegido reproduce la permisividad histórica: no traslada el riesgo de sobreendeudamiento a los solicitantes ni aumenta la exclusión.

## 6. Justicia (sistémica) frente a equidad (matemática)
- **Equidad matemática:** el modelo no trata distinto a perfiles financieramente equivalentes (OR {n(K['or_mod'])}).
- **Justicia sistémica:** queda una brecha estructural de ahorro y endeudamiento que **no puede programarse como salida del modelo**. Las respuestas sociotécnicas son tres:
  - intervención en el pipeline (auditoría y mitigación evaluadas);
  - métricas contextuales, según el costo del falso negativo frente al falso positivo;
  - supervisión humana con contestabilidad.

Además, la entidad puede ofrecer **programas de apoyo al pago inicial** fuera del modelo.

## 7. Comparación a igual capacidad: el mismo número de créditos
Una política "más equitativa" solo puede atribuirse a la equidad si se compara con la línea base **concediendo exactamente el mismo número de créditos**. Si no, la mejora de una brecha puede esconder dos cosas:
- más personas solventes excluidas en total;
- un simple cambio en el volumen aprobado.

Por eso todas las estrategias se comparan aquí con los **{n(K['k_obs'], 0)} créditos** que se concedieron en 2025, y se reportan **conteos absolutos**, no solo tasas.

| Política (todas con {n(K['k_obs'], 0)} créditos) | Solventes excluidos | Hispanos excluidos | No hispanos excluidos | Aprobados que la historia rechazó | DIR hispano | DIR mujer | DIR mayor de 74 | Exactitud balanceada |
|---|---|---|---|---|---|---|---|---|
{cap_rows}

Con el mismo número de créditos que la historia, cada aprobación indebida implica una exclusión indebida. Por eso las columnas de solventes excluidos y de aprobados que la historia rechazó coinciden.

Lectura:
- **Modelo base:** con el mismo volumen que la historia no amplifica la brecha étnica ({n(K['cap_base'].DIR_hisp)} frente a {n(K['cap_hist'].DIR_hisp)}), pero sí la de mujeres y mayores de 74 años.
- **Reponderación:** mejora levemente todo ({n(K['cap_base'].solventes_excluidos_FN - K['cap_rw'].solventes_excluidos_FN, 0)} solventes excluidos menos, DIR {n(K['cap_rw'].DIR_hisp)}). Es una mejora marginal, sin costo.
- **Gradiente exponenciado:** sube la paridad a {n(K['cap_eg'].DIR_hisp)}, pero **excluye a {n(K['cap_eg'].solventes_excluidos_FN - K['cap_base'].solventes_excluidos_FN, 0)} solicitantes solventes más** que el modelo base. Baja {n(K['cap_base'].FN_hisp - K['cap_eg'].FN_hisp, 0)} exclusiones hispanas a costa de {n(K['cap_eg'].FN_nohisp - K['cap_base'].FN_nohisp, 0)} no hispanas. La brecha se cierra sobre todo porque empeora la situación de los no hispanos, más que por la mejora de los hispanos.
- **Umbrales por grupo:** logran la paridad ({n(K['cap_gt'].DIR_hisp)}) redistribuyendo errores: {n(K['cap_base'].FN_hisp - K['cap_gt'].FN_hisp, 0)} exclusiones hispanas menos y {n(K['cap_gt'].FN_nohisp - K['cap_base'].FN_nohisp, 0)} no hispanas más ({n(K['cap_gt'].solventes_excluidos_FN - K['cap_base'].solventes_excluidos_FN, 0)} más en total). Además usan la etnia en cada decisión y empeoran el DIR de mayores de 74 años ({n(K['cap_gt'].DIR_mayor74)}).
- **Con su umbral:** el modelo concede {n(K['k_gap'], 0)} créditos menos que la práctica de 2025. Por eso las brechas medidas con ese umbral (DIR mayor de 74 de {n(K['dir_74'])}) son algo mayores que a igual capacidad. Ese efecto de volumen se corrige recalibrando el umbral.
"""


def doc_transparency_oversight(R, K, C, n, pct):
    x = C["xai_quality"]
    b = K["bands"]
    return f"""
# 13. Transparencia, explicabilidad y supervisión humana

## 1. Los cinco niveles de transparencia y sus audiencias
| Nivel | Objetivo | Artefacto del proyecto | Audiencia |
|---|---|---|---|
| Trazabilidad | Reconstruir la historia del sistema | `logs/runs.jsonl`, huellas SHA-256, registro de decisiones | Ingeniería y cumplimiento |
| Auditabilidad | Certificar el cumplimiento | Anexo de verificación, matriz 00, ALTAI | Auditores externos y reguladores |
| Transparencia | Informar la naturaleza del sistema | Fichas del modelo y de los datos, instrucciones de uso | Público y solicitantes |
| Interpretabilidad | Entender la mecánica | Restricciones monótonas, odds ratios de la regresión logística | Ciencia de datos |
| Explicabilidad | Justificar decisiones individuales | SHAP local, contrafactual y carta | Solicitantes y analistas |

## 2. Calidad de las explicaciones (evaluación operativa de la XAI)
| Criterio | Prueba | Resultado |
|---|---|---|
| Concisión | Proporción de la influencia explicada por 3 factores | {pct(x['concision_top3_share'])} |
| Robustez | Correlación de Spearman de los SHAP con dos fondos distintos | {n(x['robustness_spearman'])}. Top-3 idéntico en el {pct(x['robustness_top3_identical'])} de los casos: la carta presenta factores, no un ranking exacto |
| Fidelidad (local y global) | Prueba de eliminación: Δ log-odds al reemplazar los 3 factores principales frente a 3 al azar | {n(x['fidelity_delta_top3'])} frente a {n(x['fidelity_delta_random3'])} (**×{n(x['fidelity_ratio'], 1)}**) |
| Aditividad | Base + suma de SHAP = salida del modelo | Error < 10⁻¹³ |

*La explicabilidad sin fidelidad es relaciones públicas algorítmicas.* Las pruebas muestran que las explicaciones reflejan lo que el modelo realmente usa.

Contrafactuales plausibles y accionables:
- solo varían el monto o la deuda/ingreso;
- nunca la edad ni atributos inmutables;
- existe un cambio accionable en el {pct(K['cf_feasible'])} de los rechazos propuestos.

## 3. La paradoja de la explicación
Las explicaciones demasiado técnicas generan sobrecarga y rechazo. Por eso la carta al solicitante:
- usa lenguaje claro;
- muestra tres factores y una acción concreta;
- no presenta valores SHAP ni gráficos técnicos.

La persona analista sí recibe el detalle técnico.

## 4. Posición del humano frente al algoritmo
| Configuración | ¿Se usa? | Motivo |
|---|---|---|
| Human-in-the-loop (HITL) | **Sí**, para la concesión de crédito | El curso lo exige para el crédito: una denegación hipotecaria altera la trayectoria vital |
| Human-on-the-loop (HOTL) | Solo en el seguimiento agregado | El comité de ética puede suspender el sistema |
| Human-out-of-the-loop (HOOTL) | **No** | Prohibido por diseño (art. 22 RGPD) |

En la matriz de calibración de la autonomía del curso, la decisión está en el cuadrante **HITL estricto**: alto impacto y alta necesidad de contexto.

## 5. Revisión humana significativa (criterios del EDPB)
| Criterio | Medida |
|---|---|
| No a la aprobación automática sin revisión (*rubber-stamping*) | Revisión **a ciegas** en la franja B: la persona analista registra su valoración antes de ver la recomendación |
| Acceso a la información | La persona analista ve probabilidad, factores, contrafactual y alertas OOD |
| Capacidad real de modificar | Puede apartarse siempre; el desacuerdo queda registrado sin penalización |
| Procedimientos y recursos | Capacitación, tiempo asignado por caso y segunda revisión en apelaciones |

**Indicadores de seguimiento:**
- tasa de desacuerdo entre analista y sistema (una tasa cercana a 0 % indica sesgo de automatización);
- tiempo medio por caso;
- tasa de apelaciones aceptadas.

## 6. Sesgo de automatización y pérdida de habilidades
- **Dependencia excesiva:** casos de control con respuesta conocida y auditoría de concordancia trimestral.
- **Pérdida de habilidades (*deskilling*):** una fracción mensual de casos se evalúa sin apoyo del sistema, para mantener el criterio experto ante casos límite.
- **Distribución del trabajo:** franja A {pct(b.loc['A','participacion'])}, B {pct(b.loc['B','participacion'])}, C {pct(b.loc['C','participacion'])}, más un {pct(C['ood']['deploy_flag_rate'])} escalado por validación u OOD.
"""


def doc_social(R, K, C, n, pct):
    return f"""
# 14. Impacto social y riesgos

## 1. Impacto en las personas y en la sociedad
- **Acceso a la vivienda e inclusión financiera:**
  - el sistema no reduce la tasa de aprobación respecto de la práctica histórica;
  - elimina la brecha no explicada de las decisiones humanas (OR {n(K['or_hist'])} → {n(K['or_mod'])}).
- **Desigualdad estructural:**
  - reproduce la brecha que explican las diferencias de ahorro y deuda (DIR {n(K['dir_h'])});
  - no debe presentarse como neutral, porque automatizarla a escala podría consolidarla;
  - por eso se acompaña de seguimiento y de propuestas de política fuera del modelo.
- **Personas mayores y mujeres:** sufren una leve amplificación de la brecha, que persiste a igual número de créditos ({n(K['cap_base'].DIR_mayor74)} y {n(K['cap_base'].DIR_mujer)} frente a {n(K['cap_hist'].DIR_mayor74)} y {n(K['cap_hist'].DIR_mujer)}). La alerta para mayores de 74 años está activa y sus rechazos tienen segunda revisión.
- **Confianza:** la contestabilidad (explicación más apelación) y la transparencia sobre los compromisos elegidos son la base de la confianza, más que la precisión.
- **Riesgo territorial:** en otra población, Nuevo México, la brecha étnica se amplía incluso concediendo los mismos créditos que la práctica local ({n(K['nm_cap'].DIR_hisp)} frente a {n(K['nm_hist'].DIR_hisp)}). Trasladar el sistema sin auditar dañaría a comunidades enteras.

## 2. Impacto en el trabajo
Según la evidencia que revisa el curso sobre el mercado laboral:
- la IA tiende a congelar la contratación de nivel inicial más que a provocar despidos;
- la automatización prolongada erosiona el criterio experto.

Para este sistema:
- **Analistas:** el sistema concentra su trabajo en los casos difíciles: el {pct(K['bands'].loc['B','participacion'] + K['bands'].loc['C','participacion'])} de las solicitudes requiere revisión completa.
- **Compromisos:**
  - mantener puestos de análisis con formación continua;
  - no reducir la contratación de analistas junior sin evaluar su efecto;
  - medir el desplazamiento de tareas.

## 3. Impacto ambiental
El pipeline completo consumió **{n(K['energy_wh'], 1)} Wh** ({n(K['co2_g'], 1)} g CO₂e, estimación de codecarbon con la red eléctrica de Bolivia). Es un costo ecológico mínimo frente a modelos masivos.

## 4. Riesgos principales (resumen del registro, documento 04)
| Riesgo | Nivel residual |
|---|---|
| Reproducción del sesgo histórico de las etiquetas | Medio |
| Amplificación para mujeres y mayores | Medio, con alerta activa |
| Exclusión errónea mayor en hispanos (FNR {pct(C['asymmetry']['fnr_hisp'])} frente a {pct(C['asymmetry']['fnr_nohisp'])}) | Medio, mitigado por revisión obligatoria |
| Uso fuera del dominio sin recalibrar | Alto, mitigado con prohibición expresa |
| Sesgo de automatización de analistas | Medio |
| Decisiones automatizadas (art. 22 RGPD) | Bajo |
| Memorización y fuga de datos | Bajo |
| Datos anómalos o manipulados | Bajo o medio, mitigado con validación OOD y verificación documental |
"""


def doc_verdict(R, K, C, n, pct):
    return f"""
# 15. Conclusión: ¿debería desplegarse el sistema?

| Modalidad de uso | Veredicto | Motivo |
|---|---|---|
| Decisión totalmente automatizada (HOOTL) | **No** | Alto riesgo, art. 22 RGPD, asimetría del error contra solicitantes hispanos (FNR {pct(C['asymmetry']['fnr_hisp'])} frente a {pct(C['asymmetry']['fnr_nohisp'])}) |
| Herramienta de apoyo con supervisión humana (HITL), en Arizona | **Sí, con condiciones** | Desempeño fuera de tiempo (AUC {n(K['auc_dep'])}), sin brecha condicionada, regla 4/5 cumplida, explicaciones fieles, sin memorización |
| Uso en otra población (por ejemplo, Nuevo México) sin recalibrar | **No** | Aun con el mismo número de créditos, la brecha étnica se amplía ({n(K['nm_cap'].DIR_hisp)} frente a {n(K['nm_hist'].DIR_hisp)} observada) |

## Condiciones obligatorias para el despliegue
1. Supervisión humana en las franjas B y C y en todo caso escalado por validación u OOD, con revisión a ciegas en la franja B.
2. Ningún rechazo sin justificación escrita, carta de explicación y canal de apelación con segunda persona analista.
3. Seguimiento mensual de equidad:
   - suspensión si un DIR baja de 0,80;
   - alerta si la brecha se amplía más de 0,05;
   - la alerta para mayores de 74 años está **activa** desde la línea base, con segunda revisión obligatoria;
   - se vigilan además el FNR de solicitantes hispanos y el DIR de mujeres.
4. Recalibración del umbral para conceder el mismo volumen de créditos que la práctica vigente (en 2025 el modelo concedería {n(K['k_gap'], 0)} menos), y nueva auditoría completa antes de usarlo en otro territorio o con nuevas variables. Toda política de equidad se evalúa a igual número de créditos, con conteos de personas excluidas.
5. Incorporar el puntaje crediticio y el historial de pagos, con una nueva auditoría, para reducir el sesgo de etiqueta y de variable omitida.
6. Consulta previa con organizaciones de consumidores y representantes de los grupos afectados.
7. Pruebas adversariales dirigidas (*gaming*) y verificación documental de los datos declarados.
8. Sistema de gestión de IA (ISO/IEC 42001) con comité de ética, registros conservados al menos seis meses y control de acceso por rol.

**Síntesis:** el sistema es **éticamente desplegable solo como apoyo a la decisión humana, dentro de su dominio y bajo gobernanza activa**. Su valor ético no está en el modelo, sino en el conjunto de controles que lo rodean. *La equidad no es un plugin estadístico; es un compromiso continuo con el diseño responsable.*
"""
