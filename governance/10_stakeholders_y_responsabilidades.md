# 10. Stakeholders, responsabilidad, rendición de cuentas y responsabilidad legal

## 1. Mapa de partes interesadas
| Parte interesada | Interés | Impacto que recibe | Influencia | Cómo se considera |
|---|---|---|---|---|
| Solicitantes de crédito | Acceso justo a la vivienda y trato digno | Muy alto: la decisión altera su trayectoria de vida | Baja | Explicación, contrafactual, apelación, revisión humana |
| Grupos protegidos (hispanos, indígenas, afroamericanos, mujeres, mayores) | No ser discriminados de forma directa ni indirecta | Alto | Baja | Auditoría por grupo, interseccional y del peor subgrupo, con alertas de seguimiento |
| Co-solicitantes | Evaluación conjunta correcta | Medio | Baja | Variable de co-solicitante sin atributos protegidos |
| Personas analistas de crédito | Herramienta útil sin perder criterio ni empleo | Alto: cambia su trabajo | Media | HITL, revisión a ciegas en la franja B, capacitación, prevención de la pérdida de habilidades |
| Entidad financiera | Riesgo controlado, cumplimiento y reputación | Alto | Alta | Umbral que conserva la tasa histórica de aprobación; responsabilidad legal asumida |
| Comité de ética y cumplimiento | Rendición de cuentas | Medio | Alta | Responsable de suspender el sistema y revisar alertas |
| Reguladores (supervisor financiero, protección de datos, vigilancia del mercado) | Cumplimiento normativo | Medio | Muy alta | Matriz de trazabilidad, FRIA, DPIA, registros |
| Equipo de desarrollo (*data scientists*, desarrolladores) | Modelo técnicamente sólido | Medio | Alta | Pipeline reproducible, pruebas y documentación |
| Proveedor de datos (CFPB) | Uso legítimo de los datos públicos | Bajo | Media | Uso conforme a la finalidad de la ley HMDA |
| Comunidades y barrios | Evitar el *redlining* algorítmico | Alto a nivel colectivo | Baja | Exclusión de variables geográficas |
| Organizaciones de consumidores y sociedad civil | Transparencia y defensa | Medio | Media | Pendiente: consulta antes del uso real |

## 2. Tres dimensiones de la responsabilidad
- **Responsibility (obligación):** quien ejecuta la tarea técnica.
- **Accountability (rendición de cuentas):** quien responde por el resultado, lo explica y audita el sistema.
- **Liability (responsabilidad legal):** quien asume las sanciones y el riesgo jurídico.

| Actor (capa) | Responsibility | Accountability | Liability |
|---|---|---|---|
| Proveedor de datos: CFPB (origen) | Procedencia y anonimización de los datos públicos | Calidad del conjunto publicado | Limitada: datos públicos |
| *Data scientist* (origen) | Balancear métricas, auditar y mitigar sesgos | Ante el comité de ética | — |
| Desarrollador (origen) | Código robusto, validación de entradas, integridad | Ante el responsable técnico | — |
| Proveedor del modelo base: bibliotecas abiertas (origen) | Corrección de los algoritmos de scikit-learn y Fairlearn | Comunidad de código abierto | No aplica |
| Fabricante e infraestructura (integración) | Seguridad del entorno de cómputo | Proveedor de la nube o centro de datos | Según contrato |
| Empresa: entidad financiera (integración) | Implantación conforme a las instrucciones de uso (art. 26 RIA) | Dirección y comité de ética (ISO/IEC 42001) | **Sí**: sanciones del RIA y del RGPD, demandas antidiscriminación |
| Institución supervisora (integración) | Vigilancia del mercado | Ante la ciudadanía | — |
| Profesional: persona analista (aplicación) | Revisar cada caso de las franjas B, C y OOD | **Sí**: no confiar ciegamente en la máquina | Disciplinaria, según la política interna |
| Usuario: solicitante (aplicación) | Aportar información veraz | Usar los mecanismos de apelación cuando detecta fallos | — |

## 3. Caso forense: "un algoritmo deniega un préstamo injustamente"
Supongamos una solicitante hispana solvente con propuesta de rechazo (franja C), cuyo rechazo se confirma sin revisión real.

| Dimensión | Actor | Fallo |
|---|---|---|
| Responsibility | *Data scientist* | Si el sesgo provenía de datos no auditados |
| Accountability | Persona analista | Por confirmar sin revisión significativa (*rubber-stamping*) |
| Liability | Entidad financiera | Responde ante el regulador y la persona afectada |

El diseño previene esta cadena de tres formas:
- la franja C exige una justificación escrita;
- se audita la tasa de desacuerdo entre analista y sistema;
- el solicitante recibe una carta con un canal de apelación.

## 4. Trazabilidad: quién, qué, cuándo, por qué y resultado
| Pregunta | Campo del registro de decisiones |
|---|---|
| ¿Quién? | `analista` (persona) y `modelo` + `modelo_sha256` (sistema) |
| ¿Qué? | `entrada_sha256` (huella de los datos), `factores_principales` |
| ¿Cuándo? | `timestamp_utc` y versión del modelo |
| ¿Por qué? | Finalidad: evaluación de solvencia (instrucciones de uso), `franja`, `recomendacion` |
| ¿Resultado? | `probabilidad_aprobacion`, `decision_final` |

**Regla del curso:** que la IA proponga no significa que la IA esté autorizada. El sistema no ejecuta decisiones; solo una persona autorizada puede registrar `decision_final`.
