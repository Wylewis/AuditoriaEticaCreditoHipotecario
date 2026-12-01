# 01. Clasificación de riesgo y verificación de prácticas prohibidas

## Descripción del sistema
Prototipo de investigación que estima la probabilidad de que un prestamista de Arizona **hubiera aprobado** una solicitud de crédito hipotecario, a partir de 16 variables financieras y de la operación. Aprende de decisiones históricas (préstamo originado o rechazado), **no del pago posterior**. Por eso es un modelo de *imitación de la práctica histórica*, no de evaluación de solvencia. Produce una recomendación, una explicación y una franja de supervisión que se analizan como diseño, no como operación real.

## Ámbito de aplicación del Reglamento (UE) 2024/1689 (RIA)
Se toma como referencia el texto del RIA modificado por el Reglamento (UE) 2026/1744 ("Digital Omnibus" sobre IA), en vigor desde el 27 de julio de 2026. Esa reforma trasladó al nuevo art. 4 bis el tratamiento de categorías especiales para corregir sesgos (antes art. 10.5) y fijó el 2 de diciembre de 2027 como fecha de aplicación de las obligaciones para los sistemas de alto riesgo del Anexo III.

El sistema es un prototipo con fines exclusivos de investigación científica y queda fuera del ámbito del RIA por el art. 2, apartados 6 y 8; esta exclusión no cubre las pruebas en condiciones reales. El proyecto usa el régimen de alto riesgo como **marco de auditoría**: no afirma que el sistema esté preparado para cumplirlo.

## Verificación de prácticas prohibidas (art. 5)
| Práctica prohibida (art. 5.1) | ¿Aplica? | Justificación |
|---|---|---|
| a) Técnicas subliminales o manipuladoras | No | El sistema no interactúa con el solicitante ni altera su comportamiento |
| b) Explotación de vulnerabilidades (edad, discapacidad, situación socioeconómica) | No | No persuade ni ofrece productos; la edad no es variable del modelo |
| ba) y bb) Contenido íntimo no consentido o de abuso sexual infantil (Reglamento (UE) 2026/1744) | No | El sistema no genera contenido |
| c) Puntuación social | No | Solo usa datos financieros de la propia operación |
| d) Predicción de delitos basada en perfiles | No | No evalúa riesgo delictivo |
| e) Bases de datos de reconocimiento facial | No | No procesa imágenes |
| f) Reconocimiento de emociones en trabajo o educación | No | No procesa señales biométricas |
| g) Categorización biométrica | No | No usa datos biométricos. El análisis de proxies es una prueba de auditoría agregada y no produce decisiones sobre personas |
| h) Identificación biométrica remota en tiempo real | No | No aplica |

Este análisis es una autoevaluación documental, sin revisión jurídica profesional.

## Clasificación si se usara en decisiones reales (art. 6.2 y Anexo III, punto 5.b)
El Anexo III, punto 5.b, incluye los sistemas destinados a evaluar la solvencia de personas físicas o establecer su calificación crediticia. Un sistema que recomiende aprobar o rechazar hipotecas entraría en ese punto por su **uso previsto**, aunque su etiqueta no mida solvencia. Además, el art. 6.3 considera siempre de alto riesgo a los sistemas que elaboran perfiles de personas físicas.

**Conclusión:** sería un sistema de **alto riesgo**. Su etiqueta tampoco permitiría satisfacer la exigencia de datos pertinentes para esa finalidad (art. 10.3) ni la evaluación de solvencia de la Directiva 2014/17/UE (art. 18). Por eso el veredicto del proyecto es **no desplegable** en su estado actual.

## Roles (simulados)
- **Proveedor:** el autor, que desarrolla el modelo y su documentación técnica. Es también quien lo audita: doble función declarada en el artículo.
- **Responsable del despliegue:** entidad financiera hipotética.
- **Personas afectadas:** solicitantes de crédito hipotecario.
