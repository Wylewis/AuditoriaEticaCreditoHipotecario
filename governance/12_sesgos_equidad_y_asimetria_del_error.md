# 12. Sesgos, métricas de equidad y asimetría del error

## 1. Los algoritmos no son jueces objetivos: taxonomía del sesgo aplicada
| Tipo de sesgo | ¿Presente? | Evidencia | Tratamiento |
|---|---|---|---|
| Histórico | Sí | Brecha observada hispano/no hispano de 0,916 y brecha condicionada humana OR 0,802 | El modelo no observa la etnia; se audita la brecha condicionada |
| De representación | Sí | Grupos pequeños (Hawái e islas del Pacífico, n < 700; indígenas, n ≈ 2.900) | Métricas con IC y del peor subgrupo |
| De medición | Sí | Deuda/ingreso publicada en rangos; ingreso declarado; sin puntaje crediticio | Se documenta como limitación |
| De selección y muestreo | Sí | Solo solicitudes decididas; un solo estado | Validación en Nuevo México; advertencia de alcance |
| De etiqueta | **Sí, crítico** | La etiqueta es la *decisión humana*, no el pago efectivo del crédito | La brecha condicionada separa sesgo de etiqueta y diferencias financieras |
| Algorítmico | Bajo | Optimizar la pérdida global podría ignorar minorías | AUC por grupo entre 0,842 y 0,893 |
| De datos (proxies) | Sí | Las variables financieras permiten inferir la etnia (AUC 0,730) y la geografía también (0,782) | Geografía excluida; auditoría de proxies |

## 2. La falacia de la ceguera
Eliminar la etnia del modelo (*fairness through unawareness*) **no elimina el sesgo**: el atributo sensible no está en X, pero P(etnia | X) sigue siendo informativa (AUC 0,730). Por eso la etnia se conserva para auditar y no se oculta.

## 3. Matriz de métricas y teorema de imposibilidad
| Contraste | Tasa base (grupo / referencia) | Paridad demográfica (DIR) | ΔTPR (igualdad de oportunidades) | ΔFPR (*equalized odds*) | ΔPPV (paridad predictiva) |
|---|---|---|---|---|---|
| Hispano o latino vs No hispano | 73,9 % / 80,7 % | 0,916 | −0,036 | −0,011 | −0,036 |
| Negra o afroamericana vs Blanca | 71,0 % / 80,0 % | 0,928 | −0,013 | 0,005 | −0,052 |
| Indígena americana o nativa de Alaska vs Blanca | 65,5 % / 80,0 % | 0,827 | −0,036 | −0,094 | −0,047 |
| Mujer vs Hombre | 75,2 % / 76,0 % | 0,947 | −0,028 | −0,057 | 0,010 |
| >74 vs 35-44 | 72,7 % / 78,6 % | 0,868 | −0,071 | −0,073 | −0,018 |

Las tasas base difieren (por ejemplo, 73,9 % frente a 80,7 %). Por lo tanto, es **matemáticamente imposible** igualar a la vez las tres métricas.

**Elección explícita:**
- **Igualdad de oportunidades (ΔTPR) como métrica rectora**, porque el daño más grave en el crédito es excluir a quien es solvente.
- **Piso legal DIR ≥ 0,80** (regla de los cuatro quintos).
- **Paridad condicionada** a variables financieras.

Se descarta forzar la paridad demográfica porque obligaría a aprobar créditos con riesgo de sobreendeudamiento.

## 4. Desempeño en el peor subgrupo
| Grupo (5 peores por AUC) | n | AUC | Exactitud balanceada | ECE |
|---|---|---|---|---|
| Nativa de Hawái o islas del Pacífico | 627 | 0,842 | 0,770 | 0,052 |
| Negra o afroamericana | 6.908 | 0,844 | 0,760 | 0,032 |
| 45-54 | 44.865 | 0,849 | 0,764 | 0,016 |
| Hispano o latino | 46.943 | 0,849 | 0,763 | 0,024 |
| <25 | 7.445 | 0,850 | 0,775 | 0,023 |

## 5. La asimetría del error: no todos los fallos cuestan lo mismo
- **Falso positivo:** recomendar aprobar a quien fue rechazado históricamente. **Costo: sobreendeudamiento** del solicitante y pérdida para la entidad.
- **Falso negativo:** recomendar rechazar a quien fue aprobado históricamente. **Costo: exclusión** del acceso a la vivienda.

En el umbral elegido (0,702):
- hay 16.246 falsos positivos (FPR 34,7 %) y 19.245 falsos negativos (FNR 11,1 %);
- **la exclusión errónea afecta más a los solicitantes hispanos** (FNR 13,9 % frente a 10,3 %). Por eso toda propuesta de rechazo pasa por revisión humana obligatoria.

| Umbral | Tasa de aprobación | FPR (sobreendeudamiento) | FNR (exclusión) | FNR hispano / no hispano | DIR hispano |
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

Elegir el umbral es una **declaración de valores morales**, no un problema de ingeniería. El umbral elegido reproduce la permisividad histórica: no traslada el riesgo de sobreendeudamiento a los solicitantes ni aumenta la exclusión.

## 6. Justicia (sistémica) frente a equidad (matemática)
- **Equidad matemática:** el modelo no trata distinto a perfiles financieramente equivalentes (OR 1,008).
- **Justicia sistémica:** queda una brecha estructural de ahorro y endeudamiento que **no puede programarse como salida del modelo**. Las respuestas sociotécnicas son tres:
  - intervención en el pipeline (auditoría y mitigación evaluadas);
  - métricas contextuales, según el costo del falso negativo frente al falso positivo;
  - supervisión humana con contestabilidad.

Además, la entidad puede ofrecer **programas de apoyo al pago inicial** fuera del modelo.

## 7. Comparación a igual capacidad: el mismo número de créditos
Una política "más equitativa" solo puede atribuirse a la equidad si se compara con la línea base **concediendo exactamente el mismo número de créditos**. Si no, la mejora de una brecha puede esconder dos cosas:
- más personas solventes excluidas en total;
- un simple cambio en el volumen aprobado.

Por eso todas las estrategias se comparan aquí con los **172.614 créditos** que se concedieron en 2025, y se reportan **conteos absolutos**, no solo tasas.

| Política (todas con 172.614 créditos) | Solventes excluidos | Hispanos excluidos | No hispanos excluidos | Aprobados que la historia rechazó | DIR hispano | DIR mujer | DIR mayor de 74 | Exactitud balanceada |
|---|---|---|---|---|---|---|---|---|
| Decisiones históricas (observadas) | 0 | 0 | 0 | 0 | 0,916 | 0,989 | 0,924 | 1,000 |
| Modelo (base) | 17.015 | 4.267 | 9.465 | 17.015 | 0,921 | 0,951 | 0,882 | 0,769 |
| Reponderación | 16.995 | 4.196 | 9.482 | 16.995 | 0,924 | 0,954 | 0,880 | 0,769 |
| Gradiente exponenciado | 19.555 | 4.016 | 11.582 | 19.555 | 0,959 | 0,974 | 0,916 | 0,735 |
| Umbrales por grupo (paridad) | 17.197 | 2.767 | 11.110 | 17.197 | 1,000 | 0,948 | 0,864 | 0,767 |

Con el mismo número de créditos que la historia, cada aprobación indebida implica una exclusión indebida. Por eso las columnas de solventes excluidos y de aprobados que la historia rechazó coinciden.

Lectura:
- **Modelo base:** con el mismo volumen que la historia no amplifica la brecha étnica (0,921 frente a 0,916), pero sí la de mujeres y mayores de 74 años.
- **Reponderación:** mejora levemente todo (20 solventes excluidos menos, DIR 0,924). Es una mejora marginal, sin costo.
- **Gradiente exponenciado:** sube la paridad a 0,959, pero **excluye a 2.540 solicitantes solventes más** que el modelo base. Baja 251 exclusiones hispanas a costa de 2.117 no hispanas. La brecha se cierra sobre todo porque empeora la situación de los no hispanos, más que por la mejora de los hispanos.
- **Umbrales por grupo:** logran la paridad (1,000) redistribuyendo errores: 1.500 exclusiones hispanas menos y 1.645 no hispanas más (182 más en total). Además usan la etnia en cada decisión y empeoran el DIR de mayores de 74 años (0,864).
- **Con su umbral:** el modelo concede 2.999 créditos menos que la práctica de 2025. Por eso las brechas medidas con ese umbral (DIR mayor de 74 de 0,868) son algo mayores que a igual capacidad. Ese efecto de volumen se corrige recalibrando el umbral.
