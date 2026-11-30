# 06. Evaluación de impacto relativa a la protección de datos (DPIA) — art. 35 RGPD

## Descripción sistemática del tratamiento
- **Datos:** información financiera de solicitudes de crédito (sin nombres ni identificadores directos) y atributos de etnia, raza, sexo y edad.
- **Fuente:** HMDA Public Data, que el CFPB modifica para proteger la privacidad antes de publicarla.
- **Finalidad:** desarrollar y auditar un modelo de evaluación de solvencia.

## Aplicabilidad
Los datos corresponden a residentes de EE. UU. y fueron publicados por un organismo estadounidense, por lo que el RGPD no aplicaría territorialmente (art. 3). El proyecto aplica sus principios de forma voluntaria y trata los datos como seudonimizados, porque la combinación de variables de nivel de préstamo con registros públicos de propiedad podría permitir la reidentificación.

## Necesidad y proporcionalidad (art. 5)
- **Licitud y transparencia:** datos públicos de un regulador, con finalidad compatible (detectar discriminación).
- **Limitación de la finalidad:** uso exclusivo para investigación y auditoría.
- **Minimización:** se eliminan identificador de la entidad, tramo censal, condado y área metropolitana. Se conservan 16 variables financieras y 4 atributos de auditoría.
- **Exactitud:** se documentan faltantes y valores exentos.
- **Limitación del plazo de conservación:** los datos brutos pueden volver a descargarse; los procesados se eliminan al cerrar el proyecto.
- **Integridad y confidencialidad:** huellas SHA-256 y almacenamiento local.

## Categorías especiales (art. 9 RGPD y art. 4 bis RIA)
El origen racial o étnico se trata **solo** para detectar y corregir sesgos, con las salvaguardas del art. 4 bis RIA (antes art. 10.5, trasladado por el Reglamento (UE) 2026/1744):
- Es estrictamente necesario, porque sin el atributo no se puede medir la discriminación.
- No entra en el modelo.
- No se transmite a terceros.
- Se usa solo en la etapa de auditoría.
- No figura en el registro de decisiones.

## Decisiones automatizadas (art. 22)
Según la sentencia del TJUE C-634/21 (SCHUFA), generar un puntaje que determine de manera decisiva la concesión de un crédito constituye una decisión automatizada. Por eso el sistema se diseña como apoyo: ninguna recomendación es definitiva sin intervención humana significativa, y toda persona solicitante puede obtener explicación, expresar su punto de vista e impugnar la decisión. Conforme a la sentencia C-203/22 (Dun & Bradstreet Austria), la explicación describe el procedimiento y los principios efectivamente aplicados (factores y contrafactual), no solo una fórmula técnica.

## Riesgos y medidas
| Riesgo | Medida | Residual |
|---|---|---|
| Reidentificación | Minimización geográfica y de entidad | Bajo |
| Uso indebido de atributos protegidos | Separación técnica en el código (config.py) | Bajo |
| Decisión automatizada sin garantías | Supervisión humana y carta de explicación | Bajo |
| Transferencia o filtración | Datos públicos; sin transferencia a terceros | Bajo |

## Conclusión
El tratamiento es proporcionado y los riesgos residuales son bajos. No es necesaria una consulta previa a la autoridad de control (art. 36).
