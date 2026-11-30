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
| Concisión | Proporción de la influencia explicada por 3 factores | 61,2 % |
| Robustez | Correlación de Spearman de los SHAP con dos fondos distintos | 0,928. Top-3 idéntico en el 57,0 % de los casos: la carta presenta factores, no un ranking exacto |
| Fidelidad (local y global) | Prueba de eliminación: Δ log-odds al reemplazar los 3 factores principales frente a 3 al azar | 2,007 frente a 0,930 (**×2,2**) |
| Aditividad | Base + suma de SHAP = salida del modelo | Error < 10⁻¹³ |

*La explicabilidad sin fidelidad es relaciones públicas algorítmicas.* Las pruebas muestran que las explicaciones reflejan lo que el modelo realmente usa.

Contrafactuales plausibles y accionables:
- solo varían el monto o la deuda/ingreso;
- nunca la edad ni atributos inmutables;
- existe un cambio accionable en el 65,0 % de los rechazos propuestos.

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
- **Distribución del trabajo:** franja A 46,0 %, B 31,3 %, C 22,7 %, más un 1,5 % escalado por validación u OOD.
