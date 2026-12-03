# 04. Sistema de gestión de riesgos — art. 9 RIA

## Metodología
Cada riesgo se valora por probabilidad e impacto (baja, media o alta), con controles y riesgo residual. El riesgo residual se estima de forma conservadora: un control solo documentado, no probado en operación, no reduce el riesgo a "bajo".

| ID | Riesgo | Probabilidad | Impacto | Controles | Evidencia | Residual |
|---|---|---|---|---|---|---|
| R0 | Validez de constructo: la etiqueta es la decisión histórica, no el pago | Alta | Alto | Objetivo reformulado; uso real prohibido; condición de etiqueta de desempeño para cualquier piloto | AUC mide imitación | **Alto: impide el despliegue** |
| R1 | Reproducción y escalado del sesgo histórico | Alta | Alto | Comparación con la práctica a igual capacidad; seguimiento | OR histórico 0,816; DIR 0,916 | Alto |
| R2 | Discriminación indirecta por variables correlacionadas con la etnia | Media | Alto | Exclusión de geografía; auditoría de proxies | AUC etnia desde variables del modelo 0,730 | Medio |
| R3 | Amplificación de brecha para mujeres y personas mayores | Alta | Medio | Alerta si la amplificación supera 0,05; segunda revisión | A igual capacidad: 0,951 y 0,882 | Medio |
| R4 | Desempeño o equidad insuficientes en grupos pequeños | Media | Alto | Métricas por grupo con IC | DIR indígena 2025 0,827 | Medio |
| R5 | Decisiones automatizadas sin intervención humana significativa | Media | Alto | Diseño de apoyo; revisión obligatoria de rechazos | No probado en operación | Medio |
| R6 | Sesgo de automatización y fatiga del analista | Alta | Medio | Revisión a ciegas, casos de control, medición de anulaciones | Revisión completa del 54,0 % de casos | Medio-alto (no medido) |
| R7 | Capacidad operativa insuficiente para la revisión humana | Alta | Medio | Análisis de capacidad; franjas ajustables | ≈ 482 horas por 1.000 solicitudes | Medio |
| R8 | Deriva de datos o de concepto; cambio de dominio | Media | Alto | PSI mensual; prohibición de uso fuera de Arizona | PSI 0,015; Nuevo México no detectado por el OOD | Medio |
| R9 | Sensibilidad a errores de medición | Media | Medio | Verificación documental | Cambio de decisión hasta 6,9 % | Medio |
| R10 | Fuga de información posterior a la decisión | Baja | Alto | Registro de variables excluidas | 15 variables excluidas | Bajo |
| R11 | Alteración o sustitución del modelo | Baja | Alto | Huellas SHA-256 verificadas | Integridad verificada | Bajo |
| R12 | Reidentificación o difusión de registros individuales | Media | Alto | Datos de registro fuera del repositorio; historial purgado; eliminación local | Incidente corregido | Medio |
| R13 | Extracción del modelo por consultas | Alta | Medio | Límite de consultas, autenticación y alertas por volumen; ocultar la probabilidad no basta | Sustituto replica el 97,1 % de las recomendaciones solo con la decisión | Medio |
| R14 | Explicaciones incomprensibles o contrafactuales no factibles | Media | Medio | Carta en lenguaje claro; contrafactual indicativo | Cambio moderado solo en el 39,9 % de los casos | Medio |

## Riesgo residual global
**No aceptable para el despliegue** en decisiones de crédito, ni siquiera con supervisión humana. Hay tres razones:
- la validez de constructo (R0);
- el sesgo histórico (R1);
- controles humanos no validados (R5 a R7).

**Aceptable hoy** solo en usos que no deciden sobre personas: auditoría de equidad de la práctica histórica y segunda revisión humana de rechazos ya tomados (documento 15). En ese uso el sistema solo puede pedir una segunda mirada a favor del solicitante.

## Revisión
El registro se revisa ante cualquier cambio de finalidad, de datos o de etiqueta.
