# 04. Sistema de gestión de riesgos — art. 9 RIA

## Metodología
Cada riesgo para la salud, la seguridad o los derechos fundamentales se valora por probabilidad e impacto (baja, media o alta). Luego se definen controles y se estima el riesgo residual. La evidencia cuantitativa procede de las etapas 04 a 08 del pipeline.

| ID | Riesgo | Probabilidad | Impacto | Controles | Evidencia | Residual |
|---|---|---|---|---|---|---|
| R1 | Discriminación indirecta por variables correlacionadas con la etnia | Media | Alto | Exclusión de proxies geográficos; auditoría de brecha condicionada; regla 4/5 con IC | OR modelo 1,008 (n. s.) | Bajo |
| R2 | Reproducción del sesgo histórico de las etiquetas | Alta | Alto | Comparación DIR modelo frente a observado; supervisión humana; seguimiento anual | DIR 0,916 = histórico 0,916 | Medio |
| R3 | Amplificación de brecha para mujeres y personas mayores | Alta | Medio | Alerta si la amplificación supera 0,05 (activa para mayores de 74 años); segunda revisión humana de sus rechazos propuestos | DIR 0,947 y 0,868 | Medio |
| R4 | Desempeño insuficiente en grupos pequeños (indígenas, Hawái) | Media | Alto | Métricas por grupo con IC; revisión humana prioritaria | DIR 2025 0,827 | Medio |
| R5 | Decisiones automatizadas sin intervención humana (RGPD art. 22) | Baja | Alto | Diseño de recomendación; revisión obligatoria en franjas B y C | 85,7 % de desacuerdos a revisión | Bajo |
| R6 | Sesgo de automatización del analista | Media | Medio | Capacitación; justificación escrita obligatoria al confirmar un rechazo; auditoría de concordancia | Procedimiento en instrucciones de uso | Medio |
| R7 | Deriva de datos o de concepto | Media | Medio | PSI mensual; recalibración anual; umbral de alerta PSI > 0,10 | PSI puntaje 0,015 | Bajo |
| R8 | Sensibilidad a errores de medición | Media | Medio | Verificación documental de montos y valores; franja B | Cambio de decisión ≤ 6,9 % | Medio |
| R9 | Fuga de información de variables posteriores a la decisión | Baja | Alto | Registro de variables y evidencia de fuga | 15 variables excluidas | Bajo |
| R10 | Alteración o sustitución del modelo (ciberseguridad) | Baja | Alto | Huellas SHA-256 verificadas antes de cada uso; carga solo desde fuente confiable | Integridad OK | Bajo |
| R11 | Reidentificación de solicitantes | Baja | Alto | Minimización: sin entidad, tramo censal ni condado | Variables eliminadas | Bajo |
| R12 | Explicaciones incomprensibles para el solicitante | Media | Medio | Carta en lenguaje claro con factores y contrafactual accionable | Carta modelo | Bajo |

## Riesgo residual global
**Aceptable** para un uso como herramienta de apoyo con supervisión humana. **No aceptable** para decisiones totalmente automatizadas.

## Revisión
La revisión es anual, o antes si cambia la población, la normativa o se detecta un incidente.
