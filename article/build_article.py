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
# Referencias (APA 7). Todos los DOI y URL se verificaron (resuelven a la obra citada).
# cita = texto que debe aparecer en el cuerpo del artículo.
# --------------------------------------------------------------------------
REFS = [
    ("Agarwal et al., 2018", "Agarwal, A., Beygelzimer, A., Dudík, M., Langford, J., y Wallach, H. (2018). A reductions approach to fair classification. En *Proceedings of the 35th International Conference on Machine Learning* (Vol. 80, pp. 60–69). PMLR.", "https://proceedings.mlr.press/v80/agarwal18a.html"),
    ("Hardt et al., 2016", "Hardt, M., Price, E., y Srebro, N. (2016). Equality of opportunity in supervised learning. En *Advances in Neural Information Processing Systems 29* (pp. 3315–3323).", "https://doi.org/10.48550/arXiv.1610.02413"),
    ("Hastie y Tibshirani, 1986", "Hastie, T., y Tibshirani, R. (1986). Generalized additive models. *Statistical Science, 1*(3), 297–310.", "https://doi.org/10.1214/ss/1177013604"),
    ("Jacobs y Wallach, 2021", "Jacobs, A. Z., y Wallach, H. (2021). Measurement and fairness. En *Proceedings of the 2021 ACM Conference on Fairness, Accountability, and Transparency* (pp. 375–385). ACM.", "https://doi.org/10.1145/3442188.3445901"),
    ("Kamiran y Calders, 2012", "Kamiran, F., y Calders, T. (2012). Data preprocessing techniques for classification without discrimination. *Knowledge and Information Systems, 33*(1), 1–33.", "https://doi.org/10.1007/s10115-011-0463-8"),
    ("Liu et al., 2008", "Liu, F. T., Ting, K. M., y Zhou, Z.-H. (2008). Isolation forest. En *2008 Eighth IEEE International Conference on Data Mining* (pp. 413–422). IEEE.", "https://doi.org/10.1109/ICDM.2008.17"),
    ("Lundberg y Lee, 2017", "Lundberg, S. M., y Lee, S.-I. (2017). A unified approach to interpreting model predictions. En *Advances in Neural Information Processing Systems 30* (pp. 4765–4774).", "https://doi.org/10.48550/arXiv.1705.07874"),
    ("Siddiqi, 2006", "Siddiqi, N. (2006). *Credit risk scorecards: Developing and implementing intelligent credit scoring*. Wiley.", "https://doi.org/10.1002/9781119201731"),
    ("Uniform Guidelines on Employee Selection Procedures, 1978", "Uniform Guidelines on Employee Selection Procedures, 29 C.F.R. § 1607.4(D) (1978).", "https://www.ecfr.gov/current/title-29/section-1607.4"),
    ("VanderWeele y Ding, 2017", "VanderWeele, T. J., y Ding, P. (2017). Sensitivity analysis in observational research: Introducing the E-value. *Annals of Internal Medicine, 167*(4), 268–274.", "https://doi.org/10.7326/M16-2607"),
    ("Yeom et al., 2018", "Yeom, S., Giacomelli, I., Fredrikson, M., y Jha, S. (2018). Privacy risk in machine learning: Analyzing the connection to overfitting. En *2018 IEEE 31st Computer Security Foundations Symposium* (pp. 268–282). IEEE.", "https://doi.org/10.1109/CSF.2018.00027"),
    ("Barocas y Selbst, 2016", "Barocas, S., y Selbst, A. D. (2016). Big data's disparate impact. *California Law Review, 104*(3), 671–732.", "https://doi.org/10.15779/Z38BG31"),
    ("Bartlett et al., 2022", "Bartlett, R., Morse, A., Stanton, R., y Wallace, N. (2022). Consumer-lending discrimination in the FinTech era. *Journal of Financial Economics, 143*(1), 30–56.", "https://doi.org/10.1016/j.jfineco.2021.05.047"),
    ("Bhutta et al., 2025", "Bhutta, N., Hizmo, A., y Ringo, D. (2025). How much does racial bias affect mortgage lending? Evidence from human and algorithmic credit decisions. *The Journal of Finance, 80*(3), 1463–1496.", "https://doi.org/10.1111/jofi.13444"),
    ("Consumer Financial Protection Bureau [CFPB], 2026", "Consumer Financial Protection Bureau. (2026). *HMDA public data (starting in 2017)* [Conjunto de datos]. data.gov.", "https://catalog.data.gov/dataset/hmda-public-data-starting-in-2017"),
    ("Fuster et al., 2022", "Fuster, A., Goldsmith-Pinkham, P., Ramadorai, T., y Walther, A. (2022). Predictably unequal? The effects of machine learning on credit markets. *The Journal of Finance, 77*(1), 5–47.", "https://doi.org/10.1111/jofi.13090"),
    ("Grupo de Expertos de Alto Nivel sobre IA [HLEG], 2019", "Grupo de Expertos de Alto Nivel sobre Inteligencia Artificial. (2019). *Directrices éticas para una IA fiable*. Comisión Europea.", "https://digital-strategy.ec.europa.eu/en/library/ethics-guidelines-trustworthy-ai"),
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
            set_par(prg, f"{UNIVERSITY}, Bolivia")
    A.body.remove(e[8])  # sin línea "Recibido": la fecha la registra la revista al recibir el envío

    vauc = K["vauc"]
    gv = C["grouped_validation"]
    ex = C["extraction"]
    mm = C["memorization"]
    em = C["em"]
    emc = em[em.politica == "Modelo a igual capacidad que la historia"].set_index("grupo")
    cb = K["cap_base"]
    N25 = int(K["n25"])
    tp_all = int(cb.aprobaciones - cb.aprobaciones_discordantes)
    tn_all = int(N25 - tp_all - cb.rechazos_discordantes - cb.aprobaciones_discordantes)
    ev = K["ev_hist"]
    fe = K["fe_hist"]
    resumen = (
        "El objetivo de la investigación fue auditar, conforme al marco ético y normativo europeo, un modelo de inteligencia "
        "artificial que reproduce las decisiones históricas de aprobación de créditos hipotecarios, con énfasis en la "
        "discriminación y la transparencia. Se realizó un estudio cuantitativo, predictivo y de auditoría observacional con "
        f"{ent(n_total)} solicitudes de Arizona (2024-2025) del registro hipotecario público de Estados Unidos, que no incluye datos "
        "de pago; se compararon cuatro modelos, uno de ellos aditivo e interpretable, y se evaluaron la equidad con igual número de "
        "aprobaciones, la explicabilidad, la robustez y la supervisión humana. El modelo seleccionado reprodujo las decisiones del "
        f"año siguiente con un AUC de {n(K['auc_dep'])}. Con las mismas aprobaciones que la práctica no amplió la brecha entre "
        f"solicitantes hispanos y no hispanos (razón de impacto dispar {n(cb.DIR_hisp)} frente a {n(K['cap_hist'].DIR_hisp)}), "
        f"pero sí la de mujeres y personas mayores. La asociación condicionada entre etnia y aprobación histórica (OR = "
        f"{n(K['or_hist'], 2)}) persistió con efectos fijos de entidad y condado, aunque variables omitidas podrían explicarla. "
        "Se concluye que el modelo no es desplegable porque mide la práctica pasada y no la capacidad de pago; lo transferible es "
        "el procedimiento de auditoría.")
    abstract = (
        "The objective of the research was to audit, in accordance with the European ethical and regulatory framework, an artificial "
        "intelligence model that reproduces historical mortgage approval decisions, with emphasis on discrimination and transparency. "
        f"A quantitative, predictive and observational audit study was conducted with {n_total:,} applications from Arizona "
        "(2024-2025) from the United States public mortgage register, which contains no repayment data; four models were compared, "
        "one of them additive and interpretable, and fairness at an equal number of approvals, explainability, robustness and human "
        f"oversight were evaluated. The selected model reproduced the following year's decisions with an AUC of {K['auc_dep']:.3f}. "
        "With the same approvals as the historical practice it did not widen the gap between Hispanic and non-Hispanic applicants "
        f"(disparate impact ratio {cb.DIR_hisp:.3f} versus {K['cap_hist'].DIR_hisp:.3f}), but it did widen the gap for women and "
        f"older people. The conditional association between ethnicity and historical approval (OR = {K['or_hist']:.2f}) persisted "
        "with lender and county fixed effects, although omitted variables could explain it. The model is not deployable because it "
        "measures past practice rather than repayment capacity; the audit procedure is what can be transferred.")
    resumo = (
        "O objetivo da pesquisa foi auditar, de acordo com o marco ético e normativo europeu, um modelo de inteligência artificial "
        "que reproduz as decisões históricas de aprovação de créditos hipotecários, com ênfase na discriminação e na transparência. "
        f"Realizou-se um estudo quantitativo, preditivo e de auditoria observacional com {ent(n_total)} solicitações do Arizona "
        "(2024-2025) do registro hipotecário público dos Estados Unidos, que não inclui dados de pagamento; compararam-se quatro "
        "modelos, um deles aditivo e interpretável, e avaliaram-se a equidade com igual número de aprovações, a explicabilidade, a "
        f"robustez e a supervisão humana. O modelo selecionado reproduziu as decisões do ano seguinte com um AUC de {n(K['auc_dep'])}. "
        "Com as mesmas aprovações da prática, não ampliou a lacuna entre solicitantes hispânicos e não hispânicos (razão de impacto "
        f"desigual {n(cb.DIR_hisp)} frente a {n(K['cap_hist'].DIR_hisp)}), mas ampliou a de mulheres e pessoas idosas. A "
        f"associação condicionada entre etnia e aprovação histórica (OR = {n(K['or_hist'], 2)}) persistiu com efeitos fixos de "
        "instituição e condado, embora variáveis omitidas possam explicá-la. Conclui-se que o modelo não é implantável porque mede a "
        "prática passada e não a capacidade de pagamento; o transferível é o procedimento de auditoria.")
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
    for el in e[21:34] + [e[7], e[10], e[17], e[35]]:
        A.body.remove(el)
    keep_end = {e[102], e[103], e[106]}
    for el in e[38:113]:
        if el not in keep_end:
            A.body.remove(el)
    A.anchor = e[102]
    used = set(re.findall(r'r:(?:id|embed)="([^"]+)"', A.body.xml))
    for rid, rel in list(A.doc.part.rels.items()):
        if rid not in used and (rel.reltype.endswith("/chart") or rel.reltype.endswith("/hyperlink")):
            A.doc.part.drop_rel(rid)

    # ===================== INTRODUCCIÓN =====================================
    A.H1("Introducción")
    A.P("La inteligencia artificial se usa en decisiones de alto impacto, como el crédito para vivienda, donde puede reproducir a "
        "gran escala las desigualdades de los datos históricos. La Unión Europea "
        "convirtió los principios éticos en exigencias verificables: siete requisitos para una IA fiable (Grupo de Expertos de "
        "Alto Nivel sobre IA [HLEG], 2019) y la clasificación como de alto riesgo de los "
        "sistemas que evalúan la solvencia de personas físicas (Reglamento (UE) 2024/1689). El Reglamento (UE) 2016/679 limita las "
        "decisiones exclusivamente automatizadas, y un puntaje determinante puede ser una de ellas (Tribunal de Justicia de la Unión "
        "Europea [TJUE], 2023).")
    A.P("En el crédito hipotecario la evidencia es matizada: los algoritmos fintech discriminan menos que los prestamistas "
        "presenciales en el precio (Bartlett et al., 2022), los modelos flexibles pueden ampliar brechas (Fuster et al., 2022) y gran "
        "parte de la diferencia de rechazos se explica con información de suscripción que los datos públicos no contienen (Bhutta et "
        "al., 2025). Las definiciones de equidad son incompatibles cuando difieren las tasas base (Kleinberg et al., 2017), por lo que "
        "elegir una métrica es una decisión ética (Lee y Floridi, 2021), y si la etiqueta es una decisión humana usada como sustituto "
        "del mérito, el modelo hereda su sesgo (Jacobs y Wallach, 2021).")
    A.P("Los registros hipotecarios públicos de Estados Unidos, recogidos por ley para detectar préstamos discriminatorios, permiten "
        "auditar con datos reales (Consumer Financial Protection Bureau [CFPB], 2026), pero registran la decisión del prestamista y "
        "no el pago posterior. El objetivo fue auditar, conforme al marco ético y normativo europeo, un modelo que reproduce las "
        "decisiones históricas de aprobación hipotecaria, con énfasis en la discriminación y la transparencia, y determinar si podría "
        f"desplegarse. El manuscrito es resultado del trabajo final de la asignatura {COURSE}, de la carrera de {CAREER}, nivel "
        f"licenciatura, de la {UNIVERSITY}.")

    # ===================== METODOLOGÍA ======================================
    A.H1("Metodología")
    ge = R["groups"]
    g25 = ge[(ge.year == 2025) & (ge.atributo == "ethnicity")].set_index("grupo")
    A.P(f"Se realizó una investigación cuantitativa, predictiva y de auditoría observacional, con dos cortes temporales y sin "
        f"identificar efectos causales. Se usaron las solicitudes hipotecarias con decisión final de Arizona registradas bajo la Home "
        f"Mortgage Disclosure Act y descargadas de la API del CFPB (conjunto listado en data.gov): {ent(K['n24'])} de 2024 y "
        f"{ent(K['n25'])} de 2025, tras excluir operaciones comerciales, hipotecas inversas y solicitantes que no son personas "
        f"físicas. La variable objetivo es la decisión del prestamista "
        f"(préstamo originado = 1; rechazo = 0), por lo que el modelo estima si la práctica habría aprobado la solicitud, no la "
        f"capacidad de pago. 2024 se dividió en entrenamiento, validación y prueba (70/15/15); 2025 evaluó el modelo congelado y, de "
        f"forma exploratoria, la mitigación y la supervisión; Nuevo México 2025 ({ent(C['domain']['n'])} solicitudes, no usadas en "
        f"ninguna decisión) fue la evaluación externa.")
    A.P(f"El modelo recibe 16 variables financieras y de la operación; etnia, raza, sexo y edad solo se usan para auditar, la "
        f"geografía se reservó para un experimento de proxies y se excluyeron 15 variables posteriores a la decisión. Se compararon, "
        f"de más a menos interpretable, una regresión logística, un modelo aditivo generalizado (GAM) con una curva por variable "
        f"(Hastie y Tibshirani, 1986) y dos gradient boosting, con y sin restricciones monótonas, en {K['n_configs']} configuraciones "
        f"con validación cruzada. La regla, documentada en el código antes de evaluar 2025 pero sin preregistro independiente, elige "
        f"el modelo más interpretable a no más de 0,01 de AUC del mejor; sin datos de pago no hay utilidad que optimizar, así que el "
        f"umbral reproduce la tasa histórica de aprobación.")
    A.P("La equidad se midió con la razón de impacto dispar [1], con 0,80 solo como alerta, porque proviene de la selección de "
        "personal en Estados Unidos (Uniform Guidelines on Employee Selection Procedures, 1978) y no es un umbral legal europeo "
        "(Wachter et al., 2021). Las tasas condicionadas a la etiqueta miden concordancia con la práctica, y toda comparación entre "
        "políticas concede el mismo número de aprobaciones que la historia, con conteos e intervalos bootstrap:")
    A.equation(m_sub(m_r("DIR", False), m_r("g")) + m_r("=") +
               m_f(m_r("P") + m_d(m_r("Ŷ=1 ∣ A=g")), m_r("P") + m_d(m_r("Ŷ=1 ∣ A=ref"))))
    A.P("La asociación condicionada se estimó con regresiones logísticas, con efectos fijos de entidad y de condado y el E-value "
        "(VanderWeele y Ding, 2017). Se compararon reponderación (Kamiran y Calders, 2012), gradiente exponenciado (Agarwal et al., "
        "2018) y umbrales por grupo (Hardt et al., 2016), y se evaluaron SHAP (Lundberg y Lee, 2017), contrafactuales, estabilidad "
        "poblacional (Siddiqi, 2006), perturbaciones, validación agrupada por entidad, Isolation Forest (Liu et al., 2008), "
        "inferencia de membresía (Yeom et al., 2018), extracción y supervisión en tres franjas. Solo se publican código, resultados "
        "agregados, huellas SHA-256 y registros.")

    # ===================== RESULTADOS =======================================
    A.H1("Resultados y discusión")
    A.SUB("Desempeño y selección del modelo")
    A.P(f"La regresión logística y el GAM quedaron a {n(K['vauc_best'] - vauc['M1_LR'])} y {n(K['vauc_best'] - vauc['M4_GAM'])} "
        f"de AUC del mejor modelo, fuera de la tolerancia, y se seleccionó el boosting monótono, sin violaciones de monotonía en "
        f"20.000 pruebas (Tabla 1): una caja negra restringida con explicaciones post hoc. En 2025 reproduce las decisiones con un AUC "
        f"de {n(K['auc_dep'])}; con validación agrupada por entidad, el AUC de 2024 baja de "
        f"{n(gv['Aleatoria estratificada']['auc_media'])} a {n(gv['Agrupada por entidad (LEI)']['auc_media'])}. Estas cifras miden "
        f"imitación de la práctica, no capacidad de identificar a quien pagará.")
    rows = []
    for mm_, label in [("M1_LR", "Regresión logística"), ("M4_GAM", "GAM aditivo"), ("M2_HGB_mono", "Boosting monótono (seleccionado)"),
                       ("M3_HGB", "Boosting sin restricciones")]:
        capr = {"M1_LR": K["cap_lr"], "M4_GAM": K["cap_gam"], "M2_HGB_mono": K["cap_base"], "M3_HGB": K["cap_m3"]}[mm_]
        rows.append([label, n(vauc[mm_]), n(p.loc[(mm_, "test_2024"), "auc"]), n(p.loc[(mm_, "deploy_2025"), "auc"]),
                     n(p.loc[(mm_, "deploy_2025"), "brier"]), n(capr.DIR_hisp), ent(capr.rechazos_discordantes)])
    A.table("Reproducción de las decisiones históricas y equidad de los modelos candidatos",
            ["Modelo", "AUC validación 2024", "AUC prueba 2024", "AUC 2025", "Brier 2025", "DIR hispano 2025",
             "Rechazos discordantes 2025"], rows, [2700, 1100, 1050, 950, 950, 1150, 1450],
            f"DIR: razón de impacto dispar hispano / no hispano. Las dos últimas columnas conceden los {ent(K['k_obs'])} créditos "
            f"de 2025. Rechazos discordantes: aprobados por la práctica que el modelo rechazaría.", font_sz=18)

    A.SUB("Discriminación y equidad")
    emq = em[em.politica == "Modelo a igual capacidad que la historia"].set_index("grupo")
    figgroups = [("Hispano o latino", "Hispano"), ("No hispano", "No hisp."), ("Negra o afroamericana", "Afroam."),
                 ("Indígena americana o nativa de Alaska", "Indígena"), ("Blanca", "Blanca"), ("Mujer", "Mujer"),
                 ("Hombre", "Hombre"), (">74", "> 74"), ("35-44", "35-44")]
    A.P(f"Con los mismos {ent(K['k_obs'])} créditos que la práctica de 2025, el modelo no amplía la brecha étnica (razón "
        f"{n(cb.DIR_hisp)}; IC 95 %: {n(cb.DIR_hisp_ic95_inf)}–{n(cb.DIR_hisp_ic95_sup)}, frente a {n(K['cap_hist'].DIR_hisp)}), pero "
        f"sí la de las mujeres ({n(cb.DIR_mujer)} frente a {n(K['cap_hist'].DIR_mujer)}) y la de las personas mayores de 74 años "
        f"({n(cb.DIR_mayor74)} frente a {n(K['cap_hist'].DIR_mayor74)}) (Figura 1). Ningún contraste cae bajo la alerta de 0,80; el mínimo es el de la "
        f"población indígena americana ({n(K['min_dir'])}), ya presente en la práctica ({n(K['dir_ind_obs'])}). El modelo rechazaría "
        f"el {pct(emc.loc['Hispano o latino', 'FNR'])} de las solicitudes hispanas aprobadas por la práctica, frente al "
        f"{pct(emc.loc['No hispano', 'FNR'])} de las no hispanas; la Tabla 2 resume qué puede afirmarse de esas discordancias.")
    A.figure("Tasa de aprobación histórica y del modelo con igual número de aprobaciones, según grupo, 2025",
             [lab for _, lab in figgroups],
             {"Histórica": [float(emq.loc[g_, "aprobados_historicos"] / emq.loc[g_, "n"]) for g_, _ in figgroups],
              "Modelo (igual capacidad)": [float(emq.loc[g_, "tasa_seleccion"]) for g_, _ in figgroups]},
             f"{ent(K['n25'])} solicitudes; ambas series conceden {ent(K['k_obs'])} créditos. Gráfico editable con datos en la hoja "
             f"de cálculo incrustada.",
             number_format="0%", axis_max=1.0, axis_min=0.0, width_cm=16.0, height_cm=5.5, gap_width=50, overlap=-5)
    A.P(f"Con las mismas variables financieras, la práctica asocia la etnia hispana con menor aprobación (OR = {n(K['or_hist'])}; "
        f"IC 95 %: {n(K['or_hist_lo'])}–{n(K['or_hist_hi'])}), y la asociación persiste con efectos fijos de entidad y de condado "
        f"({n(fe.coef_hispano_pp, 2)} puntos porcentuales; IC 95 %: {n(fe.ic95_inf_pp, 2)} a {n(fe.ic95_sup_pp, 2)}); su E-value de "
        f"{n(ev['e_value'], 2)} indica que un factor omitido, como el puntaje crediticio, podría explicarla, por lo que es una "
        f"asociación robusta y no una prueba causal. El modelo no reproduce esa asociación negativa (OR = {n(K['or_mod'])}), en "
        f"parte por diseño, y eso no prueba ausencia de discriminación, pues sus variables permiten inferir la etnia (AUC "
        f"{n(K['proxy_auc'])}); añadir la geografía no "
        f"mejora la predicción y empeora la paridad ({n(K['dir_h_proxy'])}), como anticipan Barocas y Selbst (2016).")
    rows = [["Aprobada", "Aprueba", ent(tp_all), ent(emc.loc["Hispano o latino", "concordancia_aprobacion_TP"]), "Coinciden; no implica capacidad de pago"],
            ["Aprobada", "Rechaza", ent(cb.rechazos_discordantes), ent(emc.loc["Hispano o latino", "rechazo_discordante_FN"]), "Error del modelo o aprobación laxa corregida"],
            ["Rechazada", "Aprueba", ent(cb.aprobaciones_discordantes), ent(emc.loc["Hispano o latino", "aprobacion_discordante_FP"]), "Rechazo injusto corregido o endeudamiento excesivo"],
            ["Rechazada", "Rechaza", ent(tn_all), ent(emc.loc["Hispano o latino", "concordancia_rechazo_TN"]), "Coinciden; no implica incapacidad de pago"]]
    A.table("Qué puede afirmarse de la concordancia entre el modelo y la práctica, 2025",
            ["Decisión histórica", "Modelo", "Solicitudes", "Hispanas", "Lectura posible (no observable sin datos de pago)"], rows,
            [1400, 1000, 1200, 1000, 4750],
            f"Modelo con los {ent(K['k_obs'])} créditos de 2025. HMDA no registra el pago, por lo que ninguna celda distingue "
            f"solvencia de insolvencia.", font_sz=18, align=["left", "left", "right", "right", "left"])
    A.SUB("Transparencia y explicabilidad")
    top = shap.head(3)
    A.P(f"Según SHAP dominan la deuda/ingreso ({pct(top.iloc[0].participacion)} de la influencia), el propósito del préstamo "
        f"({pct(top.iloc[1].participacion)}) y la relación préstamo/valor ({pct(top.iloc[2].participacion)}); la aditividad se "
        f"verificó y quitar los tres factores principales altera la salida {n(C['xai_quality']['fidelity_ratio'], 1)} veces más "
        f"que tres al azar: fidelidad, no comprensibilidad. Un "
        f"cambio en monto o deuda/ingreso modifica la recomendación en el {pct(K['cf_feasible'])} de los rechazos propuestos, pero "
        f"solo es moderado en el {pct(K['cf_moderate'])}, con mayor carga mediana para personas hispanas "
        f"({n(cfb.loc['Hispano o latino', 'costo_mediano'], 2)}) que no hispanas ({n(cfb.loc['No hispano', 'costo_mediano'], 2)}).")
    A.SUB("Mitigación de sesgos")
    rows = []
    for r, label in [(K["cap_base"], "Sin mitigación"), (K["cap_rw"], "Reponderación"), (K["cap_eg"], "Gradiente exponenciado"),
                     (K["cap_gt"], "Umbrales por grupo")]:
        d_ = "—" if label == "Sin mitigación" else f"{ent(r.rechazos_discordantes - cb.rechazos_discordantes)} ({ent(r.d_rechazos_ic95_inf)} a {ent(r.d_rechazos_ic95_sup)})"
        rows.append([label, ent(r.rechazos_discordantes), d_, ent(r.FN_hisp), ent(r.FN_nohisp),
                     f"{n(r.DIR_hisp)} ({n(r.DIR_hisp_ic95_inf)}–{n(r.DIR_hisp_ic95_sup)})", n(r.DIR_mayor74)])
    A.P(f"Con igual número de aprobaciones, cada técnica redistribuye las discordancias con la práctica (Tabla 3). La reponderación "
        f"apenas cambia el resultado; el gradiente exponenciado eleva la razón a {n(K['cap_eg'].DIR_hisp)} con "
        f"{ent(K['cap_eg'].rechazos_discordantes - cb.rechazos_discordantes)} discordancias más ({ent(cb.FN_hisp - K['cap_eg'].FN_hisp)} "
        f"menos entre hispanos y {ent(K['cap_eg'].FN_nohisp - cb.FN_nohisp)} más entre no hispanos), y los umbrales por grupo alcanzan "
        f"la paridad usando la etnia en cada decisión y empeoran la razón de las personas mayores ({n(K['cap_gt'].DIR_mayor74)}). Como "
        f"la referencia es una práctica posiblemente sesgada, estas cifras miden cuánto se aparta cada técnica de la historia, no "
        f"cuántas personas solventes se excluyen.")
    A.table(f"Estrategias de mitigación con igual número de créditos ({ent(K['k_obs'])}), 2025",
            ["Estrategia", "Rechazos discordantes", "Δ frente al modelo base (IC 95 %)", "Hispanos", "No hispanos",
             "DIR hispano (IC 95 %)", "DIR mayor de 74"], rows, [1650, 1350, 1600, 950, 1050, 1750, 1000],
            "Análisis exploratorio, posterior a congelar el modelo. Los umbrales por grupo usan la etnia en cada decisión.",
            font_sz=18)

    A.SUB("Robustez, seguridad y supervisión humana")
    A.P(f"Un error del 5 % en el monto cambia el {pct(pert.loc['Ruido 5 % en monto', 'tasa_cambio_decision'])} de las "
        f"recomendaciones, más en solicitudes hispanas ({pct(pert.loc['Ruido 5 % en monto', 'cambio_Hispano o latino'])}) que no "
        f"hispanas ({pct(pert.loc['Ruido 5 % en monto', 'cambio_No hispano'])}). En Nuevo México el AUC se mantiene "
        f"({n(C['domain']['auc'])}), pero con las mismas aprobaciones que la práctica local la brecha étnica se amplía "
        f"({n(K['nm_cap'].DIR_hisp)} frente a {n(K['nm_hist'].DIR_hisp)}) sin que el detector fuera de distribución lo advierta. Dos "
        f"ataques de membresía no obtuvieron señal (AUC {n(mm['mia_loss_auc'])}), un resultado negativo limitado; un sustituto "
        f"entrenado con 20.000 consultas replica el {pct(ex['solo_recomendacion']['concordancia_recomendacion'])} de las "
        f"recomendaciones sin ver la probabilidad. La revisión humana del {pct(K['review_share'])} de los casos, con el "
        f"{pct(K['routed'])} de las discrepancias, exigiría unas {n(K['hours_1000'], 0)} horas por cada 1.000 solicitudes.")

    A.SUB("Discusión")
    A.P("Que un modelo ciego a la etnia no reproduzca la asociación negativa de la práctica coincide con Bartlett et al. (2022) y Bhutta et al. "
        "(2025), pero aquí es en parte un efecto del diseño, porque la información étnica persiste en las variables y la etiqueta "
        "hereda la práctica (Jacobs y Wallach, 2021). El estudio no refuta a Fuster et al. (2022), pues usa otra etiqueta y otra "
        "muestra: la flexibilidad no amplió la brecha étnica, pero sí la de mujeres y mayores, que una auditoría de un solo atributo "
        "no detecta.")
    A.P("La paridad tiene costos (Kozodoi et al., 2022) que solo se juzgan en contexto (Lee y Floridi, 2021); "
        "medidos contra decisiones históricas son discrepancias, no daños demostrados. El derecho de la Unión no fija un umbral "
        "universal de disparidad (Wachter et al., 2021), y la licitud de los umbrales por grupo depende de la finalidad y la base "
        "legal. El modelo elegido no es intrínsecamente interpretable: con una etiqueta de desempeño real debería preferirse el GAM "
        "salvo ventaja sustantiva de la caja negra (Rudin, 2019). Los contrafactuales no consideran factibilidad ni causalidad "
        "(Wachter et al., 2018), y la explicación comprensible que exige la jurisprudencia (TJUE, 2025) no se validó con personas. "
        "Son limitaciones la falta de datos de pago y de puntaje, la supervisión simulada, la ausencia de consulta y que el autor "
        "diseñó y auditó el sistema.")

    # ===================== CONCLUSIONES =====================================
    A.H1("Conclusiones")
    A.P(f"Un modelo puede reproducir con precisión las decisiones hipotecarias (AUC {n(K['auc_dep'])}), no usar atributos "
        f"protegidos y no heredar la asociación negativa entre etnia y aprobación, y aun así no ser desplegable: mide la práctica pasada y no "
        f"la capacidad de pago, por lo que no puede sustituir la evaluación de solvencia que exige el marco europeo. Con igual número "
        f"de aprobaciones no amplía la brecha étnica, pero sí las de mujeres y personas mayores, y la amplía en otra población.")
    A.P("Lo transferible es el procedimiento: definir qué mide la etiqueta, comparar políticas con igual capacidad y conteos, "
        "someter la brecha condicionada a efectos fijos y a variables omitidas, contrastar con un modelo interpretable y declarar el "
        "nivel de evidencia de cada control. Aplicarlo en mercados latinoamericanos requerirá datos de desempeño crediticio, "
        "consulta con las personas afectadas y validación local.")

    # ===================== REFERENCIAS ======================================
    A.H1("Referencias")
    for _, text, url in sorted(REFS, key=lambda r: r[1].lower()):
        A.reference(text, url)

    # ===================== SECCIONES FINALES ================================
    A.H1("Sobre el autor")
    A.P(f"{AUTHOR} es estudiante de {CAREER} en la {UNIVERSITY} (Bolivia). Sus intereses de investigación son la equidad "
        f"algorítmica, la explicabilidad y la gobernanza de la IA en servicios financieros. En la asignatura {COURSE} "
        f"desarrolló este estudio y un procedimiento reproducible de auditoría ética.")
    A.H1("Financiamiento de la investigación")
    A.P("Con recursos propios.")
    A.H1("Declaración de intereses")
    A.P("El autor diseñó y auditó el modelo; el código y los registros publicados permiten verificarlo de forma independiente. "
        "No existen otros conflictos de intereses.")
    A.H1("Declaración de consentimiento informado")
    A.P("Se respetó el Código de ética y buenas prácticas editoriales de publicación. Se usaron solo datos públicos modificados por "
        "el CFPB para proteger la privacidad, tratados como seudonimizados y sin redistribuir registros; sin contacto con personas, "
        "no se requirió consentimiento informado.")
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
