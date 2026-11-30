# Auditoría ética de IA en el crédito hipotecario

Proyecto para el concurso de aspectos éticos de la inteligencia artificial y artículo científico para la Revista 3i (UPDS).

Se construye un sistema de IA que recomienda aprobar o rechazar solicitudes de crédito hipotecario y se lo somete, de punta a punta, al marco ético y normativo europeo:

- Reglamento de IA (UE) 2024/1689, régimen de **alto riesgo** del Anexo III 5.b, en su versión modificada por el Reglamento (UE) 2026/1744.
- Directrices del HLEG y autoevaluación ALTAI.
- RGPD.
- Directiva 2014/17/UE.
- Carta de Derechos Fundamentales de la UE.

## Entregables

| Entregable | Ubicación |
|---|---|
| **Informe de auditoría ética** (proyecto final del curso, organizado según la rúbrica de 100 puntos) | `report/Informe_auditoria_etica_IA_credito_hipotecario.docx` |
| Artículo científico (plantilla Revista 3i, 12 páginas) | `article/Articulo_Revista3i_Auditoria_etica_IA_credito.docx` |
| Anexo de verificación (logs, corridas, entrenamiento, huellas, gobernanza) | `annex/Anexo_verificacion_auditoria_IA_credito.docx` |
| Documentos de gobernanza y cumplimiento (00–08 marco europeo; 09–15 marco del curso) | `governance/` |
| Registro de corridas (estructurado) | `logs/runs.jsonl` |
| Logs legibles de cada etapa | `logs/<run_id>__<etapa>.log` |
| Registro de decisiones de muestra (art. 12) | `logs/decision_log_sample.jsonl` |
| Emisiones de CO₂ (codecarbon) | `logs/emissions.csv` |
| Modelos entrenados y registro con SHA-256 | `models/` |
| Tablas de resultados | `results/tables/` |
| Propuesta inicial aprobada | `00_propuesta_tema_dataset.md` |

## Datos

**HMDA Public Data**, publicada por el Consumer Financial Protection Bureau (CFPB) y listada en data.gov:
https://catalog.data.gov/dataset/hmda-public-data-starting-in-2017

- Se usan los datos de Arizona: 2024 para desarrollar el modelo y 2025 como despliegue simulado fuera de tiempo.
- Solo se incluyen solicitudes aprobadas o rechazadas.
- La descarga sale de la API oficial y no requiere registro.

## Cómo reproducir

```bash
./run_all.sh
```

- Crea el entorno con `uv` (Python 3.12 y versiones exactas de `requirements.txt`), si no existe.
- Ejecuta las 10 etapas.
- Regenera el artículo y el anexo.

Para volver a descargar los datos desde la API:

```bash
./run_all.sh --fresh
```

## Etapas del pipeline (`src/`)

| Etapa | Script | Exigencia europea |
|---|---|---|
| 1 | `s01_download.py`: descarga, procedencia y SHA-256 | RIA art. 10, 12 |
| 2 | `s02_prepare.py`: población, minimización, fugas y división | RIA art. 10; RGPD art. 5 |
| 3 | `s03_train.py`: 3 modelos, validación cruzada de 5 pliegues, 28 configuraciones y regla de selección fijada de antemano | RIA art. 11, 15 |
| 4 | `s04_fairness.py`: DIR, 4/5, EOD, bootstrap, chi-cuadrado, brecha condicionada y proxies | RIA art. 10.2.f; Carta art. 21 |
| 5 | `s05_mitigation.py`: reponderación, gradiente exponenciado y umbrales por grupo | RIA art. 10.2.g |
| 6 | `s06_explain.py`: SHAP, descomposición de brechas, contrafactuales y monotonía | RIA art. 13, 86; RGPD art. 22 |
| 7 | `s07_robustness.py`: integridad, determinismo, PSI y perturbaciones | RIA art. 15 |
| 8 | `s08_oversight.py`: franjas de supervisión humana y registro de decisiones | RIA art. 12, 14, 26 |
| 9 | `s09_course_audit.py`: pruebas del marco ético del curso (matriz DP/EO/PPV, peor subgrupo, asimetría del error, validación de entradas y OOD, cambio de dominio a Nuevo México, inferencia de membresía, calidad XAI) | Curso caps. 1–8 |
| 10 | `s10_governance.py` (+ `governance_course.py`): matriz de trazabilidad, fichas, riesgos, FRIA, DPIA, ALTAI, instrucciones de uso, marco del curso, stakeholders, seguridad, sesgos, supervisión humana, impacto social y veredicto | RIA, RGPD, HLEG, UNESCO, NIST, curso |

## Marco ético del curso

El proyecto sigue el marco de *Aspectos Éticos y Sociales de la IA*:
- 10 principios en equilibrio dinámico;
- recomendación de la UNESCO de 2021;
- NIST AI RMF;
- teorema de imposibilidad de la equidad;
- asimetría del error;
- taxonomía de sesgos;
- HITL, HOTL y HOOTL;
- responsibility, accountability y liability;
- seguridad, privacidad y robustez.

Los documentos 09 a 15 de `governance/` y el informe de auditoría aplican ese marco con cifras reales. El veredicto es desplegable solo como apoyo HITL en Arizona, con 8 condiciones.

## Principios de diseño ético

- Los atributos protegidos (etnia, raza, sexo y edad) **nunca** entran al modelo; solo se usan para auditar (RIA art. 4 bis, antes art. 10.5, según el Reglamento (UE) 2026/1744).
- Las variables geográficas, que funcionan como proxy étnico, se excluyen tras demostrar experimentalmente que no aportan precisión y empeoran la equidad.
- El sistema **recomienda, no decide**: todo rechazo pasa por revisión humana y se acompaña de una explicación con un contrafactual accionable.
- Toda política de equidad se compara con el **mismo número de créditos** que la práctica real (172.614 en 2025) y se reportan **conteos absolutos** de personas excluidas, no solo tasas. Así, una mejora en la brecha no puede esconder más exclusiones totales ni un simple cambio de volumen.
- Todas las cifras del artículo se leen de los resultados al construir el documento; no hay números copiados a mano.

## Autoría

- **Autor:** Diego Lewensztain (diego.lewensztain@ucb.edu.bo).
- **Carrera:** Ingeniería en Inteligencia Artificial, Universidad Católica Boliviana "San Pablo".
- **Asignatura:** Aspectos Éticos y Sociales de la Inteligencia Artificial.
- **Docente:** M.Sc. Edgar Jaldin Torrico.

## Qué incluye este repositorio

Incluye:
- código;
- datos descargados con sus huellas SHA-256;
- datos procesados;
- modelos;
- logs de cada corrida;
- tablas de resultados;
- documentos de gobernanza;
- artículo, informe y anexo, en .docx y .pdf.

Queda fuera `models/MIT_expgrad_dp.joblib` (266 MB), porque supera el límite de 100 MB por archivo de GitHub. Es un modelo de mitigación descartado. Se regenera de forma determinista con `src/s05_mitigation.py` y su huella SHA-256 está registrada en `logs/runs.jsonl`.
