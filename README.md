# Auditoría ética de IA en el crédito hipotecario

[![Pruebas](https://github.com/Wylewis/AuditoriaEticaCreditoHipotecario/actions/workflows/tests.yml/badge.svg)](https://github.com/Wylewis/AuditoriaEticaCreditoHipotecario/actions/workflows/tests.yml)

Proyecto final de *Aspectos Éticos y Sociales de la Inteligencia Artificial* y artículo científico para la Revista 3i.

Se audita, de punta a punta y con datos reales, un modelo de IA que **reproduce las decisiones históricas de aprobación hipotecaria** de Arizona. Los marcos de referencia son:

- Reglamento de IA (UE) 2024/1689, modificado por el Reglamento (UE) 2026/1744;
- RGPD;
- Directiva 2014/17/UE;
- Carta de Derechos Fundamentales de la UE;
- HLEG/ALTAI;
- el marco ético del curso.

## Qué mide el modelo y qué no

- **Etiqueta:** `approved = 1` si el prestamista originó el préstamo (`action_taken = 1`) y 0 si lo rechazó (`action_taken = 3`).
- **No mide pago, mora, impago ni solvencia:** HMDA no contiene esa información.
- **Lectura del AUC:** un AUC alto significa que el modelo imita bien la práctica histórica, con sus sesgos.
- **Lectura de las discordancias:** un "rechazo discordante" (aprobado por la práctica, rechazado por el modelo) puede ser un error o una corrección, y no se puede saber sin datos de pago.
- **Veredicto:** **no desplegable para decidir créditos en su estado actual**, pero sí utilizable hoy sin decidir sobre nadie (`governance/15_veredicto_de_despliegue.md`):
  - **segunda revisión humana de rechazos:** señala el 10,8 % de los rechazos cuyo perfil la práctica aprueba casi siempre, con un complemento por grupo para no heredar el sesgo del modelo;
  - **tablero mensual de equidad;**
  - **hoja de ruta de tres fases** hacia un apoyo a la decisión.

## Entregables

| Entregable | Ubicación |
|---|---|
| **Informe de auditoría ética** (rúbrica de 100 puntos; sección 8: registro de cambios tras la revisión) | `report/Informe_auditoria_etica_IA_credito_hipotecario.docx` y `.pdf` |
| **Respuesta a la revisión SIRA** (mismo formato del informe del revisor: hallazgos M1–M12 y m1–m12 con su corrección y evidencia) | `report/Respuesta_revision_SIRA_Auditoria_Etica_Credito_Hipotecario.docx` y `.pdf` |
| Artículo científico (plantilla Revista 3i) | `article/Articulo_Revista3i_Auditoria_etica_IA_credito.docx` y `.pdf` |
| Anexo de verificación (logs, corridas, entrenamiento, huellas, tablas) | `annex/Anexo_verificacion_auditoria_IA_credito.docx` y `.pdf` |
| Documentos de gobernanza (00–08 marco europeo; 09–15 marco del curso) | `governance/` |
| Registro de corridas y logs de cada etapa | `logs/runs.jsonl`, `logs/<run_id>__<etapa>.log` |
| Registro de decisiones simulado (art. 12) | `logs/decision_log_sample.jsonl` |
| Modelos entrenados y registro con SHA-256 | `models/` |
| Tablas de resultados agregados | `results/tables/` |
| Pruebas automáticas e integración continua | `tests/`, `.github/workflows/tests.yml` |

## Datos y privacidad

**Fuente:** HMDA Public Data, publicada por el Consumer Financial Protection Bureau (CFPB) y listada en data.gov (https://catalog.data.gov/dataset/hmda-public-data-starting-in-2017).
- El CFPB la modifica para proteger la privacidad (*modified LAR*).
- Aquí se trata como dato seudonimizado.

**Muestras:**
- Arizona 2024: desarrollo del modelo.
- Arizona 2025: evaluación temporal del modelo congelado, más análisis exploratorios de mitigación y supervisión.
- Nuevo México 2025: evaluación externa, no usada en ninguna decisión.

**Qué no se publica:** los registros individuales (CSV brutos, parquet procesados y muestras con atributos protegidos). Están en `.gitignore` y se purgaron del historial de Git. Se publican solo el código, los resultados agregados, los registros de corrida y las huellas SHA-256 (`data/raw/provenance.json`), que permiten verificar que una nueva descarga es idéntica.

**Eliminación local:** `scripts/purge_local_data.sh` borra los datos locales al terminar.

## Cómo reproducir

```bash
./run_all.sh
```

El script hace lo siguiente:
- crea el entorno con `uv` si está instalado o, si no, con `python3.12 -m venv` y `pip`, usando las versiones exactas de `requirements.txt`;
- descarga los datos de la API del CFPB;
- ejecuta las 10 etapas;
- regenera el artículo, el informe y el anexo;
- corre las pruebas automáticas.

Instalación de uv (opcional): https://docs.astral.sh/uv/

Para correr solo las pruebas:

```bash
.venv/bin/python -m pytest -q tests
```

## Etapas del pipeline (`src/`)

| Etapa | Script | Contenido |
|---|---|---|
| 1 | `s01_download.py` | Descarga, procedencia y SHA-256 |
| 2 | `s02_prepare.py` | Población, etiqueta, minimización, fugas y división |
| 3 | `s03_train.py` | Regresión logística, GAM, boosting monótono y sin restricciones; 32 configuraciones; regla de selección documentada (sin preregistro independiente) |
| 4 | `s04_fairness.py` | DIR con IC (0,80 como alerta heurística), EOD, asociación condicionada, efectos fijos de entidad y condado, E-value, calibración por grupo, proxies |
| 5 | `s05_mitigation.py` | Reponderación, gradiente exponenciado y umbrales por grupo |
| 6 | `s06_explain.py` | SHAP post hoc, descomposición de brechas, contrafactuales indicativos, monotonía |
| 7 | `s07_robustness.py` | Integridad, determinismo, PSI y perturbaciones |
| 8 | `s08_oversight.py` | Franjas de supervisión, análisis de capacidad y registro de decisiones simulado |
| 9 | `s09_course_audit.py` | Matriz de métricas, peor subgrupo, discordancias, OOD, Nuevo México, membresía, extracción, validación agrupada por entidad, calidad XAI, comparación a igual capacidad con IC y matriz de errores por grupo |
| 10 | `s10_governance.py` + `governance_course.py` | Matriz de trazabilidad con niveles de evidencia, fichas, riesgos, FRIA, DPIA, ALTAI, instrucciones, marco del curso y veredicto |

## Principios de diseño

- **La etiqueta define el objeto:** no se hace ninguna afirmación sobre solvencia.
- **Igual capacidad:** toda política se compara con el **mismo número de aprobaciones** que la práctica (172.614 en 2025), con conteos absolutos e intervalos bootstrap.
- **Atributos protegidos:** nunca entran al modelo; solo se usan para auditar (RIA art. 4 bis).
- **Asociación, no causalidad:** la brecha condicionada se reporta como asociación, con sensibilidad a efectos fijos y a variables omitidas.
- **Niveles de evidencia:** cada control se clasifica como verificable, parcial, diseñado o no satisfecho, en lugar de "cumple".
- **Cifras sin intervención manual:** las cifras de los documentos se leen de los resultados al construirlos.

## Autoría

- **Autor:** Diego Lewensztain (diego.lewensztain@ucb.edu.bo).
- **Carrera:** Ingeniería en Inteligencia Artificial, Universidad Católica Boliviana "San Pablo", Bolivia.
- **Asignatura:** Aspectos Éticos y Sociales de la Inteligencia Artificial.
- **Docente:** M.Sc. Edgar Jaldin Torrico.

El autor diseñó y auditó el sistema; el código y los registros permiten repetir la auditoría de forma independiente.

## Licencia

El código se publica con licencia MIT (`LICENSE`). Los datos HMDA no se redistribuyen y se obtienen de la fuente oficial. El artículo se publica bajo CC BY 4.0, según la plantilla de la revista.

Queda fuera del repositorio `models/MIT_expgrad_dp.joblib` (266 MB, supera el límite de GitHub). Se regenera de forma determinista con `src/s05_mitigation.py` y su huella SHA-256 está en `logs/runs.jsonl`.
