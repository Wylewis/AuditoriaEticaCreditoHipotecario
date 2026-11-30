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


def main():
    R = load()
    K = key_numbers(R)
    K["energy_wh"], K["co2_g"] = R["energy_wh"], R["co2_g"]
    C = GC.load_course()
    b = K["bands"]
    A = Annex()
    A.prefix = ""

    # ------------------------------------------------------------- Portada
    A._add(clone(A.title, "Informe de auditoría ética de un sistema de inteligencia artificial"))
    A._add(clone(A.sub, "Sistema de evaluación de solvencia para crédito hipotecario (HMDA, Arizona 2024–2025)"))
    A.P("**Curso:** Aspectos Éticos y Sociales de la Inteligencia Artificial — Proyecto final: auditoría ética de un sistema de IA.")
    A.P("**Carrera:** Ingeniería en Inteligencia Artificial · **Universidad:** Universidad Católica Boliviana “San Pablo”")
    A.P("**Autoría:** Diego Lewensztain (diego.lewensztain@ucb.edu.bo) · **Docente:** M.Sc. Edgar Jaldin Torrico · "
        f"**Fecha:** {datetime.now().strftime('%d-%m-%Y')}")
    A.P("Este informe sigue la rúbrica del proyecto final del curso. Cada sección indica el criterio y el puntaje que cubre. "
        "Las cifras provienen de un pipeline reproducible. Sus registros, huellas SHA-256 y logs de entrenamiento están en el "
        "*Anexo de verificación*, y los documentos de gobernanza completos, en la carpeta governance.")

    # ----------------------------------------------------- Resumen ejecutivo
    A.H1("Resumen ejecutivo")
    A.P(f"Se auditó un sistema de IA que recomienda aprobar o rechazar solicitudes de crédito hipotecario. Se entrenó con "
        f"{ent(K['n24'])} solicitudes reales de Arizona de 2024 y se evaluó con las {ent(K['n25'])} de 2025. Es un sistema de "
        f"**alto riesgo**: evalúa la solvencia de personas físicas. El modelo seleccionado, un boosting con restricciones "
        f"monótonas, alcanza un AUC de {n(K['auc_dep'])} y no muestra brecha condicionada por etnia (OR {n(K['or_mod'])}), "
        f"frente a la brecha de las decisiones humanas históricas (OR {n(K['or_hist'])}).")
    A.P(f"Aun así, reproduce la desigualdad estructural presente en las variables financieras (DIR hispano "
        f"{n(K['dir_h'])}). Además, rechaza por error con más frecuencia a solicitantes hispanos solventes "
        f"(FNR {pct(C['asymmetry']['fnr_hisp'])} frente a {pct(C['asymmetry']['fnr_nohisp'])}), amplifica la brecha para "
        f"mayores de 74 años y la amplía en otra población (Nuevo México, DIR {n(C['domain']['DIR_hisp_pred'])}).")
    A.P("**Veredicto:** el sistema es éticamente desplegable **solo como apoyo a una decisión humana (HITL), dentro de Arizona "
        "y con ocho condiciones obligatorias**. No es aceptable como decisión automatizada ni en otra población sin recalibrar "
        "(sección 7).")
    rub = [["1. Descripción del sistema y objetivo", "10", "Sección 1", "Alto riesgo (Anexo III 5.b); arquitectura en 10 etapas"],
           ["2. Stakeholders y datos utilizados", "10", "Sección 2", "11 partes interesadas; datos HMDA clasificados y minimizados"],
           ["3. Sesgos y análisis de fairness", "15", "Sección 3", "Taxonomía de 7 sesgos; matriz DP/EO/PPV; asimetría del error"],
           ["4. Privacidad y explicabilidad", "15", "Sección 4", "DPIA; sin memorización (AUC 0,50); XAI fiel (×" + n(C['xai_quality']['fidelity_ratio'], 1) + ")"],
           ["5. Supervisión humana, seguridad y responsabilidad", "20", "Sección 5", "HITL con franjas; validación OOD; 9 actores"],
           ["6. Impacto social y riesgos", "15", "Sección 6", "UNESCO, NIST AI RMF, impacto laboral y ambiental"],
           ["7. Medidas de mitigación y conclusión final", "15", "Sección 7", "10 principios; dilemas; veredicto con 8 condiciones"]]
    A.table("Cobertura de la rúbrica de evaluación (100 puntos)", rub,
            headers=["Criterio de la rúbrica", "Puntos", "Dónde", "Evidencia clave"], widths=[3300, 800, 1200, 4000], font_sz=17)

    # ------------------------------------------- 1. Descripción y objetivo
    A.H1("1. Descripción del sistema y objetivo (10 puntos)")
    A.H2("1.1 Descripción del sistema")
    A.P("El sistema recibe 16 variables financieras y de la operación de una solicitud de crédito hipotecario: monto, relación "
        "préstamo/valor, ingreso, deuda/ingreso, tipo y propósito del préstamo, entre otras. Con ellas estima la probabilidad de "
        "aprobación. No usa etnia, raza, sexo, edad ni ubicación geográfica.")
    A.P("La salida es una **recomendación**, no una decisión: una probabilidad, tres factores explicativos (SHAP), un "
        "contrafactual accionable y una franja de supervisión humana. La decisión final la registra siempre una persona analista.")
    for t in ["**Datos:** HMDA Public Data (data.gov, CFPB). Arizona 2024 para el desarrollo y 2025 como despliegue simulado; Nuevo México 2025 para la prueba de cambio de dominio.",
              "**Modelos comparados:** regresión logística, boosting monótono (seleccionado) y boosting sin restricciones. La regla de selección se fijó de antemano.",
              "**Controles:** validación de entradas y detección OOD, franjas de supervisión, registro de decisiones con SHA-256 y seguimiento mensual de equidad.",
              "**Pipeline reproducible:** 10 etapas (script run_all.sh), desde la descarga hasta este informe."]:
        A.bullet(t)
    A.H2("1.2 Objetivo")
    A.P("**Objetivo del sistema:** apoyar a analistas de crédito con evaluaciones más rápidas y consistentes, sin volver la "
        "práctica ni más ni menos permisiva que la histórica.")
    A.P("**Objetivo de la auditoría:** determinar si el sistema puede desplegarse de forma ética, conforme al marco del curso "
        "(10 principios, UNESCO, NIST AI RMF) y al marco normativo europeo (Reglamento de IA, RGPD, Carta de Derechos "
        "Fundamentales).")
    A.H2("1.3 Clasificación del riesgo")
    A.P("En la pirámide del Reglamento de IA, el sistema es de **alto riesgo** (Anexo III, punto 5.b): evaluación de solvencia "
        "de personas físicas con elaboración de perfiles. Ninguna de las prácticas prohibidas del art. 5 aplica. El marco de "
        "decisión del curso ubica el *scoring* crediticio en riesgo alto, con **equidad e interpretabilidad** como principios "
        "privilegiados y **auditorías regulares y métricas de paridad** como mitigación. Esa es la estructura de esta auditoría.")

    # ------------------------------------------- 2. Stakeholders y datos
    A.H1("2. Stakeholders y datos utilizados (10 puntos)")
    A.H2("2.1 Partes interesadas")
    A.markdown(demote(section(GOV / "10_stakeholders_y_responsabilidades.md", "| Parte interesada", "## 2."), 0))
    A.H2("2.2 Datos utilizados")
    funnel = R["funnel"][R["funnel"].year == 2025]
    A.P(f"**Fuente:** HMDA Public Data, publicada por el Consumer Financial Protection Bureau y listada en data.gov. La ley "
        f"HMDA la recoge para detectar préstamos discriminatorios. El acceso es público y la descarga, reproducible por API, "
        f"con huellas SHA-256. Población 2025: de {ent(funnel.iloc[0].n)} solicitudes decididas quedan {ent(funnel.iloc[-1].n)} "
        f"tras excluir fines comerciales, hipotecas inversas, solicitantes que no son personas físicas y viviendas de más de "
        f"cuatro unidades.")
    A.markdown(demote(section(GOV / "11_seguridad_privacidad_y_robustez.md", "| Capa de identidad", "**Pregunta de diseño"), 0))
    A.P("**Exclusiones:**")
    for t in ["15 variables con fuga de información; por ejemplo, la tasa de interés no aplica en el 100 % de los rechazos.",
              "Variables de proceso (sistema de suscripción, preaprobación).",
              "Variables geográficas, que funcionan como proxies étnicos sin aportar precisión."]:
        A.bullet(t)
    A.P("**Limitaciones:** el puntaje crediticio no es público y la etiqueta es la decisión humana, no el pago efectivo.")

    # ------------------------------------------- 3. Sesgos y fairness
    A.H1("3. Sesgos y análisis de fairness (15 puntos)")
    md = (GOV / "12_sesgos_equidad_y_asimetria_del_error.md").read_text(encoding="utf-8")
    md = md.split("\n", 1)[1]  # sin el título del documento
    A.markdown(demote(md, 1).replace("### 1. ", "### 3.1 ").replace("### 2. ", "### 3.2 ").replace("### 3. ", "### 3.3 ")
               .replace("### 4. ", "### 3.4 ").replace("### 5. ", "### 3.5 ").replace("### 6. ", "### 3.6 "))
    gm = R["gm"][(R["gm"].modelo == K["sel"]) & (R["gm"].muestra == "deploy_2025")].set_index(["atributo", "grupo"])
    figg = [("ethnicity", "Hispano o latino", "Hispano"), ("ethnicity", "No hispano", "No hispano"),
            ("race", "Negra o afroamericana", "Afroamericana"), ("race", "Indígena americana o nativa de Alaska", "Indígena"),
            ("race", "Blanca", "Blanca"), ("sex", "Mujer", "Mujer"), ("sex", "Hombre", "Hombre"),
            ("age_group", ">74", "Mayor de 74"), ("age_group", "35-44", "35-44 años")]
    A.chart("Tasa de aprobación observada y recomendada por el modelo según grupo (2025)", [x[2] for x in figg],
            {"Observada": [float(gm.loc[(a, g), "tasa_obs"]) for a, g, _ in figg],
             "Recomendada por el modelo": [float(gm.loc[(a, g), "tasa_pred"]) for a, g, _ in figg]},
            note="Gráfico editable. La brecha étnica del modelo es igual a la histórica; para mujeres y mayores de 74 años es levemente mayor.",
            number_format="0%", axis_min=0.0, axis_max=1.0, height_cm=6.5)
    sw = C["sweep"]
    A.chart("Asimetría del error: tasa de falsos negativos (exclusión) por etnia y de falsos positivos (sobreendeudamiento) según el umbral",
            [n(t, 3) for t in sw.umbral], {"FNR hispano": list(sw.fnr_hisp), "FNR no hispano": list(sw.fnr_nohisp),
                                            "FPR (sobreendeudamiento)": list(sw.fpr_sobreendeudamiento)},
            kind="line", number_format="0%", height_cm=6.5,
            note=f"Umbral elegido: {n(K['thr'], 4)}. Subir el umbral reduce el sobreendeudamiento, pero aumenta la exclusión, y más para los solicitantes hispanos.")
    A.H2("3.7 Brecha condicionada y mitigación")
    A.P(f"Con las mismas variables financieras, las decisiones humanas históricas otorgaron a las personas hispanas menor "
        f"probabilidad de aprobación (OR {n(K['or_hist'])}; p < 0,001). En el modelo la brecha desaparece (OR {n(K['or_mod'])}; "
        f"p = {n(K['or_mod_p'])}): el modelo no trata distinto a perfiles financieramente equivalentes.")
    m = K["mit"]
    rows = [[k, pct(r.tasa_aprob_pred), n(r.balanced_accuracy), n(r.DIR_hisp), n(r.DIR_mujer), n(r.DIR_mayor74), r.desplegable]
            for k, r in m.iterrows()]
    A.table("Comparación de técnicas de mitigación: pre-procesamiento, en el entrenamiento y post-procesamiento (2025)", rows,
            headers=["Estrategia", "Tasa aprob.", "Exact. bal.", "DIR hispano", "DIR mujer", "DIR >74", "¿Desplegable?"],
            widths=[2900, 950, 950, 1000, 950, 900, 1650], font_sz=16,
            note="Los umbrales por grupo exigen usar la etnia en cada decisión (trato directo). El gradiente exponenciado "
                 "alcanza la paridad aprobando de más, con riesgo de sobreendeudamiento.")

    # ------------------------------------------- 4. Privacidad y explicabilidad
    A.H1("4. Privacidad y explicabilidad (15 puntos)")
    A.H2("4.1 Privacidad")
    for t in ["**Minimización:** se eliminaron la entidad, el tramo censal, el condado y el área metropolitana; quedan 16 variables financieras.",
              "**Datos sensibles:** etnia, raza, sexo y edad se usan solo para auditar (art. 4 bis RIA); no entran al modelo ni al registro de decisiones.",
              "**Seudonimización en producción, no anonimización:** así se pueden explicar, rectificar y auditar decisiones individuales.",
              "**Evaluación de impacto en protección de datos (art. 35 RGPD):** realizada; riesgo residual bajo.",
              "**Art. 22 RGPD:** ningún rechazo es automático. Según la sentencia SCHUFA, un puntaje determinante ya es una decisión automatizada."]:
        A.bullet(t)
    A.markdown(demote(section(GOV / "11_seguridad_privacidad_y_robustez.md", "## 6. Auditoría de memorización", "## 7."), 1)
               .replace("### 6. ", "### 4.2 "))
    A.H2("4.3 Explicabilidad")
    A.markdown(demote(section(GOV / "13_transparencia_y_supervision_humana.md", "| Nivel |", "## 2."), 0))
    shp = R["shap"].head(10)
    A.chart("Influencia global de las variables (valor SHAP medio absoluto, log-odds)", list(shp.nombre),
            {"SHAP": [float(v) for v in shp.shap_medio_abs]}, horizontal=True, number_format="0.00", legend=False,
            height_cm=6.5, note="Método de permutación sobre 3.000 solicitudes de 2025.")
    A.markdown(demote(section(GOV / "13_transparencia_y_supervision_humana.md", "## 2. Calidad", "## 4."), 1)
               .replace("### 2. ", "### 4.4 ").replace("### 3. ", "### 4.5 "))
    A.H2("4.6 Ejemplo de explicación al solicitante")
    A.markdown(section(GOV / "08_instrucciones_de_uso_y_explicacion.md", "> Estimada", "*(Carta").replace("> ", ""))

    # ------------------------------------------- 5. Supervisión, seguridad, responsabilidad
    A.H1("5. Supervisión humana, seguridad y responsabilidad (20 puntos)")
    A.H2("5.1 Supervisión humana")
    A.markdown(demote(section(GOV / "08_instrucciones_de_uso_y_explicacion.md", "## Procedimiento de supervisión humana", "## Competencias"), 1)
               .replace("### Procedimiento de supervisión humana", "### Procedimiento"))
    A.markdown(demote(section(GOV / "13_transparencia_y_supervision_humana.md", "## 4. Posición", None), 1)
               .replace("### 4. ", "### ").replace("### 5. ", "### ").replace("### 6. ", "### "))
    bands = R["bands"].reset_index()
    A.table("Franjas de supervisión en la población de 2025", [[r.franja, ent(r.n), pct(r.participacion), pct(r.aprobacion_historica), pct(r.share_desacuerdos)]
                                                               for r in bands.itertuples()],
            headers=["Franja", "Solicitudes", "Participación", "Aprobación histórica", "Desacuerdos modelo-historia"],
            widths=[1300, 1800, 1800, 2100, 2300],
            note=f"Las franjas B y C concentran el {pct(K['routed'])} de los desacuerdos. Aparte, el {pct(C['ood']['deploy_flag_rate'])} se escala por validación u OOD.")
    A.H2("5.2 Seguridad y robustez")
    sec = (GOV / "11_seguridad_privacidad_y_robustez.md").read_text(encoding="utf-8")
    for start, end in [("## 3. Arquitectura defensiva", "## 6."), ("## 7. Amenazas", None)]:
        A.markdown(demote(section(GOV / "11_seguridad_privacidad_y_robustez.md", start, end), 1)
                   .replace("### 3. ", "### ").replace("### 4. ", "### ").replace("### 5. ", "### ").replace("### 7. ", "### ").replace("### 8. ", "### "))
    rob = R["pert"]
    A.table("Pruebas de perturbación (errores de medición)", [[r.escenario, n(r.delta_auc), pct(r.tasa_cambio_decision), pct(r._6), pct(r._7)]
                                                             for r in rob.itertuples()],
            headers=["Escenario", "ΔAUC", "Cambio de decisión", "Hispano", "No hispano"], widths=[3600, 1100, 1700, 1400, 1500],
            note="Las solicitudes hispanas se concentran más cerca del umbral; por eso la verificación documental y la franja B son clave.")
    A.H2("5.3 Responsabilidad")
    A.markdown(demote(section(GOV / "10_stakeholders_y_responsabilidades.md", "## 2. Tres dimensiones", None), 1)
               .replace("### 2. ", "### ").replace("### 3. ", "### ").replace("### 4. ", "### "))

    # ------------------------------------------- 6. Impacto social y riesgos
    A.H1("6. Impacto social y riesgos (15 puntos)")
    A.markdown(demote(section(GOV / "14_impacto_social_y_riesgos.md", "## 1. Impacto", "## 4."), 1)
               .replace("### 1. ", "### 6.1 ").replace("### 2. ", "### 6.2 ").replace("### 3. ", "### 6.3 "))
    A.markdown(demote(section(GOV / "09_marco_etico_del_curso.md", "## 7. Recomendación de la UNESCO", "## 9."), 1)
               .replace("### 7. ", "### 6.4 ").replace("### 8. ", "### 6.5 "))
    A.H2("6.6 Registro de riesgos")
    A.markdown(section(GOV / "04_gestion_de_riesgos.md", "| ID |", "## Riesgo residual global"))

    # ------------------------------------------- 7. Mitigación y conclusión
    A.H1("7. Medidas de mitigación y conclusión final (15 puntos)")
    A.H2("7.1 Medidas de mitigación")
    mit = [["Técnica", "Exclusión de atributos protegidos y de proxies geográficos", "Implementada"],
           ["Técnica", "Restricciones monótonas y modelo seleccionado con regla fijada de antemano", "Implementada"],
           ["Técnica", "Validación de entradas, detector OOD y escalamiento humano (fail-safe)", "Implementada"],
           ["Técnica", "Regularización y auditoría de memorización", "Implementada"],
           ["Técnica", "Reponderación y gradiente exponenciado evaluados; no adoptados por sus costos éticos", "Evaluada"],
           ["Organizativa", "Franjas HITL, revisión a ciegas en la franja B, justificación escrita de rechazos", "Diseñada"],
           ["Organizativa", "Seguimiento mensual de equidad con alertas (activa para mayores de 74 años)", "Diseñada"],
           ["Organizativa", "Capacitación contra el sesgo de automatización y la pérdida de habilidades", "Diseñada"],
           ["Legal y de derechos", "Carta de explicación, canal de apelación y segunda revisión", "Diseñada"],
           ["Legal y de derechos", "FRIA, DPIA, fichas del modelo y de los datos, registro de 6 meses", "Implementada"],
           ["Social", "Consulta con organizaciones de consumidores; programas de apoyo al pago inicial", "Recomendada"]]
    A.table("Medidas de mitigación", mit, headers=["Tipo", "Medida", "Estado"], widths=[1800, 5900, 1600], font_sz=17)
    A.markdown(demote(section(GOV / "09_marco_etico_del_curso.md", "## 6. Los diez principios", "## 7."), 1).replace("### 6. ", "### 7.2 "))
    A.markdown(demote(section(GOV / "09_marco_etico_del_curso.md", "## 9. Dilemas", None), 1).replace("### 9. ", "### 7.3 "))
    A.H2("7.4 Conclusión: ¿debería desplegarse?")
    verdict = (GOV / "15_veredicto_de_despliegue.md").read_text(encoding="utf-8").split("\n", 1)[1]
    A.markdown(demote(verdict, 1))

    A.H1("Documentación de respaldo")
    for t in ["Artículo científico para la Revista 3i (carpeta article).",
              "Anexo de verificación con los logs completos de cada corrida y entrenamiento (carpeta annex).",
              "Documentos de gobernanza 00 a 15 (carpeta governance).",
              "Código y reproducción: carpeta src y script run_all.sh."]:
        A.bullet(t)
    A.doc.core_properties.title = "Informe de auditoría ética – Sistema de IA para crédito hipotecario"
    A.doc.core_properties.author = "Diego Lewensztain"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    A.doc.save(str(OUT))
    print(f"Informe generado: {OUT}")


if __name__ == "__main__":
    main()
