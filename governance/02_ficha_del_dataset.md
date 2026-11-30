# 02. Ficha del conjunto de datos (Datasheet) — art. 10 RIA

## Motivación
- **Finalidad:** desarrollar y auditar un prototipo de evaluación de solvencia hipotecaria con estándares éticos europeos.
- **Creador original:** Consumer Financial Protection Bureau (CFPB), en virtud de la Home Mortgage Disclosure Act de EE. UU. La ley persigue, entre otros fines, *identificar posibles patrones de préstamo discriminatorios*. Esto hace a los datos especialmente adecuados para auditar sesgos.
- **Acceso:** público y gratuito, listado en data.gov ("HMDA Public Data (Starting in 2017)"). Se descarga mediante la API oficial del CFPB, sin registro.

## Composición
- **Unidad de análisis:** solicitud de crédito hipotecario con decisión final de aprobación (préstamo originado) o rechazo.
- **Alcance:** estado de Arizona, años 2024 (desarrollo) y 2025 (despliegue simulado).
- **Tamaño final:** 206.072 solicitudes en 2024 y 219.493 en 2025.
- **Variable objetivo:** aprobado (1) o rechazado (0). Tasa de aprobación: 76,5 % en 2024 y 78,6 % en 2025.
- **Variables del modelo (16):** monto, relación préstamo/valor, plazo, valor de la propiedad, ingreso, deuda/ingreso, préstamo/ingreso, tipo de préstamo, propósito, prelación del gravamen, línea de crédito abierta, ocupación, método de construcción, número de unidades, existencia de co-solicitante y límite de préstamo conforme.
- **Atributos protegidos (solo auditoría):** etnia, raza, sexo y grupo de edad, según las categorías derivadas del CFPB.
- **Representación por etnia (2025):** no hispano 58,7 %, hispano o latino 21,4 %, no declarada 15,3 % y solicitud conjunta 4,6 %.

## Proceso de selección (2025)
- Solicitudes aprobadas o rechazadas: 234.045
- Excluye fines comerciales o exentas: 221.898
- Excluye hipotecas inversas: 220.282
- Solo personas físicas (excluye edad no aplicable): 219.548
- Solo viviendas de 1 a 4 unidades: 219.546
- Excluye propósito no aplicable: 219.493

## Preprocesamiento y limpieza
- Los valores "NA" y "Exempt" se tratan como faltantes; el modelo los procesa de forma nativa.
- La relación deuda/ingreso se publica en rangos y se convierte al punto medio de cada rango.
- La relación préstamo/ingreso se deriva como monto / (ingreso × 1.000) cuando el ingreso es positivo.
- **Faltantes (2025):** deuda/ingreso 5,8 %, préstamo/valor 5,0 %, ingreso 4,9 % y valor de la propiedad 3,2 %. El 84,5 % de los registros sin ingreso son refinanciaciones y el 83,1 % corresponde a préstamos VA o FHA, lo que es compatible con refinanciaciones simplificadas que no exigen verificar ingresos.

## Variables excluidas y motivo
- **Fuga de información:** tasa de interés, diferencial de tasa, costos, comisiones, comprador del préstamo, estatus HOEPA y motivos de rechazo. Solo existen después de la decisión; por ejemplo, la tasa de interés no aplica en el 100 % de los rechazos.
- **Variables de proceso:** tipo de sistema automatizado de suscripción, tipo de modelo de puntaje y preaprobación. No describen al solicitante; además, las preaprobaciones rechazadas no forman parte de la población.
- **Minimización de datos:** identificador de la entidad, tramo censal, condado y área metropolitana.
- **Proxies geográficos:** porcentaje de población minoritaria y nivel de ingreso del barrio. Se excluyen porque permiten inferir la etnia (AUC 0,782) sin mejorar la predicción (ver ficha del modelo).

## Sesgos conocidos y limitaciones
- **Sesgo de selección:** solo se observan solicitudes decididas. Las retiradas, incompletas o aprobadas y no aceptadas quedan fuera.
- **Sesgo de etiqueta:** la variable objetivo refleja decisiones humanas históricas, que pueden contener discriminación. Por eso se audita la brecha condicionada.
- **Variable omitida:** el puntaje crediticio no es público en HMDA.
- **Privacidad aplicada por el CFPB:** montos redondeados, edad y deuda/ingreso en rangos.
- **Validez externa:** los resultados corresponden a Arizona y no se extrapolan sin nueva validación.

## Usos
- **Usos adecuados:** investigación, docencia y auditoría.
- **Usos no adecuados:** decidir créditos reales sin la validación, supervisión y gobernanza descritas, o reutilizar el sistema en otros mercados sin reentrenarlo y auditarlo.

## Mantenimiento
- **Reproducibilidad:** la descarga se repite con `src/s01_download.py`, y las huellas SHA-256 están en `data/raw/provenance.json`.
- **Actualización:** anual, conforme el CFPB publica cada año.
