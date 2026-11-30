# 08. Instrucciones de uso, supervisión humana y derecho a explicación — arts. 13, 14, 26 y 86 RIA

## Finalidad prevista
Apoyar a analistas de crédito hipotecario en la evaluación de solvencia de personas físicas. **Ámbito validado: Arizona.** En otra población (en Nuevo México la brecha étnica se amplía) no debe usarse sin recalibrar y repetir la auditoría.

## Desempeño declarado y limitaciones
- **Desempeño:** AUC de 0,859 y exactitud de 83,8 % en la población de 2025.
- **Calibración:** las probabilidades son interpretables como frecuencias (ECE 0,015).
- **Limitaciones:** no usa puntaje crediticio, activos ni historial de pagos. Fue validado solo para Arizona.

## Procedimiento de supervisión humana
1. El sistema calcula la probabilidad de aprobación p y la franja.
2. **Franja A** (p ≥ 0,911; 46,0 % de los casos): la persona analista verifica la documentación y confirma o modifica.
3. **Franja B** (0,702 ≤ p < 0,911; 31,3 %): revisión completa del expediente, sin mostrar la recomendación hasta registrar una valoración propia, para reducir el sesgo de automatización.
4. **Franja C** (p < 0,702; 22,7 %): revisión obligatoria. Todo rechazo exige una justificación escrita y el envío de la carta de explicación.
5. **Escalamiento por validación u OOD (fail-safe):** si la solicitud está fuera de esquema, de rango o de distribución, el sistema se abstiene y la envía a revisión completa.
6. La persona analista puede apartarse siempre de la recomendación y el desacuerdo queda registrado.
7. El comité de ética puede suspender el sistema si se activan las alertas de seguimiento.

## Competencias exigidas
Las personas analistas deben estar capacitadas en:
- interpretación de probabilidades y explicaciones SHAP;
- sesgo de automatización;
- normativa de no discriminación.

## Registro (art. 12 y art. 26.6)
Cuando quien implanta el sistema es una entidad financiera, el registro forma parte de la documentación exigida por la normativa de servicios financieros (art. 26.6, párrafo segundo). Cada recomendación se registra con:
- marca de tiempo;
- identificador de la solicitud;
- huella del modelo y de la entrada;
- probabilidad, franja y factores principales;
- decisión final y persona analista.

El registro se conserva al menos seis meses.

## Plan de seguimiento (art. 72)
- **Mensual:** PSI de variables y del puntaje (alerta si supera 0,10) y DIR por grupo (suspensión si es menor de 0,80; alerta si la amplificación frente a la brecha observada supera 0,05).
- **Estado inicial:** alerta activa para mayores de 74 años (amplificación de 0,056 con el umbral actual; 0,042 a igual número de créditos). Sus propuestas de rechazo tienen segunda revisión humana obligatoria.
- **En cada recalibración:** ajustar el umbral para conceder el mismo volumen de créditos que la práctica vigente y comparar toda política de equidad a igual capacidad, reportando conteos absolutos de personas excluidas.
- **Trimestral:** concordancia entre persona analista y sistema.
- **Anual:** recalibración y nueva auditoría completa.

## Carta modelo de explicación al solicitante (art. 86 RIA; art. 15.1.h y 22 RGPD)
> Estimada persona solicitante: su solicitud de crédito hipotecario fue evaluada por una persona analista con el apoyo de un sistema de inteligencia artificial. El sistema estimó una probabilidad de aprobación de 66,1 %, inferior al nivel de referencia de 70,2 %. Los factores que más influyeron fueron: relación deuda/ingreso; propósito del préstamo (refinanciación con retiro de efectivo); relación préstamo/ingreso. Su origen étnico, raza, sexo o edad no se utilizaron en esta evaluación. Según el análisis del sistema, la evaluación sería favorable si usted pudiera reducir su relación deuda/ingreso en 3 puntos porcentuales. Usted tiene derecho a solicitar la revisión por otra persona analista, a presentar información adicional y a expresar su punto de vista dentro de los 30 días siguientes.

*(Carta generada a partir del caso C1 de la auditoría; valores reales del modelo.)*
