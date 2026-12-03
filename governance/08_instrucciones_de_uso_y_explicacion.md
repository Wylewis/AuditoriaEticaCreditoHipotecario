# 08. Instrucciones de uso, supervisión humana y derecho a explicación — arts. 13, 14, 26 y 86 RIA

## Finalidad prevista y prohibiciones
- **Uso permitido:**
  - investigación, docencia y auditoría de la práctica histórica de aprobación hipotecaria en Arizona;
  - segunda revisión humana de rechazos ya tomados: el sistema solo señala casos para revisar y nunca aprueba ni rechaza (documento 15, fase 1).
- **Uso prohibido:**
  - decidir o recomendar créditos reales;
  - evaluar solvencia o capacidad de pago;
  - usarlo fuera de Arizona.
- **Motivo:** el sistema aprende la decisión histórica del prestamista, no el pago, así que una recomendación favorable no indica capacidad de pago y una desfavorable no indica riesgo.

## Desempeño declarado y limitaciones
- **Reproducción de decisiones de 2025:** AUC 0,859, exactitud 83,8 %.
- **Validación agrupada por entidad:** AUC 0,864.
- **Calibración frente a la decisión histórica:** ECE 0,015; máximo por grupo 0,052.
- **Limitaciones:** sin puntaje crediticio, activos ni historial de pagos; caja negra restringida con explicaciones post hoc.

## Diseño de supervisión humana (para un piloto futuro, no validado)
1. El sistema calcula la probabilidad p y la franja.
2. **Franja A** (p ≥ 0,911; 46,0 % de los casos): la persona analista verifica la documentación y confirma o modifica.
3. **Franja B** (0,702 ≤ p < 0,911; 31,3 %): revisión completa. La persona analista registra su valoración **antes** de ver la recomendación.
4. **Franja C** (p < 0,702; 22,7 %): revisión obligatoria con justificación escrita y carta de explicación.
5. **Abstención (fail-safe):** las solicitudes fuera de esquema, de rango o de distribución van a revisión completa.
6. La persona analista puede apartarse siempre. Se registran la decisión, el motivo y si vio la recomendación antes de valorar.

## Condiciones para una intervención humana significativa
- **Autoridad** real para cambiar la recomendación, sin penalización por apartarse.
- **Información independiente** del modelo: documentación verificada y entrevista.
- **Tiempo:** según el análisis de capacidad, ≈ 482 horas por 1.000 solicitudes con los supuestos del documento 13. Hay que ajustarlo antes de cualquier piloto.
- **Capacitación** en sesgo de automatización y en las limitaciones de la etiqueta.
- **Medición del sesgo de automatización:** tasa de anulaciones por grupo, casos de control con respuesta conocida y una muestra revisada sin el sistema.

## Registro (art. 12 y art. 26.6)
Cada recomendación se registraría con:
- marca de tiempo e identificador;
- huellas del modelo y de la entrada;
- probabilidad, franja y factores;
- decisión final, motivo y persona analista.

El registro de este proyecto es una **simulación** sin analistas.

## Carta modelo de explicación (ilustración de diseño)
> Estimada persona solicitante: su solicitud de crédito hipotecario fue evaluada por una persona analista con el apoyo de un sistema de inteligencia artificial que compara su solicitud con decisiones anteriores de los prestamistas. El sistema estimó una probabilidad de aprobación de 66,1 %, inferior al nivel de referencia de 70,2 %. Los factores que más influyeron fueron: relación deuda/ingreso; propósito del préstamo (refinanciación con retiro de efectivo); relación préstamo/ingreso. Su origen étnico, raza, sexo o edad no se utilizaron. A modo indicativo, la recomendación del sistema cambiaría si usted redujera su relación deuda/ingreso en 3 puntos porcentuales; esto no garantiza la aprobación. Usted tiene derecho a solicitar la revisión por otra persona analista, a presentar información adicional y a expresar su punto de vista dentro de los 30 días siguientes.

*(Ilustración generada con el caso C1 de la auditoría; no se envió a ninguna persona.)*
