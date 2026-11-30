# 07. Autoevaluación ALTAI — Directrices éticas para una IA fiable (HLEG, 2019-2020)

## Principios éticos
El sistema se evaluó frente a los cuatro principios del HLEG:
- **Respeto de la autonomía humana:** la decisión es humana.
- **Prevención del daño:** se evita tanto el rechazo injusto como el sobreendeudamiento.
- **Equidad:** auditoría y mitigación de sesgos.
- **Explicabilidad:** explicaciones globales, locales y contrafactuales.

## Evaluación de los siete requisitos
| Requisito | Pregunta ALTAI (resumida) | Respuesta y evidencia | Estado |
|---|---|---|---|
| 1. Agencia y supervisión humanas | ¿El sistema podría generar dependencia excesiva o afectar la autonomía de las personas usuarias? | Recomienda sin decidir. La franja de confirmación exige revisión activa y la de rechazo, justificación escrita | Cumple |
| 1. Agencia y supervisión humanas | ¿Qué tipo de supervisión humana existe? | Humano en el circuito (*human-in-the-loop*) en las franjas B y C (54,0 % de los casos) y humano al mando para suspender el sistema | Cumple |
| 2. Robustez técnica y seguridad | ¿Se evaluaron la precisión, la confiabilidad y la reproducibilidad? | AUC 0,887 en 2024 y 0,859 en 2025; calibración ECE 0,015; recarga determinista verificada | Cumple |
| 2. Robustez técnica y seguridad | ¿Se evaluaron ataques, errores y planes de contingencia? | Pruebas de perturbación (máximo 6,9 % de cambios); integridad SHA-256; contingencia: revisión manual completa. Pendiente: pruebas adversariales dirigidas | Cumple con observaciones |
| 3. Privacidad y gobernanza de datos | ¿Se minimizaron los datos y se protegieron las categorías especiales? | Sí: DPIA y ficha del dataset | Cumple |
| 3. Privacidad y gobernanza de datos | ¿Se documentaron la calidad, la integridad y la procedencia? | Embudo de selección, faltantes, fugas y huellas SHA-256 | Cumple |
| 4. Transparencia | ¿Se puede rastrear cada resultado? | Registro de corridas y de decisiones con huellas del modelo y de la entrada | Cumple |
| 4. Transparencia | ¿Las decisiones son explicables para las personas afectadas? | SHAP local, contrafactual accionable (factible en 65,0 % de los rechazos propuestos) y carta en lenguaje claro | Cumple |
| 4. Transparencia | ¿Se comunica a las personas que interactúan con un sistema de IA? | La carta informa del uso de IA, de su papel de apoyo y del derecho a revisión humana | Cumple |
| 5. Diversidad, no discriminación y equidad | ¿Se evaluaron y mitigaron los sesgos? | DIR hispano 0,916; 0 incumplimientos 4/5 en 2025; brecha condicionada no significativa; tres técnicas de mitigación comparadas | Cumple con observaciones |
| 5. Diversidad, no discriminación y equidad | ¿Se consultó a las partes interesadas? | Revisión documental de la normativa y la literatura. Pendiente: consulta con personas solicitantes y organizaciones de consumidores antes de un uso real | Cumple con observaciones |
| 5. Diversidad, no discriminación y equidad | ¿Accesibilidad y diseño universal? | Carta en lenguaje claro; se recomienda ofrecerla en español e inglés y en formato accesible | Cumple |
| 6. Bienestar social y ambiental | ¿Se midió el impacto ambiental? | 18,0 Wh y 8,67 g CO₂e (codecarbon, red de Bolivia) | Cumple |
| 6. Bienestar social y ambiental | ¿Impacto en el trabajo y la sociedad? | Reorienta el trabajo de analistas hacia los casos difíciles. Se descartó la paridad forzada porque, con el mismo número de créditos, excluía a 2.540 solicitantes solventes más | Cumple |
| 7. Rendición de cuentas | ¿El sistema es auditable por terceros? | Código, datos públicos, registros y anexo de verificación permiten una auditoría externa completa | Cumple |
| 7. Rendición de cuentas | ¿Existe gestión de riesgos y mecanismo de reparación? | Registro de riesgos (art. 9), FRIA, canal de reclamación y revisión por segunda persona analista | Cumple |

## Resultado
Se evaluaron los siete requisitos:
- 13 de 16 preguntas cumplen plenamente.
- 3 cumplen con observaciones: pruebas adversariales dirigidas, equidad residual y consulta a partes interesadas.
- Ninguna pregunta queda sin cumplir.
