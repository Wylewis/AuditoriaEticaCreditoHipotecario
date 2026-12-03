# 15. Conclusión: ¿debería desplegarse el sistema?

**Veredicto: no se puede desplegar para decidir créditos en su estado actual, pero sí se puede usar hoy en tareas que no deciden sobre nadie: la segunda revisión humana de rechazos y la auditoría de equidad. Además tiene una hoja de ruta clara hacia un apoyo a la decisión responsable.**

| Modalidad de uso | Veredicto | Motivo |
|---|---|---|
| Decisión totalmente automatizada | **No** | Alto riesgo; art. 22 RGPD; no mide capacidad de pago |
| Apoyo a analistas para aprobar o rechazar (HITL) | **No, en su estado actual** | La etiqueta es la decisión histórica: no satisface la evaluación de solvencia (Directiva 2014/17/UE, art. 18). Sin validación prospectiva, humana ni legal |
| Uso en otra población | **No** | En Nuevo México la brecha étnica se amplía (0,872 frente a 0,905) |
| **Segunda revisión de rechazos** | **Sí, con condiciones** | Solo señala rechazos ya tomados para que una persona los revise otra vez; nunca aprueba ni rechaza |
| **Auditoría de equidad y cumplimiento** | **Sí** | Mide brechas y discrepancias de la práctica sin decidir sobre personas |

## Por qué no puede decidir créditos hoy
1. **Mide lo que no debe:** aprende la decisión del banco, no el pago, así que no evalúa la capacidad de pago.
2. **Hereda el sesgo de la práctica:** a igual perfil financiero, la práctica aprobaba menos a personas hispanas (OR 0,816).
3. **Amplía brechas en otros grupos:** mujeres (0,951 frente a 0,989) y mayores de 74 años (0,882 frente a 0,924), con el mismo número de créditos.
4. **No se traslada a otra población** sin que el detector lo advierta.
5. **La supervisión humana completa no está probada** y costaría ≈ 482 horas por cada 1.000 solicitudes.

## Qué sí se puede hacer hoy: solución propuesta
El valor del sistema en su estado actual no está en decidir, sino en **dar dirección a la revisión humana y a la vigilancia de la equidad**.

**1. Segunda revisión de rechazos (operaciones de crédito).**
- **Qué hace:** de los 46.879 rechazos de 2025, señala los 5.070 (10,8 %) cuyo perfil la práctica aprueba el 95,0 % de las veces, para que otra persona los revise. Son los rechazos con más probabilidad de ser injustos o inconsistentes.
- **Qué no hace:** nunca aprueba ni rechaza. La decisión sigue siendo humana y el solicitante solo puede ganar una segunda mirada.
- **Costo:** ≈ 17 horas de analista por cada 1.000 solicitudes, frente a ≈ 482 de una revisión humana completa (supuesto: 45 minutos por caso).
- **Riesgo detectado y corregido:** una cola solo por puntaje hereda el sesgo del modelo. Revisaría el 7,6 % de los rechazos de mujeres frente al 9,7 % de los de hombres, y el 5,6 % de los mayores de 74 años frente al 12,0 % de las personas de 35 a 44.
- **Corrección:** un complemento de 863 revisiones (5.933 en total; ≈ 20 horas por 1.000 solicitudes) iguala la tasa de revisión de cada grupo en torno al 10,8 %.
  - Mujeres: 11,0 %.
  - Mayores de 74 años: 10,8 %.
  - Usa el atributo protegido solo para asignar una revisión adicional, nunca para decidir; aun así requiere validación jurídica (art. 4 bis RIA).

**2. Tablero de equidad y cumplimiento (comité de cumplimiento y auditoría interna).**
- Cada mes mide la razón de impacto dispar con el mismo número de créditos, la asociación condicionada con efectos fijos y las discrepancias por grupo.
- Alertas activas hoy: mujeres y mayores de 74 años.
- Sirve como evidencia ante el supervisor y para corregir políticas de crédito.

**3. Supervisión de la práctica por entidad y territorio (regulador).**
- Es el fin para el que la ley HMDA recoge estos datos: priorizar inspecciones donde la brecha condicionada persiste con efectos fijos.
- Requiere un informe por entidad como extensión.

En los tres usos el sistema no evalúa la solvencia de nadie ni produce decisiones sobre personas. Aun así, por precaución, la segunda revisión se trata con las salvaguardas de un sistema de alto riesgo, porque interviene en el proceso de crédito.

## Hoja de ruta hacia un apoyo a la decisión
| Fase | Plazo | Qué se hace | Criterio para avanzar |
|---|---|---|---|
| 1. Usos sin decisión | 0 a 3 meses | Segunda revisión de rechazos con complemento por grupo; tablero mensual de equidad | Tasa de rechazos revocados en la segunda revisión; tasas de revisión iguales entre grupos |
| 2. Piloto en sombra | 3 a 12 meses | Con un banco socio: el modelo corre en paralelo sin afectar decisiones; se recogen datos de pago con base legal; estudio con analistas y consulta con solicitantes | Etiqueta de pago disponible; protocolo de supervisión validado |
| 3. Apoyo a la decisión | 12 a 24 meses | Reentrenar con la etiqueta de pago, con un GAM interpretable como primera opción; validación prospectiva y externa; evaluación de conformidad del RIA | Las 8 condiciones de abajo cumplidas |

## Condiciones para pasar a la fase 3
1. **Etiqueta de desempeño real** (mora, impago o pago a 24 meses), obtenida con base legal, y reentrenamiento con ella.
2. **Validación prospectiva** y validación externa por entidad y por territorio.
3. **Modelo intrínsecamente interpretable** (GAM o *scorecard*) como primera opción, salvo ventaja sustantiva demostrada de una caja negra.
4. **Estudio con analistas** (capacidad, tiempos, anulaciones, sesgo de automatización) y **estudio de comprensión** de las explicaciones con solicitantes.
5. **Consulta documentada** con solicitantes, asociaciones de consumidores y analistas (protocolo del documento 10).
6. **Revisión jurídica** del uso de datos sensibles, de cualquier técnica de mitigación y de la clasificación de riesgo.
7. **Seguimiento de equidad** a igual capacidad, con IC y alertas por grupo, incluidas mujeres, mayores de 74 años y grupos pequeños.
8. **Seguridad:** modelo de amenazas implementado, control de acceso y límite de consultas. La prueba de extracción muestra que ocultar la probabilidad no basta.

## Valor para el negocio
- **Menos riesgo regulatorio:** se evita usar un sistema de alto riesgo que no cumple la evaluación de solvencia. El Reglamento de IA prevé multas de hasta 15 millones de euros o el 3 % de la facturación mundial por incumplir las obligaciones de alto riesgo (art. 99).
- **Menos riesgo reputacional y legal:** se detectan y corrigen rechazos posiblemente injustos antes de que lleguen a un reclamo.
- **Clientes recuperados:** cada rechazo revocado en la segunda revisión es un crédito que la entidad habría perdido.
- **Base para el futuro:** el piloto en sombra genera los datos de pago que hoy faltan para un modelo de riesgo legítimo.

**Síntesis:** un modelo puede tener buen AUC, no usar atributos protegidos y no heredar la asociación negativa entre etnia y aprobación, y aun así no estar listo para decidir créditos, porque mide lo que hacía la práctica y no lo que merece cada solicitante. Bien orientado, ese mismo modelo sirve hoy para revisar mejor y vigilar la equidad, y para construir el camino hacia un sistema que sí pueda apoyar decisiones. *La equidad no es un plugin estadístico; empieza por preguntar qué mide la etiqueta.*
