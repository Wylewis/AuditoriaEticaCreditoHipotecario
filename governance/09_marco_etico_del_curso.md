# 09. Marco ético del curso aplicado al sistema

Este documento aplica al sistema de evaluación de solvencia el marco del curso *Aspectos Éticos y Sociales de la Inteligencia Artificial*.

## 1. Moral, ética y legalidad
- **Legalidad.** Es el piso: Reglamento de IA, RGPD y Carta de Derechos Fundamentales. Es estática y va un paso por detrás de la tecnología. Cumplirla no basta.
- **Ética.** Es el análisis crítico que este proyecto agrega por encima de la ley: se cuestiona qué se optimiza, qué errores se toleran y quién los paga.
- **Moral.** Son los valores sociales sobre el acceso al crédito y a la vivienda. La auditoría los hace explícitos, en lugar de esconderlos dentro de una métrica.

## 2. La provocación central: ¿todo lo que técnicamente podemos hacer, deberíamos hacerlo?
- **Técnicamente:** se puede automatizar por completo la decisión con un AUC de 0,859.
- **Éticamente:** no se debe. Un rechazo cambia la trayectoria de vida de una persona y la exactitud global oculta un impacto asimétrico: el 13,9 % de los solicitantes hispanos que fueron aprobados históricamente serían rechazados por el modelo, frente al 10,3 % de los no hispanos.
- **Conclusión:** *técnicamente correcto ≠ éticamente aceptable*. El sistema se limita a recomendar.

## 3. Paradigma sociotécnico
El sistema no existe en un vacío matemático:
- **Valores morales:** qué se optimiza. Se eligió no volver al sistema más ni menos permisivo que la práctica histórica.
- **Estructura social:** la desigualdad de ahorro y endeudamiento explica la brecha restante.
- **Desarrollo tecnológico:** un modelo monótono, explicable y supervisado.

## 4. Ecosistema de la IA responsable
| Esfera | Pregunta | Herramienta del curso | Evidencia en el proyecto |
|---|---|---|---|
| Principios éticos | ¿Por qué? | Evaluación de impacto ético (UNESCO) | Documentos 05, 09 y 14 |
| Gobernanza y ley | ¿Qué? | Cumplimiento del Reglamento de IA | Matriz 00, documentos 01 a 08 |
| Ingeniería y riesgo | ¿Cómo? | Ciclo de vida NIST (Map, Measure, Manage) | Etapas 01 a 09 del pipeline |

## 5. Marco de decisión basado en el riesgo
El curso ubica el *scoring* crediticio en **riesgo alto**. Los principios privilegiados son **la equidad y la interpretabilidad**, y la mitigación esperada son **auditorías regulares y métricas de paridad**. El proyecto aplica exactamente eso:
- un modelo monótono interpretable mediante SHAP;
- 13 contrastes de paridad con IC 95 %;
- un plan de seguimiento mensual.

En la pirámide del Reglamento de IA, el sistema está en el nivel **alto riesgo (regulación estricta)**, no en el de riesgo inaceptable (prohibido).

## 6. Los diez principios como equilibrio dinámico
Los principios no son una lista de verificación estática: aplicar uno afecta a los demás. La tabla muestra cómo se gestionó cada tensión.

| Principio | Aplicación | Evidencia | Tensión | Decisión tomada |
|---|---|---|---|---|
| Beneficencia | Decisiones más rápidas y consistentes; elimina la brecha condicionada de las decisiones humanas | OR hispano 0,802 (humanos) frente a 1,008 (modelo) | Con la no maleficencia: aprobar más no siempre beneficia | Se mantiene la tasa histórica de aprobación |
| No maleficencia | Evitar tanto la exclusión injusta como el sobreendeudamiento | Con el mismo número de créditos, la paridad forzada excluiría a 2.540 solicitantes solventes más | Con la equidad (paridad demográfica) | Prioridad al daño real sobre la paridad estadística |
| Autonomía | El solicitante puede pedir revisión, aportar información y apelar | Carta de explicación y canal de reclamación | Con la eficiencia de la automatización | Ninguna decisión adversa es automática |
| Justicia | Corregir la discriminación no explicada sin ignorar la desigualdad estructural | Brecha condicionada no significativa en el modelo | Con la precisión: la desigualdad está en las variables legítimas | Se documenta y se derivan medidas sociales fuera del modelo |
| Equidad | Métricas de paridad por grupo, interseccionales y en el peor subgrupo | DIR mínimo 0,827; peor AUC 0,842 | Teorema de imposibilidad | Métrica rectora: igualdad de oportunidades más un piso DIR ≥ 0,80 |
| Transparencia | Fichas del modelo y de los datos, registros y explicaciones | Anexo de verificación y registro de decisiones | Con la seguridad (riesgo de extracción del modelo) | La probabilidad exacta solo la ve la persona analista |
| Seguridad | Validación de entradas, detección OOD, integridad y robustez | AUROC OOD extremos 0,962; ataque de membresía AUC 0,505 | Con la transparencia | Escalamiento humano ante dudas (fail-safe) |
| Privacidad | Minimización, datos sensibles solo para auditar, seudonimización | DPIA; sin señal de memorización | Con la equidad (hacen falta datos sensibles para auditar) | Excepción del art. 4 bis RIA con salvaguardas |
| Responsabilidad | Responsabilidades asignadas a 9 actores; trazabilidad completa | Matriz de responsabilidad y registros SHA-256 | — | Comité de ética como responsable de rendición de cuentas |
| Supervisión humana | HITL en las franjas B, C y en casos OOD | 85,7 % de los desacuerdos a revisión | Con la eficiencia (cuello de botella) | Se acepta revisar el 54,0 % de los casos |

## 7. Recomendación de la UNESCO (2021): cuatro pilares
| Pilar | Evaluación |
|---|---|
| Derechos humanos y dignidad | La decisión sigue siendo humana, con derecho a explicación y apelación. Los atributos protegidos no se usan para decidir |
| Sociedades pacíficas, justas e interconectadas | Se elimina la brecha no explicada de las decisiones humanas. No hay vigilancia ni puntuación social |
| Diversidad e inclusión | Auditoría por etnia, raza, sexo, edad e intersecciones. La brecha estructural restante se reporta y no se amplifica para la etnia |
| Sostenibilidad ambiental | El cómputo completo consumió 18,0 Wh (8,7 g CO₂e) |

## 8. NIST AI RMF
| Función | Qué se hizo |
|---|---|
| Gobernar (Govern) | Roles y responsabilidades (documento 10), comité de ética, regla de selección fijada de antemano, política de suspensión |
| Mapear (Map) | Contexto de uso, stakeholders, procedencia de los datos, proxies, impacto en terceros (documentos 02, 05 y 10) |
| Medir (Measure) | Desempeño, equidad, calibración, deriva, robustez, OOD, memorización y calidad de las explicaciones |
| Gestionar (Manage) | Franjas de supervisión, alertas, recalibración anual, canal de reclamación, prohibición de uso fuera de Arizona sin nueva auditoría |

## 9. Dilemas (trade-offs) deliberados y documentados
- **Precisión frente a interpretabilidad.**
  - Opciones: la regresión logística, una caja de cristal, logra AUC 0,795; el boosting monótono, 0,859; el boosting sin restricciones, 0,869.
  - Costo en personas, con el mismo número de créditos (172.614): el modelo monótono excluye a 904 solicitantes solventes más que el boosting sin restricciones y a 4.391 menos que la regresión logística.
  - Decisión: el término medio, monotonía verificable más explicaciones SHAP fieles. El costo de la interpretabilidad queda declarado, no oculto.
  - Advertencia del curso: en decisiones críticas conviene priorizar modelos intrínsecamente interpretables. La regresión logística se conserva como modelo de contraste para auditorías.
- **Utilidad frente a privacidad.** Las variables geográficas aumentan la exposición (permiten inferir la etnia con AUC 0,782) sin mejorar la predicción, por lo que se eliminan.
- **Automatización frente a autonomía humana.** Revisar el 54,0 % de los casos crea un cuello de botella, que se acepta porque la decisión altera trayectorias de vida.
- **Equidad frente a equidad.** El teorema de imposibilidad obliga a elegir una métrica (documento 12).

**Conclusión:** la gobernanza es la ingeniería del compromiso ético. Los compromisos elegidos están documentados y son transparentes.
