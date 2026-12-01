# 03. Ficha del modelo (Model Card) — art. 11 y Anexo IV RIA

## Qué predice y qué no
- **Predice:** la probabilidad de que el prestamista **hubiera aprobado** la solicitud, según decisiones de 2024.
- **No predice:** pago, mora, impago, capacidad de pago ni solvencia. HMDA no contiene esa información.
- **Consecuencia:** un AUC alto significa que el modelo imita bien la práctica histórica, con sus aciertos y sus sesgos.

## Detalles del modelo
- **Nombre:** M2_HGB_mono. Gradient boosting por histogramas con restricciones monótonas (scikit-learn).
- **Naturaleza:** caja negra **restringida**. Las restricciones monótonas se verifican (0 violaciones en 20.000 pruebas), pero el modelo combina 308 iteraciones de árboles con interacciones. Su razonamiento solo se observa con explicaciones **post hoc** (SHAP), que no equivalen a interpretabilidad intrínseca.
- **Hiperparámetros:** {"learning_rate": 0.05, "max_leaf_nodes": 63, "l2_regularization": 1.0}.
- **Umbral:** 0,7025. Reproduce en validación la tasa histórica de aprobación. Sin etiquetas de pago no se puede optimizar utilidad ni riesgo, así que el umbral solo preserva el volumen histórico.
- **Huella SHA-256:** `0767858d0f098d65be1cd6a6f828263820528f3a2420b769d51f22d57a5f823a`.

## Selección
- **Regla:** modelo más interpretable (orden M1_LR > M4_GAM > M2_HGB_mono > M3_HGB) con AUC de validación 2024 >= mejor - 0.01; regla documentada en el código, sin preregistro independiente.
- **Aplicación (AUC de validación 2024):** regresión logística 0,825, GAM 0,864, boosting monótono 0,886 y sin restricciones 0,892. El mejor es 0,892; los dos modelos intrínsecamente interpretables quedan fuera de la tolerancia de 0,01.
- **Modelo intrínsecamente interpretable de referencia (GAM):** una curva por variable, sin interacciones. Reproduce las decisiones de 2025 con AUC 0,834, frente a 0,859 del seleccionado. Como la etiqueta no es el pago, la ventaja del boosting es solo una mejor imitación de la práctica pasada. Para cualquier uso futuro con una etiqueta de desempeño real, el GAM debe preferirse salvo que la caja negra muestre una ventaja sustantiva en esa etiqueta (Rudin, 2019).
- **Evidencia:** se evaluaron 32 configuraciones con validación cruzada de cinco pliegues.

## Uso previsto
- **Previsto:** investigación y auditoría de la práctica histórica de aprobación.
- **Fuera de alcance:** decidir o recomendar créditos reales, evaluar solvencia, fijar precios o usarlo fuera de Arizona.

## Desempeño en la tarea de reproducir decisiones históricas
| Modelo | Muestra | AUC | Exactitud balanceada | Brier | ECE |
|---|---|---|---|---|---|
| Regresión logística | test_2024 | 0,822 | 0,742 | 0,120 | 0,030 |
| Regresión logística | deploy_2025 | 0,795 | 0,709 | 0,126 | 0,026 |
| GAM aditivo | test_2024 | 0,864 | 0,785 | 0,102 | 0,011 |
| GAM aditivo | deploy_2025 | 0,834 | 0,750 | 0,110 | 0,018 |
| Boosting monótono | test_2024 | 0,887 | 0,806 | 0,091 | 0,010 |
| Boosting monótono | deploy_2025 | 0,859 | 0,771 | 0,100 | 0,015 |
| Boosting sin restricciones | test_2024 | 0,894 | 0,810 | 0,087 | 0,005 |
| Boosting sin restricciones | deploy_2025 | 0,869 | 0,783 | 0,096 | 0,010 |

- **IC bootstrap del AUC en 2025:** 0.8565 a 0.8606.
- **Validación agrupada por entidad (LEI) en 2024:** AUC medio 0,864 (mínimo 0,801), frente a 0,888 con partición aleatoria.

## Calibración por grupo (2025)
| Grupo | n | Tasa observada | Probabilidad media | ECE |
|---|---|---|---|---|
| Hispano o latino | 46.943 | 73,9 % | 74,0 % | 0,024 |
| No hispano | 128.799 | 80,7 % | 78,8 % | 0,019 |
| Hombre | 74.314 | 76,0 % | 75,5 % | 0,013 |
| Mujer | 47.316 | 75,2 % | 73,0 % | 0,025 |
| 25-34 | 38.657 | 83,6 % | 82,2 % | 0,014 |
| 35-44 | 47.768 | 78,6 % | 78,5 % | 0,013 |
| 45-54 | 44.865 | 77,3 % | 77,0 % | 0,016 |
| 55-64 | 39.724 | 77,4 % | 76,3 % | 0,018 |
| 65-74 | 27.645 | 76,9 % | 74,4 % | 0,026 |
| <25 | 7.445 | 84,7 % | 82,5 % | 0,023 |
| >74 | 13.389 | 72,7 % | 71,0 % | 0,022 |

El ECE máximo es 0,052 (Nativa de Hawái o islas del Pacífico).

## Variables más influyentes (SHAP medio absoluto, log-odds)
- Relación deuda/ingreso: 1,051 (26,3 %)
- Propósito del préstamo: 0,580 (14,5 %)
- Relación préstamo/valor: 0,487 (12,2 %)
- Prelación del gravamen: 0,433 (10,8 %)
- Relación préstamo/ingreso: 0,276 (6,9 %)
- Monto solicitado: 0,237 (5,9 %)

## Equidad (2025)
- **Etnia:** DIR hispano / no hispano 0,916 (IC 95 % 0,910 a 0,922), frente al 0,916 observado.
  - Con el mismo número de aprobaciones que la historia: 0,921.
- **Umbral heurístico de 0,80:** 13 de 13 contrastes están por encima; el mínimo es 0,827 (Indígena americana o nativa de Alaska).
  - El umbral proviene de la regla de cuatro quintos del empleo en EE. UU. (29 CFR 1607.4(D)).
  - Es una alerta, no un piso legal europeo ni una prueba de ausencia de discriminación.
- **Asociación condicionada:**
  - Decisiones históricas: OR hispano 0,816 (IC 95 % 0,791 a 0,842).
  - Decisiones del modelo: OR 1,062 (IC 95 % 1,023 a 1,102). No reproduce la asociación negativa de la práctica.
  - Esto es en parte esperable por diseño: el modelo decide solo con las variables que se usan como control.
- **Sensibilidad de la brecha histórica:** se mantiene con efectos fijos de entidad y de condado (−3,36 puntos porcentuales; IC 95 % −4,38 a −2,33).
  - E-value: 1,45.
  - Un factor omitido asociado con etnia y aprobación con riesgo relativo de esa magnitud podría explicarla. El puntaje crediticio es un candidato plausible.
- **Proxies:** las variables del modelo permiten inferir la etnia (AUC 0,730), así que excluir la etnia no elimina la información étnica.

## Advertencias
- Reproduce una práctica histórica que el propio análisis considera posiblemente sesgada; hacerlo con más consistencia puede escalar decisiones injustas.
- Amplía levemente la brecha para mujeres y personas mayores de 74 años.
- No incorpora puntaje crediticio, historial de pagos ni activos.
- No satisface la evaluación de solvencia de la Directiva 2014/17/UE (art. 18).
