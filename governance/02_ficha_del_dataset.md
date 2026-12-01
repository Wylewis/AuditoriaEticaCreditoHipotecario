# 02. Ficha del conjunto de datos (Datasheet) — art. 10 RIA

## Motivación
- **Finalidad en este proyecto:** auditar un modelo que reproduce decisiones históricas de aprobación hipotecaria.
- **Creador original:** Consumer Financial Protection Bureau (CFPB), en virtud de la Home Mortgage Disclosure Act de EE. UU. Entre sus fines está *identificar posibles patrones de préstamo discriminatorios*.
- **Acceso:** público y gratuito, listado en data.gov ("HMDA Public Data (Starting in 2017)"). Se descarga mediante la API oficial del CFPB, sin registro.
- **Privacidad aplicada por la fuente:** el CFPB publica un *modified LAR*: montos redondeados, edad y deuda/ingreso en rangos, sin fechas ni identificadores directos. No es una anonimización completa; aquí se trata como dato **seudonimizado**.

## Composición
- **Unidad de análisis:** solicitud de crédito hipotecario con decisión final.
- **Alcance:** Arizona 2024 (desarrollo) y 2025 (evaluación temporal); Nuevo México 2025 (evaluación externa).
- **Tamaño final:** 206.072 solicitudes en 2024 y 219.493 en 2025.
- **Variable objetivo:** **decisión histórica del prestamista** (`action_taken` = 1, préstamo originado, frente a 3, rechazo). Tasa de aprobación: 76,5 % en 2024 y 78,6 % en 2025. **No** mide pago, mora, impago ni capacidad de pago.
- **Variables del modelo (16):** monto, relación préstamo/valor, plazo, valor de la propiedad, ingreso, deuda/ingreso, préstamo/ingreso, tipo de préstamo, propósito, prelación del gravamen, línea de crédito abierta, ocupación, método de construcción, número de unidades, existencia de co-solicitante y límite de préstamo conforme.
- **Atributos protegidos (solo auditoría):** etnia, raza, sexo y grupo de edad.
- **Claves solo de auditoría (no entran al modelo, no se publican):** identificador de la entidad (LEI) y condado, para la validación agrupada por entidad y los efectos fijos.
- **Representación por etnia (2025):** no hispano 58,7 %, hispano o latino 21,4 %, no declarada 15,3 % y solicitud conjunta 4,6 %.

## Proceso de selección (2025)
- Solicitudes aprobadas o rechazadas: 234.045
- Excluye fines comerciales o exentas: 221.898
- Excluye hipotecas inversas: 220.282
- Solo personas físicas (excluye edad no aplicable): 219.548
- Solo viviendas de 1 a 4 unidades: 219.546
- Excluye propósito no aplicable: 219.493

## Preprocesamiento y limpieza
- Los valores "NA" y "Exempt" se tratan como faltantes.
- La deuda/ingreso se publica en rangos y se convierte al punto medio de cada rango.
- La relación préstamo/ingreso se deriva como monto / (ingreso × 1.000) cuando el ingreso es positivo.
- **Faltantes (2025):** deuda/ingreso 5,8 %, préstamo/valor 5,0 %, ingreso 4,9 % y valor de la propiedad 3,2 %. El 84,5 % de los registros sin ingreso son refinanciaciones y el 83,1 % son préstamos VA o FHA, compatibles con refinanciaciones simplificadas.

## Variables excluidas y motivo
- **Fuga de información:** tasa de interés, diferencial de tasa, costos, comisiones, comprador del préstamo, estatus HOEPA y motivos de rechazo. Solo existen después de la decisión.
- **Variables de proceso:** sistema automatizado de suscripción, tipo de puntaje y preaprobación.
- **Minimización:** tramo censal y área metropolitana.
- **Proxies geográficos:** composición minoritaria e ingreso del barrio. Permiten inferir la etnia (AUC 0,782) sin mejorar la predicción.

## Sesgos conocidos y limitaciones
- **Sesgo de etiqueta (crítico):** la etiqueta es la decisión humana histórica, que puede contener discriminación. Un modelo que la reproduce bien hereda ese sesgo, y las métricas condicionadas a la etiqueta (TPR, FPR) miden concordancia con esa práctica, no mérito crediticio.
- **Sesgo de selección:** solo se observan solicitudes decididas.
- **Variables omitidas:** puntaje crediticio, historial de pagos, activos y efectos del prestamista no están en el modelo.
- **Dependencia por entidad:** la partición aleatoria mezcla prestamistas. La validación agrupada por entidad da un AUC de 0,864 frente a 0,888 con partición aleatoria.
- **Validez externa:** los resultados corresponden a Arizona.

## Usos
- **Adecuados:** investigación, docencia y auditoría de la práctica histórica.
- **No adecuados:** evaluar solvencia o capacidad de pago, decidir créditos o reutilizar el modelo en otros mercados.

## Distribución, conservación y eliminación
- **Datos a nivel de registro:** CSV brutos, parquet procesados y muestras con atributos protegidos se guardan solo en la copia local del autor. Están excluidos del repositorio público (`.gitignore`) y se purgaron del historial de Git.
- **Lo que se publica:** código, resultados agregados, registros de corrida y huellas SHA-256 (`data/raw/provenance.json`). Cualquier persona puede descargar los mismos datos de la fuente oficial y verificar las huellas.
- **Eliminación:** `scripts/purge_local_data.sh` borra los datos locales al cerrar la evaluación del proyecto.
