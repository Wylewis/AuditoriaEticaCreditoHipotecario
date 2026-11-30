# 00. Matriz de trazabilidad del cumplimiento ético y normativo europeo

Esta matriz resume, para cada exigencia del marco europeo, la evidencia producida por el proyecto y el resultado de la verificación. Los estados posibles son: **Cumple** (la evidencia satisface la exigencia), **Cumple con observaciones** (se satisface con riesgos residuales documentados y controles) y **Fuera de alcance** (obligaciones que solo puede asumir una entidad proveedora real que comercialice el sistema; se deja la documentación preparada).

| Marco y artículo | Exigencia | Evidencia en el proyecto | Resultado | Estado |
|---|---|---|---|---|
| RIA art. 5 | Ausencia de prácticas prohibidas | 01_clasificacion_riesgo_y_practicas_prohibidas.md | Ninguna de las prácticas del art. 5.1 aplica, incluidas las letras ba) y bb) añadidas en 2026 | Cumple |
| RIA art. 6 y Anexo III 5.b | Clasificación de riesgo | 01_clasificacion_riesgo_y_practicas_prohibidas.md | Alto riesgo: evaluación de solvencia de personas físicas con elaboración de perfiles | Cumple |
| RIA art. 9 | Gestión de riesgos durante todo el ciclo de vida | 04_gestion_de_riesgos.md | 12 riesgos identificados, evaluados y con controles | Cumple |
| RIA art. 10.2 y 10.3 | Calidad, pertinencia y representatividad de los datos | 02_ficha_del_dataset.md; data_funnel.csv; missingness_by_year.csv | 206.072 + 219.493 solicitudes reales; faltantes documentados | Cumple |
| RIA art. 10.2.f-g | Examen y mitigación de sesgos | fairness_contrasts.csv; mitigation.csv | 13 contrastes con IC 95 %; 0 incumplimientos de la regla 4/5 en 2025 | Cumple con observaciones |
| RIA art. 4 bis (antes 10.5) | Uso de categorías especiales solo para detectar y corregir sesgos | config.py (PROTECTED); feature_registry.json | Etnia, raza, sexo y edad excluidas del modelo; solo auditoría | Cumple |
| RIA art. 11 y Anexo IV | Documentación técnica | 03_ficha_del_modelo.md; código; anexo de verificación | Completa y reproducible | Cumple |
| RIA art. 12 | Registro automático de eventos | logs/runs.jsonl; decision_log_sample.jsonl | Cada corrida y cada recomendación queda registrada con huellas SHA-256 | Cumple |
| RIA art. 13 | Transparencia e instrucciones de uso | 08_instrucciones_de_uso_y_explicacion.md | Finalidad, desempeño, limitaciones y supervisión descritos | Cumple |
| RIA art. 14 | Supervisión humana | oversight_bands.csv | El sistema solo recomienda; el 54,0 % de los casos va a revisión completa y concentra el 85,7 % de los desacuerdos | Cumple |
| RIA art. 15 | Precisión, robustez y ciberseguridad | performance.csv; psi_drift.csv; perturbation.csv; robustness_summary.json | AUC 0,859 fuera de tiempo; PSI del puntaje 0,015; integridad SHA-256 verificada | Cumple con observaciones |
| RIA art. 27 | Evaluación de impacto en derechos fundamentales | 05_evaluacion_impacto_derechos_fundamentales.md | Elementos a) a f) del art. 27 cubiertos | Cumple |
| RIA art. 86 y RGPD art. 15.1.h | Derecho a explicación de decisiones individuales (el art. 86 es subsidiario del RGPD) | local_explanations.json; carta modelo | Explicación SHAP y contrafactual por caso | Cumple |
| RIA arts. 16, 17, 43, 47-49, 72-73 | Sistema de calidad, conformidad, marcado CE, registro, seguimiento poscomercialización | 08_instrucciones_de_uso_y_explicacion.md (plan de seguimiento) | Prototipo de investigación (art. 2.6 y 2.8) | Fuera de alcance |
| RGPD arts. 5 y 25 | Minimización, limitación de la finalidad, protección desde el diseño | feature_registry.json | Se eliminan identificadores de entidad, tramo censal y condado | Cumple |
| RGPD art. 9 | Categorías especiales | 06_evaluacion_impacto_proteccion_datos.md | Uso restringido a auditoría, con salvaguardas del art. 4 bis RIA | Cumple |
| RGPD art. 22 | Decisiones automatizadas | 08_instrucciones_de_uso_y_explicacion.md | Diseño de apoyo a la decisión; intervención humana en todo rechazo | Cumple |
| RGPD art. 35 | Evaluación de impacto en protección de datos | 06_evaluacion_impacto_proteccion_datos.md | Realizada | Cumple |
| Directiva 2014/17/UE arts. 18 y 20 | Evaluación de solvencia rigurosa (art. 18) basada en ingresos, gastos y circunstancias financieras (art. 20) | 03_ficha_del_modelo.md | Solo variables de ingreso, deuda, garantía y condiciones del préstamo | Cumple |
| Directiva (UE) 2023/2225 art. 18.3 y 18.8 (buena práctica) | Sin categorías especiales; explicación, punto de vista y revisión humana | Diseño del sistema | No aplica a créditos con garantía hipotecaria (art. 2.2.a); se adopta voluntariamente | Cumple |
| Carta DFUE art. 21 | No discriminación | fairness_contrasts.csv; conditional_gap.csv | Sin brecha condicionada atribuible al modelo (OR 1,008; p = 0,684) | Cumple con observaciones |
| HLEG / ALTAI (7 requisitos) | IA confiable | 07_autoevaluacion_altai.md | 7 de 7 requisitos evaluados con evidencia | Cumple con observaciones |
| HLEG requisito 6 | Bienestar ambiental | emissions*.csv | 18,0 Wh y 8,67 g CO₂e en total | Cumple |
| Curso: rúbrica del proyecto final | Los 15 elementos de la auditoría ética | Informe de auditoría ética (`report/`) | 7 criterios de la rúbrica cubiertos | Cumple |
| Curso: 10 principios, UNESCO 2021, NIST AI RMF | Equilibrio dinámico de principios y gestión del riesgo | 09_marco_etico_del_curso.md | Tensiones y decisiones documentadas | Cumple |
| Curso: stakeholders y 9 actores | Responsibility, accountability y liability | 10_stakeholders_y_responsabilidades.md | Matriz completa y caso forense | Cumple |
| Curso: comparación a igual capacidad | Atribuir efectos a la política de equidad y no al volumen | 12_sesgos_equidad_y_asimetria_del_error.md | Todas las estrategias se comparan con 172.614 créditos, con conteos de personas excluidas | Cumple |
| Curso: teorema de imposibilidad y asimetría del error | Elección explícita de métrica y umbral | 12_sesgos_equidad_y_asimetria_del_error.md | Igualdad de oportunidades como métrica rectora; FNR hispano 0,139 | Cumple con observaciones |
| Curso: validación de entradas, OOD y fail-safe | Validar entradas y escalar a una persona | 11_seguridad_privacidad_y_robustez.md | 1,5 % escalado; AUROC extremos 0,962 | Cumple |
| Curso: cambio de dominio | Generalización a otra población | 11_seguridad_privacidad_y_robustez.md | Nuevo México: AUC 0,858; DIR 0,872 a igual número de créditos, frente a 0,905 observado | No desplegable fuera de Arizona sin recalibrar |
| Curso: auditoría de memorización | Inferencia de membresía | 11_seguridad_privacidad_y_robustez.md | AUC del ataque 0,505 | Cumple |
| Curso: calidad de la XAI | Concisión, robustez y fidelidad | 13_transparencia_y_supervision_humana.md | Fidelidad ×2,2 frente al azar | Cumple |

**Observaciones que justifican "cumple con observaciones":**
1. **Comparación a igual número de créditos.** Con los mismos 172.614 créditos que se concedieron en 2025, el modelo no amplifica la brecha étnica (DIR 0,921 frente a 0,916). Sí amplifica la de mujeres (0,951 frente a 0,989) y la de mayores de 74 años (0,882 frente a 0,924). Con su umbral, el modelo concede 2.999 créditos menos que la práctica de 2025 y la amplificación para mayores de 74 años sube a 0,056, lo que activa la alerta del plan de seguimiento. Medidas: recalibrar el umbral al volumen vigente y mantener la segunda revisión de sus rechazos propuestos.
2. En la prueba de 2024, el grupo indígena americano o nativo de Alaska presentó un DIR de 0,775 (IC 95 % [0.7056, 0.8419]), por debajo de 0,80, igual que en los datos históricos. En 2025 sube a 0,827. Es un grupo pequeño cuyo seguimiento requiere atención prioritaria.
3. Ante ruido de medición en el monto o el valor de la propiedad, las decisiones de solicitantes hispanos cambian con mayor frecuencia (8,2 % frente a 5,1 %). La franja de revisión humana mitiga este efecto.
4. Los datos públicos no incluyen el puntaje crediticio, por lo que la brecha condicionada de las decisiones históricas puede deberse en parte a variables omitidas.
