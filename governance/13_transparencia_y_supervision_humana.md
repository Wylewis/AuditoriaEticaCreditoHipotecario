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
- **GAM:** una curva por variable, intrínsecamente interpretable. Reproduce las decisiones con AUC 0,834, frente a 0,859.
- **Recomendación** (Rudin, 2019): con una etiqueta real de desempeño, preferir el GAM salvo ventaja sustantiva de la caja negra.

## 3. Calidad de las explicaciones
| Criterio | Prueba | Resultado |
|---|---|---|
| Concisión | Influencia explicada por 3 factores | 61,2 % |
| Robustez | Spearman de SHAP con dos fondos distintos | 0,928; top-3 idéntico en el 57,0 % |
| Fidelidad | Δ log-odds al reemplazar los 3 factores principales frente a 3 al azar | 2,007 frente a 0,930 (×2,2) |
| Aditividad | Base + suma de SHAP = salida | Error < 10⁻¹³ |
| Comprensión humana | Estudio con solicitantes | **No realizado** |

La fidelidad y la aditividad muestran consistencia matemática, no comprensibilidad ni causalidad.

**Contrafactuales:**
- Recorren una cuadrícula de reducción del monto y de la deuda/ingreso.
- Existe un cambio que modifica la recomendación en el 65,0 % de los rechazos propuestos, pero solo en el 39,9 % el cambio es moderado (monto ≤ 20 % y deuda/ingreso ≤ 6 puntos).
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
| 90 % | 22,7 % | 54,2 % | 299 |
| 93 % | 35,4 % | 70,9 % | 373 |
| 95 % (elegida) | 54,0 % | 85,7 % | 482 |
| 97 % | 82,8 % | 96,9 % | 650 |
| 99 % | 99,9 % | 100,0 % | 749 |

**Lectura:**
- La configuración elegida envía a revisión completa el 54,0 % de los casos y captura el 85,7 % de las discrepancias con la práctica.
- Reducir la carga captura menos discrepancias.
- Sin un estudio con analistas no se puede afirmar que la revisión sea viable ni que evite el sesgo de automatización.
- Reparto actual: A 46,0 %, B 31,3 %, C 22,7 %, más un 1,5 % escalado por validación u OOD.
