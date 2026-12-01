# 14. Impacto social y riesgos

## 1. Impacto en las personas y en la sociedad
- **Escalar la práctica histórica:**
  - el sistema reproduce con alta consistencia (AUC 0,859) decisiones que el propio análisis considera posiblemente sesgadas (OR 0,816);
  - automatizarlas puede consolidar esa desigualdad con apariencia técnica;
  - es el riesgo social principal.
- **Sin evidencia sobre el pago:** el sistema no sabe si un rechazo protege o excluye, ni si una aprobación ayuda o endeuda. Por eso no puede afirmarse ningún beneficio para los solicitantes.
- **Proxies:** excluir la geografía reduce la exposición, pero las 16 variables restantes permiten inferir la etnia (AUC 0,730).
- **Personas mayores y mujeres:** la brecha se amplía a igual capacidad (0,882 y 0,951, frente a 0,924 y 0,989).
- **Riesgo territorial:** en Nuevo México la brecha étnica se amplía (0,872 frente a 0,905).
- **Transferencia a otros mercados:** lo transferible es el **procedimiento de auditoría**, no el modelo. Aplicarlo en mercados latinoamericanos requeriría datos, normas y validación locales.

## 2. Impacto en el trabajo
Revisar el 54,0 % de las solicitudes requiere ≈ 482 horas de analista por cada 1.000 solicitudes, con los supuestos del documento 13. Un sistema que reduzca esa carga a costa de confirmar recomendaciones sin revisión (*rubber-stamping*) trasladaría el riesgo a los solicitantes. Compromisos para un piloto:
- formación continua;
- medición del desplazamiento de tareas;
- no reducir la contratación de analistas junior sin evaluar su efecto.

## 3. Impacto ambiental
El pipeline consumió **18,6 Wh** (9,0 g CO₂e, estimación de codecarbon con la red de Bolivia).

## 4. Riesgos principales (resumen del documento 04)
| Riesgo | Nivel residual |
|---|---|
| Validez de constructo (etiqueta = decisión histórica) | **Alto: impide el despliegue** |
| Reproducción y escalado del sesgo histórico | Alto |
| Amplificación para mujeres y mayores | Medio |
| Rechazos discordantes más frecuentes en hispanos (FNR 13,9 % frente a 10,3 %) | Medio |
| Uso fuera del dominio | Alto, mitigado con prohibición expresa |
| Sesgo de automatización y capacidad de revisión | Medio-alto (no medido) |
| Difusión de registros individuales | Medio-bajo (incidente corregido) |
| Extracción del modelo y membresía | Medio |
