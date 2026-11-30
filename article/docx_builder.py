"""Utilidades para construir documentos Word a partir de la plantilla de la
Revista 3i conservando sus estilos (Arial 12, interlineado 1,5, títulos
centrados, tablas APA 7 y notas)."""
from __future__ import annotations

import copy
import re

from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import parse_xml
from docx.oxml.ns import qn

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
NSDECL = f'xmlns:w="{W}" xmlns:m="{M}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
FONT_RPR = '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>'


def esc(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def clear_content(p):
    """Deja el párrafo solo con sus propiedades (w:pPr)."""
    for ch in list(p):
        if ch.tag != qn("w:pPr"):
            p.remove(ch)


def base_rpr(p):
    """rPr de referencia: el de la marca de párrafo o el de la primera corrida."""
    r = p.find(f".//{qn('w:r')}/{qn('w:rPr')}")
    if r is None:
        r = p.find(f"{qn('w:pPr')}/{qn('w:rPr')}")
    return copy.deepcopy(r) if r is not None else parse_xml(f'<w:rPr {NSDECL}>{FONT_RPR}</w:rPr>')


def _set_flag(rpr, tag, on):
    el = rpr.find(qn(tag))
    if on is None:
        return
    if on:
        if el is None:
            el = rpr.makeelement(qn(tag), {})
            rpr.append(el)
        if el.get(qn("w:val")) is not None:
            del el.attrib[qn("w:val")]
    else:
        if el is not None:
            rpr.remove(el)
        if tag in ("w:b", "w:i"):
            off = rpr.makeelement(qn(tag), {qn("w:val"): "0"})
            rpr.append(off)


def _reorder_rpr(rpr):
    """El esquema exige un orden concreto de los hijos de w:rPr."""
    order = ["rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps", "strike", "dstrike", "outline",
             "shadow", "emboss", "imprint", "noProof", "snapToGrid", "vanish", "webHidden", "color", "spacing",
             "w", "kern", "position", "sz", "szCs", "highlight", "u", "effect", "bdr", "shd", "fitText",
             "vertAlign", "rtl", "cs", "em", "lang", "eastAsianLayout", "specVanish", "oMath"]
    kids = list(rpr)
    for k in kids:
        rpr.remove(k)
    kids.sort(key=lambda e: order.index(e.tag.split("}")[1]) if e.tag.split("}")[1] in order else 99)
    for k in kids:
        rpr.append(k)


def make_run(text, rpr_template, bold=None, italic=None, highlight=None, sup=False, color=None):
    rpr = copy.deepcopy(rpr_template)
    for t in ("w:bCs", "w:iCs"):
        el = rpr.find(qn(t))
        if el is not None:
            rpr.remove(el)
    _set_flag(rpr, "w:b", bold)
    _set_flag(rpr, "w:i", italic)
    for el in rpr.findall(qn("w:spacing")):
        rpr.remove(el)
    if highlight:
        rpr.append(rpr.makeelement(qn("w:highlight"), {qn("w:val"): highlight}))
    if sup:
        rpr.append(rpr.makeelement(qn("w:vertAlign"), {qn("w:val"): "superscript"}))
    if color:
        for el in rpr.findall(qn("w:color")):
            rpr.remove(el)
        rpr.append(rpr.makeelement(qn("w:color"), {qn("w:val"): color}))
    _reorder_rpr(rpr)
    r = parse_xml(f'<w:r {NSDECL}/>')
    r.append(rpr)
    t = parse_xml(f'<w:t {NSDECL} xml:space="preserve">{esc(text)}</w:t>')
    r.append(t)
    return r


TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|\[\[.+?\]\])")


def fill(p, text, rpr=None, base_bold=None, base_italic=None):
    """Rellena el párrafo con texto con marcado mínimo:
    **negrita**, *cursiva*, [[resaltado amarillo para completar]]."""
    rpr = rpr if rpr is not None else base_rpr(p)
    clear_content(p)
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**"):
            p.append(make_run(part[2:-2], rpr, bold=True, italic=base_italic))
        elif part.startswith("[["):
            p.append(make_run(part[2:-2], rpr, bold=base_bold, italic=base_italic, highlight="yellow"))
        elif part.startswith("*"):
            p.append(make_run(part[1:-1], rpr, bold=base_bold, italic=True))
        else:
            p.append(make_run(part, rpr, bold=base_bold, italic=base_italic))
    return p


def clone(proto, text=None, **kw):
    p = copy.deepcopy(proto)
    for bm in p.findall(f".//{qn('w:bookmarkStart')}") + p.findall(f".//{qn('w:bookmarkEnd')}"):
        bm.getparent().remove(bm)
    if text is not None:
        fill(p, text, rpr=base_rpr(proto), **kw)
    return p


def add_hyperlink(doc, p, url, text, rpr_template):
    rid = doc.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = parse_xml(f'<w:hyperlink {NSDECL} r:id="{rid}" w:history="1"/>')
    rpr = copy.deepcopy(rpr_template)
    rpr.insert(0, rpr.makeelement(qn("w:rStyle"), {qn("w:val"): "Hipervnculo"}))
    for el in rpr.findall(qn("w:color")):
        rpr.remove(el)
    _reorder_rpr(rpr)
    r = parse_xml(f'<w:r {NSDECL}/>')
    r.append(rpr)
    r.append(parse_xml(f'<w:t {NSDECL} xml:space="preserve">{esc(text)}</w:t>'))
    h.append(r)
    p.append(h)


def page_break_paragraph():
    return parse_xml(f'<w:p {NSDECL}><w:r><w:br w:type="page"/></w:r></w:p>')


# ----------------------------------------------------------------------------
# Tablas APA 7 (bordes superior, bajo encabezado e inferior; sin verticales)
# ----------------------------------------------------------------------------
def apa_table(headers, rows, widths, font_sz=18, align=None, bold_first_col=False, total_width=None, keep_together=True):
    """Tabla APA 7. Con keep_together=True (tablas cortas) la tabla no se parte entre páginas."""
    align = align or (["left"] + ["center"] * (len(headers) - 1))
    tw = total_width or sum(widths)
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)

    def cell(text, w, jc, bold=False, top=False, bottom=False, italic=False, keep=True):
        b = []
        if top:
            b.append('<w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>')
        if bottom:
            b.append('<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>')
        borders = f"<w:tcBorders>{''.join(b)}</w:tcBorders>" if b else ""
        runs = []
        for part in TOKEN.split(str(text)):
            if not part:
                continue
            bb, ii, tx = bold, italic, part
            if part.startswith("**"):
                bb, tx = True, part[2:-2]
            elif part.startswith("*"):
                ii, tx = True, part[1:-1]
            runs.append(f'<w:r><w:rPr>{FONT_RPR}{"<w:b/>" if bb else ""}{"<w:i/>" if ii else ""}'
                        f'<w:color w:val="000000"/><w:sz w:val="{font_sz}"/><w:szCs w:val="{font_sz}"/></w:rPr>'
                        f'<w:t xml:space="preserve">{esc(tx)}</w:t></w:r>')
        return (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{borders}<w:vAlign w:val="center"/></w:tcPr>'
                f'<w:p><w:pPr>{"<w:keepNext/>" if keep else ""}<w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/>'
                f'<w:jc w:val="{jc}"/></w:pPr>{"".join(runs)}</w:p></w:tc>')

    xml = [f'<w:tbl {NSDECL}><w:tblPr><w:tblW w:w="{tw}" w:type="dxa"/><w:tblInd w:w="100" w:type="dxa"/>'
           '<w:tblLayout w:type="fixed"/>'
           '<w:tblCellMar><w:left w:w="60" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar>'
           f'<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>'
           f'</w:tblPr><w:tblGrid>{grid}</w:tblGrid>']
    xml.append('<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>' + "".join(
        cell(h, w, "center" if i else align[0], bold=True, top=True, bottom=True) for i, (h, w) in enumerate(zip(headers, widths))) + "</w:tr>")
    for k, row in enumerate(rows):
        last = k == len(rows) - 1
        xml.append('<w:tr><w:trPr><w:cantSplit/></w:trPr>' + "".join(
            cell(v, w, align[i], bold=(bold_first_col and i == 0), bottom=last, keep=(not last and keep_together))
            for i, (v, w) in enumerate(zip(row, widths))) + "</w:tr>")
    xml.append("</w:tbl>")
    return parse_xml("".join(xml))


# ----------------------------------------------------------------------------
# Ecuaciones OMML (Editor de ecuaciones de Word)
# ----------------------------------------------------------------------------
def m_r(text, italic=True):
    sty = "" if italic else '<m:rPr><m:sty m:val="p"/></m:rPr>'
    return f'<m:r>{sty}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t xml:space="preserve">{esc(text)}</m:t></m:r>'


def m_f(num, den):
    return f"<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>"


def m_sub(base, sub):
    return f"<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>"


def m_d(inner, beg="(", end=")"):
    return f'<m:d><m:dPr><m:begChr m:val="{beg}"/><m:endChr m:val="{end}"/></m:dPr><m:e>{inner}</m:e></m:d>'


def equation_paragraph(omml_inner: str, number: int):
    """Ecuación centrada con número entre corchetes a la derecha (tabulación)."""
    return parse_xml(
        f'<w:p {NSDECL}><w:pPr><w:tabs><w:tab w:val="center" w:pos="4680"/><w:tab w:val="right" w:pos="9360"/></w:tabs>'
        f'<w:spacing w:before="120" w:after="120" w:line="360" w:lineRule="auto"/></w:pPr>'
        f'<w:r><w:rPr>{FONT_RPR}<w:sz w:val="24"/></w:rPr><w:tab/></w:r>'
        f'<m:oMath>{omml_inner}</m:oMath>'
        f'<w:r><w:rPr>{FONT_RPR}<w:sz w:val="24"/></w:rPr><w:tab/><w:t>[{number}]</w:t></w:r></w:p>')
