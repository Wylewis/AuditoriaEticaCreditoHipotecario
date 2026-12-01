# 15. Conclusión: ¿debería desplegarse el sistema?

**Veredicto: no.** El sistema es un **prototipo no desplegable**. Solo es útil como herramienta de investigación para auditar la práctica histórica.

| Modalidad de uso | Veredicto | Motivo |
|---|---|---|
| Decisión totalmente automatizada | **No** | Alto riesgo; art. 22 RGPD; no mide capacidad de pago |
| Apoyo a analistas en decisiones reales (HITL), incluso en Arizona | **No, en su estado actual** | La etiqueta es la decisión histórica: no satisface la evaluación de solvencia (Directiva 2014/17/UE, art. 18). Sin validación prospectiva, humana ni legal; supervisión no probada |
| Uso en otra población | **No** | En Nuevo México la brecha étnica se amplía (0,872 frente a 0,905) |
| Herramienta de auditoría de la práctica histórica (investigación) | **Sí** | Permite medir brechas, discrepancias y su sensibilidad, sin decidir sobre personas |

## Condiciones para reconsiderar un piloto en el futuro
No son condiciones para desplegar hoy, sino para reabrir la evaluación:
1. **Etiqueta de desempeño real** (mora, impago o pago a 24 meses), obtenida con base legal, y reentrenamiento con ella.
2. **Validación prospectiva** y validación externa por entidad y por territorio.
3. **Modelo intrínsecamente interpretable** (GAM o *scorecard*) como primera opción, salvo ventaja sustantiva demostrada de una caja negra.
4. **Estudio con analistas** (capacidad, tiempos, anulaciones, sesgo de automatización) y **estudio de comprensión** de las explicaciones con solicitantes.
5. **Consulta documentada** con solicitantes, asociaciones de consumidores y analistas (protocolo del documento 10).
6. **Revisión jurídica** del uso de datos sensibles, de cualquier técnica de mitigación y de la clasificación de riesgo.
7. **Seguimiento de equidad** a igual capacidad, con IC y alertas por grupo, incluidas mujeres, mayores de 74 años y grupos pequeños.
8. **Seguridad:** modelo de amenazas implementado, control de acceso y límite de consultas. La prueba de extracción muestra que ocultar la probabilidad no basta.

**Síntesis:** la auditoría muestra que un modelo puede tener buen AUC, no usar atributos protegidos y no heredar la asociación negativa entre etnia y aprobación de la práctica, y aun así no ser éticamente desplegable. Mide lo que hacía la práctica, no lo que merece cada solicitante. *La equidad no es un plugin estadístico; empieza por preguntar qué mide la etiqueta.*
