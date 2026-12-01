# 06. Evaluación de impacto relativa a la protección de datos (DPIA) — art. 35 RGPD

## Descripción sistemática del tratamiento
- **Datos:** solicitudes de crédito a nivel de registro: variables financieras, etnia, raza, sexo y edad, más las claves de auditoría de entidad y condado. No hay nombres ni identificadores directos.
- **Fuente:** HMDA Public Data, que el CFPB **modifica para proteger la privacidad** antes de publicarla (*modified LAR*). No es una anonimización: se trata como **dato seudonimizado**, porque la combinación de variables con registros públicos de propiedad podría permitir la reidentificación.
- **Finalidad:** investigación y auditoría de un modelo que reproduce decisiones históricas de aprobación.

## Aplicabilidad
Los datos corresponden a residentes de EE. UU. y los publica un organismo estadounidense, por lo que el RGPD no aplicaría territorialmente (art. 3). El proyecto aplica sus principios de forma voluntaria.

## Incidente detectado y corrección
La primera versión pública del repositorio (commits del 30-11-2026) incluía:
- los CSV brutos, con 99 columnas: entidad, tramo censal, condado, atributos protegidos y montos;
- el parquet procesado, con atributos protegidos.

Eso contradecía la minimización y las salvaguardas declaradas. Se corrigió así:
1. Se retiraron del repositorio todos los datos a nivel de registro: `data/raw/*.csv`, `data/processed/*` y la muestra de contrafactuales con atributos protegidos.
2. Se reescribió el historial de Git para eliminarlos de los commits anteriores.
3. Se añadió `.gitignore` para que no vuelvan a publicarse.
4. Las huellas SHA-256 de `data/raw/provenance.json` se mantienen: protegen la **integridad** y permiten verificar los datos, pero no la confidencialidad.

**Riesgo remanente.** Pueden persistir copias en clones de terceros o en cachés de la plataforma. Como los mismos datos son públicos en la fuente oficial del CFPB, el riesgo adicional se considera medio-bajo.

## Necesidad y proporcionalidad (art. 5)
- **Licitud y limitación de la finalidad:** datos públicos de un regulador, usados con una finalidad compatible (detectar discriminación).
- **Minimización:**
  - el modelo usa 16 variables financieras;
  - el tramo censal y el área metropolitana se descartan;
  - entidad y condado se conservan solo localmente para la auditoría;
  - el repositorio publica solo resultados agregados.
- **Exactitud:** faltantes y valores exentos documentados.
- **Conservación:** los datos locales se eliminan con `scripts/purge_local_data.sh` al cerrar la evaluación del proyecto y pueden volver a descargarse de la fuente.
- **Integridad y confidencialidad:** tratamiento solo en el equipo del autor, sin transmisión a terceros. SHA-256 verifica la integridad.

## Categorías especiales (art. 9 RGPD y art. 4 bis RIA)
El origen racial o étnico se trata **solo** para detectar sesgos, con estas salvaguardas:

| Salvaguarda del art. 4 bis | Implementación |
|---|---|
| Necesidad estricta | Sin el atributo no se puede medir la discriminación |
| No uso en el modelo | Excluido por diseño (`config.py`, prueba automática) |
| No transmisión a terceros | Tratamiento local; el repositorio público solo contiene agregados |
| Acceso restringido | Solo el autor, en su equipo |
| Eliminación | Script de purga al cierre de la evaluación |
| Registro | Registros de corrida (`logs/`) |

## Decisiones automatizadas (art. 22)
- **Si el sistema se usara en decisiones reales:** según la sentencia del TJUE C-634/21 (SCHUFA), un puntaje que desempeña un papel determinante constituye una decisión automatizada. El diseño exige intervención humana significativa.
- **Explicación:** según la sentencia C-203/22 (Dun & Bradstreet Austria), debe describir el procedimiento y los principios aplicados de forma comprensible e impugnable. Su comprensión no se validó con solicitantes.

## Riesgos y medidas
| Riesgo | Medida | Residual |
|---|---|---|
| Difusión de registros individuales | Retiro del repositorio y purga del historial | Medio-bajo |
| Reidentificación | Datos locales, sin geografía fina en los resultados | Bajo |
| Uso indebido de atributos protegidos | Separación técnica y prueba automática | Bajo |
| Inferencia de membresía o extracción del modelo | Membresía: resultado negativo limitado. Extracción: límite de consultas, porque ocultar la probabilidad no basta | Medio |
| Decisión automatizada sin garantías | Diseño HITL (no probado) | Medio |

## Conclusión
Con las correcciones, el tratamiento es proporcionado para una finalidad de investigación. Un uso real requeriría una nueva DPIA con datos de desempeño crediticio y su base legal.
