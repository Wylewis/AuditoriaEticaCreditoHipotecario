# 15. Conclusión: ¿debería desplegarse el sistema?

| Modalidad de uso | Veredicto | Motivo |
|---|---|---|
| Decisión totalmente automatizada (HOOTL) | **No** | Alto riesgo, art. 22 RGPD, asimetría del error contra solicitantes hispanos (FNR 13,9 % frente a 10,3 %) |
| Herramienta de apoyo con supervisión humana (HITL), en Arizona | **Sí, con condiciones** | Desempeño fuera de tiempo (AUC 0,859), sin brecha condicionada, regla 4/5 cumplida, explicaciones fieles, sin memorización |
| Uso en otra población (por ejemplo, Nuevo México) sin recalibrar | **No** | Aun con el mismo número de créditos, la brecha étnica se amplía (0,872 frente a 0,905 observada) |

## Condiciones obligatorias para el despliegue
1. Supervisión humana en las franjas B y C y en todo caso escalado por validación u OOD, con revisión a ciegas en la franja B.
2. Ningún rechazo sin justificación escrita, carta de explicación y canal de apelación con segunda persona analista.
3. Seguimiento mensual de equidad:
   - suspensión si un DIR baja de 0,80;
   - alerta si la brecha se amplía más de 0,05;
   - la alerta para mayores de 74 años está **activa** desde la línea base, con segunda revisión obligatoria;
   - se vigilan además el FNR de solicitantes hispanos y el DIR de mujeres.
4. Recalibración del umbral para conceder el mismo volumen de créditos que la práctica vigente (en 2025 el modelo concedería 2.999 menos), y nueva auditoría completa antes de usarlo en otro territorio o con nuevas variables. Toda política de equidad se evalúa a igual número de créditos, con conteos de personas excluidas.
5. Incorporar el puntaje crediticio y el historial de pagos, con una nueva auditoría, para reducir el sesgo de etiqueta y de variable omitida.
6. Consulta previa con organizaciones de consumidores y representantes de los grupos afectados.
7. Pruebas adversariales dirigidas (*gaming*) y verificación documental de los datos declarados.
8. Sistema de gestión de IA (ISO/IEC 42001) con comité de ética, registros conservados al menos seis meses y control de acceso por rol.

**Síntesis:** el sistema es **éticamente desplegable solo como apoyo a la decisión humana, dentro de su dominio y bajo gobernanza activa**. Su valor ético no está en el modelo, sino en el conjunto de controles que lo rodean. *La equidad no es un plugin estadístico; es un compromiso continuo con el diseño responsable.*
