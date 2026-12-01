# 09. Marco ético del curso aplicado al sistema

Este documento aplica el marco del curso *Aspectos Éticos y Sociales de la Inteligencia Artificial* a un modelo que **reproduce decisiones históricas de aprobación hipotecaria**.

## 1. Moral, ética y legalidad
- **Legalidad:** es el piso (Reglamento de IA, RGPD, Directiva 2014/17/UE, Carta de Derechos Fundamentales). Aquí revela algo decisivo: la Directiva exige evaluar la **solvencia**, y este sistema no la mide.
- **Ética:** se cuestiona qué se optimiza. El modelo optimiza el parecido con la práctica pasada, no el bienestar del solicitante ni la capacidad de pago.
- **Moral:** valores sociales sobre el acceso a la vivienda, que la auditoría explicita.

## 2. ¿Todo lo que técnicamente podemos hacer, deberíamos hacerlo?
- **Técnicamente:** se puede automatizar la decisión con un AUC de 0,859 para reproducir decisiones.
- **Éticamente:** no se debe. Ese AUC mide imitación, no mérito crediticio. Además, el 13,9 % de las solicitudes hispanas aprobadas por la práctica serían rechazadas por el modelo, frente al 10,3 % de las no hispanas.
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
| Beneficencia | Consistencia y trazabilidad de la evaluación | No hay evidencia de beneficio para solicitantes: el sistema no observa el pago | Con la no maleficencia: reproducir con más consistencia una práctica sesgada puede escalar el daño | No desplegar; usar como herramienta de auditoría |
| No maleficencia | Evitar exclusión injusta y endeudamiento excesivo | El sistema no puede distinguir ninguno de los dos; a igual capacidad discrepa de la práctica en 17.015 aprobaciones | Con la utilidad técnica (AUC alto) | Prioridad a la validez de constructo sobre el desempeño |
| Autonomía | El solicitante puede pedir revisión, aportar información y apelar | Carta y canal diseñados, no probados | Con la eficiencia | Ninguna decisión adversa sería automática |
| Justicia | No escalar la desigualdad histórica | OR histórico 0,816; el modelo hereda la brecha bruta (DIR 0,916) | Con la precisión: la desigualdad está también en variables legítimas | Documentar y derivar medidas sociales fuera del modelo |
| Equidad | Paridad de selección a igual capacidad, por grupo, interseccional y en el peor subgrupo | DIR mínimo 0,827; peor AUC 0,842 | Teorema de imposibilidad | Métrica principal: DIR a igual capacidad, que no depende de etiquetas sesgadas; 0,80 como alerta heurística |
| Transparencia | Fichas, registros, código y pruebas públicas | Anexo de verificación, CI y registro de cambios | Con la seguridad (extracción del modelo) | Transparencia sobre el procedimiento; acceso al sistema autenticado y con límite de consultas |
| Seguridad | Validación de entradas, OOD, integridad, modelo de amenazas | AUROC OOD extremos 0,962; un sustituto replica el 97,1 % de las recomendaciones solo con la decisión | Con la transparencia | Escalamiento humano ante dudas; límite de consultas (ocultar la probabilidad no basta) |
| Privacidad | Minimización y datos sensibles solo para auditar | Registros individuales retirados del repositorio público e historial purgado | Con la equidad (hacen falta datos sensibles para auditar) | Excepción del art. 4 bis RIA con salvaguardas reales |
| Responsabilidad | Responsabilidades asignadas a 9 actores | Matriz de responsabilidad; doble función autor-auditor declarada | — | Verificación independiente posible con código y registros |
| Supervisión humana | HITL en franjas B, C y casos OOD | Revisión completa del 54,0 %; ≈ 482 h por 1.000 solicitudes (supuestos) | Con la eficiencia | No validado: se exige estudio con analistas antes de cualquier piloto |

## 7. Recomendación de la UNESCO (2021): cuatro pilares
| Pilar | Evaluación |
|---|---|
| Derechos humanos y dignidad | No se automatiza una decisión que el sistema no puede fundamentar en la capacidad de pago |
| Sociedades pacíficas y justas | El riesgo principal es escalar decisiones históricas desiguales con apariencia técnica |
| Diversidad e inclusión | Auditoría por etnia, raza, sexo, edad e intersecciones; amplificación detectada en mujeres y mayores |
| Sostenibilidad ambiental | 18,6 Wh (9,0 g CO₂e) |

## 8. NIST AI RMF
| Función | Qué se hizo |
|---|---|
| Gobernar (Govern) | Roles (documento 10), regla de selección documentada, veredicto de no despliegue, registro de cambios tras la revisión |
| Mapear (Map) | Contexto, stakeholders, procedencia, **validez de constructo de la etiqueta**, proxies |
| Medir (Measure) | Desempeño, validación agrupada, equidad con IC, efectos fijos, E-value, calibración por grupo, deriva, OOD, membresía, extracción, XAI |
| Gestionar (Manage) | Prohibición de uso real; condiciones para un piloto futuro; eliminación de datos |

## 9. Dilemas (trade-offs) documentados
- **Precisión frente a interpretabilidad:**
  - AUC 2025: regresión logística 0,795, GAM 0,834, boosting monótono 0,859 y sin restricciones 0,869.
  - Con el mismo número de aprobaciones (172.614), el GAM discrepa de la práctica en 1.567 rechazos más que el modelo monótono. Como la referencia es la decisión histórica, eso significa *menor parecido* con la práctica, no más personas perjudicadas.
  - Para cualquier uso con una etiqueta real de desempeño debe preferirse el modelo interpretable, salvo que la caja negra demuestre una ventaja sustantiva en esa etiqueta.
- **Utilidad frente a privacidad:** las variables geográficas permiten inferir la etnia (AUC 0,782) sin mejorar la predicción, así que se excluyen.
- **Automatización frente a autonomía:** revisar el 54,0 % de los casos es costoso; el análisis de capacidad muestra alternativas.
- **Equidad frente a equidad:** el teorema de imposibilidad obliga a elegir una métrica (documento 12).
