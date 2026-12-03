# 00. Matriz de trazabilidad ético-normativa

**Objeto auditado.** Un modelo que reproduce la **decisión histórica de aprobación** de los prestamistas de Arizona (préstamo originado = 1, rechazo = 0). HMDA no contiene pago, mora ni impago, por lo que nada en esta matriz se refiere a solvencia.

**Niveles de evidencia** (no se usa "cumple"):
- **Evidencia verificable:** cifra o control reproducible por el pipeline o por pruebas automáticas.
- **Evidencia parcial:** verificado con limitaciones declaradas (autoevaluación, etiqueta sesgada, datos simulados).
- **Diseñado, no verificado en operación:** procedimiento documentado que solo puede comprobarse en una operación real.
- **No satisfecho:** la evidencia muestra que la exigencia no se satisface.
- **Fuera de alcance:** obligación de un proveedor que comercialice el sistema.

| Marco y artículo | Exigencia | Evidencia | Resultado | Nivel |
|---|---|---|---|---|
| RIA art. 5 | Ausencia de prácticas prohibidas | 01_clasificacion_riesgo_y_practicas_prohibidas.md | Ninguna práctica del art. 5.1 aplica, incluidas las letras ba) y bb) añadidas en 2026 (análisis documental del autor) | Evidencia parcial |
| RIA art. 6 y Anexo III 5.b | Clasificación de riesgo | 01_clasificacion_riesgo_y_practicas_prohibidas.md | Prototipo de investigación (art. 2.6 y 2.8). Si se usara en decisiones de crédito sería de alto riesgo | Evidencia parcial |
| RIA art. 9 | Gestión de riesgos | 04_gestion_de_riesgos.md | 15 riesgos con controles; riesgo residual global NO aceptable para despliegue | Diseñado, no verificado en operación |
| RIA art. 10.2 y 10.3 | Pertinencia y calidad de los datos para la finalidad | 02_ficha_del_dataset.md | 206.072 + 219.493 solicitudes reales; faltantes y fugas documentados. La etiqueta es la decisión histórica, no el pago: los datos NO son pertinentes para evaluar solvencia | Evidencia parcial |
| RIA art. 10.2.f-g | Examen y mitigación de sesgos | fairness_contrasts.csv; equal_capacity_comparison.csv; conditional_gap_sensitivity.csv | 13 contrastes con IC 95 %; comparación a igual número de aprobaciones con IC; sensibilidad con efectos fijos y E-value. Todas las métricas condicionadas a Y miden concordancia con una práctica que puede estar sesgada | Evidencia parcial |
| RIA art. 4 bis (antes 10.5) | Categorías especiales solo para detectar sesgos, sin transmisión, con acceso restringido y eliminación | 06_evaluacion_impacto_proteccion_datos.md; .gitignore; scripts/purge_local_data.sh | Atributos fuera del modelo. Los registros individuales ya no se publican y se purgó el historial del repositorio; tratamiento local con script de eliminación. La versión pública anterior los incluía (incidente documentado) | Evidencia parcial |
| RIA art. 11 y Anexo IV | Documentación técnica | 03_ficha_del_modelo.md; anexo de verificación; tests/; CI | Pipeline reproducible, registros SHA-256, pruebas automáticas e integración continua | Evidencia verificable |
| RIA art. 12 | Registro de eventos | logs/runs.jsonl; decision_log_sample.jsonl | Corridas registradas con huellas; el registro de decisiones es una simulación sin analistas reales | Evidencia parcial |
| RIA art. 13 | Transparencia e instrucciones de uso | 08_instrucciones_de_uso_y_explicacion.md | Finalidad limitada a investigación y auditoría; uso para decidir créditos expresamente excluido | Diseñado, no verificado en operación |
| RIA art. 14 | Supervisión humana | oversight_bands.csv; oversight_capacity.csv | Franjas diseñadas: revisión completa del 54,0 % de los casos (≈ 482 horas de analista por cada 1.000 solicitudes con supuestos explícitos). Sin estudio con analistas ni medición del sesgo de automatización | Diseñado, no verificado en operación |
| RIA art. 15 | Precisión, robustez y ciberseguridad | performance.csv; psi_drift.csv; perturbation.csv; 11_seguridad_privacidad_y_robustez.md | AUC 0,859 para reproducir decisiones de 2025; PSI 0,015; OOD; modelo de amenazas; prueba de extracción | Evidencia parcial |
| RIA art. 27 | Evaluación de impacto en derechos fundamentales | 05_evaluacion_impacto_derechos_fundamentales.md | Autoevaluación sin consulta a personas afectadas; concluye que el impacto residual no es aceptable para uso real | Evidencia parcial |
| RIA art. 86 y RGPD art. 15.1.h | Explicación de decisiones individuales | local_explanations.json; carta modelo | Explicación SHAP post hoc y contrafactual indicativo; sin estudio de comprensión con solicitantes | Diseñado, no verificado en operación |
| RIA arts. 16, 17, 43, 47-49, 72-73 | Calidad, conformidad, marcado CE, registro, seguimiento | — | Solo aplicable a un proveedor que comercialice el sistema | Fuera de alcance |
| RGPD arts. 5 y 25 | Minimización y protección desde el diseño | feature_registry.json; .gitignore | 16 variables en el modelo; tramo censal y área metropolitana descartados; entidad y condado solo como claves locales de auditoría | Evidencia parcial |
| RGPD art. 9 | Categorías especiales | 06_evaluacion_impacto_proteccion_datos.md | Uso restringido a auditoría con salvaguardas del art. 4 bis RIA (aplicación voluntaria) | Evidencia parcial |
| RGPD art. 22 | Decisiones automatizadas | 08_instrucciones_de_uso_y_explicacion.md | Diseño de apoyo con intervención humana; no probado en operación | Diseñado, no verificado en operación |
| RGPD art. 35 | Evaluación de impacto en protección de datos | 06_evaluacion_impacto_proteccion_datos.md | Realizada y corregida tras detectar la publicación de registros; RGPD no aplicable territorialmente (aplicación voluntaria) | Evidencia parcial |
| Directiva 2014/17/UE arts. 18 y 20 | Evaluación rigurosa de la solvencia del consumidor | 03_ficha_del_modelo.md | El modelo reproduce decisiones históricas y no mide capacidad de pago: no puede sustituir la evaluación de solvencia | No satisfecho |
| Directiva (UE) 2023/2225 art. 18 (buena práctica) | Sin categorías especiales; explicación y revisión humana | Diseño del sistema | No aplica a créditos con garantía hipotecaria (art. 2.2.a); se adopta como referencia | Diseñado, no verificado en operación |
| Carta DFUE art. 21 | No discriminación | conditional_gap.csv; conditional_gap_sensitivity.csv; equal_capacity_comparison.csv | La asociación negativa de la práctica (OR 0,816) no aparece en el modelo (OR 1,062), en parte por diseño; no prueba ausencia de discriminación. Amplificación para mujeres y mayores de 74 años; brecha mayor en Nuevo México | Evidencia parcial |
| HLEG / ALTAI | IA fiable (7 requisitos) | 07_autoevaluacion_altai.md | Autoevaluación, no certificación | Evidencia parcial |
| HLEG requisito 6 | Bienestar ambiental | emissions*.csv | 17,6 Wh y 8,49 g CO₂e | Evidencia verificable |
| Curso: comparación a igual capacidad | Atribuir efectos a la política y no al volumen | 12_sesgos_equidad_y_asimetria_del_error.md | Todas las estrategias con 172.614 aprobaciones, conteos absolutos e IC bootstrap | Evidencia verificable |
| Curso: teorema de imposibilidad y asimetría del error | Elección explícita de métrica y umbral | 12_sesgos_equidad_y_asimetria_del_error.md | Paridad de selección a igual capacidad como métrica principal (no depende de etiquetas); TPR y FPR como concordancia | Evidencia verificable |
| Curso: OOD y fail-safe | Validar entradas y escalar a una persona | 11_seguridad_privacidad_y_robustez.md | AUROC frente a valores extremos 0,962; no detecta el cambio a Nuevo México | Evidencia parcial |
| Curso: cambio de dominio | Generalización a otra población | 11_seguridad_privacidad_y_robustez.md | Nuevo México: DIR 0,872 a igual número de aprobaciones frente a 0,905 observado | No satisfecho |
| Curso: memorización y extracción | Privacidad del modelo | 11_seguridad_privacidad_y_robustez.md | Dos ataques de membresía sin señal (AUC 0,505): resultado negativo limitado. Un sustituto entrenado con 20.000 consultas replica el 97,1 % de las recomendaciones aun sin ver la probabilidad | Evidencia parcial |
| Curso: calidad de la XAI | Concisión, robustez y fidelidad | 13_transparencia_y_supervision_humana.md | Fidelidad ×2,2 frente al azar; sin estudio de comprensión humana | Evidencia parcial |
| Curso: stakeholders | Consulta a partes interesadas | 10_stakeholders_y_responsabilidades.md | Mapa y protocolo de consulta definidos; la consulta no se realizó | Diseñado, no verificado en operación |

**Recuento:** 16 evidencia parcial, 7 diseñado, no verificado en operación, 4 evidencia verificable, 2 no satisfecho, 1 fuera de alcance.

**Observaciones principales:**
1. **Validez de constructo.** El modelo aprende la decisión histórica. Un AUC de 0,859 mide cuánto reproduce esas decisiones, no si identifica a quien pagará. Por eso no satisface la evaluación de solvencia de la Directiva 2014/17/UE y el veredicto es **no desplegable para decidir créditos en su estado actual**. Sí puede usarse hoy, sin decidir sobre nadie, para la segunda revisión humana de rechazos y la auditoría de equidad (documento 15).
2. **Igual número de aprobaciones.** Con los 172.614 créditos concedidos en 2025, el modelo no amplía la brecha étnica (DIR 0,921, IC 95 % 0,916 a 0,927, frente a 0,916), pero sí la de mujeres (0,951 frente a 0,989) y la de mayores de 74 años (0,882 frente a 0,924).
3. **Asociación, no causalidad.** La brecha condicionada histórica (OR 0,816) se mantiene con efectos fijos de entidad y de condado (−3,36 puntos porcentuales), pero un factor omitido como el puntaje crediticio con E-value 1,45 bastaría para explicarla.
4. **Privacidad.** La versión pública anterior del repositorio incluía los CSV brutos y los datos procesados con atributos protegidos. Se retiraron y se reescribió el historial; queda documentado como incidente en la DPIA.
