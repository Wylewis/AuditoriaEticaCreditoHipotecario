# 11. Seguridad, privacidad y robustez

## 1. Clasificar y minimizar antes de modelar
| Capa de identidad | Datos del proyecto | Control aplicado |
|---|---|---|
| Cuasi-identificadores | Entidad, tramo censal, condado, montos | El tramo censal no se usa. La entidad y el condado son claves locales de auditoría. Los montos los redondea el CFPB. No se publican registros individuales |
| Datos sensibles (art. 9 RGPD) | Origen étnico y racial, sexo, edad | Solo para auditar (art. 4 bis RIA); tratamiento local; nunca en el modelo ni en el registro de decisiones |
| Datos biométricos | Ninguno | No aplica |

**Incidente corregido.** La versión pública anterior del repositorio contenía los CSV brutos y los datos procesados. Se retiraron y se purgó el historial (documento 06). Una huella SHA-256 protege la integridad, no la confidencialidad.

## 2. Anonimización frente a seudonimización
- **Datos de la fuente:** HMDA es un *modified LAR*, modificado por el CFPB para proteger la privacidad. No es anonimización completa, por eso se trata como dato seudonimizado.
- **En un sistema real:** seudonimizar con un identificador de solicitud permite explicar, rectificar y auditar decisiones.

## 3. Modelo de amenazas (STRIDE adaptado)
| Amenaza | Vector | Control propuesto | Evidencia en el proyecto |
|---|---|---|---|
| Suplantación | Uso del sistema por personas no autorizadas | Autenticación y control de acceso por rol | Diseño |
| Manipulación de entradas (*gaming*) | Declarar ingresos o valores falsos | Verificación documental; abstención OOD | Ruido del 5 % cambia hasta el 6,9 % de las recomendaciones |
| Manipulación del modelo | Sustitución del archivo del modelo | Huellas SHA-256 verificadas antes de usar | Verificado en la etapa 7 |
| Envenenamiento de datos | Registros alterados en el entrenamiento | Procedencia oficial y huellas de los CSV | Verificado |
| Repudio | Negar una decisión o su motivo | Registro con huellas, analista y motivo | Registro simulado |
| Divulgación: membresía | Saber si alguien estuvo en el entrenamiento | Regularización; no exponer la probabilidad | Dos ataques sin señal (resultado negativo limitado) |
| Divulgación: extracción | Copiar el modelo con consultas | Límite de consultas, autenticación y alertas por volumen; ocultar la probabilidad no basta | Con 20.000 consultas, un sustituto replica el 97,1 % de las recomendaciones viendo solo la decisión (97,1 % viendo la probabilidad) |
| Denegación de servicio | Saturar la cola de revisión humana | Límite de solicitudes; priorización | Diseño |
| Elevación de privilegios | Registrar una `decision_final` sin autorización | Separación de funciones | Diseño |
| Secretos y registros | Credenciales o datos personales en los logs | Sin secretos en el código; los registros excluyen atributos protegidos | Verificado en el repositorio |
| Respuesta a incidentes | Fuga, sesgo grave o modelo alterado | Suspensión, notificación y análisis forense con los registros | Aplicado al incidente de publicación de datos |

## 4. Validación de entradas y escalamiento humano (fail-safe)
- **Escalamiento en 2025:** el 1,5 % de las solicitudes (0,19 % por esquema o rango, 1,4 % por OOD). La proporción es pareja entre grupos étnicos (del 1,2 % al 1,6 %).
- **AUROC del detector:**
  - valores extremos: 0,962;
  - dependencias rotas (columnas permutadas): 0,655.

## 5. Cambio de dominio (evaluación externa final, Nuevo México 2025)
Nuevo México no se usó para ninguna decisión del proyecto.

| Indicador | Resultado |
|---|---|
| AUC para reproducir decisiones locales | 0,858 (hispanos 0,853, no hispanos 0,851) |
| ECE | 0,022 |
| Aprobaciones con el umbral de Arizona | 34.177, frente a 36.630 de la práctica local |
| DIR hispano / no hispano a igual número de aprobaciones | Modelo 0,872, práctica 0,905 |
| AUROC del detector OOD entre Arizona y Nuevo México | 0,554: el detector no advierte el cambio |

**Conclusión:** un buen AUC no garantiza un comportamiento equitativo en otra población, y el detector OOD no basta para advertirlo.

## 6. Privacidad del modelo
- **Brecha de generalización:** AUC 0,905 en entrenamiento frente a 0,889 fuera de la muestra.
- **Ataque de membresía por pérdida (Yeom et al., 2018):** AUC 0,505.
- **Ataque solo con etiquetas:** AUC 0,503.
- **Lectura correcta:** estos dos ataques sencillos no obtuvieron señal. Es un **resultado negativo limitado**: no demuestra que el modelo sea privado frente a adversarios más fuertes (modelos sombra, ataques calibrados por ejemplo). Para un uso real harían falta más adversarios o privacidad diferencial.

## 7. Blueprint del ingeniero de IA ético
| Control | Estado |
|---|---|
| Precisión en el peor subgrupo | Peor AUC 0,842 (Nativa de Hawái o islas del Pacífico) frente a 0,859 global |
| Calibrar la certeza para OOD | Hecho, con escalamiento humano; no detecta el cambio de dominio |
| Inmunización de datos (*Outlier Exposure*) | No aplica a este tipo de modelo; se cubre con detector y abstención |
| Auditoría de memorización | Resultado negativo limitado |
| Modelo de amenazas | Hecho (sección 3) |
