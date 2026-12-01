"""Construye el ANEXO DE VERIFICACIÓN (Word) a partir de los artefactos reales del
pipeline: registros de corridas, validación cruzada pliegue por pliegue,
curvas de entrenamiento, huellas SHA-256, métricas, documentos de gobernanza
y los logs completos de cada etapa. Todo se lee de disco; nada se escribe a mano.
"""
import copy
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import docx
import pandas as pd
from docx.shared import Pt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "article"))
sys.path.insert(0, str(ROOT / "src"))
from docx_builder import apa_table, clone, fill  # noqa: E402
from docx_charts import build_bar_chart, build_line_chart, insert_chart  # noqa: E402

TEMPLATE = ROOT / "article" / "plantilla_revista3i.docx"
OUT = ROOT / "annex" / "Anexo_verificacion_auditoria_IA_credito.docx"
LOGS, TABLES, MODELS, GOV = ROOT / "logs", ROOT / "results" / "tables", ROOT / "models", ROOT / "governance"

STAGE_NAMES = {
    "01_download": "Descarga de datos", "02_prepare": "Preparación y gobernanza de datos",
    "03_train": "Entrenamiento y validación cruzada", "04_fairness": "Auditoría de equidad",
    "05_mitigation": "Mitigación de sesgos", "06_explain": "Explicabilidad",
    "07_robustness": "Robustez e integridad", "08_oversight": "Supervisión humana",
    "09_course_audit": "Pruebas del marco ético del curso", "10_governance": "Documentos de gobernanza",
}


class Annex:
    def __init__(self):
        self.doc = docx.Document(str(TEMPLATE))
        body = self.doc.element.body
        els = list(body.iterchildren())
        self.h1 = copy.deepcopy(els[41])
        self.h2 = copy.deepcopy(els[51])
        self.p = copy.deepcopy(els[43])
        self.cap = copy.deepcopy(els[55])
        self.note = copy.deepcopy(els[57])
        self.title = copy.deepcopy(els[1])
        self.sub = copy.deepcopy(els[2])
        for el in els:
            if el.tag.endswith("sectPr"):
                continue
            body.remove(el)
        for rid, rel in list(self.doc.part.rels.items()):
            if rel.reltype.endswith(("/chart", "/image", "/hyperlink")):
                self.doc.part.drop_rel(rid)
        self.body = body
        self.sect = body[-1]
        self.n_table = 0
        self.n_fig = 0
        self.prefix = "A"  # el informe de auditoría usa numeración sin prefijo

    def _add(self, el):
        self.sect.addprevious(el)
        return el

    @staticmethod
    def _keep(el):
        W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        ppr = el.find(W + "pPr")
        if ppr is not None and ppr.find(W + "keepNext") is None:
            ppr.insert(1, ppr.makeelement(W + "keepNext", {}))
        return el

    def H1(self, t):
        return self._add(self._keep(clone(self.h1, t)))

    def H2(self, t):
        return self._add(self._keep(clone(self.h2, t)))

    def P(self, t):
        return self._add(clone(self.p, t))

    def bullet(self, t, level=0, marker="– "):
        W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        p = clone(self.p, marker + t)
        ppr = p.find(W + "pPr")
        ind = p.find(".//" + W + "ind")
        if ind is not None:
            ind.set(W + "left", str(500 + 420 * level))
            ind.set(W + "hanging", "300")
        jc = ppr.find(W + "jc") if ppr is not None else None
        if jc is not None:
            jc.set(W + "val", "left")
        sp = ppr.find(W + "spacing") if ppr is not None else None
        if sp is not None:
            sp.set(W + "before", "40")
        return self._add(p)

    def table(self, title, df_or_rows, headers=None, widths=None, note=None, font_sz=16):
        self.n_table += 1
        cap = clone(self.cap)
        fill(cap, f"**Tabla {self.prefix}{self.n_table}**", base_italic=False)
        self._add(cap)
        t2 = self._keep(clone(self.p, f"*{title}*"))
        self._add(t2)
        if isinstance(df_or_rows, pd.DataFrame):
            headers = list(df_or_rows.columns)
            rows = df_or_rows.astype(str).values.tolist()
        else:
            rows = df_or_rows
        n = len(headers)
        widths = widths or [int(9300 / n)] * n
        self._add(apa_table(headers, rows, widths, font_sz=font_sz, align=["left"] + ["center"] * (n - 1), keep_together=len(rows) <= 12))
        if note:
            self._add(clone(self.note, f"*Nota.* {note}"))
        else:
            self._add(clone(self.note, ""))

    def chart(self, title, categories, series, note=None, kind="bar", **kw):
        self.n_fig += 1
        self._add(clone(self.h2, f"Figura {self.prefix}{self.n_fig}"))
        self._add(self._keep(clone(self.p, f"*{title}*")))
        holder = self._add(clone(self.p, ""))
        x, xl, cx, cy = (build_line_chart if kind == "line" else build_bar_chart)(categories, series, **kw)
        from docx.text.paragraph import Paragraph
        insert_chart(self.doc, Paragraph(holder, self.doc._body), x, xl, cx, cy, f"Figura {self.prefix}{self.n_fig}")
        if note:
            self._add(clone(self.note, f"*Nota.* {note}"))

    def mono(self, text, size=7):
        """Bloque de texto monoespaciado (logs)."""
        from docx.oxml import parse_xml
        from docx_builder import NSDECL, esc
        for line in text.splitlines():
            line = line if line.strip() else " "
            self._add(parse_xml(
                f'<w:p {NSDECL}><w:pPr><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>'
                f'<w:ind w:left="100"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/>'
                f'<w:sz w:val="{size * 2}"/><w:szCs w:val="{size * 2}"/></w:rPr>'
                f'<w:t xml:space="preserve">{esc(line)}</w:t></w:r></w:p>'))

    def markdown(self, md: str):
        """Conversor mínimo de Markdown: títulos, párrafos, viñetas (anidadas),
        listas numeradas, citas y tablas con anchos proporcionales al contenido."""
        md = md.replace("`", "")
        lines = md.splitlines()
        is_item = lambda l: bool(re.match(r"^\s*(- |\* |\d+\. )", l))  # noqa: E731
        i = 0
        while i < len(lines):
            raw = lines[i].rstrip()
            ln = raw.strip()
            if ln.startswith("# "):
                self.H1(ln[2:].strip())
            elif ln.startswith("## ") or ln.startswith("### "):
                self.H2(ln.lstrip("#").strip())
            elif ln.startswith("|"):
                block = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    block.append(lines[i].strip())
                    i += 1
                cells = [[c.strip() for c in r.strip("|").split("|")] for r in block]
                cells = [r for r in cells if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
                hdr, rows = cells[0], cells[1:]
                k = len(hdr)
                lens = [max(len(re.sub(r"[*_]", "", (r[j] if j < len(r) else ""))) for r in [hdr] + rows) for j in range(k)]
                wts = [min(max(L, 11), 70) ** 0.75 for L in lens]
                widths = [int(9300 * w / sum(wts)) for w in wts]
                self._add(apa_table(hdr, rows, widths, font_sz=16, align=["left"] * k, keep_together=len(rows) <= 12))
                self._add(clone(self.note, ""))
                continue
            elif is_item(raw):
                level = (len(raw) - len(raw.lstrip())) // 2
                m = re.match(r"^\s*(- |\* |(\d+)\. )(.*)$", raw)
                marker = f"{m.group(2)}. " if m.group(2) else ("– " if level == 0 else "· ")
                self.bullet(m.group(3).strip(), level=level, marker=marker)
            elif ln.startswith("> "):
                self.P("*" + ln[2:].strip() + "*")
            elif ln:
                para = [ln]
                while i + 1 < len(lines) and lines[i + 1].strip() and not re.match(r"^(#|\||> )", lines[i + 1].strip()) \
                        and not is_item(lines[i + 1]):
                    i += 1
                    para.append(lines[i].strip())
                self.P(" ".join(para))
            i += 1

    def save(self):
        self.doc.core_properties.title = "Anexo de verificación – Auditoría ética de IA en crédito hipotecario"
        self.doc.core_properties.author = "Diego Lewensztain"
        self.doc.save(str(OUT))


def fmt(v, nd=4):
    if isinstance(v, float):
        return f"{v:.{nd}f}"
    return str(v)


def main():
    A = Annex()
    runs = [json.loads(l) for l in (LOGS / "runs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    reg = json.loads((MODELS / "model_registry.json").read_text())
    prov = json.loads((ROOT / "data" / "raw" / "provenance.json").read_text())
    sel = reg["_selected"]

    A._add(clone(A.title, "Anexo de verificación"))
    A._add(clone(A.sub, "Auditoría ética de un modelo que reproduce decisiones históricas de aprobación hipotecaria"))
    A.P(f"Documento generado automáticamente el {datetime.now().strftime('%d-%m-%Y %H:%M')} a partir de los artefactos "
        "del pipeline (registros, tablas, modelos y documentos de gobernanza). Su propósito es que cualquier persona "
        "evaluadora pueda verificar cada cifra del artículo y reproducir el estudio de punta a punta.")

    # 1. Cómo verificar
    A.H1("1. Cómo reproducir y verificar")
    for b in ["Ejecutar ./run_all.sh en la carpeta del proyecto (con uv o, si no está instalado, con Python 3.12). El script crea el entorno con las versiones exactas de requirements.txt, ejecuta las diez etapas, regenera el artículo, el informe y este anexo y corre las pruebas automáticas (pytest), que también se ejecutan en la integración continua de GitHub.",
              "Los datos a nivel de registro no se publican en el repositorio: run_all.sh los descarga de la API oficial del CFPB y las huellas SHA-256 de la Tabla A2 permiten comprobar que los archivos son idénticos a los usados. scripts/purge_local_data.sh los elimina al terminar.",
              "Cada etapa escribe un log legible (logs/<run_id>__<etapa>.log) y un registro estructurado (logs/runs.jsonl) con parámetros, métricas, entradas y salidas con su huella SHA-256.",
              f"La semilla aleatoria es {runs[0]['params'].get('seed')} en todas las etapas; los modelos se recargan y reproducen predicciones idénticas (ver etapa 07).",
              "Las cifras del artículo se leen directamente de results/tables/ al construir el documento; no hay números copiados a mano."]:
        A.bullet(b)

    # 2. Entorno y datos
    A.H1("2. Entorno de cómputo y procedencia de los datos")
    env = runs[0]["env"]
    A.table("Entorno de software y hardware", [["Python", env["python"]], ["Sistema", env["platform"]], ["Arquitectura", env["machine"]]]
            + [[k, str(v)] for k, v in env["packages"].items()], headers=["Componente", "Versión"], widths=[3500, 5800])
    rows = [[f["file"], str(f["year"]), f"{f['rows']:,}".replace(",", "."), str(f["columns"]), f"{f['bytes']/1e6:.1f} MB", f["sha256"]] for f in prov["files"]]
    A.table("Archivos de datos descargados y huellas SHA-256", rows,
            headers=["Archivo", "Año", "Filas", "Columnas", "Tamaño", "SHA-256"], widths=[2300, 600, 900, 900, 900, 3700], font_sz=13,
            note=f"Fuente: {prov['dataset']} ({prov['publisher']}), registrada en {prov['catalog_entry']}. URL de la API: {prov['files'][0]['api_url']}.")
    funnel = pd.read_csv(TABLES / "data_funnel.csv")
    A.table("Embudo de selección de la población de estudio", funnel.rename(columns={"year": "Año", "paso": "Paso", "n": "Registros"}),
            widths=[900, 6400, 2000])
    leak = pd.read_csv(TABLES / "leakage_evidence.csv")
    leak = leak[leak.year == 2025].drop(columns="year")
    A.table("Evidencia de fuga de información: proporción de registros con valor 'no aplica' según la decisión (2025)",
            leak.rename(columns={"variable": "Variable", "no_aplica_aprobadas": "Aprobadas", "no_aplica_rechazadas": "Rechazadas"}),
            widths=[4300, 2500, 2500], note="Una variable que vale 'no aplica' en el 100 % de los rechazos solo existe después de la decisión y se excluye del modelo.")

    # 3. Registro de corridas
    A.H1("3. Registro de corridas del pipeline")
    rows = []
    for r in runs:
        rows.append([r["run_id"], STAGE_NAMES.get(r["stage"], r["stage"]), r["started_utc"][:19].replace("T", " "), f"{r['duration_s']:.1f}",
                     r["status"], str(len(r["inputs"])), str(len(r["outputs"]))])
    A.table("Corridas ejecutadas (logs/runs.jsonl)", rows, headers=["ID de corrida", "Etapa", "Inicio (UTC)", "Duración (s)", "Estado", "Entradas", "Salidas"],
            widths=[2300, 2300, 1700, 900, 700, 700, 700], font_sz=13)
    rows = []
    for r in runs:
        for k, v in r["metrics"].items():
            rows.append([STAGE_NAMES.get(r["stage"], r["stage"]), k, fmt(v) if not isinstance(v, list) else str(v)])
    A.table("Métricas registradas por corrida", rows, headers=["Etapa", "Métrica", "Valor"], widths=[2600, 4700, 2000], font_sz=13)
    rows = []
    for r in runs:
        for k, v in list(r["inputs"].items()) + list(r["outputs"].items()):
            rows.append([STAGE_NAMES.get(r["stage"], r["stage"]), "entrada" if k in r["inputs"] else "salida", k, v])
    A.table("Huellas SHA-256 de entradas y salidas de cada etapa", rows, headers=["Etapa", "Tipo", "Archivo", "SHA-256"],
            widths=[1700, 800, 3000, 3800], font_sz=11)

    # 4. Entrenamiento
    A.H1("4. Entrenamiento de los modelos")
    cvs = pd.read_csv(TABLES / "cv_summary.csv")
    cvs = cvs.sort_values(["model", "cv_auc"], ascending=[True, False])
    A.table("Búsqueda de hiperparámetros: validación cruzada estratificada de 5 pliegues (datos de entrenamiento 2024)",
            [[r.model, r.config, f"{r.cv_auc:.4f}", f"{r.cv_auc_sd:.4f}", f"{r.cv_logloss:.4f}"] for r in cvs.itertuples()],
            headers=["Familia", "Configuración", "AUC medio", "DE", "Log-loss"], widths=[1700, 4400, 1100, 900, 1200], font_sz=13)
    folds = pd.read_csv(TABLES / "cv_folds.csv")
    A.table("Resultados de cada pliegue de validación cruzada (140 ajustes)",
            [[r.config, str(r.fold), f"{r.auc:.4f}", f"{r.log_loss:.4f}", str(r.n_iter)] for r in folds.itertuples()],
            headers=["Configuración", "Pliegue", "AUC", "Log-loss", "Iteraciones"], widths=[4600, 900, 1200, 1300, 1300], font_sz=12)
    curves = pd.read_csv(TABLES / "training_curves.csv")
    for m in curves.model.unique():
        c = curves[curves.model == m]
        step = max(1, len(c) // 40)
        cs = c.iloc[::step]
        A.chart(f"Curva de entrenamiento de {m}: pérdida logarítmica por iteración",
                [str(int(i)) for i in cs.iteration], {"Entrenamiento": list(-cs.train_neg_logloss), "Validación interna": list(-cs.val_neg_logloss)},
                kind="line", number_format="0.000", height_cm=6.0, axis_title="Log-loss",
                note=f"{len(c)} iteraciones hasta la parada temprana (25 iteraciones sin mejora). Eje horizontal: iteración. "
                     "Datos completos en results/tables/training_curves.csv.")
    rows = [[k, v["file"], v["sha256"], f"{v['threshold']:.4f}", str(v["n_iter"]), "Sí" if v.get("candidate_model") else "No (experimento)", json.dumps(v["params"])]
            for k, v in reg.items() if not k.startswith("_")]
    A.table("Registro de modelos entrenados (models/model_registry.json)", rows,
            headers=["Modelo", "Archivo", "SHA-256", "Umbral", "Iter.", "Cand.", "Hiperparámetros"], widths=[1400, 1500, 2600, 700, 500, 500, 2100], font_sz=11,
            note=f"Modelo seleccionado: {sel}. Regla: {reg['_selection_rule']}. Huella de los datos de entrenamiento: {reg['_training_data_sha256']}.")
    perf = pd.read_csv(TABLES / "performance.csv")
    A.table("Desempeño por modelo y muestra", [[r.model, r.split, f"{r.auc:.4f}", f"{r.accuracy:.4f}", f"{r.balanced_accuracy:.4f}", f"{r.f1_approve:.4f}",
                                               f"{r.brier:.4f}", f"{r.ece:.4f}", f"{r.pred_approval_rate:.4f}"] for r in perf.itertuples()],
            headers=["Modelo", "Muestra", "AUC", "Exactitud", "Exact. bal.", "F1", "Brier", "ECE", "Tasa aprob."],
            widths=[1700, 1300, 800, 900, 900, 800, 800, 800, 1000], font_sz=12)
    em = pd.concat([pd.read_csv(p) for p in sorted(LOGS.glob("emissions*.csv"))])
    A.table("Consumo energético y emisiones estimadas (codecarbon, modo sin conexión, red eléctrica de Bolivia)",
            [[r.project_name, f"{r.duration:.1f}", f"{r.energy_consumed * 1000:.3f}", f"{r.emissions * 1000:.3f}", r.cpu_model, r.country_name]
             for r in em.itertuples()], headers=["Etapa", "Duración (s)", "Energía (Wh)", "Emisiones (g CO₂e)", "CPU", "País"],
            widths=[1500, 1300, 1400, 1700, 2000, 1400])

    # 5. Resultados detallados
    A.H1("5. Resultados detallados de la auditoría")
    ct = pd.read_csv(TABLES / "fairness_contrasts.csv")
    ct = ct[ct.modelo == sel]
    A.table(f"Contrastes de equidad del modelo {sel} con intervalos bootstrap al 95 %",
            [[r.muestra, r.atributo, r.grupo, r.referencia, str(r.n), f"{r.DIR_pred:.3f}", r.DIR_pred_ic95, f"{r.DIR_obs:.3f}", f"{r.EOD_tpr:+.3f}",
              "Sí" if r.sobre_umbral_4_5 else "No"] for r in ct.itertuples()],
            headers=["Muestra", "Atributo", "Grupo", "Referencia", "n", "DIR modelo", "IC 95 %", "DIR obs.", "EOD", "≥ 0,80 (alerta)"],
            widths=[1100, 900, 1700, 900, 700, 800, 1300, 700, 700, 500], font_sz=11)
    gm = pd.read_csv(TABLES / "fairness_group_metrics.csv")
    g2 = gm[(gm.modelo == sel) & (gm.muestra == "deploy_2025") & (gm.atributo == "eth_sex")]
    A.table("Análisis interseccional etnia × sexo (despliegue 2025)",
            [[r.grupo, str(int(r.n)), f"{r.tasa_obs:.3f}", f"{r.tasa_pred:.3f}", f"{r.tpr:.3f}", f"{r.fpr:.3f}", f"{r.auc:.3f}"] for r in g2.itertuples()],
            headers=["Grupo", "n", "Tasa obs.", "Tasa modelo", "TPR", "FPR", "AUC"], widths=[3300, 900, 1000, 1100, 1000, 1000, 1000], font_sz=12)
    cg = pd.read_csv(TABLES / "conditional_gap.csv")
    A.table("Brecha condicionada: odds ratios ajustados por variables financieras (regresión logística, 2025)",
            [[r.modelo_resultado, r.variable, f"{r.odds_ratio:.3f}", f"[{r.ic95_inf:.3f}; {r.ic95_sup:.3f}]", f"{r.p_valor:.2e}"] for r in cg.itertuples()],
            headers=["Resultado", "Variable", "OR", "IC 95 %", "p"], widths=[2800, 3200, 900, 1500, 900], font_sz=11)
    shp = pd.read_csv(TABLES / "shap_global.csv")
    A.chart("Influencia global de las variables en la recomendación del modelo seleccionado (valor SHAP medio absoluto, log-odds)",
            list(shp.nombre), {"SHAP medio absoluto": [float(v) for v in shp.shap_medio_abs]}, horizontal=True, number_format="0.00",
            legend=False, height_cm=8.5, gap_width=40,
            note="Método de permutación sobre 3.000 solicitudes de 2025 con 200 de fondo; aditividad verificada (error < 1e-13).")
    for name, title in [("equal_capacity_comparison.csv", "Comparación a igual capacidad: todas las políticas con el mismo número de créditos que la historia (2025), con conteos absolutos e IC bootstrap. Rechazos/aprobaciones discordantes: discrepancias con la decisión histórica, no con el pago"),
                        ("error_matrix_by_group.csv", "Matriz de errores por grupo frente a la decisión histórica, con conteos y denominadores"),
                        ("conditional_gap_sensitivity.csv", "Sensibilidad de la asociación condicionada: modelos lineales con efectos fijos de entidad y condado (errores agrupados por entidad)"),
                        ("calibration_by_group.csv", "Calibración por grupo (2025)"),
                        ("grouped_validation.csv", "Validación agrupada por entidad (LEI) frente a partición aleatoria, 2024"),
                        ("oversight_capacity.csv", "Análisis de capacidad de la supervisión humana (supuestos: 10 min confirmación, 45 min revisión completa)"),
                        ("domain_equal_capacity.csv", "Nuevo México: decisiones históricas, modelo con umbral de Arizona y modelo a igual capacidad"),
                        ("mitigation.csv", "Referencia: estrategias de mitigación con su propio umbral (volúmenes distintos; no permite atribuir efectos a la equidad)"),
                        ("shap_global.csv", "Importancia global SHAP del modelo seleccionado"),
                        ("shap_gap_ethnicity.csv", "Descomposición SHAP de la brecha hispano / no hispano"),
                        ("counterfactual_burden_ethnicity.csv", "Carga contrafactual por etnia (muestra de 2.000 rechazos propuestos)"),
                        ("lr_odds_ratios.csv", "Odds ratios de la regresión logística (variables estandarizadas)"),
                        ("psi_drift.csv", "Deriva poblacional 2024 → 2025 (PSI)"),
                        ("perturbation.csv", "Pruebas de perturbación y estrés"),
                        ("oversight_bands.csv", "Franjas de supervisión humana (despliegue 2025)"),
                        ("oversight_bands_by_ethnicity.csv", "Enrutamiento a revisión humana por etnia"),
                        ("fairness_metric_matrix.csv", "Marco del curso: matriz de métricas de fairness (DP, TPR, FPR, PPV) y tasas base"),
                        ("worst_group_performance.csv", "Marco del curso: desempeño por subgrupo (peor subgrupo primero)"),
                        ("threshold_sweep.csv", "Marco del curso: asimetría del error según el umbral"),
                        ("data_funnel_domain.csv", "Marco del curso: población de Nuevo México para la prueba de cambio de dominio")]:
        df = pd.read_csv(TABLES / name)
        df = df.map(lambda v: f"{v:.4f}" if isinstance(v, float) else v)
        n = len(df.columns)
        A.table(title, df, widths=[int(9300 / n)] * n, font_sz=11 if n > 7 else 13)
    for name, title in [("conditional_gap_evalue.json", "E-value de la asociación condicionada (VanderWeele y Ding, 2017)"),
                        ("proxy_analysis.json", "Análisis de variables proxy"), ("monotonicity_check.json", "Verificación de monotonía"),
                        ("robustness_summary.json", "Integridad y robustez"), ("local_explanations.json", "Explicaciones locales (casos C1–C3)"),
                        ("course_audit_summary.json", "Marco del curso: OOD, cambio de dominio, memorización, extracción, validación agrupada y calidad XAI")]:
        A.H2(title)
        A.mono(json.dumps(json.loads((TABLES / name).read_text()), ensure_ascii=False, indent=1), size=7)

    # 6. Gobernanza
    A.H1("6. Documentos de gobernanza y cumplimiento")
    for md in sorted(GOV.glob("*.md")):
        A.markdown(md.read_text(encoding="utf-8"))

    # 7. Registro de decisiones
    A.H1("7. Muestra del registro de decisiones (art. 12)")
    A.P("Primeros cinco registros de logs/decision_log_sample.jsonl (500 registros en total). Los atributos protegidos no se registran.")
    lines = (LOGS / "decision_log_sample.jsonl").read_text(encoding="utf-8").splitlines()[:5]
    A.mono("\n".join(json.dumps(json.loads(l), ensure_ascii=False, indent=1) for l in lines), size=7)

    # 8. Logs completos
    A.H1("8. Logs completos de cada etapa")
    for r in runs:
        A.H2(f"{STAGE_NAMES.get(r['stage'], r['stage'])} — corrida {r['run_id']}")
        A.mono((ROOT / r["log_file"]).read_text(encoding="utf-8"), size=6)
    A.save()
    print(f"Anexo generado: {OUT}")


if __name__ == "__main__":
    main()
