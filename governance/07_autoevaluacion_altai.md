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
| 1. Agencia y supervisión humanas | ¿Hay supervisión humana significativa? | Franjas HITL diseñadas (revisión completa del 54,0 %); sin estudio con analistas ni medición del sesgo de automatización | Diseñado, no verificado en operación |
| 2. Robustez técnica y seguridad | ¿Precisión, confiabilidad y reproducibilidad? | AUC 0,859 para reproducir decisiones de 2025; pipeline determinista con pruebas automáticas | Evidencia verificable |
| 2. Robustez técnica y seguridad | ¿Ataques y contingencia? | Perturbaciones, OOD, membresía, extracción y modelo de amenazas; sin pruebas adversariales dirigidas | Evidencia parcial |
| 3. Privacidad y gobernanza de datos | ¿Minimización y protección de categorías especiales? | Corregido tras publicar registros individuales; ahora solo agregados en el repositorio | Evidencia parcial |
| 4. Transparencia | ¿Trazabilidad? | Registros de corrida y de decisiones con huellas | Evidencia verificable |
| 4. Transparencia | ¿Explicable para las personas afectadas? | SHAP post hoc y contrafactual indicativo (cambio moderado en el 39,9 %); sin estudio de comprensión | Diseñado, no verificado en operación |
| 5. Diversidad, no discriminación y equidad | ¿Sesgos evaluados y mitigados? | Contrastes con IC, igual capacidad, efectos fijos y E-value; la etiqueta es posiblemente sesgada | Evidencia parcial |
| 5. Diversidad, no discriminación y equidad | ¿Consulta a partes interesadas? | No realizada; protocolo definido | Diseñado, no verificado en operación |
| 6. Bienestar social y ambiental | ¿Impacto ambiental? | 18,6 Wh y 8,96 g CO₂e | Evidencia verificable |
| 6. Bienestar social y ambiental | ¿Impacto en el trabajo y la sociedad? | Riesgo de escalar decisiones históricas; carga de revisión estimada con supuestos | Evidencia parcial |
| 7. Rendición de cuentas | ¿Auditable por terceros? | Código, procedencia, registros y CI públicos | Evidencia verificable |
| 7. Rendición de cuentas | ¿Gestión de riesgos y reparación? | Registro de riesgos y FRIA; canal de reclamación solo diseñado | Diseñado, no verificado en operación |

**Recuento:** 4 diseñado, no verificado en operación, 4 evidencia verificable, 4 evidencia parcial.
