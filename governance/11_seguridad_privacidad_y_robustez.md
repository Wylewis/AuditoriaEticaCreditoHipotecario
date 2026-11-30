# 11. Seguridad, privacidad y robustez

## 1. Clasificar y minimizar antes de modelar
| Capa de identidad | Datos del proyecto | Control aplicado |
|---|---|---|
| Datos personales y cuasi-identificadores | No hay nombres ni identificadores directos. Hay cuasi-identificadores: entidad, tramo censal, condado, montos exactos | Se eliminaron la entidad, el tramo censal y el condado. El CFPB redondea los montos y agrupa la edad y la deuda/ingreso en rangos |
| Datos sensibles (art. 9 RGPD) | Origen étnico y racial, sexo, edad | Solo para auditar (art. 4 bis RIA). Nunca entran al modelo ni al registro de decisiones |
| Datos biométricos | Ninguno | No aplica |

**Pregunta de diseño del curso:** ¿este dato mejora materialmente el objetivo o solo aumenta la exposición? Las variables geográficas no mejoran el AUC y empeoran la paridad, por eso se eliminaron.

## 2. Anonimización frente a seudonimización
- **Datos públicos:** HMDA está *modificado* para proteger la privacidad, pero no es anonimización perfecta, por lo que se trata como dato seudonimizado.
- **En producción, seudonimizar y no anonimizar:** el registro de decisiones usa un identificador (`solicitud_id`). Así se pueden explicar decisiones, auditar casos y atender derechos de acceso, rectificación y oposición, cosa que la anonimización completa impediría.

## 3. Arquitectura defensiva del ciclo de vida
| Paso | Estado en el prototipo | Requisito en producción |
|---|---|---|
| Minimizar | Hecho: 16 variables; atributos sensibles separados | Mantener |
| Cifrar | Datos públicos en almacenamiento local | TLS y cifrado en reposo (AES/KMS) del registro de decisiones |
| Aislar | Entorno virtual reproducible | Separar desarrollo y producción; sin datos reales en desarrollo |
| Autorizar | El sistema no decide | Acceso por rol (RBAC); solo analistas registran `decision_final` |
| Validar | **Hecho:** validación de esquema y rangos y detector OOD | Mantener y recalibrar |
| Monitorear | Hecho: PSI, equidad, registros | Tablero mensual y alertas |
| Eliminar | Datos procesados eliminables | Política de retención (mínimo 6 meses de registros, art. 26.6 RIA) |

## 4. Validación de entradas y escalamiento humano (fail-safe)
Toda solicitud con datos fuera de esquema, fuera de rango o fuera de distribución **no recibe recomendación automática**: se escala a revisión humana completa.
- **Despliegue 2025:** se escala el 1,5 % de las solicitudes (0,19 % por esquema o rango y 1,4 % por OOD). La proporción es pareja entre grupos étnicos (del 1,2 % al 1,6 %): la abstención no recae sobre un grupo.
- **Calibración de certeza (AUROC del detector):**
  - valores extremos (montos ×20 o ×0,05): 0,962, con un 46,0 % de esas solicitudes escaladas;
  - registros con dependencias rotas (columnas permutadas): 0,655. Las inconsistencias sutiles entre variables son difíciles de detectar; por eso se mantienen la verificación documental y la revisión humana.

## 5. Cambio de dominio (el pueblo Potemkin estadístico)
El modelo de Arizona se aplicó a 49.443 solicitudes de **Nuevo México 2025**, una población con un 38,4 % de solicitantes hispanos.

| Indicador | Resultado |
|---|---|
| AUC | 0,858, igual que en Arizona (0,859). Lo mismo para hispanos (0,853) y no hispanos (0,851) |
| ECE | 0,022 |
| Tasa de aprobación | Prevista 69,1 %, observada 74,1 %: con el umbral de Arizona el sistema concede 2.453 créditos menos |
| DIR hispano / no hispano con el umbral de Arizona | Modelo 0,849, datos 0,905 |
| DIR hispano / no hispano **a igual número de créditos** (36.630) | Modelo 0,872, datos 0,905: **amplificación de 0,033 atribuible al modelo** |
| AUROC del detector OOD entre Arizona y Nuevo México | 0,554: la población es parecida y el detector no la distingue |

**Conclusión:** un buen AUC no garantiza un comportamiento justo en otra población. Aun concediendo el mismo número de créditos que la práctica local, el modelo amplía la brecha étnica: recalibrar el umbral al volumen local reduce la amplificación, pero no la elimina. El sistema **no debe usarse fuera de Arizona sin recalibrar y repetir la auditoría**. El detector OOD no basta para advertirlo.

## 6. Auditoría de memorización (privacidad del modelo)
- **Brecha de generalización:** AUC de 0,905 en entrenamiento frente a 0,889 fuera de la muestra (diferencia 0,016); log-loss de 0,283 frente a 0,303.
- **Ataque de inferencia de membresía por pérdida:** AUC 0,505.
- **Ataque solo con etiquetas (tipo ALOA, robustez ante ruido):** AUC 0,503.
- **Conclusión:** un AUC de 0,5 equivale a adivinar al azar, así que no hay señal de memorización. La regularización (parada temprana, L2 y mínimo de 40 casos por hoja) cumple el requisito ético de regularizar.

## 7. Amenazas del pipeline
| Amenaza | Control |
|---|---|
| Envenenamiento del conjunto de datos | Procedencia oficial, huellas SHA-256 verificadas y revisión de anomalías |
| Extracción o inversión del modelo | La probabilidad exacta solo la ve la persona analista; la carta al solicitante da factores y contrafactual; acceso autenticado y limitado |
| Fuga de datos personales | Las salidas no contienen datos personales; el registro excluye atributos protegidos |
| Manipulación de la solicitud (*gaming*) | Verificación documental de ingresos, montos y valor de la propiedad. Con ruido del 5 % cambia hasta el 6,9 % de las decisiones |
| Inyección de instrucciones (*prompt injection*) | No aplica: el sistema no usa modelos de lenguaje |

## 8. Blueprint del ingeniero de IA ético
| Control | Estado |
|---|---|
| Medir la precisión en el peor subgrupo | Hecho: peor AUC 0,842 (Nativa de Hawái o islas del Pacífico) frente a 0,859 global |
| Calibrar la certeza con AUROC para OOD | Hecho, con escalamiento humano |
| Inmunización de datos (*Outlier Exposure*) | No aplica directamente: se formula para redes neuronales con salida *softmax*. El objetivo se cubre con el detector OOD y la abstención |
| Auditoría de memorización | Hecho: sin señal de membresía |
