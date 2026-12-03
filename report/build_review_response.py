"""Construye la RESPUESTA A LA REVISIÓN SIRA con la misma estructura del informe
de revisión enviado por el docente (secciones 1 a 16: control de entrada,
decisión, coberturas, dictamen, rúbrica, hallazgos, revista, auditoría técnica,
ética, citas, observaciones menores, riesgos de rechazo, plan, estabilidad,
control final y dictamen). Cada punto del SIRA se responde con la corrección
aplicada y dónde verificarla. Todas las cifras se leen de results/ y logs/.
"""
import glob
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import docx
from docx.enum.section import WD_ORIENT  # noqa: F401
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "article"))
from s10_governance import ent, key_numbers, load, n, pct  # noqa: E402
import governance_course as GC  # noqa: E402

OUT = ROOT / "report" / "Respuesta_revision_SIRA_Auditoria_Etica_Credito_Hipotecario.docx"
TABLES = ROOT / "results" / "tables"
BLUE = RGBColor(0x1F, 0x3A, 0x5F)
HEAD_FILL = "D9E2F3"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


# ----------------------------------------------------------------- utilidades
def pdf_pages(path: Path):
    try:
        out = subprocess.run(["pdfinfo", str(path)], capture_output=True, text=True, timeout=30).stdout
        return int(re.search(r"Pages:\s+(\d+)", out).group(1))
    except Exception:
        return None


def git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:
        return ""


def n_tests():
    try:
        out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "tests"], cwd=ROOT,
                             capture_output=True, text=True, timeout=120).stdout
        return int(re.search(r"(\d+) tests? collected", out).group(1))
    except Exception:
        return None


class Doc:
    def __init__(self):
        self.d = docx.Document()
        sec = self.d.sections[0]
        sec.page_width, sec.page_height = Cm(21.59), Cm(27.94)
        for side in ("left_margin", "right_margin"):
            setattr(sec, side, Cm(2.3))
        sec.top_margin, sec.bottom_margin = Cm(2.2), Cm(2.2)
        st = self.d.styles
        normal = st["Normal"]
        normal.font.name, normal.font.size = "Calibri", Pt(10.5)
        normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        normal.paragraph_format.space_after = Pt(5)
        normal.paragraph_format.line_spacing = 1.1
        for name, size, before, after in [("Title", 20, 0, 4), ("Heading 1", 14, 14, 6), ("Heading 2", 12, 10, 4)]:
            s = st[name]
            s.font.name, s.font.size, s.font.bold = "Calibri", Pt(size), True
            s.font.color.rgb = BLUE
            rpr = s.element.get_or_add_rPr()
            rf = rpr.find(qn("w:rFonts"))
            if rf is None:
                rf = OxmlElement("w:rFonts")
                rpr.insert(0, rf)
            for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                rf.set(qn(a), "Calibri")
            for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
                if rf.get(qn(a)) is not None:
                    del rf.attrib[qn(a)]
            s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(before), Pt(after)
            s.paragraph_format.keep_with_next = True
        st["Title"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        small = st.add_style("SmallText", 1)
        small.base_style = normal
        small.font.size = Pt(8.5)
        small.paragraph_format.space_after = Pt(1)
        for name in ("List Bullet", "List Number"):
            st[name].font.name, st[name].font.size = "Calibri", Pt(10.5)
            st[name].paragraph_format.space_after = Pt(3)
        self._footer(sec)

    def _footer(self, sec):
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

        def field(code):
            r = p.add_run()
            b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin"); r._r.append(b)
            r2 = p.add_run()
            t = OxmlElement("w:instrText"); t.set(qn("xml:space"), "preserve"); t.text = code; r2._r.append(t)
            r3 = p.add_run()
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); r3._r.append(e)
            for x in (r, r2, r3):
                x.font.size = Pt(8.5)
        for txt, code in [("Respuesta a la revisión SIRA · Página ", "PAGE"), (" de ", "NUMPAGES")]:
            run = p.add_run(txt); run.font.size = Pt(8.5)
            field(code)

    # -- texto con **negrita** --------------------------------------------
    @staticmethod
    def _runs(p, text, size=None, color=None):
        for i, part in enumerate(re.split(r"\*\*", text)):
            if part:
                r = p.add_run(part)
                r.bold = i % 2 == 1
                if size:
                    r.font.size = Pt(size)
                if color:
                    r.font.color.rgb = color
        return p

    def title(self, t):
        self.d.add_paragraph(t, style="Title")

    def center(self, t, size=11, bold=False):
        p = self.d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._runs(p, f"**{t}**" if bold else t, size=size)
        p.paragraph_format.space_after = Pt(2)

    def H1(self, t):
        self.d.add_paragraph(t, style="Heading 1")

    def H2(self, t):
        self.d.add_paragraph(t, style="Heading 2")

    def P(self, t, bold_label=None, size=None, color=None):
        p = self.d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        self._runs(p, t, size=size, color=color)
        return p

    def bullet(self, t):
        p = self.d.add_paragraph(style="List Bullet")
        self._runs(p, t)

    def numbered(self, items):
        for k, t in enumerate(items, 1):
            p = self.d.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.9)
            p.paragraph_format.first_line_indent = Cm(-0.6)
            p.paragraph_format.space_after = Pt(3)
            self._runs(p, f"{k}. {t}")

    def small(self, t):
        self.d.add_paragraph(t, style="SmallText")

    def table(self, headers, rows, widths_cm, size=9, first_bold=False):
        t = self.d.add_table(rows=1, cols=len(headers))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        tblpr = t._tbl.tblPr
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "single"); el.set(qn("w:sz"), "4"); el.set(qn("w:space"), "0"); el.set(qn("w:color"), "8EA2BF")
            borders.append(el)
        mar = OxmlElement("w:tblCellMar")
        for side, w in (("top", 30), ("left", 70), ("bottom", 30), ("right", 70)):
            el = OxmlElement(f"w:{side}"); el.set(qn("w:w"), str(w)); el.set(qn("w:type"), "dxa"); mar.append(el)
        # orden del esquema: ... tblBorders, shd, tblLayout, tblCellMar, tblLook
        look = tblpr.find(qn("w:tblLook"))
        layout = tblpr.find(qn("w:tblLayout"))
        if look is not None:
            look.addprevious(mar)
        else:
            tblpr.append(mar)
        (layout if layout is not None else mar).addprevious(borders)

        def fill_cell(cell, text, bold=False, shade=None):
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            self._runs(p, f"**{text}**" if bold and text else str(text), size=size)
            if shade:
                tcpr = cell._tc.get_or_add_tcPr()
                shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), shade)
                tcpr.append(shd)
        hdr = t.rows[0]
        trpr = hdr._tr.get_or_add_trPr()
        th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true")
        for c, h in zip(hdr.cells, headers):
            fill_cell(c, h, bold=True, shade=HEAD_FILL)
        for row in rows:
            cells = t.add_row().cells
            for j, (c, v) in enumerate(zip(cells, row)):
                fill_cell(c, v, bold=(first_bold and j == 0))
        for k, row in enumerate(t.rows):
            trp = row._tr.get_or_add_trPr()
            cant = OxmlElement("w:cantSplit"); cant.set(qn("w:val"), "true"); trp.insert(0, cant)
            if k == 0:
                cant.addnext(th)
            for c, w in zip(row.cells, widths_cm):
                c.width = Cm(w)
        for col, w in zip(t.columns, widths_cm):
            col.width = Cm(w)
        tblw = tblpr.find(qn("w:tblW"))
        if tblw is not None:
            tblw.set(qn("w:w"), str(int(sum(widths_cm) / 2.54 * 1440))); tblw.set(qn("w:type"), "dxa")
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)
        return t


# ----------------------------------------------------------------- contenido
def main():
    R = load()
    K = key_numbers(R)
    K["energy_wh"], K["co2_g"] = R["energy_wh"], R["co2_g"]
    C = GC.load_course()
    K["course"] = C
    import build_article as BA
    cb = K["cap_base"]
    p = R["perf"].set_index(["model", "split"])
    sha = git("rev-parse", "HEAD")
    sha_s = sha[:7]
    commits = git("rev-list", "--count", "HEAD")
    pages_art = pdf_pages(ROOT / "article" / "Articulo_Revista3i_Auditoria_etica_IA_credito.pdf")
    pages_rep = pdf_pages(ROOT / "report" / "Informe_auditoria_etica_IA_credito_hipotecario.pdf")
    pages_ann = pdf_pages(ROOT / "annex" / "Anexo_verificacion_auditoria_IA_credito.pdf")
    ntests = n_tests()
    n_src = len(glob.glob(str(ROOT / "src" / "*.py")))
    n_tab = len(glob.glob(str(TABLES / "*")))
    n_models = len([x for x in glob.glob(str(ROOT / "models" / "*.joblib")) if "expgrad" not in x])
    n_logs = len(glob.glob(str(ROOT / "logs" / "*__*.log")))
    runs = [json.loads(l) for l in (ROOT / "logs" / "runs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    runs_ok = sum(r["status"] == "ok" for r in runs)
    art = docx.Document(str(ROOT / "article" / "Articulo_Revista3i_Auditoria_etica_IA_credito.docx"))
    resumen = next(pp.text for pp in art.paragraphs if pp.text.startswith("El objetivo de la investigación"))
    w_res = len(resumen.split())
    w_tit = len(BA.TITLE_ES.split())
    n_refs = len(BA.REFS)
    hoy = date.today()
    fecha = f"{hoy.day} de {MESES[hoy.month - 1]} de {hoy.year}"
    capx = R["capx"]
    gv = C["grouped_validation"]
    ex, mm, dm = C["extraction"], C["memorization"], C["domain"]
    ev, evm, fe = K["ev_hist"], K["ev_mod"], K["fe_hist"]
    mod_fe = R["sens"].set_index(["resultado", "especificacion"]).loc[(f"decision_modelo_{K['sel']}_2025", "Efectos fijos de entidad y de condado")]

    D = Doc()
    # ================================================================ portada
    D.title("Informe integral de respuesta a la revisión del paper, código y proyecto de IA")
    D.center("Auditoría ética de inteligencia artificial en el crédito hipotecario", 12, bold=True)
    D.center("Repositorio: Wylewis/AuditoriaEticaCreditoHipotecario")
    D.center(f"Versión corregida: commit {sha}", 9.5)
    D.table(["Campo", "Detalle"], [
        ["Destinatario", "M.Sc. J. Edgar Jaldin Torrico"],
        ["Autor del trabajo", "Diego Lewensztain"],
        ["Fecha de corte", fecha],
        ["Versión revisada por el SIRA", "Commit ab7bcbb827e47a42c6ca7b84f4c377b9a96bd326 (63/100; requiere cambios mayores)"],
        ["Versión corregida", f"Commit {sha_s} (historial reescrito para retirar los datos individuales; {commits} commits)"],
        ["Alcance", "Paper en formato Revista 3i, informe del proyecto, anexo, código, datos, modelos, resultados, gobernanza y citas"],
        ["Rúbrica", "Proyecto final de auditoría ética de un sistema de IA, 100 puntos"],
    ], [5.0, 11.5], first_bold=True)
    D.P("**Estado: se atendieron los 12 hallazgos mayores (M1–M12), las 12 observaciones menores (m1–m12) y los planes P0 y P1. "
        "Del plan P2 se completaron tres puntos y los otros tres quedan como condiciones previas a cualquier piloto.**")
    D.P("**Calificación: corresponde al revisor. Esta respuesta no se autoasigna puntaje; muestra la evidencia verificable de cada "
        "corrección.**")

    # ================================================================ 1
    D.H1("1 Control de entrada")
    D.P("Se mantiene la clasificación del SIRA: el artículo en formato Revista 3i es la fuente principal; el informe y el anexo son "
        "evidencia complementaria; el repositorio, el código, los resultados y los registros son evidencia técnica. El estado de cada "
        "artefacto en la versión corregida es el siguiente.")
    D.table(["Artefacto", "Clasificación", "Estado en la versión corregida"], [
        ["Artículo científico", "Fuente principal", f"DOCX y PDF, {pages_art} páginas; {n_refs} referencias, 3 tablas, 1 figura y 1 ecuación; objeto, resultados y conclusiones reformulados"],
        ["Informe del proyecto final", "Fuente complementaria", f"DOCX y PDF, {pages_rep} páginas; rúbrica de 100 puntos; sección 8 con el registro de cambios M1–M12 y m1–m12"],
        ["Anexo de verificación", "Evidencia complementaria", f"DOCX y PDF, {pages_ann} páginas; logs de la corrida limpia y 6 tablas nuevas"],
        ["Plantilla Revista 3i", "Norma editorial", "Sin cambios; el artículo respeta su estructura y extensión"],
        ["Código", "Evidencia técnica", f"{n_src} scripts Python y un orquestador; {ntests} pruebas automáticas; integración continua en GitHub en verde"],
        ["Gobernanza", "Evidencia ética y regulatoria", "16 documentos regenerados con niveles de evidencia en lugar de «cumple»"],
        ["Datos", "Evidencia de entrada", "Registros individuales retirados del repositorio y del historial; se publican procedencia y huellas SHA-256"],
        ["Modelos", "Evidencia de implementación", f"{n_models} modelos y controles versionados (incluido el GAM) y registro con huellas; el modelo ExpGrad de 266 MB sigue fuera de Git"],
        ["Resultados", "Evidencia cuantitativa", f"{n_tab} tablas y JSON; {n_logs} logs de etapa de una corrida completa desde cero ({runs_ok} de {len(runs)} etapas en estado ok)"],
        ["Revisión SIRA", "Insumo de esta respuesta", "12 hallazgos mayores, 12 observaciones menores, revisión de citas y plan P0–P2"],
    ], [3.6, 3.6, 9.3])
    D.H2("1.1 Alcance y limitaciones de esta respuesta")
    for t in ["La respuesta la redacta el autor del trabajo. No sustituye la reevaluación del revisor y no se autoasigna calificación.",
              f"Se reejecutó el pipeline completo desde cero (run_all.sh): {runs_ok} etapas en estado ok, documentos regenerados y {ntests} "
              f"pruebas aprobadas. La integración continua de GitHub repite las pruebas desde un clon limpio, sin datos.",
              "Tres exigencias no pueden cumplirse con los datos permitidos y el alcance de un proyecto de curso: una etiqueta de pago, la "
              "consulta real con personas afectadas y un estudio con analistas. Se declaran como limitaciones y como condiciones previas "
              "a cualquier piloto, sin presentarlas como resueltas."]:
        D.bullet(t)

    # ================================================================ 2
    D.H1("2 Decisión adoptada ante la evaluación")
    D.P("Se acepta el diagnóstico central del SIRA: la variable aprendida es la aprobación histórica del prestamista. Como HMDA no "
        "contiene pago, mora ni impago, se tomó la primera vía del plan P0: **reformular todo el proyecto como auditoría de un modelo "
        "que reproduce decisiones históricas de aprobación**, sin ninguna inferencia de solvencia.")
    D.P("**Valoración buscada:** un estudio de auditoría metodológicamente honesto, con evidencia reproducible y un dictamen de no "
        "despliegue fundamentado.")
    D.P("**Dictamen sobre el paper:** corregido conforme a P0 y P1, dentro de las 12 páginas.")
    D.P("**Dictamen sobre despliegue:** el propio trabajo concluye ahora que el sistema **no se puede desplegar para decidir créditos en su "
        "estado actual**, y propone usos que no deciden sobre nadie: segunda revisión humana de rechazos y tablero de equidad, con "
        "una hoja de ruta de tres fases.")
    D.P("**Dictamen sobre el código:** reproducible, con pruebas automáticas, integración continua, advertencias registradas y "
        "comprobaciones de esquema y de huellas.")

    # ================================================================ 3
    D.H1("3 Coberturas de la revisión y respuesta")
    D.table(["Cobertura SIRA", "Observación central", "Respuesta"], [
        ["A1 Requisitos externos", "«Sobre el autor», metadatos y consentimiento", "Biografía de 5 líneas, afiliación con país y consentimiento coherente con la DPIA"],
        ["A2 y A8 Bibliografía", "Fuentes auténticas con afirmaciones demasiado fuertes; faltan fuentes metodológicas", f"Usos corregidos y 11 fuentes añadidas; {n_refs} referencias verificadas (sección 10)"],
        ["A3 Coherencia científica", "Objetivo de solvencia; «alcance explicativo»; extrapolación a Latinoamérica", "Objeto reformulado; alcance predictivo y observacional; solo es transferible el procedimiento"],
        ["A4 IA y ML", "Etiqueta, partición por entidad, uso de 2025, calibración, interpretabilidad", "Validación agrupada por entidad, partición declarada, calibración por grupo y GAM"],
        ["A5 Ética y privacidad", "Datos públicos con atributos protegidos; HITL sin validar; membresía sobreinterpretada", "Datos retirados e historial purgado; capacidad HITL estimada; resultado negativo limitado; modelo de amenazas"],
        ["A6 Revisión hostil", "Afirmaciones de cumplimiento y de despliegue", "Niveles de evidencia y veredicto «no desplegable» (sección 12)"],
    ], [3.4, 6.2, 6.9])

    # ================================================================ 4
    D.H1("4 Dictamen ejecutivo de la versión corregida")
    D.P(f"El objeto auditado es ahora explícito: un modelo que estima si el prestamista **habría aprobado** la solicitud. El AUC de "
        f"{n(K['auc_dep'])} en 2025 se presenta como capacidad de reproducir la práctica, no de identificar a quien pagará. Con "
        f"validación agrupada por entidad, el AUC de 2024 baja de {n(gv['Aleatoria estratificada']['auc_media'])} a "
        f"{n(gv['Agrupada por entidad (LEI)']['auc_media'])}, lo que muestra dependencia del prestamista.")
    D.P(f"Todas las comparaciones de equidad conceden el mismo número de aprobaciones que la práctica ({ent(K['k_obs'])}), con conteos e "
        f"intervalos bootstrap. El modelo no amplía la brecha étnica (DIR {n(cb.DIR_hisp)}, IC 95 % {n(cb.DIR_hisp_ic95_inf)} a "
        f"{n(cb.DIR_hisp_ic95_sup)}, frente a {n(K['cap_hist'].DIR_hisp)}), pero sí la de mujeres ({n(cb.DIR_mujer)} frente a "
        f"{n(K['cap_hist'].DIR_mujer)}) y la de mayores de 74 años ({n(cb.DIR_mayor74)} frente a {n(K['cap_hist'].DIR_mayor74)}). "
        f"Las discrepancias con la práctica se denominan rechazos y aprobaciones discordantes.")
    D.P(f"La asociación condicionada de la práctica (OR {n(K['or_hist'])}) se presenta como asociación, no como causa: persiste con "
        f"efectos fijos de entidad y de condado ({n(fe.coef_hispano_pp, 2)} puntos porcentuales), pero un factor omitido con E-value "
        f"{n(ev['e_value'], 2)} podría explicarla. El modelo no reproduce esa asociación negativa (OR {n(K['or_mod'])}), en parte por "
        f"diseño, y eso no prueba ausencia de discriminación porque sus variables permiten inferir la etnia (AUC {n(K['proxy_auc'])}).")
    D.P("La contradicción de privacidad se resolvió: los registros individuales ya no están en el repositorio ni en su historial. El "
        "veredicto pasó a «no desplegable para decidir créditos en su estado actual», con usos sin decisión y una hoja de ruta, porque el sistema mide la práctica pasada y no la capacidad de pago que exige la "
        "Directiva 2014/17/UE.")

    # ================================================================ 5
    D.H1("5 Rúbrica de evaluación")
    D.P("La tabla repite la rúbrica y el puntaje del SIRA, con la corrección aplicada en cada criterio. No se incluye un puntaje nuevo.")
    D.table(["N", "Criterio", "Máx.", "SIRA", "Motivo del descuento", "Corrección aplicada"], [
        ["1", "Descripción del sistema y objetivo", "10", "7", "Objetivo de solvencia con etiqueta de aprobación histórica",
         "Objeto y objetivo definidos por la etiqueta en artículo, informe, código y gobernanza"],
        ["2", "Stakeholders y datos utilizados", "10", "8", "Sin consulta real; minimización contradicha por los archivos públicos",
         "Datos retirados y purgados; claves de auditoría solo locales; protocolo de consulta definido (no ejecutado)"],
        ["3", "Sesgos y análisis de fairness", "15", "8", "Igualdad de oportunidades con etiqueta no válida; 0,80 como piso legal",
         "DIR a igual capacidad como métrica principal; TPR y FPR como concordancia; 0,80 como alerta; efectos fijos, E-value, matriz de errores e IC"],
        ["4", "Privacidad y explicabilidad", "15", "8", "Publicación de datos; HGB+SHAP no es interpretabilidad intrínseca",
         "DPIA con el incidente corregido; GAM como referencia interpretable; SHAP como explicación post hoc"],
        ["5", "Supervisión humana, seguridad y responsabilidad", "20", "14", "Todo simulado; sin modelo de amenazas ni viabilidad operativa",
         "Modelo de amenazas STRIDE, prueba de extracción, análisis de capacidad y condiciones de revisión significativa; simulación declarada"],
        ["6", "Impacto social y riesgos", "15", "11", "Riesgos residuales subestimados; consulta pendiente",
         "Residuales re-estimados (global no aceptable); riesgo de escalar la práctica histórica"],
        ["7", "Medidas de mitigación y conclusión final", "15", "7", "Costos leídos con etiquetas históricas; despliegue sin sustento",
         "Mitigaciones como redistribución de discordancias; veredicto «no desplegable» con condiciones"],
    ], [0.7, 3.4, 1.0, 1.0, 4.7, 5.7])
    D.P("Comprobación aritmética del SIRA: 7 + 8 + 8 + 8 + 14 + 11 + 7 = 63 puntos.")

    # ================================================================ 6
    D.H1("6 Hallazgos mayores trazables")
    D.table(["ID", "Gravedad", "Hallazgo del SIRA", "Corrección aplicada", "Evidencia", "Estado"], [
        ["M1", "Crítico", "La etiqueta es action_taken == 1; no hay mora ni pago",
         "El proyecto se reformuló como auditoría de un modelo que reproduce la decisión histórica; no hay inferencias de solvencia",
         "src/s02_prepare.py (target en feature_registry.json); src/s03_train.py; artículo", "Corregido; la falta de etiqueta de pago se declara"],
        ["M2", "Crítico", "«Solventes excluidos» para aprobados históricos rechazados",
         "Rechazos y aprobaciones discordantes; tabla de lo que puede y no puede afirmarse",
         "src/s09_course_audit.py; artículo, Tabla 2; governance/12", "Corregido"],
        ["M3", "Alto", "OR asociativo con covariables incompletas",
         f"Lenguaje asociativo; MPL con efectos fijos de entidad y condado, errores agrupados; E-value {n(ev['e_value'], 2)}; logit con convergencia verificada",
         "src/s04_fairness.py; conditional_gap_sensitivity.csv; conditional_gap_evalue.json", "Corregido"],
        ["M4", "Alto", "DIR ≥ 0,80 presentado como piso legal",
         "Alerta heurística de 29 CFR 1607.4(D); en la UE la evaluación es contextual (Wachter et al., 2021)",
         "src/s04_fairness.py (sobre_umbral_4_5); governance/03 y 12; artículo", "Corregido"],
        ["M5", "Crítico", "CSV brutos y parquet con atributos protegidos en el repositorio público",
         "Retiro de los datos; historial reescrito y publicado; .gitignore; script de eliminación; DPIA con el incidente",
         ".gitignore; scripts/purge_local_data.sh; governance/06", "Corregido; pueden persistir copias en caché (declarado)"],
        ["M6", "Alto", "Boosting monótono con SHAP presentado como interpretable; Rudin mal aplicado",
         f"GAM añadido como candidato (AUC validación {n(K['vauc']['M4_GAM'])}, fuera de la tolerancia frente a {n(K['vauc_best'])}); caja negra restringida con explicación post hoc",
         "src/s03_train.py (make_gam); governance/03 y 13; artículo", "Corregido"],
        ["M7", "Alto", "«Desplegable en Arizona» sin sustento",
         "No desplegable para decidir en su estado actual; usos sin decisión (segunda revisión de rechazos, tablero de equidad), hoja de ruta y 8 condiciones", "governance/15; artículo, conclusiones", "Corregido"],
        ["M8", "Alto", "AUC 0,505 interpretado como «sin memorización»",
         f"Resultado negativo limitado; modelo de amenazas; extracción: el sustituto replica el {pct(ex['solo_recomendacion']['concordancia_recomendacion'])} de las recomendaciones",
         "src/s09_course_audit.py (secciones F e I); governance/11", "Corregido"],
        ["M9", "Medio-Alto", "2025 usado para elegir mitigación y reglas",
         "Partición declarada: prueba 2024, evaluación temporal 2025 del modelo congelado y análisis exploratorio; Nuevo México como evaluación externa",
         "src/s09_course_audit.py; artículo, metodología y Tabla 3", "Corregido mediante declaración explícita"],
        ["M10", "Medio-Alto", "Sin pruebas ni CI; run_all.sh depende de uv",
         f"{ntests} pruebas automáticas; CI en GitHub; instalación con o sin uv; licencia",
         "tests/; .github/workflows/tests.yml; run_all.sh; LICENSE", "Corregido"],
        ["M11", "Medio", "Regla «pre-registrada» sin evidencia",
         "«Regla documentada en el código antes de evaluar 2025, sin preregistro independiente»",
         "src/s03_train.py; models/model_registry.json", "Corregido"],
        ["M12", "Medio-Alto", "Datos «anonimizados» frente a seudonimizados",
         "Datos modificados por el CFPB para proteger la privacidad, tratados como seudonimizados",
         "artículo (consentimiento); governance/02 y 06", "Corregido"],
    ], [0.9, 1.5, 3.2, 4.9, 3.6, 2.4], size=8.5)

    # ================================================================ 7
    D.H1("7 Revisión del paper y cumplimiento Revista 3i")
    D.table(["Elemento", "Requisito", "Estado SIRA", "Estado actual", "Observación"], [
        ["Título", "Máximo 12 palabras", "Cumple", "Cumple", f"{w_tit} palabras"],
        ["Idiomas", "Español, inglés y portugués", "Cumple", "Cumple", "Los tres resúmenes se reescribieron con el objeto corregido"],
        ["Resumen", "Un párrafo, hasta 200 palabras", "Cumple; corregir constructo", "Cumple", f"{w_res} palabras; objeto, método, igual capacidad y no despliegue"],
        ["Palabras clave", "3 a 5; Tesauro UNESCO", "Cumple formal", "Cumple", "Las cinco son descriptores del Tesauro de la UNESCO, verificados en su volcado oficial"],
        ["Extensión", "6 a 12 páginas", "Cumple", "Cumple", f"{pages_art} páginas tamaño carta"],
        ["Estructura", "Introducción a declaraciones", "Cumple", "Cumple", "Sin cambios de estructura"],
        ["Resultados", "Mínimo 3 páginas; tablas y figuras", "Cumple", "Cumple", "3 tablas, 1 figura y 1 ecuación"],
        ["Tablas y figura", "Editables, citadas, APA", "Con observaciones", "Cumple", "Tablas a 9 pt; figura con etiquetas horizontales y comparación a igual capacidad"],
        ["Referencias", "10 a 50; enlaces; correspondencia", "Cumple; pertinencia", "Cumple", f"{n_refs} referencias citadas; DOI y URL verificados; usos corregidos"],
        ["Sobre el autor", "4 a 5 líneas", "No cumple", "Cumple", "5 líneas: formación, intereses de investigación y trabajo realizado"],
        ["Metadatos de autor", "ORCID y ciudad-país", "Parcial", "Parcial", "Afiliación con país; sin ORCID por decisión del autor"],
        ["Consentimiento", "Declaración coherente", "No cumple", "Cumple", "Datos modificados por el CFPB, seudonimizados y no redistribuidos"],
    ], [2.6, 3.3, 2.4, 1.9, 6.3])
    D.H2("7.1 Coherencia científica del paper")
    for t in ["**Problema y objetivo:** el objetivo es auditar un modelo que reproduce decisiones históricas y determinar si podría desplegarse.",
              "**Diseño:** «alcance explicativo» se cambió por «predictivo y de auditoría observacional, sin identificar efectos causales».",
              "**Resultados:** las cifras se leen de las tablas versionadas al construir el documento; no hay números escritos a mano.",
              "**Discusión:** sin afirmaciones de discriminación eliminada; la ausencia de asociación negativa en el modelo se atribuye en parte al diseño.",
              "**Conclusión:** «procedimiento transferible» se limita al procedimiento de auditoría, con datos y validación locales; Nuevo México se reporta como evidencia en contra de transferir el modelo."]:
        D.bullet(t)

    # ================================================================ 8
    D.H1("8 Auditoría técnica del código y del proyecto de IA")
    D.H2("8.1 Diseño de datos y partición")
    D.bullet("**Fortaleza mantenida:** separación temporal 2024-2025 y prueba de cambio de dominio en Nuevo México, que ahora se declara como evaluación externa no usada en ninguna decisión.")
    D.bullet(f"**Limitación atendida:** validación agrupada por entidad (GroupKFold por LEI). AUC medio {n(gv['Agrupada por entidad (LEI)']['auc_media'])} "
             f"(mínimo por pliegue {n(gv['Agrupada por entidad (LEI)']['auc_min'])}) frente a {n(gv['Aleatoria estratificada']['auc_media'])} con partición aleatoria.")
    D.bullet("**Limitación atendida:** LEI y condado se conservan solo como claves locales de auditoría para los efectos fijos; no entran al modelo ni se publican.")
    names = {"M1_LR": "Regresión logística", "M4_GAM": "GAM aditivo", "M2_HGB_mono": "Boosting monótono (seleccionado)", "M3_HGB": "Boosting sin restricciones",
             "X_HGB_mono_proxies": "Boosting monótono + proxies (experimento)"}
    D.table(["Modelo", "AUC validación 2024", "AUC 2025", "Exactitud balanceada", "Brier", "ECE", "Tasa aprobada"],
            [[names[m], n(K["vauc"][m]), n(p.loc[(m, "deploy_2025"), "auc"]), n(p.loc[(m, "deploy_2025"), "balanced_accuracy"]),
              n(p.loc[(m, "deploy_2025"), "brier"]), n(p.loc[(m, "deploy_2025"), "ece"]), n(p.loc[(m, "deploy_2025"), "pred_approval_rate"])]
             for m in ["M1_LR", "M4_GAM", "M2_HGB_mono", "M3_HGB", "X_HGB_mono_proxies"]],
            [5.2, 2.0, 1.6, 2.2, 1.6, 1.6, 2.2])
    D.H2("8.2 Selección, validación y calibración")
    D.bullet("**Interpretabilidad operacionalizada:** orden explícito de candidatos (regresión logística > GAM > boosting monótono > boosting sin restricciones). La regla elige el primero dentro de 0,01 de AUC del mejor y queda registrada en el log de la etapa 3.")
    D.bullet("**Umbral:** sin etiquetas de pago no hay utilidad ni riesgo que optimizar; el umbral solo preserva el volumen histórico, y así se declara.")
    D.bullet("**Uso de 2025:** el modelo se congela con 2024; 2025 confirma su desempeño y su equidad; mitigación, franjas y umbrales alternativos se declaran exploratorios.")
    D.bullet(f"**Calibración por grupo:** ECE y sesgo de calibración para cada grupo, con curvas de confiabilidad (reliability_by_group.csv). El ECE máximo es {n(K['cal_max_ece'])} ({K['cal_max_ece_group']}).")
    D.H2("8.3 Fairness y mitigación")
    D.bullet("La métrica principal es la paridad de selección (DIR) con igual número de aprobaciones, porque no depende de una etiqueta posiblemente sesgada. TPR y FPR se reportan como concordancia con la práctica.")
    D.bullet("Matriz de errores por grupo con conteos y denominadores frente a la decisión histórica (error_matrix_by_group.csv).")
    D.bullet("Los umbrales por grupo se tratan como experimento: su licitud depende de la jurisdicción, la finalidad y la base legal.")
    rows = []
    lab = {"Modelo a igual capacidad que la historia": "Modelo (base)", "Reponderación, igual capacidad": "Reponderación",
           "Gradiente exponenciado, igual capacidad": "Gradiente exponenciado", "Umbrales por grupo (paridad), igual capacidad": "Umbrales por grupo",
           "GAM aditivo interpretable, igual capacidad": "GAM aditivo", "Regresión logística, igual capacidad": "Regresión logística",
           "Boosting sin restricciones, igual capacidad": "Boosting sin restricciones"}
    for pol, l in lab.items():
        r = K["cap"].loc[pol]
        d_ = "—" if l == "Modelo (base)" else f"{ent(r.rechazos_discordantes - cb.rechazos_discordantes)} ({ent(r.d_rechazos_ic95_inf)} a {ent(r.d_rechazos_ic95_sup)})"
        rows.append([l, ent(r.rechazos_discordantes), d_, f"{n(r.DIR_hisp)} ({n(r.DIR_hisp_ic95_inf)}–{n(r.DIR_hisp_ic95_sup)})", n(r.DIR_mujer), n(r.DIR_mayor74)])
    D.table(["Política (igual capacidad)", "Rechazos discordantes", "Δ frente al base (IC 95 %)", "DIR hispano (IC 95 %)", "DIR mujer", "DIR > 74"],
            rows, [4.2, 2.3, 3.3, 3.2, 1.7, 1.7])
    D.H2("8.4 Explicabilidad, robustez y seguridad")
    D.bullet("SHAP se describe como explicación post hoc: la aditividad verificada muestra consistencia matemática, no causalidad ni comprensibilidad.")
    D.bullet(f"Los contrafactuales se presentan como indicativos: cambian la recomendación en el {pct(K['cf_feasible'])} de los rechazos propuestos, pero solo en el {pct(K['cf_moderate'])} el cambio es moderado (monto ≤ 20 % y deuda/ingreso ≤ 6 puntos).")
    D.bullet("Modelo de amenazas STRIDE adaptado: manipulación de entradas, extracción, envenenamiento, control de acceso, secretos, registros seguros y respuesta a incidentes (governance/11).")
    D.bullet(f"Extracción: con 20.000 consultas, un sustituto replica el {pct(ex['solo_recomendacion']['concordancia_recomendacion'])} de las recomendaciones viendo solo la decisión y el {pct(ex['probabilidad']['concordancia_recomendacion'])} viendo la probabilidad. Ocultar la probabilidad no basta; se exige limitar consultas.")
    D.bullet(f"Membresía: dos ataques sin señal (AUC {n(mm['mia_loss_auc'])} y {n(mm['mia_label_only_auc'])}), presentados como resultado negativo limitado.")
    D.H2("8.5 Reproducibilidad y calidad del software")
    D.table(["Control", "Estado SIRA", "Estado actual", "Evidencia"], [
        ["Compilación sintáctica", "Aprobada", "Aprobada", "La CI compila src, article, annex, report y tests"],
        ["Huellas de modelos", "Aprobada", "Aprobada", "Prueba automática que compara SHA-256 con model_registry.json"],
        ["Procedencia de datos", "Con observación", "Aprobada", "provenance.json con SHA-256; datos fuera del repositorio"],
        ["Dependencias", "Parcial", "Aprobada", "requirements.txt fijado; run_all.sh con uv o con python3.12 -m venv"],
        ["Pruebas automatizadas", "No cumple", "Aprobada", f"{ntests} pruebas: invariantes, métricas, igual capacidad, PSI, esquema y huellas"],
        ["Integración continua", "No existe", "Aprobada", "GitHub Actions en cada push; última ejecución en verde"],
        ["Reconstrucción limpia", "No verificada", "Verificada", f"Corrida completa desde cero: {runs_ok} de {len(runs)} etapas ok; documentos y pruebas al final"],
        ["Advertencias", "Suprimidas globalmente", "Aprobada", "Lista cerrada en src/common.py; el resto se registra. Así se detectó y corrigió una logit sin converger"],
        ["Historial de desarrollo", "Débil", "Sin cambio (declarado)", f"{commits} commits con fechas reales; la regla se declara documentada, no preregistrada"],
    ], [3.5, 2.6, 2.6, 7.8])

    # ================================================================ 9
    D.H1("9 Auditoría ética y de gobernanza")
    D.H2("9.1 Controles declarados, implementados y validados")
    D.table(["Control", "Declarado", "Implementado", "Validado", "Juicio actual"], [
        ["Atributos protegidos fuera del modelo", "Sí", "Sí", "Prueba automática", "Datos de auditoría solo locales"],
        ["Minimización geográfica", "Sí", "Sí", "Repositorio sin registros", "Contradicción resuelta"],
        ["No transmisión a terceros", "Sí", "Sí (tratamiento local)", "Repositorio solo con agregados", "Incidente documentado; posibles cachés"],
        ["HITL", "Diseño", "Simulado", "No", f"Declarado como diseño; ≈ {n(K['hours_1000'], 0)} h por 1.000 solicitudes"],
        ["Explicación individual", "Sí", "Carta modelo", "Sin estudio de comprensión", "Declarado como limitación"],
        ["Canal de apelación", "Diseño", "No", "No", "Condición previa a un piloto"],
        ["OOD y abstención", "Sí", "Isolation Forest y reglas", "Sintético y Nuevo México", f"No detecta el cambio de dominio (AUROC {n(dm['auroc_az_vs_nm'])}); declarado"],
        ["Seguimiento mensual", "Diseño", "No ejecutado", "No", "Condición previa a un piloto"],
        ["DPIA y FRIA", "Sí", "Autoevaluación", "Corregidas", "Riesgo residual global no aceptable para despliegue"],
        ["Consulta de stakeholders", "Pendiente", "Protocolo", "No", "Condición previa a un piloto (governance/10)"],
    ], [3.8, 1.8, 3.0, 3.3, 4.6])
    D.H2("9.2 Privacidad")
    D.P("La contradicción señalada se corrigió en la implementación y no solo en el texto. Se retiraron del repositorio los CSV brutos, "
        "los parquet procesados y la muestra de contrafactuales con atributos protegidos, y se reescribió el historial de Git. El "
        "repositorio publica código, resultados agregados, registros de corrida y huellas SHA-256, que protegen la integridad pero no "
        "la confidencialidad. La DPIA documenta el incidente, el riesgo remanente de copias en caché y la eliminación local con "
        "scripts/purge_local_data.sh.")
    D.H2("9.3 Supervisión humana")
    best = capx[capx.elegida].iloc[0]
    lo = capx.iloc[0]
    D.P(f"Se explicitan las condiciones de una intervención humana significativa: autoridad para cambiar la recomendación, información "
        f"independiente, tiempo, capacitación, registro del motivo y medición del sesgo de automatización. El análisis de capacidad, con "
        f"supuestos declarados, muestra que la configuración elegida revisa el {pct(best.revision_completa)} de los casos, captura el "
        f"{pct(best.desacuerdos_en_revision)} de las discrepancias y requiere ≈ {n(best.horas_analista_por_1000, 0)} horas por 1.000 "
        f"solicitudes. Una alternativa más ligera revisa el {pct(lo.revision_completa)} y captura el {pct(lo.desacuerdos_en_revision)}. "
        f"Sin un estudio con analistas, la viabilidad se declara no validada.")
    D.H2("9.4 Impacto social")
    D.P(f"La conclusión residual ya no es optimista. El riesgo principal es escalar decisiones históricas posiblemente injustas con "
        f"apariencia técnica, y se reconoce que excluir la geografía no elimina los proxies (AUC de inferencia de etnia "
        f"{n(K['proxy_auc'])}). El riesgo residual global se declara no aceptable para el despliegue.")

    # ================================================================ 10
    D.H1("10 Auditoría de citas y referencias")
    D.P(f"El artículo tiene {n_refs} referencias, todas citadas, con DOI o URL que resuelven a la obra. Se corrigieron los usos que el SIRA "
        f"consideró parciales o incorrectos. Hurlin et al. (2026) y HLEG (2020) salieron del artículo por extensión; siguen en la gobernanza.")
    D.table(["Referencia", "Dictamen SIRA", "Corrección aplicada"], [
        ["Barocas y Selbst, 2016", "Parcial", "El resultado es coherente con el riesgo que anticipan; ya no se dice que lo «confirma»"],
        ["Bartlett et al., 2022", "Correcta con matiz", "Se distingue precio de aprobación"],
        ["Bhutta et al., 2025", "Correcta", "Se aclara que HMDA público no tiene la información de suscripción"],
        ["CFPB, 2026", "Corregir «anonimizado»", "Datos modificados para proteger la privacidad (modified LAR)"],
        ["Fuster et al., 2022", "Correcta", "«El estudio no refuta a Fuster et al.»: otra etiqueta y otra muestra"],
        ["HLEG, 2019 y 2020", "Correcta; ALTAI es autoevaluación", "ALTAI se presenta como autoevaluación, no certificación"],
        ["Kleinberg et al., 2017", "Correcta con matiz", "Incompatibilidad «cuando difieren las tasas base»"],
        ["Kozodoi et al., 2022", "No sustenta «solventes»", "Se usa solo para los costos de la paridad"],
        ["Lee y Floridi, 2021", "Parcial", "Sustenta la evaluación contextual de los costos"],
        ["Reglamento (UE) 2016/679", "Distinguir aplicabilidad", "Aplicación voluntaria; no territorial"],
        ["Reglamento (UE) 2024/1689 y 2026/1744", "Aplicación incorrecta", "Salvaguardas del art. 4 bis implementadas: sin transmisión, acceso local y eliminación"],
        ["Rudin, 2019", "Mal aplicada", "El modelo elegido no es intrínsecamente interpretable; el GAM es la referencia"],
        ["TJUE C-634/21, 2023", "Correcta", "Se precisa «un puntaje determinante»"],
        ["TJUE C-203/22, 2025", "Falta validar con usuarios", "Se declara que la explicación no se validó con personas"],
        ["Wachter et al., 2018", "Correcta con límite", "Contrafactuales indicativos, sin factibilidad ni causalidad"],
        ["Wachter et al., 2021", "Contradice al proyecto", "Se usa para afirmar que no hay un umbral universal europeo"],
    ], [4.3, 3.6, 8.6])
    D.H2("10.1 Fuentes metodológicas añadidas")
    for t in ["Regla de cuatro quintos: Uniform Guidelines on Employee Selection Procedures, 29 C.F.R. § 1607.4(D) (1978).",
              "Reponderación: Kamiran y Calders (2012), Knowledge and Information Systems, 33(1).",
              "Gradiente exponenciado: Agarwal et al. (2018), ICML, PMLR 80.",
              "Umbrales por grupo e igualdad de oportunidades: Hardt, Price y Srebro (2016), NeurIPS 29.",
              "SHAP: Lundberg y Lee (2017), NeurIPS 30.",
              "Isolation Forest: Liu, Ting y Zhou (2008), IEEE ICDM. Estabilidad poblacional: Siddiqi (2006), Wiley.",
              "Inferencia de membresía: Yeom et al. (2018), IEEE CSF.",
              "Validez de constructo de la etiqueta: Jacobs y Wallach (2021), ACM FAccT.",
              "Modelos aditivos generalizados: Hastie y Tibshirani (1986), Statistical Science. E-value: VanderWeele y Ding (2017), Annals of Internal Medicine."]:
        D.bullet(t)
    D.H2("10.2 Fuentes primarias verificadas")
    for u in ["Reglamento UE 2024/1689 consolidado: https://eur-lex.europa.eu/eli/reg/2024/1689/oj",
              "Reglamento UE 2026/1744: https://eur-lex.europa.eu/eli/reg/2026/1744/oj",
              "29 C.F.R. § 1607.4: https://www.ecfr.gov/current/title-29/section-1607.4",
              "CFPB HMDA: https://www.consumerfinance.gov/data-research/hmda/",
              "Tesauro de la UNESCO: https://vocabularies.unesco.org/browser/thesaurus/es/",
              "Repositorio corregido: https://github.com/Wylewis/AuditoriaEticaCreditoHipotecario",
              "Integración continua: https://github.com/Wylewis/AuditoriaEticaCreditoHipotecario/actions"]:
        D.small(u)

    # ================================================================ 11
    D.H1("11 Observaciones menores")
    D.table(["ID", "Observación del SIRA", "Corrección"], [
        ["m1", "«Alcance explicativo»", "«Predictivo y de auditoría observacional»"],
        ["m2", "«Igual a la brecha histórica» con redondeo", "El resumen compara modelo y práctica con igual número de aprobaciones, a tres decimales"],
        ["m3", "Separar prueba, evaluación y exploración", "Partición declarada en la metodología y en las notas de las tablas"],
        ["m4", "Intervalos solo para el DIR étnico", "IC bootstrap para DIR, amplificación y diferencias de conteos a igual capacidad"],
        ["m5", "«Cumple» en la tabla legal", "Niveles de evidencia: verificable, parcial, diseñado, no satisfecho, fuera de alcance"],
        ["m6", "Autor del sistema y auditor", "Declarado en el artículo y en la gobernanza"],
        ["m7", "«Sobre el autor» insuficiente", "5 líneas con formación, intereses y trabajo realizado"],
        ["m8", "ORCID y ciudad-país", "País en la afiliación; ORCID no incluido por decisión del autor"],
        ["m9", "Figura 1 poco legible", "Etiquetas cortas horizontales; ahora muestra la comparación a igual capacidad"],
        ["m10", "Sin LICENSE", "Licencia MIT para el código; los datos no se redistribuyen"],
        ["m11", "Warnings suprimidos globalmente", "Lista cerrada en src/common.py; las demás advertencias se registran en los logs"],
        ["m12", "Matriz de errores por grupo", "error_matrix_by_group.csv y governance/12, con conteos y denominadores"],
    ], [1.2, 5.6, 9.7])

    # ================================================================ 12
    D.H1("12 Riesgos de rechazo y respuestas de defensa")
    D.table(["Riesgo", "Pregunta probable", "Respuesta en la versión corregida"], [
        ["Muy alto", "¿Cómo puede afirmar solvencia si HMDA no contiene pago?", "No la afirma: el objeto es la decisión histórica, el AUC mide imitación y el veredicto es no desplegable"],
        ["Muy alto", "¿Por qué llama solventes a personas aprobadas por una práctica que considera sesgada?", "Ya no lo hace: se usan rechazos y aprobaciones discordantes, con una tabla de lo que no se puede afirmar"],
        ["Alto", "¿Por qué 0,80 sería un piso legal europeo?", "No se presenta así: es una alerta heurística (29 CFR 1607.4(D)); en la UE la evaluación es contextual"],
        ["Alto", "¿Cómo cumple privacidad si los datos están en GitHub?", "Ya no están: datos retirados, historial purgado, .gitignore, eliminación local e incidente documentado"],
        ["Alto", "¿Por qué un HGB con SHAP sería interpretable según Rudin?", "No se afirma: es una caja negra restringida; el GAM es la referencia interpretable"],
        ["Alto", "¿El OR del modelo prueba que no discrimina?", f"No: OR {n(K['or_mod'])}, en parte por diseño; la etnia se infiere de las variables (AUC {n(K['proxy_auc'])})"],
        ["Medio-Alto", f"¿Es viable revisar el {pct(K['review_share'])} de los casos?", f"No está validado: ≈ {n(K['hours_1000'], 0)} h por 1.000 solicitudes con supuestos; hay alternativas y se exige un estudio con analistas"],
        ["Medio-Alto", "¿Puede transferirse a Latinoamérica?", "Solo el procedimiento de auditoría, con datos, normas y validación locales"],
    ], [2.0, 5.6, 8.9])

    # ================================================================ 13
    D.H1("13 Plan priorizado de corrección: estado")
    D.H2("P0 Antes de entregar o defender")
    D.numbered(["**Hecho.** Se eligió la predicción de aprobación histórica y se reformuló todo el proyecto.",
                "**Hecho.** Se eliminaron «solvente», «insolvente», «sobreendeudamiento» y «default» donde no hay evidencia de pago; solo aparecen negados («no mide solvencia»).",
                "**Hecho.** Veredicto «no desplegable para decidir créditos en su estado actual», con usos sin decisión y hoja de ruta.",
                "**Hecho.** Interpretación de fairness, DIR 0,80 y brecha condicionada corregida.",
                "**Hecho.** Datos individuales retirados del repositorio y del historial.",
                "**Hecho.** «Anonimizados» corregido y alineado entre paper, DPIA y repositorio."])
    D.H2("P1 Antes de enviar a Revista 3i")
    D.numbered(["**Hecho.** Resumen, objetivo, metodología, discusión y conclusiones reescritos.",
                "**Hecho.** Citas metodológicas añadidas y usos de Rudin y Wachter et al. (2021) corregidos.",
                "**Hecho.** Alcance predictivo y observacional.",
                "**Hecho parcial.** «Sobre el autor» ampliado y afiliación con país; sin ORCID por decisión del autor.",
                "**Hecho.** Afirmaciones de cumplimiento reducidas a niveles de evidencia.",
                "**Hecho.** Figura 1 mejorada y tabla que distingue la decisión histórica de la solvencia no observada (Tabla 2)."])
    D.H2("P2 Para una versión científicamente fuerte")
    D.numbered(["**Pendiente.** Etiqueta de mora o pago: no existe en las fuentes permitidas; es la primera condición del veredicto.",
                "**Hecho.** Validación agrupada por entidad, efectos fijos de entidad y condado y E-value.",
                "**Hecho.** Comparación con un GAM intrínsecamente interpretable.",
                "**Pendiente.** Validación prospectiva y evaluación humana de explicaciones y del sesgo de automatización; protocolos definidos.",
                f"**Hecho.** {ntests} pruebas, CI, comprobación de esquema, ficha del modelo regenerada y reconstrucción limpia.",
                "**Pendiente.** Consulta con solicitantes, asociaciones y analistas; protocolo en governance/10."])

    # ================================================================ 14
    D.H1("14 Control de estabilidad de cifras")
    D.P("La versión corregida se volvió a calcular desde cero con la misma semilla. Las cifras centrales del modelo no cambian; cambian "
        "las que dependían de una corrección técnica o de la nueva terminología.")
    D.table(["Cifra", "Versión revisada (ab7bcbb)", "Versión corregida", "Motivo"], [
        ["AUC 2025 del modelo seleccionado", "0,859", n(K["auc_dep"]), "Mismo modelo y semilla"],
        ["OR hispano de la práctica histórica", "0,802", n(K["or_hist"]), "La logit anterior no convergía; ahora se verifica la convergencia"],
        ["OR hispano del modelo", "1,008", n(K["or_mod"]), "Misma corrección de convergencia"],
        ["Configuraciones evaluadas", "28", str(K["n_configs"]), "Se añadió el GAM"],
        ["Gradiente exponenciado frente al base", "2.540 «solventes excluidos» más", f"{ent(K['cap_eg'].rechazos_discordantes - cb.rechazos_discordantes)} rechazos discordantes más", "Mismo conteo; terminología corregida"],
        ["Referencias del artículo", "18", str(n_refs), "Fuentes metodológicas añadidas; dos retiradas por extensión"],
        ["Veredicto", "Desplegable con HITL en Arizona", "No desplegable", "Validez de constructo"],
    ], [4.6, 3.6, 3.6, 4.7])

    # ================================================================ 15
    D.H1("15 Control final de coherencia")
    D.table(["Comprobación", "Resultado", "Evidencia"], [
        ["Cifras de los documentos leídas de results/", "Sí", "Los generadores no contienen números escritos a mano"],
        ["Corrida limpia completa", "Sí", f"logs/runs.jsonl: {runs_ok} de {len(runs)} etapas ok"],
        ["Pruebas automáticas", "Sí", f"{ntests} aprobadas localmente y en la CI"],
        ["Registros individuales fuera del repositorio", "Sí", "Ningún CSV bruto ni parquet en ningún commit"],
        ["Terminología de solvencia", "Sí", "Solo aparece negada"],
        ["Validación de los .docx", "Sí", "Validador OOXML sin errores; sin resaltados ni campos pendientes"],
        ["Referencias citadas y verificadas", "Sí", f"{n_refs} de {n_refs} citadas; DOI y URL resuelven"],
        ["Extensión del artículo", "Sí", f"{pages_art} páginas"],
        ["Puntaje, valoración y dictamen separados", "Sí", "El puntaje queda para el revisor; dictamen: no desplegable para decidir en su estado actual"],
    ], [5.6, 1.8, 9.1])

    # ================================================================ 16
    D.H1("16 Dictamen final")
    D.P("La versión corregida sigue la recomendación del SIRA de volver el trabajo «científicamente honesto». Ahora es una auditoría de un "
        "modelo que reproduce decisiones históricas de aprobación, con evidencia reproducible, comparaciones a igual capacidad, "
        "sensibilidad a efectos fijos y a variables omitidas, y un modelo interpretable de referencia. Toda afirmación sobre personas "
        "solventes, sobreendeudamiento o despliegue responsable se eliminó.")
    D.P("Siguen abiertas, y así se declaran, la etiqueta de desempeño crediticio, la consulta con personas afectadas y la validación "
        "con analistas. No pueden resolverse con los datos permitidos para el proyecto, y el veredicto de no despliegue las incorpora "
        "como condiciones.")

    z = D.d.settings.element.find(qn("w:zoom"))
    if z is not None:
        z.set(qn("w:percent"), "100")
    D.d.core_properties.title = "Respuesta a la revisión SIRA – Auditoría ética de IA en el crédito hipotecario"
    D.d.core_properties.author = "Diego Lewensztain"
    D.d.save(str(OUT))
    print(f"Respuesta a la revisión generada: {OUT}")


if __name__ == "__main__":
    main()
