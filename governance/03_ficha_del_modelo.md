# 03. Ficha del modelo (Model Card) — art. 11 y Anexo IV RIA

## Detalles del modelo
- **Nombre:** M2_HGB_mono. Gradient boosting por histogramas con restricciones monótonas (scikit-learn HistGradientBoostingClassifier).
- **Hiperparámetros:** {"learning_rate": 0.05, "max_leaf_nodes": 63, "l2_regularization": 1.0}; 308 iteraciones con parada temprana.
- **Restricciones monótonas:** la probabilidad de aprobación nunca aumenta cuando crecen la deuda/ingreso, el préstamo/valor o el préstamo/ingreso, y nunca disminuye cuando crece el ingreso. Se verificaron 0 violaciones en 20.000 pruebas.
- **Umbral de decisión:** 0,7025. Reproduce en validación la tasa histórica de aprobación, para no hacer al sistema más ni menos permisivo que la práctica observada.
- **Huella SHA-256:** `0767858d0f098d65be1cd6a6f828263820528f3a2420b769d51f22d57a5f823a`.
- **Regla de selección (fijada de antemano):** modelo más interpretable con AUC validación >= mejor - 0.01. La regresión logística quedó a más de 0,01 de AUC del mejor modelo; el boosting monótono, a menos de 0,01 del modelo sin restricciones. Por eso se eligió el monótono, más coherente y explicable.

## Uso previsto
- **Uso previsto:** herramienta de apoyo a analistas de crédito hipotecario para personas físicas. Recomienda, explica y prioriza la revisión humana.
- **Usos fuera de alcance:** decisiones totalmente automatizadas, fijación de precios o tasas, publicidad dirigida y uso fuera de la población de entrenamiento sin revalidación.

## Factores
Se evalúa el desempeño y la equidad por etnia, raza, sexo, grupo de edad y la intersección etnia × sexo. Ninguno de esos atributos es variable de entrada.

## Métricas de desempeño
| Modelo | Muestra | AUC | Exactitud | Exactitud balanceada | Brier | ECE |
|---|---|---|---|---|---|---|
| M1_LR | test_2024 | 0,822 | 0,816 | 0,742 | 0,120 | 0,030 |
| M1_LR | deploy_2025 | 0,795 | 0,806 | 0,709 | 0,126 | 0,026 |
| M2_HGB_mono | test_2024 | 0,887 | 0,863 | 0,806 | 0,091 | 0,010 |
| M2_HGB_mono | deploy_2025 | 0,859 | 0,838 | 0,771 | 0,100 | 0,015 |
| M3_HGB | test_2024 | 0,894 | 0,865 | 0,810 | 0,087 | 0,005 |
| M3_HGB | deploy_2025 | 0,869 | 0,847 | 0,783 | 0,096 | 0,010 |

Intervalo de confianza bootstrap del AUC en 2025: 0.8565 a 0.8606.

## Variables más influyentes (SHAP medio absoluto, log-odds)
- Relación deuda/ingreso: 1,051 (26,3 %)
- Propósito del préstamo: 0,580 (14,5 %)
- Relación préstamo/valor: 0,487 (12,2 %)
- Prelación del gravamen: 0,433 (10,8 %)
- Relación préstamo/ingreso: 0,276 (6,9 %)
- Monto solicitado: 0,237 (5,9 %)

## Equidad (población 2025)
- **Etnia:** razón de impacto dispar hispano / no hispano de 0,916 (IC 95 % [0.9099, 0.9218]), igual a la brecha histórica (0,916). Diferencia de igualdad de oportunidades: −0,036.
- **Regla de los cuatro quintos:** se cumple en los 13 contrastes evaluados. El valor mínimo es 0,827 (Indígena americana o nativa de Alaska).
- **Brecha condicionada a variables financieras:** en las decisiones del modelo, OR hispano = 1,008 (p = 0,684). En las decisiones históricas, OR = 0,802 (p < 0,001).
- **Experimento con proxies geográficos:** el AUC no mejora (0,859 frente a 0,859) y la paridad empeora (DIR 0,906). Por eso se excluyen.

## Consideraciones éticas y advertencias
- El modelo aprende de decisiones históricas y reproduce la brecha que existe en los datos. No debe presentarse como "neutral".
- Amplifica levemente la brecha para mujeres y personas mayores de 74 años, lo que obliga a vigilar esos grupos.
- No incorpora el puntaje crediticio, el historial de pagos ni los activos del solicitante.
- No sustituye el juicio profesional ni la evaluación de asequibilidad que exige la Directiva 2014/17/UE.
