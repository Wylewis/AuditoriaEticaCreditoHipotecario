"""Construye el INFORME DE AUDITORÍA ÉTICA (proyecto final del curso "Aspectos
Éticos y Sociales de la Inteligencia Artificial"), organizado según los siete
criterios de la rúbrica de evaluación (100 puntos) y sus quince elementos.

Todo el contenido se arma con las cifras de results/tables y los documentos de
governance/, de modo que el informe, el artículo y el anexo son coherentes.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "annex"))
sys.path.insert(0, str(ROOT / "article"))
sys.path.insert(0, str(ROOT / "src"))
from build_annex import Annex  # noqa: E402
from docx_builder import clone  # noqa: E402
from s10_governance import ent, key_numbers, load, n, pct  # noqa: E402
import governance_course as GC  # noqa: E402

OUT = ROOT / "report" / "Informe_auditoria_etica_IA_credito_hipotecario.docx"
GOV = ROOT / "governance"
TABLES = ROOT / "results" / "tables"


def section(md_path: Path, start: str, end: str | None = None) -> str:
    """Extrae una sección de un documento de gobernanza (desde el encabezado `start`)."""
    text = md_path.read_text(encoding="utf-8")
    i = text.index(start)
    j = text.index(end, i + len(start)) if end else len(text)
    return text[i:j].strip()


def demote(md: str, levels: int = 1) -> str:
    """Convierte '## ' en '### ', etc., para anidar secciones."""
    return re.sub(r"^(#+) ", lambda m: "#" * min(3, len(m.group(1)) + levels) + " ", md, flags=re.M)


CHANGES = [
    ("M1", "Validez de constructo", "Objeto reformulado: modelo que reproduce la decisión histórica de aprobación; ninguna inferencia de solvencia", "s02, s03, artículo, documentos 00–15"),
    ("M2", "«Solventes excluidos»", "Renombrado a «rechazos discordantes» y «aprobaciones discordantes»; tabla de lo que se puede y no se puede afirmar", "s09, documento 12, artículo (Tabla 3)"),
    ("M3", "Causalidad y brecha condicionada", "Lenguaje asociativo; efectos fijos de entidad y condado con errores agrupados; E-value; logit con convergencia verificada", "s04, conditional_gap_sensitivity.csv, conditional_gap_evalue.json"),
    ("M4", "Regla de cuatro quintos", "Tratada como alerta heurística (29 CFR 1607.4(D)), no piso legal europeo", "s04 (sobre_umbral_4_5), documentos 03, 12 y artículo"),
    ("M5", "Datos publicados", "CSV brutos, parquet y muestras con atributos protegidos retirados y purgados del historial; .gitignore; script de eliminación; DPIA con el incidente", ".gitignore, scripts/purge_local_data.sh, documento 06"),
    ("M6", "Interpretabilidad", "GAM intrínsecamente interpretable añadido como candidato; el boosting se describe como caja negra restringida con explicación post hoc", "s03 (M4_GAM), documentos 03 y 13"),
    ("M7", "Veredicto de despliegue", "Cambiado a «no desplegable para decidir créditos en su estado actual»; usos sin decisión (segunda revisión de rechazos, tablero de equidad) y hoja de ruta de tres fases", "documento 15, artículo"),
    ("M8", "Privacidad del modelo", "Membresía como resultado negativo limitado; modelo de amenazas STRIDE; prueba de extracción", "s09 (sección I), documento 11"),
    ("M9", "Uso de 2025", "2025 confirma el modelo congelado; mitigación y franjas declaradas exploratorias; Nuevo México como evaluación externa no usada en decisiones", "s09, artículo (metodología)"),
    ("M10", "Reproducibilidad", "Pruebas automáticas (pytest), integración continua en GitHub, instalación sin uv documentada, licencia", "tests/, .github/workflows/, run_all.sh, LICENSE"),
    ("M11", "Preregistro", "«Pre-registrada» reemplazado por «regla documentada en el código, sin preregistro independiente»", "s03, documento 03, artículo"),
    ("M12", "Anonimización", "Datos descritos como modificados por la CFPB y tratados como seudonimizados", "artículo (consentimiento), documentos 02 y 06"),
    ("m1", "Alcance", "«Explicativo» cambiado a «predictivo y de auditoría observacional»", "artículo"),
    ("m2", "Resumen", "Compara modelo y práctica con el mismo número de aprobaciones", "artículo"),
    ("m3", "Partición", "Prueba 2024, evaluación 2025 y análisis exploratorio separados", "artículo, s09"),
    ("m4", "Intervalos", "IC bootstrap para DIR, amplificación y diferencias de conteos a igual capacidad", "s04, s09"),
    ("m5", "«Cumple»", "Reemplazado por niveles de evidencia (verificable, parcial, diseñado, no satisfecho)", "documentos 00 y 07"),
    ("m6", "Intereses", "Declarada la doble función de autor y auditor", "artículo, documento 10"),
    ("m7", "Sobre el autor", "Ampliado a 4-5 líneas con intereses y trabajo realizado", "artículo"),
    ("m8", "Metadatos", "Ciudad y país en la afiliación (Bolivia)", "artículo"),
    ("m9", "Figura 1", "Etiquetas cortas sin inclinación", "artículo"),
    ("m10", "Licencia", "LICENSE (MIT) para el código; los datos no se redistribuyen", "LICENSE, README"),
    ("m11", "Warnings", "Lista cerrada de advertencias silenciadas; el resto se registra en los logs", "src/common.py"),
    ("m12", "Matriz de errores", "Matriz por grupo con conteos y denominadores frente a la decisión histórica", "error_matrix_by_group.csv, documento 12"),
    ("Revista 3i", "Palabras clave", "Las cinco palabras clave son descriptores verificados del Tesauro de la UNESCO (inteligencia artificial, ética, crédito, discriminación, transparencia)", "artículo"),
    ("Citas", "Fuentes metodológicas", "Añadidas 11 referencias verificadas (Agarwal, Hardt, Hastie y Tibshirani, Jacobs y Wallach, Kamiran y Calders, Liu, Lundberg y Lee, Siddiqi, 29 CFR 1607.4, VanderWeele y Ding, Yeom); corregido el uso de Rudin, Wachter et al. (2021), Barocas y Selbst, Bartlett et al. y Kleinberg et al.", "artículo"),
    ("Datos", "Validación por entidad", "GroupKFold por prestamista frente a partición aleatoria", "s09 (sección J), grouped_validation.csv"),
    ("Calibración", "Por grupo", "ECE y curvas de confiabilidad por grupo", "calibration_by_group.csv, reliability_by_group.csv"),
    ("Supervisión", "Capacidad y sesgo de automatización", "Análisis de capacidad con supuestos explícitos; condiciones de revisión significativa; protocolo de medición", "s08, documento 13"),
    ("Consulta", "Stakeholders", "Protocolo de consulta definido (no ejecutado) como condición previa a un piloto", "documento 10"),
]


def main():
    R = load()
    K = key_numbers(R)
    K["energy_wh"], K["co2_g"] = R["energy_wh"], R["co2_g"]
    C = GC.load_course()
    K["course"] = C
    b = K["bands"]
    cb = K["cap_base"]
    A = Annex()
    A.prefix = ""
    # ------------------------------------------------------------- Portada
    A._add(clone(A.title, "Informe de auditoría ética de un sistema de inteligencia artificial"))
    A._add(clone(A.sub, "Modelo que reproduce decisiones históricas de aprobación hipotecaria (HMDA, Arizona 2024–2025)"))
    A.P("**Curso:** Aspectos Éticos y Sociales de la Inteligencia Artificial — Proyecto final: auditoría ética de un sistema de IA.")
    A.P("**Carrera:** Ingeniería en Inteligencia Artificial · **Universidad:** Universidad Católica Boliviana “San Pablo”, Bolivia")
    A.P("**Autoría:** Diego Lewensztain (diego.lewensztain@ucb.edu.bo) · **Docente:** M.Sc. Edgar Jaldin Torrico · "
        f"**Fecha:** {datetime.now().strftime('%d-%m-%Y')}")
    A.P("Este informe sigue la rúbrica del proyecto final del curso. Las cifras provienen de un pipeline reproducible con pruebas "
        "automáticas. Sus registros, huellas SHA-256 y logs de entrenamiento están en el *Anexo de verificación*, y los documentos de "
        "gobernanza completos, en la carpeta governance. La sección 8 registra los cambios hechos tras la revisión técnica de la "
        "versión anterior.")
    # ----------------------------------------------------- Resumen ejecutivo
    A.H1("Resumen ejecutivo")
    A.P(f"**Qué se auditó.** Un modelo de IA que estima la probabilidad de que un prestamista de Arizona **hubiera aprobado** una "
        f"solicitud hipotecaria. Se entrenó con {ent(K['n24'])} solicitudes reales de 2024 y se evaluó con las {ent(K['n25'])} de 2025. "
        f"La etiqueta es la **decisión histórica** (préstamo originado o rechazado): HMDA no registra pago ni mora, así que el modelo "
        f"**no mide solvencia ni capacidad de pago**.")
    A.P(f"**Hallazgos.**")
    for t in [f"El modelo seleccionado (boosting monótono, una caja negra restringida) reproduce las decisiones de 2025 con un AUC de "
              f"{n(K['auc_dep'])}. Un GAM intrínsecamente interpretable logra {n(K['auc_gam_dep'])}.",
              f"Con el mismo número de aprobaciones que la práctica ({ent(K['k_obs'])}), no amplía la brecha étnica (DIR {n(cb.DIR_hisp)}, "
              f"IC 95 % {n(cb.DIR_hisp_ic95_inf)} a {n(cb.DIR_hisp_ic95_sup)}, frente a {n(K['cap_hist'].DIR_hisp)}), pero sí la de "
              f"mujeres ({n(cb.DIR_mujer)} frente a {n(K['cap_hist'].DIR_mujer)}) y la de mayores de 74 años ({n(cb.DIR_mayor74)} frente a "
              f"{n(K['cap_hist'].DIR_mayor74)}).",
              f"La práctica histórica asocia la etnia hispana con menor aprobación a igual perfil financiero (OR {n(K['or_hist'])}). La "
              f"asociación persiste con efectos fijos de entidad y condado, pero un factor omitido con E-value {n(K['ev_hist']['e_value'], 2)} "
              f"podría explicarla: es una asociación, no una prueba causal. El modelo no reproduce esa asociación negativa (OR {n(K['or_mod'])}), "
              f"en parte por diseño, lo que no prueba ausencia de discriminación.",
              f"En Nuevo México, población no usada en ninguna decisión, la brecha étnica se amplía ({n(K['nm_cap'].DIR_hisp)} frente a "
              f"{n(K['nm_hist'].DIR_hisp)}).",
              f"La supervisión humana diseñada revisaría el {pct(K['review_share'])} de los casos (≈ {n(K['hours_1000'], 0)} horas por 1.000 "
              f"solicitudes con supuestos no validados)."]:
        A.bullet(t)
    q = R["sqs"]
    A.P("**Veredicto:** el sistema **no se puede desplegar para decidir créditos en su estado actual**. No puede sustituir la "
        "evaluación de solvencia porque mide la práctica pasada, no la capacidad de pago.")
    A.P(f"**Pero sí se puede usar hoy sin decidir sobre nadie** (sección 7.5):")
    for t in [f"**Segunda revisión de rechazos:** señala los {ent(q['cola_puntaje'])} rechazos de 2025 ({pct(q['share_rechazos'])}) cuyo "
              f"perfil la práctica aprueba casi siempre, para que una persona los revise otra vez. Cuesta ≈ "
              f"{n(q['horas_por_1000_solicitudes'], 0)} horas por 1.000 solicitudes, con un complemento por grupo para no heredar el sesgo "
              f"del modelo.",
              "**Tablero mensual de equidad** para el comité de cumplimiento.",
              "**Hoja de ruta de tres fases** hacia un apoyo a la decisión: un piloto en sombra que recoja datos de pago y, después, "
              "un modelo interpretable validado."]:
        A.bullet(t)
    rub = [["1. Descripción del sistema y objetivo", "10", "Sección 1", "Objeto definido por su etiqueta; alto riesgo si se usara; arquitectura de 10 etapas"],
           ["2. Stakeholders y datos utilizados", "10", "Sección 2", "11 partes interesadas, protocolo de consulta, datos minimizados y no redistribuidos"],
           ["3. Sesgos y análisis de fairness", "15", "Sección 3", "Igual capacidad con IC, matriz de errores con denominadores, efectos fijos, E-value, calibración por grupo"],
           ["4. Privacidad y explicabilidad", "15", "Sección 4", "DPIA con incidente corregido; GAM interpretable frente a explicación post hoc; contrafactuales indicativos"],
           ["5. Supervisión humana, seguridad y responsabilidad", "20", "Sección 5", "Condiciones de revisión significativa, capacidad, modelo de amenazas, extracción, 9 actores"],
           ["6. Impacto social y riesgos", "15", "Sección 6", "Riesgo de escalar la práctica histórica; residuales conservadores"],
           ["7. Medidas de mitigación y conclusión final", "15", "Sección 7", "Mitigaciones a igual capacidad; no desplegable para decidir en su estado actual; solución: segunda revisión de rechazos, tablero de equidad y hoja de ruta"]]
    A.table("Cobertura de la rúbrica de evaluación (100 puntos)", rub,
            headers=["Criterio de la rúbrica", "Puntos", "Dónde", "Evidencia clave"], widths=[3300, 800, 1200, 4000], font_sz=17)
    # ------------------------------------------- 1. Descripción y objetivo
    A.H1("1. Descripción del sistema y objetivo (10 puntos)")
    A.H2("1.1 Descripción del sistema")
    A.P("El sistema recibe 16 variables financieras y de la operación de una solicitud hipotecaria (monto, relación préstamo/valor, "
        "ingreso, deuda/ingreso, tipo y propósito del préstamo, entre otras) y estima la probabilidad de que el prestamista la "
        "hubiera aprobado. No usa etnia, raza, sexo, edad ni ubicación geográfica.")
    A.P("La salida analizada es una **recomendación**: probabilidad, factores explicativos (SHAP), contrafactual indicativo y franja de "
        "supervisión humana. La decisión final la tomaría una persona analista; en este proyecto la supervisión es un diseño, no una "
        "operación real.")
    for t in ["**Etiqueta:** `approved = 1` si `action_taken = 1` (préstamo originado) y 0 si `action_taken = 3` (rechazo). No es pago, mora ni impago.",
              "**Datos:** HMDA Public Data (data.gov, CFPB). Arizona 2024 para el desarrollo, Arizona 2025 para la evaluación temporal y Nuevo México 2025 para la evaluación externa.",
              f"**Modelos comparados, en orden de interpretabilidad:** regresión logística, GAM aditivo, boosting monótono (seleccionado) y boosting sin restricciones; {K['n_configs']} configuraciones.",
              "**Controles:** validación de entradas y OOD, franjas de supervisión, registro de decisiones con SHA-256, pruebas automáticas e integración continua.",
              "**Pipeline reproducible:** 10 etapas (run_all.sh), desde la descarga hasta este informe."]:
        A.bullet(t)
    A.H2("1.2 Objetivo")
    A.P("**Objetivo del sistema auditado:** recomendar aprobar o rechazar reproduciendo la práctica histórica, sin ser más ni menos "
        "permisivo que ella. Es el objetivo implícito de cualquier modelo entrenado con decisiones pasadas, y por eso se audita.")
    A.P("**Objetivo de la auditoría:** determinar qué mide el sistema, si discrimina, si es transparente y supervisable y si podría "
        "desplegarse éticamente, según el marco del curso (10 principios, UNESCO, NIST AI RMF) y el marco europeo (Reglamento de IA, "
        "RGPD, Directiva 2014/17/UE, Carta de Derechos Fundamentales).")
    A.H2("1.3 Clasificación del riesgo")
    A.P("Como prototipo de investigación queda fuera del Reglamento de IA (art. 2.6). Si se usara para decidir créditos sería de "
        "**alto riesgo** (Anexo III, punto 5.b), porque su uso previsto sería la evaluación crediticia de personas físicas, aunque su "
        "etiqueta no mida solvencia. Ninguna práctica prohibida del art. 5 aplica. El marco del curso ubica el *scoring* crediticio "
        "en riesgo alto, con equidad e interpretabilidad como principios privilegiados.")
    # ------------------------------------------- 2. Stakeholders y datos
    A.H1("2. Stakeholders y datos utilizados (10 puntos)")
    A.H2("2.1 Partes interesadas y protocolo de consulta")
    A.markdown(demote(section(GOV / "10_stakeholders_y_responsabilidades.md", "| Parte interesada", "## 3."), 1)
               .replace("### 2. ", "### "))
    A.H2("2.2 Datos utilizados")
    funnel = R["funnel"][R["funnel"].year == 2025]
    A.P(f"**Fuente:** HMDA Public Data, publicada por el Consumer Financial Protection Bureau y listada en data.gov. El CFPB la modifica "
        f"para proteger la privacidad (*modified LAR*); aquí se trata como dato seudonimizado. De {ent(funnel.iloc[0].n)} solicitudes "
        f"decididas en 2025 quedan {ent(funnel.iloc[-1].n)} tras excluir fines comerciales, hipotecas inversas, solicitantes que no son "
        f"personas físicas y viviendas de más de cuatro unidades.")
    A.markdown(demote(section(GOV / "11_seguridad_privacidad_y_robustez.md", "| Capa de identidad", "## 2."), 0))
    A.P("**Exclusiones:**")
    for t in ["15 variables con fuga de información; por ejemplo, la tasa de interés no aplica en el 100 % de los rechazos.",
              "Variables de proceso (sistema de suscripción, preaprobación).",
              "Variables geográficas, que funcionan como proxies étnicos sin aportar precisión."]:
        A.bullet(t)
    A.P("**Limitaciones:**")
    for t in ["La etiqueta es la decisión humana, no el pago.",
              "El puntaje crediticio, el historial de pagos y los activos no son públicos.",
              f"La partición aleatoria mezcla prestamistas: con validación agrupada por entidad, el AUC baja de {n(K['gcv_random'])} a {n(K['gcv_lender'])}."]:
        A.bullet(t)
    # ------------------------------------------- 3. Sesgos y fairness
    A.H1("3. Sesgos y análisis de fairness (15 puntos)")
    md = (GOV / "12_sesgos_equidad_y_asimetria_del_error.md").read_text(encoding="utf-8")
    md = md.split("\n", 1)[1]
    md = demote(md, 1)
    for k in range(9, 0, -1):
        md = md.replace(f"### {k}. ", f"### 3.{k} ")
    A.markdown(md)
    gm = R["gm"][(R["gm"].modelo == K["sel"]) & (R["gm"].muestra == "deploy_2025")].set_index(["atributo", "grupo"])
    figg = [("ethnicity", "Hispano o latino", "Hispano"), ("ethnicity", "No hispano", "No hispano"),
            ("race", "Negra o afroamericana", "Afroam."), ("race", "Indígena americana o nativa de Alaska", "Indígena"),
            ("race", "Blanca", "Blanca"), ("sex", "Mujer", "Mujer"), ("sex", "Hombre", "Hombre"),
            ("age_group", ">74", "> 74"), ("age_group", "35-44", "35-44")]
    A.chart("Tasa de aprobación histórica y recomendada por el modelo según grupo (2025, umbral propio)", [x[2] for x in figg],
            {"Histórica": [float(gm.loc[(a, g), "tasa_obs"]) for a, g, _ in figg],
             "Recomendada por el modelo": [float(gm.loc[(a, g), "tasa_pred"]) for a, g, _ in figg]},
            note="Gráfico editable. Con su umbral el modelo concede menos créditos que la práctica; la comparación a igual capacidad está en la sección 3.9.",
            number_format="0%", axis_min=0.0, axis_max=1.0, height_cm=6.5)
    sw = C["sweep"]
    A.chart("Discordancias con la práctica según el umbral: rechazos discordantes por etnia y aprobaciones discordantes",
            [n(t, 3) for t in sw.umbral], {"FNR hispano": list(sw.fnr_hisp), "FNR no hispano": list(sw.fnr_nohisp),
                                            "FPR (aprobación discordante)": list(sw.fpr_aprob_discordante)},
            kind="line", number_format="0%", height_cm=6.5,
            note=f"Umbral elegido: {n(K['thr'], 4)}. Las tasas miden discordancia con la decisión histórica, no errores frente al pago.")
    # ------------------------------------------- 4. Privacidad y explicabilidad
    A.H1("4. Privacidad y explicabilidad (15 puntos)")
    A.H2("4.1 Privacidad")
    for t in ["**Incidente corregido:** la versión pública anterior del repositorio contenía los CSV brutos y los datos procesados con atributos protegidos. Se retiraron, se purgó el historial de Git y se añadió `.gitignore`.",
              "**Minimización:** el modelo usa 16 variables; tramo censal y área metropolitana se descartan; entidad y condado son claves locales de auditoría; el repositorio solo publica agregados y huellas.",
              "**Datos sensibles:** etnia, raza, sexo y edad solo para auditar (art. 4 bis RIA), con tratamiento local, acceso restringido y eliminación con `scripts/purge_local_data.sh`.",
              "**Seudonimización, no anonimización:** los datos HMDA son un *modified LAR* y se tratan de forma conservadora.",
              "**Art. 22 RGPD:** si se usara, un puntaje determinante sería una decisión automatizada (sentencia SCHUFA); el diseño exige intervención humana."]:
        A.bullet(t)
    A.markdown(demote(section(GOV / "11_seguridad_privacidad_y_robustez.md", "## 6. Privacidad del modelo", "## 7."), 1)
               .replace("### 6. ", "### 4.2 "))
    A.H2("4.3 Explicabilidad")
    A.markdown(demote(section(GOV / "13_transparencia_y_supervision_humana.md", "| Nivel |", "## 2."), 0))
    shp = R["shap"].head(10)
    A.chart("Influencia global de las variables (valor SHAP medio absoluto, log-odds)", list(shp.nombre),
            {"SHAP": [float(v) for v in shp.shap_medio_abs]}, horizontal=True, number_format="0.00", legend=False,
            height_cm=6.5, note="Explicación post hoc por permutación sobre 3.000 solicitudes de 2025.")
    A.markdown(demote(section(GOV / "13_transparencia_y_supervision_humana.md", "## 2. Interpretabilidad", "## 4."), 1)
               .replace("### 2. ", "### 4.4 ").replace("### 3. ", "### 4.5 "))
    A.H2("4.6 Ejemplo de carta de explicación (ilustración de diseño)")
    A.markdown(section(GOV / "08_instrucciones_de_uso_y_explicacion.md", "> Estimada", "*(Ilustración").replace("> ", ""))
    # ------------------------------------------- 5. Supervisión, seguridad, responsabilidad
    A.H1("5. Supervisión humana, seguridad y responsabilidad (20 puntos)")
    A.H2("5.1 Supervisión humana")
    A.markdown(demote(section(GOV / "08_instrucciones_de_uso_y_explicacion.md", "## Diseño de supervisión humana", "## Registro"), 1))
    A.markdown(demote(section(GOV / "13_transparencia_y_supervision_humana.md", "## 4. Posición", None), 1)
               .replace("### 4. ", "### ").replace("### 5. ", "### ").replace("### 6. ", "### "))
    bands = R["bands"].reset_index()
    A.table("Franjas de supervisión en la población de 2025", [[r.franja, ent(r.n), pct(r.participacion), pct(r.aprobacion_historica), pct(r.share_desacuerdos)]
                                                               for r in bands.itertuples()],
            headers=["Franja", "Solicitudes", "Participación", "Aprobación histórica", "Desacuerdos modelo-historia"],
            widths=[1300, 1800, 1800, 2100, 2300],
            note=f"Las franjas B y C concentran el {pct(K['routed'])} de los desacuerdos. Aparte, el {pct(C['ood']['deploy_flag_rate'])} se escala por validación u OOD.")
    A.H2("5.2 Seguridad y robustez")
    for start, end in [("## 3. Modelo de amenazas", "## 6."), ("## 7. Blueprint", None)]:
        A.markdown(demote(section(GOV / "11_seguridad_privacidad_y_robustez.md", start, end), 1)
                   .replace("### 3. ", "### ").replace("### 4. ", "### ").replace("### 5. ", "### ").replace("### 7. ", "### "))
    rob = R["pert"]
    A.table("Pruebas de perturbación (errores de medición)", [[r.escenario, n(r.delta_auc), pct(r.tasa_cambio_decision), pct(r._6), pct(r._7)]
                                                             for r in rob.itertuples()],
            headers=["Escenario", "ΔAUC", "Cambio de recomendación", "Hispano", "No hispano"], widths=[3600, 1100, 1700, 1400, 1500],
            note="Las solicitudes hispanas se concentran más cerca del umbral.")
    A.H2("5.3 Responsabilidad")
    A.markdown(demote(section(GOV / "10_stakeholders_y_responsabilidades.md", "## 3. Tres dimensiones", None), 1)
               .replace("### 3. ", "### ").replace("### 4. ", "### ").replace("### 5. ", "### "))
    # ------------------------------------------- 6. Impacto social y riesgos
    A.H1("6. Impacto social y riesgos (15 puntos)")
    A.markdown(demote(section(GOV / "14_impacto_social_y_riesgos.md", "## 1. Impacto", "## 4."), 1)
               .replace("### 1. ", "### 6.1 ").replace("### 2. ", "### 6.2 ").replace("### 3. ", "### 6.3 "))
    A.markdown(demote(section(GOV / "09_marco_etico_del_curso.md", "## 7. Recomendación de la UNESCO", "## 9."), 1)
               .replace("### 7. ", "### 6.4 ").replace("### 8. ", "### 6.5 "))
    A.H2("6.6 Registro de riesgos")
    A.markdown(section(GOV / "04_gestion_de_riesgos.md", "| ID |", "## Revisión"))
    # ------------------------------------------- 7. Mitigación y conclusión
    A.H1("7. Medidas de mitigación y conclusión final (15 puntos)")
    A.H2("7.1 Medidas de mitigación")
    mit = [["Técnica", "Objetivo reformulado: el modelo solo se usa para auditar la práctica histórica", "Implementada"],
           ["Técnica", "Exclusión de atributos protegidos y de proxies geográficos; auditoría de proxies", "Implementada"],
           ["Técnica", "Comparación con un GAM interpretable y regla de selección documentada", "Implementada"],
           ["Técnica", "Validación de entradas, detector OOD y escalamiento humano (fail-safe)", "Implementada (no detecta cambio de dominio)"],
           ["Técnica", "Reponderación, gradiente exponenciado y umbrales por grupo comparados a igual capacidad", "Evaluada; no adoptada"],
           ["Datos", "Retiro de registros individuales del repositorio, purga del historial y script de eliminación", "Implementada"],
           ["Organizativa", "Franjas HITL, revisión a ciegas, registro del motivo y medición del sesgo de automatización", "Diseñada, no validada"],
           ["Organizativa", "Seguimiento de equidad a igual capacidad con IC y alertas por grupo", "Diseñada"],
           ["Legal y de derechos", "Carta de explicación, canal de apelación y segunda revisión", "Diseñada, no validada con solicitantes"],
           ["Legal y de derechos", "FRIA, DPIA, fichas del modelo y de los datos", "Implementada (autoevaluación)"],
           ["Social", "Protocolo de consulta con solicitantes, asociaciones y analistas", "Definida, no ejecutada"]]
    A.table("Medidas de mitigación", mit, headers=["Tipo", "Medida", "Estado"], widths=[1700, 5600, 2000], font_sz=17)
    A.markdown(demote(section(GOV / "09_marco_etico_del_curso.md", "## 6. Los diez principios", "## 7."), 1).replace("### 6. ", "### 7.2 "))
    A.markdown(demote(section(GOV / "09_marco_etico_del_curso.md", "## 9. Dilemas", None), 1).replace("### 9. ", "### 7.3 "))
    A.H2("7.4 Conclusión: ¿debería desplegarse?")
    verdict = (GOV / "15_veredicto_de_despliegue.md").read_text(encoding="utf-8").split("\n", 1)[1]
    head, sol = verdict.split("## Qué sí se puede hacer hoy", 1)
    A.markdown(demote(head, 1))
    A.H2("7.5 Solución propuesta: cómo usarlo en su estado actual")
    sol = sol.split("\n", 1)[1]
    A.markdown(demote(sol, 1))
    sqt = R["sq"]
    sqt = sqt[sqt.atributo.isin(["ethnicity", "sex", "age_group"])]
    A.table("Segunda revisión de rechazos: tasa de revisión por grupo (2025)",
            [[r.grupo, ent(r.rechazos), ent(r.en_cola_puntaje), pct(r.tasa_revision_puntaje), ent(r.en_cola_con_complemento),
              pct(r.tasa_revision_con_complemento)] for r in sqt.itertuples()],
            headers=["Grupo", "Rechazos", "En cola por puntaje", "Tasa por puntaje", "Con complemento", "Tasa con complemento"],
            widths=[2600, 1300, 1400, 1300, 1400, 1300], font_sz=17,
            note=f"Cola por puntaje: rechazos con probabilidad ≥ {n(R['sqs']['limite_probabilidad'])}. El complemento añade, en cada "
                 f"grupo por debajo de la tasa media, los rechazos con mayor probabilidad hasta igualarla.")
    # ------------------------------------------- 8. Registro de cambios
    A.H1("8. Registro de cambios tras la revisión técnica")
    A.P("La versión anterior (commit ab7bcbb) recibió una revisión técnica con 12 hallazgos mayores (M1–M12) y 12 observaciones "
        "menores (m1–m12). La tabla indica qué se cambió y dónde verificarlo.")
    A.table("Hallazgos de la revisión y correcciones aplicadas", [list(r) for r in CHANGES],
            headers=["ID", "Tema", "Corrección", "Dónde verificar"], widths=[700, 1700, 4400, 2500], font_sz=15)
    A.H1("Documentación de respaldo")
    for t in ["Artículo científico para la Revista 3i (carpeta article).",
              "Anexo de verificación con los logs completos de cada corrida y entrenamiento (carpeta annex).",
              "Documentos de gobernanza 00 a 15 (carpeta governance).",
              "Código, pruebas automáticas y reproducción: carpetas src y tests, script run_all.sh."]:
        A.bullet(t)
    A.doc.core_properties.title = "Informe de auditoría ética – Modelo de aprobación hipotecaria"
    A.doc.core_properties.author = "Diego Lewensztain"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    A.doc.save(str(OUT))
    print(f"Informe generado: {OUT}")


if __name__ == "__main__":
    main()
