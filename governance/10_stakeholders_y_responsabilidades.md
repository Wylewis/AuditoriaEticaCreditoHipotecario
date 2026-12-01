# 10. Stakeholders, responsabilidad, rendición de cuentas y responsabilidad legal

## 1. Mapa de partes interesadas
| Parte interesada | Interés | Impacto que recibe | Influencia | Cómo se considera |
|---|---|---|---|---|
| Solicitantes de crédito | Acceso justo a la vivienda y trato digno | Muy alto | Baja | No despliegue; explicación y apelación en el diseño |
| Grupos protegidos (hispanos, indígenas, afroamericanos, mujeres, mayores) | No ser discriminados | Alto | Baja | Auditoría por grupo, interseccional y del peor subgrupo |
| Co-solicitantes | Evaluación conjunta correcta | Medio | Baja | Variable de co-solicitante sin atributos protegidos |
| Personas analistas de crédito | Herramienta útil sin perder criterio | Alto | Media | Diseño HITL; estudio de capacidad y de sesgo de automatización exigido |
| Entidad financiera | Riesgo controlado y cumplimiento | Alto | Alta | Advertencia: el modelo no mide solvencia ni satisface la Directiva 2014/17/UE |
| Comité de ética y cumplimiento | Rendición de cuentas | Medio | Alta | Responsable de autorizar o vetar un piloto |
| Reguladores | Cumplimiento normativo | Medio | Muy alta | Matriz de trazabilidad con niveles de evidencia |
| Equipo de desarrollo | Modelo sólido | Medio | Alta | Pipeline reproducible, pruebas e integración continua |
| Proveedor de datos (CFPB) | Uso legítimo de los datos | Bajo | Media | Uso conforme a la finalidad HMDA; no se redistribuyen registros |
| Comunidades y barrios | Evitar el *redlining* algorítmico | Alto colectivo | Baja | Exclusión de variables geográficas; prueba de proxies |
| Organizaciones de consumidores | Transparencia y defensa | Medio | Media | **Consulta no realizada**; protocolo definido abajo |

## 2. Protocolo de consulta (no ejecutado; condición previa a cualquier piloto)
| Grupo | Método | Preguntas clave | Uso del resultado |
|---|---|---|---|
| Solicitantes, con sobrerrepresentación de grupos afectados | Entrevistas y prueba de comprensión de la carta de explicación | ¿Se entiende el motivo? ¿Sabe cómo impugnar? ¿Le parece justo el criterio? | Rediseño de la explicación y del canal de apelación |
| Asociaciones de consumidores y vivienda | Taller con los resultados de equidad | ¿Qué brechas son inaceptables? ¿Qué métrica priorizar? | Umbrales de alerta y métrica rectora |
| Analistas de crédito | Prueba piloto en simulación con casos de control | Tiempo por caso, anulaciones, confianza en la recomendación | Dimensionamiento de franjas y medición del sesgo de automatización |
| Expertos legales | Revisión documental | Base legal de cualquier mitigación y del uso de datos | Ajuste del diseño y de la DPIA |

## 3. Tres dimensiones de la responsabilidad
- **Responsibility (obligación):** quien ejecuta la tarea técnica.
- **Accountability (rendición de cuentas):** quien responde por el resultado.
- **Liability (responsabilidad legal):** quien asume las sanciones.

| Actor (capa) | Responsibility | Accountability | Liability |
|---|---|---|---|
| Proveedor de datos: CFPB (origen) | Procedencia y modificación de los datos públicos para proteger la privacidad | Calidad del conjunto publicado | Limitada |
| *Data scientist* (origen) | Validez de la etiqueta, auditoría y mitigación de sesgos | Ante el comité de ética | — |
| Desarrollador (origen) | Código robusto, validación de entradas, integridad, pruebas | Ante el responsable técnico | — |
| Bibliotecas abiertas (origen) | Corrección de scikit-learn y Fairlearn | Comunidad de código abierto | No aplica |
| Infraestructura (integración) | Seguridad del entorno | Proveedor de la nube o centro de datos | Según contrato |
| Entidad financiera (integración) | No usar el sistema fuera de su finalidad | Dirección y comité de ética (ISO/IEC 42001) | **Sí** |
| Institución supervisora (integración) | Vigilancia del mercado | Ante la ciudadanía | — |
| Persona analista (aplicación) | Revisar cada caso con criterio propio | **Sí** | Disciplinaria |
| Solicitante (aplicación) | Aportar información veraz | Usar los mecanismos de apelación | — |

**Doble función:** en este proyecto, la misma persona diseñó y auditó el sistema. Se mitiga publicando el código, la procedencia de los datos, los registros y las pruebas, para que un tercero pueda repetir la auditoría.

## 4. Caso forense: "un algoritmo deniega un préstamo injustamente"
Supongamos una solicitante hispana con un perfil financiero sólido que recibe una propuesta de rechazo (franja C), y que el rechazo se confirma sin revisión real.

| Dimensión | Actor | Fallo |
|---|---|---|
| Responsibility | *Data scientist* | Entrenar con una etiqueta de decisión histórica sesgada y presentarla como mérito crediticio |
| Accountability | Persona analista | Confirmar sin revisión significativa (*rubber-stamping*) |
| Liability | Entidad financiera | Usar un sistema que no mide solvencia para decidir créditos |

## 5. Trazabilidad: quién, qué, cuándo, por qué y resultado
| Pregunta | Campo del registro |
|---|---|
| ¿Quién? | `analista` y `modelo` + `modelo_sha256` |
| ¿Qué? | `entrada_sha256`, `factores_principales` |
| ¿Cuándo? | `timestamp_utc` |
| ¿Por qué? | `franja`, `recomendacion`, `motivo_de_la_decision_humana` |
| ¿Resultado? | `probabilidad_aprobacion`, `decision_final` |
