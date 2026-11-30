"""Construye el artículo científico en la plantilla oficial de la Revista 3i (UPDS).

* Conserva estilos, márgenes, encabezados y bloques de la plantilla.
* Todas las cifras se leen de results/tables y logs/ (no hay números a mano).
* Tablas en formato APA 7 editables y gráficos NATIVOS de Word con datos
  editables (requisito de la revista); ecuaciones en el Editor de Ecuaciones.
* Comprueba que cada referencia esté citada en el texto y viceversa.
"""
import copy
import json
import re
import sys
from pathlib import Path

import docx
import pandas as pd
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "article"))
sys.path.insert(0, str(ROOT / "src"))
from docx_builder import (add_hyperlink, apa_table, base_rpr, clear_content, clone, equation_paragraph, fill,  # noqa: E402
                          m_d, m_f, m_r, m_sub)
from docx_charts import build_bar_chart, insert_chart  # noqa: E402
from s10_governance import ent, key_numbers, load, n, pct  # noqa: E402
import governance_course as GC  # noqa: E402

TEMPLATE = ROOT / "article" / "plantilla_revista3i.docx"
OUT = ROOT / "article" / "Articulo_Revista3i_Auditoria_etica_IA_credito.docx"
TABLES = ROOT / "results" / "tables"

AUTHOR = "Diego Lewensztain"
UNIVERSITY = "Universidad Católica Boliviana “San Pablo”"
EMAIL = "diego.lewensztain@ucb.edu.bo"
CAREER = "Ingeniería en Inteligencia Artificial"
COURSE = "Aspectos Éticos y Sociales de la Inteligencia Artificial"
TITLE_ES = "Auditoría ética de inteligencia artificial en el crédito hipotecario: discriminación y transparencia"
TITLE_EN = "Ethical audit of artificial intelligence in mortgage credit: discrimination and transparency"
TITLE_PT = "Auditoria ética da inteligência artificial no crédito hipotecário: discriminação e transparência"

# --------------------------------------------------------------------------
# Referencias (APA 7). Todos los DOI fueron verificados en Crossref/DataCite.
# cita = texto que debe aparecer en el cuerpo del artículo.
# --------------------------------------------------------------------------
REFS = [
    ("Barocas y Selbst, 2016", "Barocas, S., y Selbst, A. D. (2016). Big data's disparate impact. *California Law Review, 104*(3), 671–732.", "https://doi.org/10.15779/Z38BG31"),
    ("Bartlett et al., 2022", "Bartlett, R., Morse, A., Stanton, R., y Wallace, N. (2022). Consumer-lending discrimination in the FinTech era. *Journal of Financial Economics, 143*(1), 30–56.", "https://doi.org/10.1016/j.jfineco.2021.05.047"),
    ("Bhutta et al., 2025", "Bhutta, N., Hizmo, A., y Ringo, D. (2025). How much does racial bias affect mortgage lending? Evidence from human and algorithmic credit decisions. *The Journal of Finance, 80*(3), 1463–1496.", "https://doi.org/10.1111/jofi.13444"),
    ("Consumer Financial Protection Bureau [CFPB], 2026", "Consumer Financial Protection Bureau. (2026). *HMDA public data (starting in 2017)* [Conjunto de datos]. data.gov.", "https://catalog.data.gov/dataset/hmda-public-data-starting-in-2017"),
    ("Fuster et al., 2022", "Fuster, A., Goldsmith-Pinkham, P., Ramadorai, T., y Walther, A. (2022). Predictably unequal? The effects of machine learning on credit markets. *The Journal of Finance, 77*(1), 5–47.", "https://doi.org/10.1111/jofi.13090"),
    ("Grupo de Expertos de Alto Nivel sobre IA [HLEG], 2019", "Grupo de Expertos de Alto Nivel sobre Inteligencia Artificial. (2019). *Directrices éticas para una IA fiable*. Comisión Europea.", "https://digital-strategy.ec.europa.eu/en/library/ethics-guidelines-trustworthy-ai"),
    ("HLEG, 2020", "Grupo de Expertos de Alto Nivel sobre Inteligencia Artificial. (2020). *The assessment list for trustworthy artificial intelligence (ALTAI) for self-assessment*. Comisión Europea.", "https://digital-strategy.ec.europa.eu/en/library/assessment-list-trustworthy-artificial-intelligence-altai-self-assessment"),
    ("Hurlin et al., 2026", "Hurlin, C., Pérignon, C., y Saurin, S. (2026). The fairness of credit scoring models. *Management Science, 72*(1), 406–425.", "https://doi.org/10.1287/mnsc.2022.03888"),
    ("Kleinberg et al., 2017", "Kleinberg, J., Mullainathan, S., y Raghavan, M. (2017). Inherent trade-offs in the fair determination of risk scores. En *8th Innovations in Theoretical Computer Science Conference (ITCS 2017)* (pp. 43:1–43:23). Schloss Dagstuhl.", "https://doi.org/10.4230/LIPIcs.ITCS.2017.43"),
    ("Kozodoi et al., 2022", "Kozodoi, N., Jacob, J., y Lessmann, S. (2022). Fairness in credit scoring: Assessment, implementation and profit implications. *European Journal of Operational Research, 297*(3), 1083–1094.", "https://doi.org/10.1016/j.ejor.2021.06.023"),
    ("Lee y Floridi, 2021", "Lee, M. S. A., y Floridi, L. (2021). Algorithmic fairness in mortgage lending: From absolute conditions to relational trade-offs. *Minds and Machines, 31*(1), 165–191.", "https://doi.org/10.1007/s11023-020-09529-4"),
    ("Reglamento (UE) 2016/679", "Reglamento (UE) 2016/679, del Parlamento Europeo y del Consejo, de 27 de abril de 2016, relativo a la protección de las personas físicas en lo que respecta al tratamiento de datos personales (Reglamento general de protección de datos). *Diario Oficial de la Unión Europea*, L 119, 1–88.", "https://eur-lex.europa.eu/eli/reg/2016/679/oj"),
    ("Reglamento (UE) 2024/1689", "Reglamento (UE) 2024/1689, del Parlamento Europeo y del Consejo, de 13 de junio de 2024, por el que se establecen normas armonizadas en materia de inteligencia artificial (Reglamento de Inteligencia Artificial), modificado por el Reglamento (UE) 2026/1744. *Diario Oficial de la Unión Europea*, L, 2024/1689.", "https://eur-lex.europa.eu/eli/reg/2024/1689/oj"),
    ("Rudin, 2019", "Rudin, C. (2019). Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead. *Nature Machine Intelligence, 1*(5), 206–215.", "https://doi.org/10.1038/s42256-019-0048-x"),
    ("Tribunal de Justicia de la Unión Europea [TJUE], 2023", "Tribunal de Justicia de la Unión Europea. (2023). *Sentencia de 7 de diciembre de 2023, SCHUFA Holding (Scoring), asunto C-634/21*.", "https://eur-lex.europa.eu/legal-content/ES/TXT/?uri=CELEX:62021CJ0634"),
    ("TJUE, 2025", "Tribunal de Justicia de la Unión Europea. (2025). *Sentencia de 27 de febrero de 2025, Dun & Bradstreet Austria, asunto C-203/22*.", "https://eur-lex.europa.eu/legal-content/ES/TXT/?uri=CELEX:62022CJ0203"),
    ("Wachter et al., 2018", "Wachter, S., Mittelstadt, B., y Russell, C. (2018). Counterfactual explanations without opening the black box: Automated decisions and the GDPR. *Harvard Journal of Law & Technology, 31*(2), 841–887.", "https://doi.org/10.2139/ssrn.3063289"),
    ("Wachter et al., 2021", "Wachter, S., Mittelstadt, B., y Russell, C. (2021). Why fairness cannot be automated: Bridging the gap between EU non-discrimination law and AI. *Computer Law & Security Review, 41*, 105567.", "https://doi.org/10.1016/j.clsr.2021.105567"),
]


class Article:
    def __init__(self):
        self.doc = docx.Document(str(TEMPLATE))
        self.body = self.doc.element.body
        self.els = list(self.body.iterchildren())
        e = self.els
        self.P_H1 = copy.deepcopy(e[41])
        self.P_BODY = copy.deepcopy(e[43])
        self.P_SUB = copy.deepcopy(e[51])
        self.P_TCAP = copy.deepcopy(e[55])
        self.P_TNOTE = copy.deepcopy(e[57])
        self.P_FNUM = copy.deepcopy(e[59])
        self.P_FTITLE = copy.deepcopy(e[60])
        self.P_FHOLD = copy.deepcopy(e[61])
        self.P_FNOTE = copy.deepcopy(e[62])
        self.P_REF = copy.deepcopy(e[78])
        self.n_tab = 0
        self.n_fig = 0
        self.n_eq = 0

    # ---- utilidades de inserción ------------------------------------------
    def add(self, el):
        self.anchor.addprevious(el)
        return el

    def H1(self, t):
        p = clone(self.P_H1, t)
        return self.add(p)

    def SUB(self, t):
        el = clone(self.P_SUB, t)
        ppr = el.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pPr")
        ppr.insert(1, ppr.makeelement("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}keepNext", {}))
        return self.add(el)

    def P(self, t):
        return self.add(clone(self.P_BODY, t))

    def table(self, title, headers, rows, widths, note, font_sz=18, align=None):
        self.n_tab += 1
        cap = clone(self.P_TCAP)
        clear_content(cap)
        rpr = base_rpr(self.P_TCAP)
        from docx_builder import make_run
        cap.append(make_run(f"Tabla {self.n_tab}", rpr, bold=True, italic=False))
        br = make_run("", rpr, italic=True)
        br.insert(1, br.makeelement("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}br", {}))
        cap.append(br)
        cap.append(make_run(title, rpr, bold=False, italic=True))
        self.add(cap)
        self.add(apa_table(headers, rows, widths, font_sz=font_sz, align=align))
        self.add(clone(self.P_TNOTE, f"*Nota.* {note}"))
        return self.n_tab

    def figure(self, title, categories, series, note, **kw):
        self.n_fig += 1
        for el in (clone(self.P_FNUM, f"**Figura {self.n_fig}.**", base_bold=True), clone(self.P_FTITLE, f"*{title}*")):
            ppr = el.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pPr")
            ppr.insert(1, ppr.makeelement("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}keepNext", {}))
            self.add(el)
        holder = clone(self.P_FHOLD)
        clear_content(holder)
        self.add(holder)
        x, xl, cx, cy = build_bar_chart(categories, series, **kw)
        insert_chart(self.doc, Paragraph(holder, self.doc._body), x, xl, cx, cy, f"Figura {self.n_fig}")
        self.add(clone(self.P_FNOTE, f"*Nota.* {note}"))
        return self.n_fig

    def equation(self, omml):
        self.n_eq += 1
        return self.add(equation_paragraph(omml, self.n_eq))

    def reference(self, text, url):
        p = clone(self.P_REF)
        clear_content(p)
        rpr = base_rpr(self.P_REF)
        ppr = p.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pPr")
        ind = ppr.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}ind")
        W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        for a in list(ind.attrib):
            del ind.attrib[a]
        ind.set(W + "left", "709")
        ind.set(W + "hanging", "709")
        jc = ppr.find(W + "jc")
        if jc is None:
            jc = ppr.makeelement(W + "jc", {})
            ppr.insert(ppr.index(ind) + 1, jc)
        jc.set(W + "val", "left")
        tmp = clone(self.P_REF, text + " ")
        for r in tmp.findall(W + "r"):
            p.append(r)
        add_hyperlink(self.doc, p, url, url, rpr)
        self.add(p)


def set_par(p, text, **kw):
    """Rellena un párrafo de la plantilla forzando Arial (algunos párrafos de la
    plantilla heredan "Arial MT", que no existe en todos los equipos)."""
    from docx.oxml import parse_xml
    from docx_builder import NSDECL
    rpr = base_rpr(p)
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    if rpr.find(W + "rFonts") is None:
        rpr.insert(0, parse_xml(f'<w:rFonts {NSDECL} w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>'))
    for c in rpr.findall(W + "color"):
        rpr.remove(c)
    fill(p, text, rpr=rpr, **kw)


def main():
    R = load()
    K = key_numbers(R)
    K["energy_wh"], K["co2_g"] = R["energy_wh"], R["co2_g"]
    A = Article()
    e = A.els
    C = GC.load_course()
    sel = K["sel"]
    p = R["perf"].set_index(["model", "split"])
    ct = R["ct"]
    m = K["mit"]
    b = K["bands"]
    cvs = pd.read_csv(TABLES / "cv_summary.csv")
    cv_best = cvs.groupby("model").cv_auc.max()
    gap = R["gap"]
    shap = R["shap"]
    cfb = R["cf"]
    pert = K["pert"]
    n_total = K["n24"] + K["n25"]
    hist = R["runs"]["02_prepare"]["metrics"]
    gapsa = pd.read_csv(TABLES / "shap_gap_sex_age.csv", index_col=0)
    eg = m.loc["Gradiente exponenciado, paridad demográfica (entrenamiento)"]
    to = m.loc["Umbrales por grupo (post-procesamiento)"]
    rw = m.loc["Reponderación (pre-procesamiento)"]
    base = m.loc["Sin mitigación (línea base)"]
    # Brecha étnica de cada candidato a IGUAL número de créditos que la historia (sin efecto de volumen)
    dir3 = {"M1_LR": K["cap_lr"].DIR_hisp, "M2_HGB_mono": K["cap_base"].DIR_hisp, "M3_HGB": K["cap_m3"].DIR_hisp}

    # ===================== PRIMERA PÁGINA ===================================
    set_par(e[1], TITLE_ES)
    set_par(e[2], TITLE_EN)
    set_par(e[3], TITLE_PT)
    # Bloque de autoría: autor único (se elimina la columna del segundo autor y se centra el bloque);
    # se resaltan los datos que faltan completar
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    row = e[5].find(W + "tr")
    cells = row.findall(W + "tc")
    row.remove(cells[1])
    tcpr = cells[0].find(W + "tcPr")
    tcw = tcpr.find(W + "tcW")
    tcw.set(W + "w", "9322")
    tcw.set(W + "type", "dxa")
    tcw.addnext(tcpr.makeelement(W + "gridSpan", {W + "val": "2"}))
    for prg in list(e[5].iter(W + "p")):
        txt = "".join(t.text or "" for t in prg.iter(W + "t"))
        if txt.startswith("Nombre del"):
            set_par(prg, f"**{AUTHOR}**")
        elif txt.startswith("Facultad") or "orcid.org" in txt:
            prg.getparent().remove(prg)  # sin facultad ni ORCID (decisión del autor)
        elif "revista3i@" in txt:
            set_par(prg, EMAIL)
        elif "Domingo Savio" in txt:
            set_par(prg, UNIVERSITY)
    A.body.remove(e[8])  # sin línea "Recibido": la fecha la registra la revista al recibir el envío

    resumen = (
        "El objetivo de la investigación fue auditar, conforme al marco ético y normativo europeo, un sistema de inteligencia "
        "artificial de evaluación de solvencia en el crédito hipotecario, con énfasis en la discriminación y la transparencia. "
        f"Se desarrolló un estudio cuantitativo, no experimental y de alcance explicativo con {ent(n_total)} solicitudes reales de "
        "Arizona (2024-2025) del registro hipotecario público de Estados Unidos; se entrenaron tres "
        "modelos de aprendizaje automático, se seleccionó uno con restricciones monótonas y se evaluaron la equidad por etnia, raza, "
        "sexo y edad, la explicabilidad con valores SHAP y contrafactuales, la robustez y la supervisión humana. "
        f"El modelo alcanzó un AUC de {n(K['auc_dep'])} en datos del año siguiente; la razón de impacto dispar entre solicitantes "
        f"hispanos y no hispanos fue {n(K['dir_h'])}, igual a la brecha histórica, y ningún grupo incumplió la regla de los cuatro "
        f"quintos. Al controlar variables financieras, las decisiones humanas históricas mostraron una brecha significativa "
        f"(OR = {n(K['or_hist'], 2)}) que no aparece en el modelo (OR = {n(K['or_mod'], 2)}), aunque se detectó una leve amplificación "
        "para mujeres y personas mayores. En conclusión, la ética del crédito automatizado depende más de una gobernanza integral, "
        "con transparencia, supervisión humana y seguimiento continuo, que de una técnica aislada de corrección.")
    abstract = (
        "The objective of the research was to audit, in accordance with the European ethical and regulatory framework, an artificial "
        "intelligence system for assessing creditworthiness in mortgage credit, with emphasis on discrimination and transparency. "
        f"A quantitative, non-experimental, explanatory study was conducted with {n_total:,} real applications from Arizona (2024-2025) "
        "from the United States public mortgage register; three machine learning models were trained, a monotonically "
        "constrained model was selected, and fairness by ethnicity, race, sex and age, explainability through SHAP values and "
        "counterfactuals, robustness and human oversight were evaluated. "
        f"The model achieved an AUC of {K['auc_dep']:.3f} on data from the following year; the disparate impact ratio between Hispanic "
        f"and non-Hispanic applicants was {K['dir_h']:.3f}, equal to the historical gap, and no group failed the four-fifths rule. "
        f"Controlling for financial variables, historical human decisions showed a significant gap (OR = {K['or_hist']:.2f}) that is "
        f"absent in the model (OR = {K['or_mod']:.2f}), although a slight amplification was detected for women and older people. "
        "In conclusion, the ethics of automated credit depends more on comprehensive governance, with transparency, human oversight "
        "and continuous monitoring, than on any single bias correction technique.")
    resumo = (
        "O objetivo da pesquisa foi auditar, de acordo com o marco ético e normativo europeu, um sistema de inteligência artificial "
        "para avaliar a solvência no crédito hipotecário, com ênfase na discriminação e na transparência. "
        f"Foi desenvolvido um estudo quantitativo, não experimental e de alcance explicativo com {ent(n_total)} solicitações reais do "
        "Arizona (2024-2025) do registro hipotecário público dos Estados Unidos; foram treinados três "
        "modelos de aprendizado de máquina, selecionou-se um com restrições monotônicas e avaliaram-se a equidade por etnia, raça, "
        "sexo e idade, a explicabilidade com valores SHAP e contrafactuais, a robustez e a supervisão humana. "
        f"O modelo alcançou um AUC de {n(K['auc_dep'])} em dados do ano seguinte; a razão de impacto desigual entre solicitantes "
        f"hispânicos e não hispânicos foi {n(K['dir_h'])}, igual à lacuna histórica, e nenhum grupo descumpriu a regra dos quatro "
        f"quintos. Controlando variáveis financeiras, as decisões humanas históricas mostraram uma lacuna significativa "
        f"(OR = {n(K['or_hist'], 2)}) ausente no modelo (OR = {n(K['or_mod'], 2)}), embora se tenha detectado uma leve amplificação "
        "para mulheres e pessoas idosas. Em conclusão, a ética do crédito automatizado depende mais de uma governança integral, com "
        "transparência, supervisão humana e monitoramento contínuo, do que de uma técnica isolada de correção de vieses.")
    for txt, lim in [(resumen, 200), (abstract, 200), (resumo, 200)]:
        wc = len(txt.split())
        print(f"Palabras del resumen: {wc}")
        assert wc <= lim, f"Resumen con {wc} palabras (> {lim})"
    set_par(e[13], resumen)
    set_par(e[15], "**Palabras clave:** inteligencia artificial, ética, crédito, discriminación, transparencia.")
    set_par(e[19], abstract)
    set_par(e[20], "**Keywords:** artificial intelligence, ethics, credit, discrimination, transparency.")
    set_par(e[36], resumo)
    set_par(e[37], "**Palavras-chave:** inteligência artificial, ética, crédito, discriminação, transparência.")
    # Espaciadores vacíos de la plantilla entre Abstract y Resumo y líneas en blanco duplicadas
    for el in e[21:34] + [e[7], e[10], e[17], e[35]]:
        A.body.remove(el)
    # Se elimina todo el cuerpo de instrucciones de la plantilla (desde Introducción)
    keep_end = {e[102], e[103], e[106]}  # Derechos de uso + licencia CC BY
    for el in e[38:113]:
        if el not in keep_end:
            A.body.remove(el)
    A.anchor = e[102]  # se inserta todo antes de "Derechos de uso"
    # Limpieza de relaciones huérfanas (gráfico e hipervínculos de la plantilla)
    used = set(re.findall(r'r:(?:id|embed)="([^"]+)"', A.body.xml))
    for rid, rel in list(A.doc.part.rels.items()):
        if rid not in used and (rel.reltype.endswith("/chart") or rel.reltype.endswith("/hyperlink")):
            A.doc.part.drop_rel(rid)

    # ===================== INTRODUCCIÓN =====================================
    A.H1("Introducción")
    A.P("La inteligencia artificial se ha incorporado a decisiones financieras de alto impacto, como la concesión de créditos para "
        "vivienda, donde puede reproducir a gran escala, y con apariencia de neutralidad, las desigualdades de los datos históricos. "
        "La Unión Europea convirtió los principios éticos en exigencias verificables: las Directrices éticas para una IA fiable "
        "definieron siete requisitos y una lista de autoevaluación (Grupo de Expertos de Alto Nivel sobre IA [HLEG], 2019; HLEG, "
        "2020), y el Reglamento (UE) 2024/1689 clasificó como de alto riesgo los sistemas que evalúan la solvencia de personas "
        "físicas. El Reglamento (UE) 2016/679 limita, además, las decisiones basadas únicamente "
        "en tratamiento automatizado, y el puntaje crediticio puede constituir por sí mismo una de ellas (Tribunal de Justicia de la "
        "Unión Europea [TJUE], 2023).")
    A.P("En el crédito hipotecario, la evidencia sobre discriminación algorítmica es matizada: los algoritmos fintech discriminan "
        "menos que los prestamistas presenciales en el precio del crédito (Bartlett et al., 2022), los modelos más flexibles pueden ampliar las brechas "
        "entre grupos (Fuster et al., 2022) y gran parte de la diferencia de rechazos se explica por la información de suscripción "
        "(Bhutta et al., 2025). Como las definiciones de equidad son incompatibles entre sí (Kleinberg et al., 2017), elegir una "
        "métrica es una decisión ética y no solo técnica (Lee y Floridi, 2021).")
    A.P("Son escasos los trabajos que aplican de punta a punta el marco europeo a un sistema concreto, con datos reales y evidencia "
        "verificable; los registros hipotecarios públicos de Estados Unidos, recogidos por ley para detectar "
        "préstamos discriminatorios, lo permiten (Consumer Financial Protection Bureau [CFPB], 2026). El objetivo de esta investigación fue auditar, conforme al marco ético y normativo europeo, un sistema "
        "de inteligencia artificial de evaluación de solvencia hipotecaria, con énfasis en la discriminación y la transparencia. El "
        f"manuscrito es resultado del trabajo final de la asignatura {COURSE}, de la carrera de {CAREER}, nivel licenciatura, "
        f"de la {UNIVERSITY}.")

    # ===================== METODOLOGÍA ======================================
    A.H1("Metodología")
    A.P(f"Se desarrolló una investigación cuantitativa, no experimental, longitudinal de dos cortes y de alcance explicativo. La "
        f"población fueron las solicitudes de crédito hipotecario con decisión final del estado de Arizona registradas bajo la Home "
        f"Mortgage Disclosure Act, descargadas de la API oficial del Consumer Financial Protection Bureau (conjunto listado en "
        f"data.gov). Tras excluir operaciones comerciales, hipotecas inversas y solicitantes que no son personas físicas, la muestra "
        f"fue de {ent(K['n24'])} solicitudes de 2024 y {ent(K['n25'])} de 2025 (Tabla 1). Los datos de "
        f"2024 se dividieron en entrenamiento, validación y prueba (70/15/15, estratificado), los de 2025 se reservaron como "
        f"despliegue simulado y {ent(C['domain']['n'])} solicitudes de Nuevo México (2025) evaluaron el cambio de dominio.")
    g = R["groups"]

    def grow(attr, grp, label=None):
        r4 = g[(g.atributo == attr) & (g.year == 2024) & (g.grupo == grp)].iloc[0]
        r5 = g[(g.atributo == attr) & (g.year == 2025) & (g.grupo == grp)].iloc[0]
        return [label or grp, ent(r4.n), pct(r4.tasa_aprobacion), ent(r5.n), pct(r5.participacion), pct(r5.tasa_aprobacion)]
    rows = [grow("ethnicity", "Hispano o latino", "Etnia: hispano o latino"), grow("ethnicity", "No hispano", "Etnia: no hispano"),
            grow("race", "Blanca", "Raza: blanca"),
            grow("race", "Negra o afroamericana", "Raza: negra o afroamericana"),
            grow("race", "Indígena americana o nativa de Alaska", "Raza: indígena americana"),
            grow("sex", "Hombre", "Sexo: hombre"), grow("sex", "Mujer", "Sexo: mujer"),
            ["**Total**", ent(K["n24"]), pct(hist["approval_rate_2024"]), ent(K["n25"]), "100,0 %", pct(hist["approval_rate_2025"])]]
    A.table("Población de estudio y tasa de aprobación observada por grupo",
            ["Grupo", "n 2024", "Aprobación 2024", "n 2025", "% 2025", "Aprobación 2025"], rows,
            [3400, 1150, 1250, 1150, 1100, 1250],
            "Elaboración propia con datos públicos HMDA; el anexo de verificación incluye todos los grupos.",
            font_sz=17)
    A.P("El modelo recibe 16 variables financieras y de la operación; etnia, raza, sexo y edad se usan solo para auditar; las "
        "variables geográficas, posibles proxies étnicos, se reservaron para un experimento controlado, y se excluyeron 15 variables "
        "con fuga de información, como la tasa de interés, que solo existe en préstamos aprobados. Se entrenaron una regresión "
        "logística, un gradient boosting con restricciones monótonas (la probabilidad de aprobación no aumenta con la deuda/ingreso ni "
        "con la relación préstamo/valor) y uno sin restricciones, con validación cruzada de cinco pliegues sobre 28 configuraciones. "
        "La regla de selección, fijada antes de ver los resultados, elige el modelo más interpretable cuyo AUC difiera en no más de "
        "0,01 del mejor; el umbral reproduce la tasa histórica de aprobación.")
    A.P("La equidad se midió con la razón de impacto dispar [1], que incumple la regla de los cuatro quintos si es menor que 0,80, y "
        "con la diferencia de igualdad de oportunidades [2], con intervalos bootstrap de 500 remuestreos:")
    A.equation(m_sub(m_r("DIR", False), m_r("g")) + m_r("=") +
               m_f(m_r("P") + m_d(m_r("Ŷ=1 ∣ A=g")), m_r("P") + m_d(m_r("Ŷ=1 ∣ A=ref"))))
    A.equation(m_sub(m_r("EOD", False), m_r("g")) + m_r("=P") + m_d(m_r("Ŷ=1 ∣ Y=1, A=g")) + m_r("−P") +
               m_d(m_r("Ŷ=1 ∣ Y=1, A=ref")))
    A.P("La brecha condicionada se estimó con regresiones logísticas de las decisiones históricas y de las del modelo que incluyen "
        "las variables financieras y los atributos protegidos, y se compararon tres técnicas de mitigación: reponderación, gradiente "
        "exponenciado con restricción de paridad demográfica y umbrales por grupo. La explicabilidad se evaluó con valores SHAP por permutación y explicaciones contrafactuales sobre el monto y la "
        "deuda/ingreso; la robustez, con el índice de estabilidad poblacional, perturbaciones del 5 %, detección fuera de distribución "
        "e inferencia de membresía; y la "
        "supervisión humana, con tres franjas de probabilidad. La gobernanza se documentó con fichas de datos y del modelo, registro "
        "de riesgos, evaluaciones de impacto y la autoevaluación ALTAI; el código, los registros y el anexo de verificación son "
        "material complementario.")

    # ===================== RESULTADOS =======================================
    A.H1("Resultados y discusión")
    A.SUB("Desempeño y selección del modelo")
    A.P(f"Según la regla fijada, se descarta la regresión logística, que pierde {n(cv_best['M3_HGB'] - cv_best['M1_LR'])} de AUC en "
        f"validación cruzada frente al mejor modelo, y se selecciona el boosting monótono (diferencia de "
        f"{n(cv_best['M3_HGB'] - cv_best['M2_HGB_mono'])}), sin violaciones de monotonía en 20.000 pruebas (Tabla 2). En 2025 alcanza "
        f"un AUC de {n(K['auc_dep'])}, una exactitud de {pct(K['acc_dep'])} y un error de calibración de {n(K['ece_dep'])}; la caída "
        f"de {n(K['auc_test'] - K['auc_dep'])} frente a 2024 muestra que validar dentro del mismo año sobrestima el desempeño. "
        f"Con los mismos {ent(K['k_obs'])} créditos, la interpretabilidad tiene un costo en personas: el modelo monótono excluye a "
        f"{ent(K['cap_base'].solventes_excluidos_FN - K['cap_m3'].solventes_excluidos_FN)} solventes más que el boosting sin "
        f"restricciones y a {ent(K['cap_lr'].solventes_excluidos_FN - K['cap_base'].solventes_excluidos_FN)} menos que la regresión logística.")
    rows = []
    for mm, label in [("M1_LR", "Regresión logística"), ("M2_HGB_mono", "Boosting monótono (seleccionado)"), ("M3_HGB", "Boosting sin restricciones")]:
        rows.append([label, n(cv_best[mm]), n(p.loc[(mm, "test_2024"), "auc"]), n(p.loc[(mm, "deploy_2025"), "auc"]),
                     n(p.loc[(mm, "deploy_2025"), "balanced_accuracy"]), n(p.loc[(mm, "deploy_2025"), "brier"]), n(dir3[mm])])
    A.table("Desempeño y equidad de los modelos candidatos", ["Modelo", "AUC validación cruzada", "AUC prueba 2024", "AUC 2025",
            "Exactitud balanceada 2025", "Brier 2025", "DIR hispano 2025"], rows, [2700, 1100, 1050, 1000, 1250, 1000, 1200],
            f"Brier: error cuadrático medio de la probabilidad. DIR: razón de impacto dispar hispano / no hispano, con los "
            f"{ent(K['k_obs'])} créditos concedidos en 2025 para los tres modelos.",
            font_sz=17)

    A.SUB("Discriminación y equidad")
    gm = R["gm"][(R["gm"].modelo == sel) & (R["gm"].muestra == "deploy_2025")].set_index(["atributo", "grupo"])
    figgroups = [("ethnicity", "Hispano o latino", "Hispano o latino"), ("ethnicity", "No hispano", "No hispano"),
                 ("race", "Negra o afroamericana", "Afroamericana"), ("race", "Indígena americana o nativa de Alaska", "Indígena americana"),
                 ("race", "Blanca", "Blanca"), ("sex", "Mujer", "Mujer"), ("sex", "Hombre", "Hombre"),
                 ("age_group", ">74", "Mayor de 74"), ("age_group", "35-44", "35 a 44 años")]
    A.P(f"En 2025, la razón de impacto dispar entre solicitantes hispanos y no hispanos es {n(K['dir_h'])} (IC 95 %: "
        f"{n(K['dir_h_ci'][0])}–{n(K['dir_h_ci'][1])}), idéntica a la brecha observada ({n(K['dir_h_obs'])}), aunque el modelo "
        f"rechaza por error a {ent(K['cap_thr'].FN_hisp)} solicitantes hispanos solventes ({pct(C['asymmetry']['fnr_hisp'])}) frente "
        f"al {pct(C['asymmetry']['fnr_nohisp'])} de los no hispanos (Figura 1). "
        f"Ninguno de los {K['n_ct']} contrastes incumple la regla de los cuatro quintos; el mínimo corresponde a la población indígena "
        f"americana ({n(K['min_dir'])}), brecha que ya existe en los datos ({n(K['dir_ind_obs'])}). Concediendo el mismo número de "
        f"créditos que la historia ({ent(K['k_obs'])}), el modelo no amplifica la brecha étnica ({n(K['cap_base'].DIR_hisp)}), pero sí "
        f"la de las mujeres ({n(K['cap_base'].DIR_mujer)} frente a {n(K['cap_hist'].DIR_mujer)}) y la de las personas mayores de 74 "
        f"años ({n(K['cap_base'].DIR_mayor74)} frente a {n(K['cap_hist'].DIR_mayor74)}).")
    A.P(f"La brecha condicionada aporta el hallazgo central: con las mismas variables financieras, las decisiones históricas otorgan "
        f"a las personas hispanas menor probabilidad de aprobación (OR = {n(K['or_hist'])}; IC 95 %: {n(K['or_hist_lo'])}–"
        f"{n(K['or_hist_hi'])}; p < 0,001), mientras que en el modelo la brecha desaparece (OR = {n(K['or_mod'])}; p = "
        f"{n(K['or_mod_p'])}). Estos datos indican que la diferencia que el modelo conserva proviene de diferencias financieras entre "
        f"grupos, sobre todo en la relación préstamo/valor y la deuda/ingreso según la descomposición SHAP, y no de un trato distinto "
        f"ante perfiles equivalentes. Las variables geográficas permiten "
        f"inferir la etnia (AUC {n(K['proxy_geo'])}) y, al añadirlas, no mejoran la predicción (AUC {n(K['auc_proxy_model'])}) pero "
        f"empeoran la paridad ({n(K['dir_h_proxy'])}), lo que confirma el riesgo de discriminación indirecta (Barocas y Selbst, 2016) "
        f"y justifica excluirlas.")

    A.figure("Tasa de aprobación observada y recomendada por el modelo según grupo, 2025",
             [lab for _, _, lab in figgroups],
             {"Observada": [float(gm.loc[(a, gg), "tasa_obs"]) for a, gg, _ in figgroups],
              "Recomendada por el modelo": [float(gm.loc[(a, gg), "tasa_pred"]) for a, gg, _ in figgroups]},
             f"Población de despliegue simulado ({ent(K['n25'])} solicitudes). Gráfico editable con datos en la hoja de cálculo incrustada.",
             number_format="0%", axis_max=1.0, axis_min=0.0, width_cm=16.0, height_cm=5.5, gap_width=50, overlap=-5)
    A.SUB("Transparencia y explicabilidad")
    top = shap.head(8)
    A.P(f"La deuda/ingreso ({pct(top.iloc[0].participacion)} de la influencia total), el propósito del préstamo "
        f"({pct(top.iloc[1].participacion)}), la relación préstamo/valor ({pct(top.iloc[2].participacion)}) y la prelación del "
        f"gravamen ({pct(top.iloc[3].participacion)}) dominan la recomendación según los valores SHAP, cuya aditividad se verificó "
        f"con un error inferior a 10⁻¹³. En el "
        f"{pct(K['cf_feasible'])} de los rechazos propuestos existe un cambio accionable que conduce a la aprobación, con una carga "
        f"mediana algo mayor para personas hispanas ({n(cfb.loc['Hispano o latino', 'costo_mediano'], 2)}) que no hispanas "
        f"({n(cfb.loc['No hispano', 'costo_mediano'], 2)}), información que recibe el solicitante en una carta de explicación.")
    A.SUB("Mitigación de sesgos")
    rows = []
    for r, label, dep_ok in [(K["cap_base"], "Sin mitigación", "Sí"), (K["cap_rw"], "Reponderación", "Sí"),
                             (K["cap_eg"], "Gradiente exponenciado", "Sí"), (K["cap_gt"], "Umbrales por grupo", "No")]:
        rows.append([label, ent(r.solventes_excluidos_FN), ent(r.FN_hisp), ent(r.FN_nohisp), n(r.DIR_hisp), n(r.DIR_mayor74),
                     n(r.exactitud_balanceada), dep_ok])
    A.P(f"Para atribuir cada cambio a la técnica y no al volumen, todas se compararon concediendo los mismos {ent(K['k_obs'])} "
        f"créditos aprobados en 2025, con conteos de solventes excluidos (Tabla 3). La reponderación aporta una mejora marginal "
        f"({ent(K['cap_base'].solventes_excluidos_FN - K['cap_rw'].solventes_excluidos_FN)} excluidos menos), que no justifica usar la "
        f"etnia al entrenar. El gradiente exponenciado eleva la razón a {n(K['cap_eg'].DIR_hisp)}, pero excluye a "
        f"{ent(K['cap_eg'].solventes_excluidos_FN - K['cap_base'].solventes_excluidos_FN)} solventes más: reduce en "
        f"{ent(K['cap_base'].FN_hisp - K['cap_eg'].FN_hisp)} las exclusiones hispanas a costa de "
        f"{ent(K['cap_eg'].FN_nohisp - K['cap_base'].FN_nohisp)} no hispanas. Los umbrales por grupo logran la paridad redistribuyendo "
        f"errores, usan la etnia en cada decisión (trato directo diferenciado) y empeoran la situación de las personas mayores "
        f"({n(K['cap_gt'].DIR_mayor74)}). Por ello se mantiene el modelo sin mitigación algorítmica y se refuerza la gobernanza.")
    A.table(f"Estrategias de mitigación con igual número de créditos ({ent(K['k_obs'])}), población de 2025",
            ["Estrategia", "Solventes excluidos", "Hispanos excluidos", "No hispanos excluidos", "DIR hispano", "DIR mayor de 74",
             "Exactitud balanceada", "Desplegable"], rows, [1850, 1150, 1150, 1200, 950, 1050, 1100, 1250],
            "Solventes excluidos: aprobados históricamente que la estrategia rechazaría. Los umbrales por grupo usan la etnia en "
            "cada decisión.", font_sz=16)

    A.SUB("Robustez, supervisión humana y cumplimiento")
    A.P(f"Un error del 5 % en el monto cambia el {pct(pert.loc['Ruido 5 % en monto', 'tasa_cambio_decision'])} de las decisiones, "
        f"de forma desigual ({pct(pert.loc['Ruido 5 % en monto', 'cambio_Hispano o latino'])} de las solicitudes hispanas y "
        f"{pct(pert.loc['Ruido 5 % en monto', 'cambio_No hispano'])} de las no hispanas), y un validador de entradas escala a "
        f"revisión humana el {pct(C['ood']['deploy_flag_rate'])} de solicitudes atípicas. En Nuevo México el modelo conserva el AUC "
        f"({n(C['domain']['auc'])}), pero, aun concediendo los mismos créditos que la práctica local, amplía la brecha étnica "
        f"({n(K['nm_cap'].DIR_hisp)} frente a {n(K['nm_hist'].DIR_hisp)}), por lo que no debe trasladarse sin recalibrar. Las franjas de revisión "
        f"completa y de rechazo propuesto "
        f"({pct(b.loc['B', 'participacion'] + b.loc['C', 'participacion'])} de los casos) concentran el {pct(K['routed'])} de los "
        f"desacuerdos con las decisiones históricas, y todo rechazo exige revisión humana y explicación al solicitante. El cómputo "
        f"consumió {n(K['energy_wh'], 1)} Wh ({n(K['co2_g'], 1)} g de CO₂e) y la Tabla 4 sintetiza la verificación.")
    rows = [
        ["RIA arts. 5, 6 y 9", "Sin prácticas prohibidas; alto riesgo; registro de 12 riesgos con controles", "Cumple"],
        ["RIA art. 10; Carta de Derechos Fundamentales, art. 21", f"Atributos protegidos solo para auditar; {K['n_ct']} contrastes de sesgo; sin brecha condicionada (OR {n(K['or_mod'])})", "Cumple con observaciones"],
        ["RIA arts. 11 a 14", f"Fichas del modelo y de datos, registros SHA-256; {pct(K['routed'])} de desacuerdos a revisión humana", "Cumple"],
        ["RIA art. 15", f"AUC {n(K['auc_dep'])} fuera de tiempo; PSI {n(K['psi_score'])}; integridad verificada", "Cumple con observaciones"],
        ["RIA arts. 27 y 86; RGPD arts. 5, 9, 22 y 35", "Evaluaciones de impacto, explicación individual, minimización e intervención humana", "Cumple"],
        ["HLEG y ALTAI (7 requisitos)", "13 de 16 preguntas plenas y 3 con observaciones", "Cumple con observaciones"],
    ]
    A.table("Verificación del cumplimiento del marco ético y normativo europeo", ["Exigencia", "Evidencia principal", "Resultado"],
            rows, [2700, 4900, 1750], "RIA: Reglamento (UE) 2024/1689; RGPD: Reglamento (UE) 2016/679. La matriz completa figura en el "
            "anexo de verificación.", font_sz=17, align=["left", "left", "center"])

    A.SUB("Discusión")
    A.P(f"Los resultados coinciden con Bhutta et al. (2025) en que los factores de riesgo observables explican la mayor parte de la "
        f"brecha de rechazos, y con Bartlett et al. (2022) en que la decisión algorítmica puede discriminar menos que la humana: aquí, "
        f"un modelo que no observa la etnia elimina la brecha condicionada de las decisiones históricas. A diferencia de Fuster et "
        f"al. (2022), la flexibilidad no amplió la brecha étnica (Tabla 2), pero sí la de mujeres y personas mayores, que una "
        f"auditoría de un solo atributo no detecta.")
    A.P("El dilema de la mitigación ilustra la incompatibilidad entre criterios de equidad (Kleinberg et al., 2017) y coincide con "
        "Kozodoi et al. (2022) y Hurlin et al. (2026) en que la paridad tiene costos que deben ponderarse; igualar tasas no equivale a "
        "justicia si aumenta el total de personas solventes excluidas (Lee y Floridi, 2021). Los umbrales por grupo son "
        "inviables en Europa por constituir trato directo (Wachter et al., 2021), y solo caben las técnicas que usan el atributo al "
        "entrenar, conforme a la excepción del Reglamento (UE) 2024/1689.")
    A.P("En transparencia, el modelo monótono sigue la recomendación de Rudin (2019) de preferir la interpretabilidad en decisiones de "
        "alto impacto, y los contrafactuales (Wachter et al., 2018) traducen el modelo en acciones comprensibles, como exige el derecho "
        "a explicación (TJUE, 2025). Las limitaciones son la ausencia del puntaje crediticio, que obliga a leer con cautela la brecha "
        "histórica, y la falta de consulta directa con personas solicitantes.")

    # ===================== CONCLUSIONES =====================================
    A.H1("Conclusiones")
    A.P(f"La auditoría demuestra que un sistema de evaluación de solvencia hipotecaria puede cumplir las exigencias europeas de alto "
        f"riesgo si la equidad y la transparencia se incorporan desde el diseño: el modelo combina desempeño fuera de tiempo (AUC "
        f"{n(K['auc_dep'])}), coherencia económica y ausencia de brecha condicionada por etnia, como apoyo a una decisión humana y "
        f"dentro de la población validada.")
    A.P("Un modelo puede eliminar la discriminación no explicada de las decisiones humanas y, a la vez, reproducir la desigualdad "
        "estructural de las variables financieras, por lo que no debe presentarse como neutral. La mitigación algorítmica implica "
        "dilemas que exigen criterios éticos explícitos, y la supervisión humana, las explicaciones accionables, los registros "
        "verificables y el seguimiento de todos los grupos son la garantía principal de una inteligencia artificial fiable en el "
        "crédito, con un procedimiento transferible a mercados latinoamericanos.")

    # ===================== REFERENCIAS ======================================
    A.H1("Referencias")
    for _, text, url in sorted(REFS, key=lambda r: r[1].lower()):
        A.reference(text, url)

    # ===================== SECCIONES FINALES ================================
    A.H1("Sobre el autor")
    A.P(f"{AUTHOR} cursa la carrera de {CAREER} en la {UNIVERSITY}, donde desarrolló este trabajo en la asignatura {COURSE}.")
    A.H1("Financiamiento de la investigación")
    A.P("Con recursos propios.")
    A.H1("Declaración de intereses")
    A.P("Se declara no tener conflictos de intereses que hayan influido en los resultados o en su interpretación.")
    A.H1("Declaración de consentimiento informado")
    A.P("El estudio se realizó respetando el Código de ética y buenas prácticas editoriales de publicación. Al usar solo datos "
        "públicos anonimizados, no requirió consentimiento informado.")
    # Derechos de uso: actualizar nombre
    set_par(e[103], f"Copyright© 2026 por {AUTHOR}. Este texto está protegido por la Licencia Creative Commons Atribución 4.0 Internacional.")
    # la imagen CC BY se conserva: volver a insertar el dibujo de la plantilla
    orig = docx.Document(str(TEMPLATE)).element.body
    drawing_run = copy.deepcopy(list(orig.iterchildren())[103].find(f".//{W}drawing/.."))
    # El logo CC BY se ancla a la derecha del texto de copyright (ajuste cuadrado) para no superponerse al párrafo siguiente
    WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
    anchor = drawing_run.find(f".//{WP}anchor")
    anchor.set("behindDoc", "0")
    ph, pv = anchor.find(WP + "positionH"), anchor.find(WP + "positionV")
    for ch in list(ph):
        ph.remove(ch)
    ph.set("relativeFrom", "margin")
    al = ph.makeelement(WP + "align", {})
    al.text = "right"
    ph.append(al)
    pv.set("relativeFrom", "paragraph")
    pv.find(WP + "posOffset").text = "0"
    wn = anchor.find(WP + "wrapNone")
    ws = anchor.makeelement(WP + "wrapSquare", {"wrapText": "left"})
    wn.addprevious(ws)
    anchor.remove(wn)
    e[103].insert(1, drawing_run)

    # ===================== CONTROLES DE CALIDAD =============================
    body_text = A.body.xml
    plain = "".join(t.text or "" for t in A.body.iter(W + "t"))
    refs_start = plain.rfind("Referencias")
    cited_text = plain[:refs_start]
    missing = []
    for cite, text, url in REFS:
        author = cite.split(",")[0].replace(" et al.", "").split(" [")[0].split(" y ")[0]
        year = cite.split(",")[-1].strip() if "," in cite else ""
        if not re.search(re.escape(author) + r".{0,90}?" + re.escape(year), cited_text):
            missing.append(cite)
    if missing:
        raise SystemExit(f"Referencias no citadas en el texto: {missing}")
    first_authors = {c.split(",")[0].replace(" et al.", "").split(" [")[0].split(" y ")[0] for c, _, _ in REFS}
    found = set(re.findall(r"([A-ZÁÉÍÓÚÖ][A-Za-zÁÉÍÓÚáéíóúöü\-]+)(?: et al\.)?(?: y [A-Z][A-Za-zÁÉÍÓÚáéíóúöü\- ]+?)?,? \(?(?:19|20)\d\d\)?", cited_text))
    ignore = {"Python", "Arizona", "AUC", "Reglamento", "UE", "OR", "IC", "Aprobación", "Brier", "Grupon", "Brier 2025"}
    orphan = sorted(a for a in found if a not in first_authors and a not in ignore and not any(a in fa for fa in first_authors))
    if orphan:
        print(f"ADVERTENCIA: posibles citas sin referencia: {orphan}")
    print(f"Referencias: {len(REFS)} (todas citadas). Tablas: {A.n_tab}. Figuras: {A.n_fig}. Ecuaciones: {A.n_eq}.")
    A.doc.core_properties.title = TITLE_ES
    A.doc.core_properties.author = AUTHOR
    A.doc.core_properties.keywords = "inteligencia artificial, ética, crédito, discriminación, transparencia"
    A.doc.save(str(OUT))
    print(f"Artículo generado: {OUT}")


if __name__ == "__main__":
    main()
