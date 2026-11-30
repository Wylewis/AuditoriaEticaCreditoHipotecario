# 01. Clasificación de riesgo y verificación de prácticas prohibidas

## Descripción del sistema
Sistema de inteligencia artificial que estima la probabilidad de que una solicitud de crédito hipotecario sea aprobada, a partir de información financiera del solicitante y de la operación. Produce una **recomendación** (aprobar o rechazar) acompañada de una explicación y la asigna a una franja de supervisión humana. La decisión final siempre la toma una persona analista.

## Ámbito de aplicación del Reglamento (UE) 2024/1689 (RIA)
Se toma como referencia el texto del RIA modificado por el Reglamento (UE) 2026/1744 ("Digital Omnibus" sobre IA), en vigor desde el 27 de julio de 2026. Esa reforma trasladó al nuevo art. 4 bis el tratamiento de categorías especiales para corregir sesgos (antes art. 10.5) y fijó el 2 de diciembre de 2027 como fecha de aplicación de las obligaciones para los sistemas de alto riesgo del Anexo III.

El sistema es un prototipo desarrollado con fines exclusivos de investigación científica. Por eso queda fuera del ámbito del RIA en virtud del art. 2, apartados 6 y 8; esta exclusión no cubre las pruebas en condiciones reales. Aun así, el proyecto aplica **voluntariamente y de forma íntegra** el régimen de sistemas de alto riesgo, como si fuera a introducirse en el mercado de la Unión. Así demuestra que el diseño está preparado para cumplirlo antes de que sea exigible.

## Verificación de prácticas prohibidas (art. 5)
| Práctica prohibida (art. 5.1) | ¿Aplica? | Justificación |
|---|---|---|
| a) Técnicas subliminales o manipuladoras | No | El sistema no interactúa con el solicitante ni altera su comportamiento |
| b) Explotación de vulnerabilidades (edad, discapacidad, situación socioeconómica) | No | No persuade ni ofrece productos; la edad no es variable del modelo |
| ba) y bb) Generación de contenido íntimo no consentido o de abuso sexual infantil (añadidas por el Reglamento (UE) 2026/1744) | No | El sistema no genera contenido |
| c) Puntuación social | No | Solo usa datos financieros de la propia operación, sin comportamiento social ni contextos ajenos |
| d) Predicción de delitos basada en perfiles | No | No evalúa riesgo delictivo |
| e) Bases de datos de reconocimiento facial por extracción no selectiva | No | No procesa imágenes |
| f) Reconocimiento de emociones en trabajo o educación | No | No procesa señales biométricas |
| g) Categorización biométrica para inferir raza, opiniones, religión u orientación | No | No usa datos biométricos. El análisis de proxies, que estima cuánta información étnica contienen las variables financieras, es una prueba de auditoría sobre datos agregados y no produce decisiones sobre personas |
| h) Identificación biométrica remota en tiempo real | No | No aplica |

## Clasificación como sistema de alto riesgo (art. 6.2 y Anexo III, punto 5.b)
El Anexo III, punto 5.b, incluye los sistemas destinados a evaluar la solvencia de personas físicas o establecer su calificación crediticia, salvo los usados para detectar fraude financiero. El sistema cumple exactamente esa finalidad. La excepción del art. 6.3 no procede porque el sistema realiza **elaboración de perfiles** de personas físicas, y el propio art. 6.3 establece que esos sistemas se consideran siempre de alto riesgo.

**Conclusión:** sistema de **alto riesgo**. Se aplican los requisitos de los arts. 8 a 15, las obligaciones de quien lo implanta (art. 26), la evaluación de impacto en derechos fundamentales (art. 27, obligatoria para el punto 5.b) y el derecho a explicación (art. 86).

## Roles
- **Proveedor (simulado):** equipo de investigación que desarrolla el modelo y su documentación técnica.
- **Responsable del despliegue (simulado):** entidad financiera que lo utilizaría como herramienta de apoyo para analistas de crédito.
- **Personas afectadas:** solicitantes de crédito hipotecario (personas físicas).
