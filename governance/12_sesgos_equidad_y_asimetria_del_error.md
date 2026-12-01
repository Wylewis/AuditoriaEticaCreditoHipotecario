# 12. Sesgos, métricas de equidad y asimetría del error

**Advertencia de lectura.** La etiqueta es la decisión histórica del prestamista. Toda métrica que la usa como verdad (TPR, FPR, PPV, exactitud) mide **concordancia con una práctica que puede estar sesgada**, no mérito crediticio. Un "rechazo discordante" es una persona que la práctica aprobó y el modelo rechazaría: puede ser un error del modelo o una corrección de la práctica, y sin datos de pago no se puede saber.

## 1. Taxonomía del sesgo aplicada
| Tipo de sesgo | ¿Presente? | Evidencia | Tratamiento |
|---|---|---|---|
| De etiqueta | **Sí, crítico** | La etiqueta es la decisión humana, no el pago | Objetivo reformulado; no se infiere solvencia; DIR como métrica principal |
| Histórico | Sí | Brecha observada 0,916; asociación condicionada OR 0,816 | Sensibilidad con efectos fijos y E-value |
| De representación | Sí | Grupos pequeños (Hawái, indígenas) | IC y peor subgrupo |
| De medición | Sí | Deuda/ingreso en rangos; ingreso declarado; sin puntaje | Limitación declarada |
| De selección | Sí | Solo solicitudes decididas; un estado | Validación en Nuevo México |
| Algorítmico | Medio | Amplificación para mujeres y mayores a igual capacidad | Seguimiento por grupo |
| Por proxies | Sí | Variables del modelo infieren la etnia (AUC 0,730); geografía (0,782) | Geografía excluida; la información étnica persiste |

## 2. La falacia de la ceguera
Quitar la etnia del modelo no elimina el sesgo: P(etnia | X) sigue siendo informativa (AUC 0,730). Por eso la etnia se conserva para auditar.

## 3. Matriz de métricas y teorema de imposibilidad
| Contraste | Tasa base (grupo / referencia) | DIR | ΔTPR | ΔFPR | ΔPPV |
|---|---|---|---|---|---|
| Hispano o latino vs No hispano | 73,9 % / 80,7 % | 0,916 | −0,036 | −0,011 | −0,036 |
| Negra o afroamericana vs Blanca | 71,0 % / 80,0 % | 0,928 | −0,013 | 0,005 | −0,052 |
| Indígena americana o nativa de Alaska vs Blanca | 65,5 % / 80,0 % | 0,827 | −0,036 | −0,094 | −0,047 |
| Mujer vs Hombre | 75,2 % / 76,0 % | 0,947 | −0,028 | −0,057 | 0,010 |
| >74 vs 35-44 | 72,7 % / 78,6 % | 0,868 | −0,071 | −0,073 | −0,018 |

Las tasas base difieren, así que no se pueden igualar las tres familias de métricas a la vez (Kleinberg et al., 2017). La incompatibilidad depende de esas tasas base y de que la predicción no sea perfecta.

**Elección explícita:**
- **Métrica principal: paridad de selección (DIR) a igual número de aprobaciones.** Es la única que no depende de la etiqueta potencialmente sesgada y no se ve afectada por el volumen.
- **ΔTPR y ΔFPR:** se reportan como diferencias de concordancia con la práctica, no como "igualdad de oportunidades" en sentido sustantivo.
- **Umbral de 0,80:** solo alerta heurística. Proviene de la regla de cuatro quintos del empleo en EE. UU. (29 CFR 1607.4(D)); no es un piso legal europeo, donde la evaluación es contextual (Wachter et al., 2021), ni una prueba de ausencia de discriminación.

## 4. Asociación condicionada y sensibilidad
- **Logit de la práctica histórica:** OR hispano 0,816 (IC 95 % 0,791 a 0,842).
- **Logit de las decisiones del modelo:** OR 1,062 (IC 95 % 1,023 a 1,102).

El modelo no reproduce la asociación negativa de la práctica: su OR es levemente mayor que 1. Esto es en buena parte una propiedad del diseño, porque el modelo decide solo con las variables que la regresión usa como control. **No prueba ausencia de discriminación**: la información étnica está en esas mismas variables.

**Sensibilidad.** Modelos de probabilidad lineal, coeficiente hispano en puntos porcentuales, con errores agrupados por entidad:

| Resultado | Especificación | Coeficiente (pp) | IC 95 % | Entidades / condados |
|---|---|---|---|---|
| Práctica histórica | Sin efectos fijos | −2,56 | −3,62 a −1,50 | 787 / 16 |
| Práctica histórica | Efectos fijos de entidad | −3,30 | −4,34 a −2,26 | 787 / 16 |
| Práctica histórica | Efectos fijos de entidad y de condado | −3,36 | −4,38 a −2,33 | 787 / 16 |
| Modelo | Sin efectos fijos | 0,62 | −0,20 a 1,44 | 787 / 16 |
| Modelo | Efectos fijos de entidad | 0,61 | −0,04 a 1,26 | 787 / 16 |
| Modelo | Efectos fijos de entidad y de condado | 0,67 | 0,04 a 1,30 | 787 / 16 |

- **E-value** (VanderWeele y Ding, 2017): 1,45 para el OR histórico (límite del IC: 1,40). Un factor omitido asociado con la etnia y con la aprobación con un riesgo relativo de 1,45 bastaría para explicar la brecha. El puntaje crediticio es un candidato plausible.
- **Lectura:** la brecha histórica es una **asociación robusta a entidad y territorio, no una prueba causal de discriminación**.

## 5. Matriz de errores por grupo frente a la decisión histórica
Modelo a igual número de aprobaciones que la práctica, población de 2025.

| Grupo | n | Aprobados por la práctica | Concordancia en aprobación | Rechazos discordantes (FNR) | Rechazados por la práctica | Aprobaciones discordantes (FPR) | Concordancia en rechazo |
|---|---|---|---|---|---|---|---|
| Hispano o latino | 46.943 | 34.710 | 30.443 | 4.267 (12,3 %) | 12.233 | 4.300 (35,1 %) | 7.933 |
| No hispano | 128.799 | 103.930 | 94.465 | 9.465 (9,1 %) | 24.869 | 8.982 (36,1 %) | 15.887 |
| Mujer | 47.316 | 35.576 | 30.849 | 4.727 (13,3 %) | 11.740 | 3.556 (30,3 %) | 8.184 |
| Hombre | 74.314 | 56.479 | 50.438 | 6.041 (10,7 %) | 17.835 | 6.399 (35,9 %) | 11.436 |
| >74 | 13.389 | 9.729 | 8.272 | 1.457 (15,0 %) | 3.660 | 1.157 (31,6 %) | 2.503 |
| 35-44 | 47.768 | 37.565 | 34.240 | 3.325 (8,8 %) | 10.203 | 3.908 (38,3 %) | 6.295 |
| Negra o afroamericana | 6.908 | 4.908 | 4.352 | 556 (11,3 %) | 2.000 | 739 (37,0 %) | 1.261 |
| Indígena americana o nativa de Alaska | 2.903 | 1.900 | 1.647 | 253 (13,3 %) | 1.003 | 265 (26,4 %) | 738 |
| Blanca | 153.967 | 123.237 | 110.962 | 12.275 (10,0 %) | 30.730 | 11.200 (36,4 %) | 19.530 |

## 6. Calibración por grupo (2025)
| Grupo | Tasa observada | Probabilidad media | Sesgo (p − tasa) | ECE |
|---|---|---|---|---|
| Hispano o latino | 73,9 % | 74,0 % | 0,001 | 0,024 |
| No hispano | 80,7 % | 78,8 % | −0,019 | 0,019 |
| Asiática | 80,2 % | 80,6 % | 0,004 | 0,009 |
| Blanca | 80,0 % | 78,1 % | −0,019 | 0,020 |
| Dos o más razas minoritarias | 72,7 % | 73,7 % | 0,010 | 0,043 |
| Indígena americana o nativa de Alaska | 65,5 % | 68,5 % | 0,031 | 0,031 |
| Nativa de Hawái o islas del Pacífico | 72,2 % | 70,8 % | −0,014 | 0,052 |
| Negra o afroamericana | 71,0 % | 73,4 % | 0,024 | 0,032 |
| Hombre | 76,0 % | 75,5 % | −0,005 | 0,013 |
| Mujer | 75,2 % | 73,0 % | −0,021 | 0,025 |
| 25-34 | 83,6 % | 82,2 % | −0,014 | 0,014 |
| 35-44 | 78,6 % | 78,5 % | −0,002 | 0,013 |
| 45-54 | 77,3 % | 77,0 % | −0,003 | 0,016 |
| 55-64 | 77,4 % | 76,3 % | −0,011 | 0,018 |
| 65-74 | 76,9 % | 74,4 % | −0,024 | 0,026 |
| <25 | 84,7 % | 82,5 % | −0,022 | 0,023 |
| >74 | 72,7 % | 71,0 % | −0,017 | 0,022 |

## 7. Desempeño en el peor subgrupo
| Grupo (5 peores por AUC) | n | AUC | Exactitud balanceada | ECE |
|---|---|---|---|---|
| Nativa de Hawái o islas del Pacífico | 627 | 0,842 | 0,770 | 0,052 |
| Negra o afroamericana | 6.908 | 0,844 | 0,760 | 0,032 |
| 45-54 | 44.865 | 0,849 | 0,764 | 0,016 |
| Hispano o latino | 46.943 | 0,849 | 0,763 | 0,024 |
| <25 | 7.445 | 0,850 | 0,775 | 0,023 |

## 8. Asimetría del error respecto de la práctica
- **Aprobación discordante:** el modelo aprobaría a quien la práctica rechazó. Puede corregir un rechazo injusto o aprobar a alguien sin capacidad de pago; el sistema no puede distinguirlo.
- **Rechazo discordante:** el modelo rechazaría a quien la práctica aprobó. Puede excluir a alguien o corregir una aprobación laxa; tampoco puede distinguirlo.

En el umbral elegido (0,702) hay 16.246 aprobaciones discordantes y 19.245 rechazos discordantes. Los rechazos discordantes son más frecuentes entre solicitudes hispanas aprobadas por la práctica (FNR 13,9 % frente a 10,3 %).

| Umbral | Tasa de aprobación | FPR (aprob. discordante) | FNR (rechazo discordante) | FNR hispano / no hispano | DIR hispano |
|---|---|---|---|---|---|
| 0,50 | 85,7 % | 46,7 % | 3,7 % | 4,8 % / 3,4 % | 0,946 |
| 0,55 | 84,2 % | 44,1 % | 4,9 % | 6,4 % / 4,5 % | 0,939 |
| 0,60 | 82,5 % | 41,5 % | 6,3 % | 8,2 % / 5,8 % | 0,934 |
| 0,65 | 80,3 % | 38,3 % | 8,3 % | 10,5 % / 7,6 % | 0,927 |
| 0,70 | 77,5 % | 34,8 % | 11,0 % | 13,7 % / 10,2 % | 0,916 |
| 0,7025 (elegido) | 77,3 % | 34,7 % | 11,2 % | 13,9 % / 10,3 % | 0,916 |
| 0,75 | 73,6 % | 30,5 % | 14,7 % | 17,9 % / 13,8 % | 0,905 |
| 0,80 | 68,0 % | 25,0 % | 20,3 % | 23,9 % / 19,4 % | 0,894 |
| 0,85 | 59,7 % | 18,4 % | 29,0 % | 33,1 % / 28,2 % | 0,878 |
| 0,90 | 49,2 % | 12,2 % | 40,8 % | 45,2 % / 40,1 % | 0,857 |

Elegir el umbral es una decisión de valores. Sin datos de pago, la única opción defendible es **preservar el volumen histórico**, no optimizar un riesgo que no se observa.

## 9. Comparación a igual capacidad: el mismo número de aprobaciones
Una política solo puede compararse con otra concediendo **exactamente el mismo número de créditos**. Aquí se usan los 172.614 de 2025, con conteos absolutos e IC bootstrap.

| Política (todas con 172.614 aprobaciones) | Rechazos discordantes | Hispanos | No hispanos | DIR hispano (IC 95 %) | DIR mujer | DIR mayor de 74 | Δ rechazos discordantes vs base (IC 95 %) |
|---|---|---|---|---|---|---|---|
| Decisiones históricas (observadas) | 0 | 0 | 0 | 0,916 (0,911 a 0,921) | 0,989 | 0,924 | — |
| Modelo (base) | 17.015 | 4.267 | 9.465 | 0,921 (0,916 a 0,927) | 0,951 | 0,882 | 0 (0 a 0) |
| Reponderación | 16.995 | 4.196 | 9.482 | 0,924 (0,918 a 0,929) | 0,954 | 0,880 | −20 (−115 a 75) |
| Gradiente exponenciado | 19.555 | 4.016 | 11.582 | 0,959 (0,953 a 0,965) | 0,974 | 0,916 | 2.540 (2.242 a 2.825) |
| Umbrales por grupo (paridad) | 17.197 | 2.767 | 11.110 | 1,000 (0,994 a 1,005) | 0,948 | 0,864 | 182 (30 a 305) |
| Regresión logística | 21.406 | 5.523 | 12.170 | 0,918 (0,913 a 0,924) | 0,928 | 0,834 | 4.391 (4.155 a 4.668) |
| GAM aditivo interpretable | 18.582 | 4.635 | 10.555 | 0,923 (0,918 a 0,929) | 0,954 | 0,883 | 1.567 (1.349 a 1.815) |
| Boosting sin restricciones | 16.111 | 3.923 | 9.048 | 0,924 (0,919 a 0,929) | 0,959 | 0,891 | −904 (−1.088 a −714) |

A igual capacidad, cada rechazo discordante se compensa con una aprobación discordante. La referencia es la práctica histórica, que puede estar sesgada: una diferencia de conteos significa **redistribución de discordancias**, no personas solventes excluidas.

**Lectura:**
- **Modelo base:** no amplía la brecha étnica, pero sí la de mujeres y la de mayores de 74 años.
- **Reponderación:** cambia la distribución de forma marginal (−20 rechazos discordantes respecto del base).
- **Gradiente exponenciado:**
  - sube el DIR a 0,959;
  - aumenta las discordancias en 2.540;
  - reduce 251 discordancias hispanas y añade 2.117 no hispanas.
- **Umbrales por grupo:** logran la paridad (1,000) usando la etnia en cada decisión. Su licitud depende de la jurisdicción, la finalidad y la base legal, por lo que aquí son solo un experimento. Además empeoran el DIR de mayores de 74 años (0,864).
- **Con su umbral:** el modelo concede 2.999 créditos menos que la práctica de 2025, lo que infla las brechas medidas.

*Estas comparaciones usan 2025 después de congelar el modelo: son un análisis exploratorio, no una evaluación confirmatoria.*
