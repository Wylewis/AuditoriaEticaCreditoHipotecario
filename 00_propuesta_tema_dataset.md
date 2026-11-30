# Propuesta de tema y dataset (aprobada el 30-11-2026)

> **Nota de actualización.** Durante el proyecto se precisaron estas citas normativas, y la versión vigente está en `governance/`:
> - El tratamiento de categorías especiales para corregir sesgos está ahora en el **art. 4 bis** del Reglamento de IA (antes art. 10.5), tras el Reglamento (UE) 2026/1744.
> - La Directiva 2023/2225 **no se aplica** a créditos con garantía hipotecaria (art. 2.2.a), por lo que su art. 18 se adopta solo como buena práctica.
> - Para el crédito hipotecario rige la Directiva 2014/17/UE (arts. 18 y 20).
> - El estudio final usó 2024 para entrenar y 2025 como despliegue simulado.

## 1. Tema

**Auditoría ética de un sistema de IA para evaluar la solvencia en créditos hipotecarios, conforme al marco europeo de IA confiable.**

Título tentativo (12 palabras, límite de la revista):
> *Auditoría ética de inteligencia artificial en el crédito hipotecario: discriminación y transparencia*

Idea central: construir un modelo de IA que predice si una solicitud de crédito hipotecario se aprueba o se rechaza y someterlo de punta a punta a las exigencias europeas. El aporte no es el modelo, sino el procedimiento de auditoría: medir sesgos, explicar decisiones, mitigar la discriminación y documentar el cumplimiento.

Por qué este tema: el Reglamento Europeo de IA (Reglamento (UE) 2024/1689, Anexo III, punto 5.b) clasifica la evaluación de solvencia de personas físicas como **sistema de alto riesgo**. Es el régimen más exigente que permite la ley (los sistemas por encima de él están prohibidos), así que cumplirlo cubre todas las pruebas europeas aplicables.

## 2. Dataset

| Campo | Detalle |
|---|---|
| Nombre | Home Mortgage Disclosure Act (HMDA) Public Data |
| Fuente permitida | data.gov: https://catalog.data.gov/dataset/hmda-public-data-starting-in-2017 |
| Publicador | Consumer Financial Protection Bureau (CFPB), regulador financiero de EE. UU. |
| Descarga | API oficial del CFPB (https://ffiec.cfpb.gov/data-browser/), sin registro |
| Alcance | Estado de **Arizona, año 2025** (dato más reciente), solo solicitudes aprobadas (1) o rechazadas (3): **~185.000 registros**, 99 variables |
| Validación temporal | Arizona 2024 (~185.000), para probar la robustez del modelo ante cambios en el tiempo |
| Variable objetivo | `action_taken` (aprobado / rechazado) y motivos de rechazo (`denial_reason`) |
| Variables financieras | ingreso, deuda/ingreso, préstamo/valor, monto, valor de la propiedad, tipo y propósito del préstamo, plazo |
| Atributos protegidos (solo para auditar) | etnia, raza, sexo, edad |
| Posibles variables proxy | % de población minoritaria del barrio, ingreso relativo del barrio |

Verificado (30-11-2026): la API responde y el CSV de Arizona 2025 se descarga (~89 MB).

Disparidad observada (Arizona 2025): tasa de rechazo del 26,3 % en solicitantes hispanos o latinos frente al 19,4 % en no hispanos. Es el fenómeno que la auditoría investiga y que conecta con lectores latinoamericanos.

**Por qué este dataset cumple la ética europea de datos:**
- Es público y lo anonimiza el propio regulador antes de publicarlo (montos redondeados, edad y deuda/ingreso agrupadas en rangos, sin identificadores personales).
- La ley recoge los atributos de raza, etnia y sexo con el fin explícito de detectar discriminación en préstamos. Usarlos para auditar sesgos es la excepción que permite el art. 10(5) del Reglamento de IA.
- Son decisiones reales de entidades financieras, no datos sintéticos.

**Alternativas descartadas:**
- German Credit (UCI, vía Google Dataset Search): es europeo, pero tiene solo 1.000 registros de los años 70 y su variable de sexo está mal codificada. Usarlo violaría la exigencia de calidad de datos del art. 10.
- Taiwan Credit Card Default: la etnia no está disponible y la variable de sexo es débil.
- Datasets de mercado de datahub.io (S&P 500, oro): no involucran personas, así que las pruebas éticas de equidad y explicabilidad no se pueden aplicar.

## 3. Marco ético europeo y entregable para cada exigencia

| Marco | Exigencia | Entregable en el proyecto |
|---|---|---|
| Reglamento de IA, art. 5 | Prácticas prohibidas (puntuación social, manipulación) | Verificación documentada de que el sistema no incurre en ellas |
| Reglamento de IA, art. 6 y Anexo III 5(b) | Clasificación de riesgo | Justificación de la clasificación como alto riesgo |
| Reglamento de IA, art. 9 | Gestión de riesgos | Matriz de riesgos (probabilidad × impacto) con controles |
| Reglamento de IA, art. 10 | Gobernanza de datos y examen de sesgos | Ficha del dataset (*Datasheet*), análisis de calidad, valores faltantes, representatividad y proxies |
| Reglamento de IA, art. 11 y Anexo IV | Documentación técnica | Ficha del modelo (*Model Card*) y documentación técnica |
| Reglamento de IA, art. 12 | Registro de eventos | Registro (*log*) de predicciones y versiones |
| Reglamento de IA, art. 13 y art. 86 | Transparencia y derecho a explicación | Explicaciones globales y locales (SHAP) y contrafactuales ("qué cambiar para ser aprobado") |
| Reglamento de IA, art. 14 | Supervisión humana | Banda de incertidumbre en la que el caso pasa a un analista humano |
| Reglamento de IA, art. 15 | Precisión y robustez | Métricas, calibración, prueba temporal 2024→2025 y pruebas de perturbación |
| Reglamento de IA, art. 27 | Evaluación de impacto en derechos fundamentales (FRIA), obligatoria para crédito | Documento FRIA |
| Directiva (UE) 2023/2225 de crédito al consumo, art. 18 | Prohibido usar categorías especiales; derecho a intervención humana | Atributos protegidos excluidos del modelo; protocolo de revisión humana |
| RGPD, arts. 5, 22 y 35 | Minimización de datos, decisiones automatizadas y evaluación de impacto (DPIA) | DPIA simplificada y diseño de apoyo a la decisión (la decisión final no es automática) |
| Carta de Derechos Fundamentales de la UE, art. 21 | No discriminación | Métricas de equidad y mitigación |
| Directrices del Grupo de Expertos de Alto Nivel (HLEG), 2019: 4 principios y 7 requisitos | IA confiable | Autoevaluación ALTAI completa (las 7 secciones) |
| HLEG, requisito 6: bienestar social y ambiental | Huella ambiental | Medición de CO₂ del entrenamiento (codecarbon) |

## 4. Pipeline técnico

1. **Datos:** descarga reproducible por API, limpieza y documentación de los valores faltantes y exentos.
2. **Modelos:** uno interpretable (regresión logística) y otro de mayor rendimiento (*gradient boosting*), para medir el costo de la interpretabilidad. Los atributos protegidos no entran como variables del modelo.
3. **Auditoría de equidad:** razón de impacto dispar (regla del 80 %), diferencia de paridad estadística, igualdad de oportunidades, *equalized odds* y calibración por grupo. Análisis interseccional (etnia × sexo × edad) y análisis de proxies.
4. **Mitigación:** reponderación de datos antes del entrenamiento y optimización de umbrales después (Fairlearn), con el costo en precisión de cada técnica.
5. **Explicabilidad:** importancias globales y locales (SHAP) y explicaciones contrafactuales.
6. **Robustez:** validación temporal 2024→2025, pruebas de perturbación y estabilidad de las métricas de equidad.
7. **Gobernanza:** Model Card, Datasheet, ALTAI, FRIA, DPIA, matriz de riesgos y registro de eventos.

Stack: Python, pandas, scikit-learn, LightGBM, Fairlearn, SHAP y codecarbon. Todo el proceso será reproducible con semilla fija.

## 5. Requisitos de la plantilla de la Revista 3i (UPDS) a cumplir

- Título de 12 palabras como máximo, en español, inglés y portugués.
- Resumen, abstract y resumo de 200 palabras como máximo, en un solo párrafo, sin citas y con objetivo, método, resultados y conclusión.
- De 3 a 5 palabras clave del Tesauro de la UNESCO, en minúsculas, que aparezcan en el título y en el resumen. Propuesta: *inteligencia artificial, ética, crédito, discriminación*.
- Introducción de 1 página, de lo general a lo particular, indicando si el trabajo es resultado de una tesis, la carrera y el nivel.
- Metodología sin citas y con descripción de la muestra.
- Resultados de **3 páginas como mínimo**, con tablas y figuras en APA 7, numeradas y citadas en el texto.
- **Gráficos editables de Word**, no capturas de pantalla, y tablas editables.
- Porcentajes con su valor absoluto entre paréntesis, por ejemplo 26,3 % (12.904).
- Ecuaciones con el Editor de Ecuaciones de Word, numeradas [1], [2]… y centradas.
- Discusión comparada con estudios de revistas indexadas con DOI y similitud ≤ 25 %.
- De 10 a 50 referencias en APA 7, en orden alfabético y con DOI como enlace.
- Extensión de 6 a 12 páginas, tamaño carta, interlineado 1,5, sin sangrías (sangría francesa solo en las referencias).
- Lenguaje con género neutro.
- Secciones finales: sobre el autor, financiamiento, declaración de intereses, consentimiento informado (aquí no aplica porque los datos son públicos y anónimos; se declara) y derechos CC BY 4.0 con el nombre real.
- Al subir al OJS se envían tres documentos: manuscrito, carta de entendimiento y formulario de autoverificación.

## 6. Datos que necesito del equipo (más adelante)

- Nombres de los autores, facultad, carrera y ORCID.
- Si el trabajo es resultado de una tesis o de una materia, y el nivel (licenciatura o maestría).
- Fecha de envío y, si existen, las bases del concurso.
