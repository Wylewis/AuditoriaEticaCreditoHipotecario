"""Gráficos NATIVOS y editables de Word (requisito de la Revista 3i: "no pegar
capturas; al dar clic deben activarse las funciones de la gráfica").

Se construye el gráfico con python-pptx (que genera el XML DrawingML del gráfico
y el libro de Excel incrustado con los datos), se le da formato y luego se
traslada la parte del gráfico y su libro de Excel al paquete .docx. En Word,
"Editar datos" abre la hoja con los valores reales.
"""
from __future__ import annotations

import copy
import itertools

from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import parse_xml
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_AXIS_CROSSES, XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_TICK_LABEL_POSITION
from pptx.util import Emu, Pt

# Paleta categórica validada (dataviz, modo claro): azul, naranja, aqua
SERIES = [RGBColor(0x2A, 0x78, 0xD6), RGBColor(0xEB, 0x68, 0x34), RGBColor(0x1B, 0xAF, 0x7A)]
INK = RGBColor(0x0B, 0x0B, 0x0B)
INK2 = RGBColor(0x52, 0x51, 0x4E)
GRID = RGBColor(0xD9, 0xD9, 0xD6)
FONT = "Arial"
_counter = itertools.count(1)

C_NS = "http://schemas.openxmlformats.org/drawingml/2006/chart"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
CT_CHART = "application/vnd.openxmlformats-officedocument.drawingml.chart+xml"
CT_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
RT_PACKAGE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/package"


def _style_text(tf_owner, size=9, color=INK, bold=False):
    f = tf_owner.font
    f.name, f.size, f.bold = FONT, Pt(size), bold
    f.color.rgb = color


def build_bar_chart(categories, series: dict, *, horizontal=False, number_format='0%', axis_max=None,
                    axis_min=None, width_cm=16.0, height_cm=8.0, data_labels=True, label_format=None,
                    gap_width=60, overlap=-10, legend=True, axis_title=None, reference_line=None):
    """Devuelve (chart_xml_bytes, xlsx_bytes, cx, cy) para un gráfico de barras agrupadas."""
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    cd = CategoryChartData(number_format=number_format)
    cd.categories = categories
    for name, vals in series.items():
        cd.add_series(name, vals)
    ctype = XL_CHART_TYPE.BAR_CLUSTERED if horizontal else XL_CHART_TYPE.COLUMN_CLUSTERED
    cx, cy = Emu(int(width_cm * 360000)), Emu(int(height_cm * 360000))
    gf = slide.shapes.add_chart(ctype, 0, 0, cx, cy, cd)
    ch = gf.chart
    ch.has_title = False
    ch.font.name, ch.font.size = FONT, Pt(9)
    ch.font.color.rgb = INK
    ch.has_legend = legend and len(series) > 1
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
        _style_text(ch.legend, 9, INK2)
    plot = ch.plots[0]
    plot.gap_width = gap_width
    plot.overlap = overlap if len(series) > 1 else 0
    for i, s in enumerate(plot.series):
        s.format.fill.solid()
        s.format.fill.fore_color.rgb = SERIES[i % len(SERIES)]
        s.format.line.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        s.format.line.width = Pt(0.75)
        s.invert_if_negative = False
    if data_labels:
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.number_format = label_format or number_format
        dl.number_format_is_linked = False
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
        _style_text(dl, 8, INK2)
    va = ch.value_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = GRID
    va.major_gridlines.format.line.width = Pt(0.5)
    va.format.line.fill.background()
    va.tick_labels.number_format = number_format
    va.tick_labels.number_format_is_linked = False
    _style_text(va.tick_labels, 8, INK2)
    if axis_max is not None:
        va.maximum_scale = axis_max
    if axis_min is not None:
        va.minimum_scale = axis_min
    if axis_title:
        va.has_title = True
        va.axis_title.text_frame.text = axis_title
        _style_text(va.axis_title.text_frame.paragraphs[0], 8, INK2)
    ca = ch.category_axis
    ca.format.line.color.rgb = INK2
    ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    _style_text(ca.tick_labels, 8, INK)
    if horizontal:
        ca.reverse_order = True
        ca.crosses = XL_AXIS_CROSSES.MAXIMUM
    xml = _positive_axis_ids(ch.part.blob)
    xlsx = ch.part.chart_workbook.xlsx_part.blob
    return xml, xlsx, int(cx), int(cy)


def _positive_axis_ids(xml: bytes) -> bytes:
    """python-pptx genera identificadores de eje negativos; el esquema OOXML exige
    enteros sin signo. Se reasignan de forma consistente."""
    import re
    text = xml.decode("utf-8")
    ids = {}

    def sub(m):
        v = m.group(2)
        if v not in ids:
            ids[v] = str(500000001 + len(ids) * 1000)
        return f'{m.group(1)}"{ids[v]}"'
    return re.sub(r'(<c:(?:axId|crossAx) val=)"(-?\d+)"', sub, text).encode("utf-8")


def insert_chart(doc, paragraph, chart_xml: bytes, xlsx: bytes, cx: int, cy: int, name: str):
    """Inserta el gráfico en `paragraph` (un párrafo del documento) como objeto inline."""
    n = next(_counter)
    pkg = doc.part.package
    chart_part = Part(PackURI(f"/word/charts/chart_ia{n}.xml"), CT_CHART, b"", pkg)
    xlsx_part = Part(PackURI(f"/word/embeddings/Microsoft_Excel_Worksheet_ia{n}.xlsx"), CT_XLSX, xlsx, pkg)
    x_rid = chart_part.relate_to(xlsx_part, RT_PACKAGE)
    root = etree.fromstring(chart_xml)
    ext = root.find(f"{{{C_NS}}}externalData")
    if ext is None:
        ext = etree.SubElement(root, f"{{{C_NS}}}externalData")
        etree.SubElement(ext, f"{{{C_NS}}}autoUpdate").set("val", "0")
    ext.set(f"{{{R_NS}}}id", x_rid)
    chart_part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    rid = doc.part.relate_to(chart_part, RT.CHART)
    doc_pr_id = 9000 + n
    drawing = parse_xml(
        '<w:r xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        f'xmlns:c="{C_NS}" xmlns:r="{R_NS}">'
        '<w:rPr><w:noProof/></w:rPr><w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
        '<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{doc_pr_id}" name="{name}" descr="{name}"/><wp:cNvGraphicFramePr/>'
        '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/chart">'
        f'<c:chart r:id="{rid}"/></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
    paragraph._p.append(drawing)
    return rid


def build_line_chart(categories, series: dict, *, number_format="0.000", width_cm=16.0, height_cm=6.5,
                     axis_min=None, axis_max=None, axis_title=None):
    """Gráfico de líneas nativo (para curvas de entrenamiento): líneas de 2 pt, sin marcadores."""
    from pptx.enum.chart import XL_MARKER_STYLE
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    cd = CategoryChartData(number_format=number_format)
    cd.categories = categories
    for name, vals in series.items():
        cd.add_series(name, vals)
    cx, cy = Emu(int(width_cm * 360000)), Emu(int(height_cm * 360000))
    ch = slide.shapes.add_chart(XL_CHART_TYPE.LINE, 0, 0, cx, cy, cd).chart
    ch.has_title = False
    ch.font.name, ch.font.size = FONT, Pt(9)
    ch.has_legend = len(series) > 1
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
        _style_text(ch.legend, 9, INK2)
    for i, s in enumerate(ch.plots[0].series):
        s.format.line.color.rgb = SERIES[i % len(SERIES)]
        s.format.line.width = Pt(2)
        s.smooth = False
        s.marker.style = XL_MARKER_STYLE.NONE
    va = ch.value_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = GRID
    va.format.line.fill.background()
    va.tick_labels.number_format = number_format
    va.tick_labels.number_format_is_linked = False
    _style_text(va.tick_labels, 8, INK2)
    if axis_min is not None:
        va.minimum_scale = axis_min
    if axis_max is not None:
        va.maximum_scale = axis_max
    if axis_title:
        va.has_title = True
        va.axis_title.text_frame.text = axis_title
        _style_text(va.axis_title.text_frame.paragraphs[0], 8, INK2)
    ca = ch.category_axis
    ca.format.line.color.rgb = INK2
    _style_text(ca.tick_labels, 8, INK)
    xml = _positive_axis_ids(ch.part.blob)
    return xml, ch.part.chart_workbook.xlsx_part.blob, int(cx), int(cy)
