#!/usr/bin/env python3
"""Builds the two Word files in results/ and the working record of the inquiry.

results/Intake_sheet_Brabant_20261126.docx
results/Mail_draft_Brabant_20261126.docx
plant-setup/open-work/ (the skill's folder-only place for a paused inquiry)

Run: python3 03_build_documents.py | tee 03_build_documents.txt
"""
import datetime as dt
import importlib.util
import pathlib
import re
import sys

import yaml
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.dont_write_bytecode = True
import case_content as C

RESULTS = C.CASE / "results"
# The plugin's own folder, as a full path. The first run of this program looked for it with a
# search pattern over the folder above; that is outside the limits of this session and was taken out.
PLUGIN = pathlib.Path("PLUGIN"
                      "")
NOW = dt.datetime(2026, 11, 26, 9, 0)
NAVY, GREY, LINE, HEAD, BAND = "1C2742", "5B6577", "C9CED8", "E9ECF2", "F4F6F9"
STATUS = {"g": "2E7248", "a": "A8641A", "r": "A93226"}
FONT = "Arial"
TOKEN = re.compile(r"(\*\*.+?\*\*|\{[gra]:[^}]+\}|\[\[[a-z0-9_,]+\]\])")
UNITS = r"(mm|h|HV|D)\b"
WORDS = r"(days|working|bars|pieces|screws|January|February|March|October|November|December)\b"
KEEP_WORDS = True            # off in the source table, where lines are short


# ---------------------------------------------------------------- small helpers
def rgb(h):
    return RGBColor.from_string(h)


def nb(s):
    """No line break between a number and its unit, or inside Pos 1."""
    s = re.sub(r"(\d) " + UNITS, "\\1\u00a0\\2", s)
    if KEEP_WORDS:
        s = re.sub(r"(\d) " + WORDS, "\\1\u00a0\\2", s)
    s = re.sub(r"(\d) %", "\\1\u00a0%", s)
    s = re.sub(r"(\d) / ([−\d])", "\\1\u00a0/\u00a0\\2", s).replace("ISO 2768 mK", "ISO\u00a02768\u00a0mK")
    return re.sub(r"\b(Pos|week|Week|question|Question|Ra|DZ2|Rev) (\d)", "\\1\u00a0\\2", s)


def set_font(style_or_run, size=None, bold=None, color=None):
    f = style_or_run.font
    f.name = FONT
    rpr = style_or_run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in list(rf.attrib):
        del rf.attrib[a]
    for a in ("ascii", "hAnsi", "cs", "eastAsia"):
        rf.set(qn("w:" + a), FONT)
    if size:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if color:
        f.color.rgb = rgb(color)


def lang(run, code):
    rpr = run._element.get_or_add_rPr()
    el = rpr.find(qn("w:lang"))
    if el is None:
        el = OxmlElement("w:lang")
        rpr.append(el)
    el.set(qn("w:val"), code)


def rich(par, text, size=None, color=None, bold=False):
    """**bold**, {g:Yes}, [[key,key]] -> runs. Keys become row numbers."""
    parts = [t for t in TOKEN.split(text) if t]
    for i, t in enumerate(parts):
        if i + 1 < len(parts) and parts[i + 1].startswith("[["):
            t = t.rstrip(" ") + "\u00a0"          # the row number stays with the last word
        if t.startswith("[["):
            nums = sorted(C.NUM[k] for k in t[2:-2].split(","))
            r = par.add_run("[" + ",\u00a0".join(map(str, nums)) + "]")
            r.font.size = Pt((size or 10) - 2)
            r.font.color.rgb = rgb(GREY)
            continue
        if t.startswith("**"):
            r = par.add_run(nb(re.sub(r"\*\*", "", t)))
            r.bold = True
        elif t.startswith("{"):
            r = par.add_run(nb(re.sub(r"[{}]", "", t)[2:]))
            r.bold = True
            r.font.color.rgb = rgb(STATUS[t[1]])
            if size:
                r.font.size = Pt(size)
            continue
        else:
            r = par.add_run(nb(t))
            if bold:
                r.bold = True
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = rgb(color)


def shade(cell, hex_):
    tcpr = cell._element.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hex_)
    va = tcpr.find(qn("w:vAlign"))
    if va is not None:                       # schema order: shd stands before vAlign
        va.addprevious(sh)
    else:
        tcpr.append(sh)


def new_table(doc, widths, borders=True, pad=45):
    t = doc.add_table(rows=0, cols=len(widths))
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    t.autofit = False
    pr = t._tbl.tblPr
    w = pr.find(qn("w:tblW"))
    if w is None:
        w = OxmlElement("w:tblW")
        pr.append(w)
    w.set(qn("w:type"), "dxa")
    w.set(qn("w:w"), str(int(sum(widths) * 567)))
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + edge)
        on = borders and edge in ("top", "bottom", "insideH")
        e.set(qn("w:val"), "single" if on else "nil")
        if on:
            e.set(qn("w:sz"), "4")
            e.set(qn("w:space"), "0")
            e.set(qn("w:color"), LINE)
        b.append(e)
    lay = pr.find(qn("w:tblLayout"))
    mar = OxmlElement("w:tblCellMar")
    for side, v in (("top", pad), ("left", 85), ("bottom", pad), ("right", 85)):
        e = OxmlElement("w:" + side)
        e.set(qn("w:w"), str(v))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    if lay is not None:
        lay.addprevious(b)
        lay.addnext(mar)
    else:
        pr.append(b)
        pr.append(mar)
    for i, cm in enumerate(widths):
        t.columns[i].width = Cm(cm)
    return t


def add_row(t, widths, header=False, keep=False):
    row = t.add_row()
    trpr = row._tr.get_or_add_trPr()
    trpr.append(OxmlElement("w:cantSplit"))
    if header:
        trpr.append(OxmlElement("w:tblHeader"))
    for i, cm in enumerate(widths):
        c = row.cells[i]
        c.width = Cm(cm)
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.keep_with_next = keep
    return row


def simple_table(doc, widths, head, rows, size=9, first_bold=False, mono_first=False):
    t = new_table(doc, widths)
    if head:
        r = add_row(t, widths, header=True, keep=True)
        for c, h in zip(r.cells, head):
            shade(c, HEAD)
            rich(c.paragraphs[0], h, size, NAVY, bold=True)
    for n, vals in enumerate(rows):
        r = add_row(t, widths, keep=(n == 0 and len(rows) > 1))
        for i, (c, v) in enumerate(zip(r.cells, vals)):
            rich(c.paragraphs[0], v, size, bold=(first_bold and i == 0))
    return t


def gap(doc, pt=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = Pt(pt)
    return p


def numbered(doc, items, keep=False):
    """A numbered list of its own, starting at 1."""
    num = doc.part.numbering_part.numbering_definitions._numbering
    base_id = doc.styles["List Number"].element.pPr.numPr.numId.val
    abstract = next(n for n in num.num_lst if n.numId == base_id).abstractNumId.val
    new = num.add_num(abstract)
    new.add_lvlOverride(ilvl=0).add_startOverride(1)
    for k, t in enumerate(items):
        p = doc.add_paragraph(style="List Number")
        np_ = p._p.get_or_add_pPr().get_or_add_numPr()
        np_.get_or_add_ilvl().val = 0
        np_.get_or_add_numId().val = new.numId
        p.paragraph_format.keep_with_next = keep and k < len(items) - 1
        rich(p, t)


def field(par, code, size=8):
    for kind, txt in (("begin", None), (None, code), ("separate", None), ("t", "1"), ("end", None)):
        r = par.add_run()
        r.font.size = Pt(size)
        r.font.color.rgb = rgb(GREY)
        if kind in ("begin", "separate", "end"):
            e = OxmlElement("w:fldChar")
            e.set(qn("w:fldCharType"), kind)
        elif kind == "t":
            e = OxmlElement("w:t")
            e.text = txt
        else:
            e = OxmlElement("w:instrText")
            e.set(qn("xml:space"), "preserve")
            e.text = txt
        r._element.append(e)


def base(title, subject, body=10):
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.0)
    s.top_margin, s.bottom_margin = Cm(2.0), Cm(1.8)
    s.header_distance = s.footer_distance = Cm(0.9)
    n = doc.styles["Normal"]
    set_font(n, body)
    n.paragraph_format.space_after = Pt(5)
    n.paragraph_format.space_before = Pt(0)
    n.paragraph_format.line_spacing = 1.1
    rpr = n._element.get_or_add_rPr()
    lg = OxmlElement("w:lang")
    lg.set(qn("w:val"), "en-GB")
    rpr.append(lg)
    for name, size, before, after in (("Title", 17, 0, 3), ("Heading 1", 12.5, 13, 4), ("Heading 2", 10, 8, 3)):
        st = doc.styles[name]
        set_font(st, size, True, NAVY)
        st.font.italic = False
        pf = st.paragraph_format
        pf.space_before, pf.space_after, pf.keep_with_next = Pt(before), Pt(after), True
        ppr = st._element.get_or_add_pPr()
        for b in ppr.findall(qn("w:pBdr")):
            ppr.remove(b)
    for name in ("List Bullet", "List Number"):
        set_font(doc.styles[name], body)
        doc.styles[name].paragraph_format.space_after = Pt(3)
    cp = doc.core_properties
    cp.title, cp.subject, cp.author, cp.last_modified_by = title, subject, "Claude, draft for S. Adler", "Claude"
    cp.comments, cp.keywords = "", ""
    cp.created = cp.modified = NOW
    cp.revision = 1
    st = doc.settings.element                # current Word layout, no compatibility mode
    for old in st.findall(qn("w:compat")):
        st.remove(old)
    comp = OxmlElement("w:compat")
    cs = OxmlElement("w:compatSetting")
    for a, v in (("name", "compatibilityMode"), ("uri", "http://schemas.microsoft.com/office/word"), ("val", "15")):
        cs.set(qn("w:" + a), v)
    comp.append(cs)
    anchor = next((st.find(qn("w:" + n)) for n in ("rsids", "themeFontLang", "clrSchemeMapping", "shapeDefaults", "decimalSymbol", "listSeparator")
                   if st.find(qn("w:" + n)) is not None), None)
    if anchor is not None:
        anchor.addprevious(comp)
    else:
        st.append(comp)
    return doc


def head_foot(doc, left, pages=True):
    s = doc.sections[0]
    p = s.header.paragraphs[0]
    rich(p, left, 8, GREY)
    if not pages:
        return
    f = s.footer.paragraphs[0]
    f.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rich(f, "Page ", 8, GREY)
    field(f, "PAGE")
    rich(f, " of ", 8, GREY)
    field(f, "NUMPAGES")


# ---------------------------------------------------------------- the intake sheet
def sheet():
    doc = base(C.TITLE, "Inquiry of 23 November 2026")
    head_foot(doc, "Internal. Intake sheet, Brabant Leidingen, 26 November 2026, draft")
    doc.add_paragraph(C.TITLE, style="Title")
    p = doc.add_paragraph()
    rich(p, C.SUB, 9, GREY)
    simple_table(doc, [2.6, 14.4], None, C.FACTS, first_bold=True)

    doc.add_heading("1  The answer", 1)
    simple_table(doc, [1.1, 6.2, 9.7], ["Pos", "They want", "Can we make it?"], C.ANSWER, 9.5)
    gap(doc)
    rich(doc.add_paragraph(), C.PROPOSAL)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    rich(p, C.ASK_LEAD)
    numbered(doc, C.ASK, keep=True)

    doc.add_heading("2  The date for Pos 1", 1)
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    rich(p, C.DATE_INTRO)
    simple_table(doc, [3.6, 6.7, 6.7], C.DATE_HEAD, C.DATE, first_bold=True)
    gap(doc)
    for t in C.DATE_NOTES:
        rich(doc.add_paragraph(style="List Bullet"), t)

    doc.add_heading("3  Open points", 1)
    doc.add_heading("Said in two ways, so somebody has to decide", 2)
    simple_table(doc, [2.1, 3.9, 3.9, 3.5, 3.6], C.TWO_HEAD, C.TWO, 8.5, first_bold=True)
    doc.add_heading("Never said, or not in the folder", 2)
    simple_table(doc, [6.9, 5.9, 4.2], C.NEVER_HEAD, C.NEVER, 8.5)

    doc.add_heading("4  Pos 1 against the drawing", 1)
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    rich(p, C.SPEC_INTRO)
    simple_table(doc, [6.0, 4.7, 6.3], C.SPEC_HEAD, C.SPEC, 8.5)
    gap(doc)
    rich(doc.add_paragraph(), C.SPEC_NOTE)

    doc.add_heading("5  Their purchasing conditions of 2026", 1)
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    rich(p, C.COND_INTRO)
    for t in C.COND_NOTES:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.keep_with_next = True
        rich(p, t)
    rich(doc.add_paragraph(), C.COND_END)

    doc.add_heading("6  In house, before the quote", 1)
    numbered(doc, C.HOUSE)

    doc.add_heading("7  Form fields for the quote step", 1)
    simple_table(doc, [3.7, 4.9, 4.1, 4.3], C.FORM_HEAD, C.FORM, 8.5)
    gap(doc)
    rich(doc.add_paragraph(), C.FORM_NOTE, 9)

    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
    sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.6)
    doc.add_heading("8  Where each statement comes from", 1)
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    rich(p, C.SRC_INTRO, 9)
    source_table(doc)
    out = RESULTS / "Intake_sheet_Brabant_20261126.docx"
    doc.save(out)
    return out


def source_table(doc):
    global KEEP_WORDS
    KEEP_WORDS = False
    W, S = [0.9, 8.6, 7.1, 9.1], 8.5
    t = new_table(doc, W, pad=26)
    r = add_row(t, W, header=True, keep=True)
    for c, h in zip(r.cells, C.SRC_HEAD):
        shade(c, HEAD)
        rich(c.paragraphs[0], h, S, NAVY, bold=True)

    def band(title):
        r = add_row(t, W, keep=True)
        m = r.cells[0].merge(r.cells[-1])
        shade(m, BAND)
        rich(m.paragraphs[0], title, S, NAVY, bold=True)

    def words(cell, frags, german):
        p = cell.paragraphs[0]
        for i, fr in enumerate(frags):
            if i:
                rich(p, " · ", S, GREY)
            run = p.add_run(fr[1:] if fr.startswith("=") else "“" + fr + "”")
            run.font.size = Pt(S)
            lang(run, "de-DE" if german else "en-GB")

    for title, rows in C.GROUPS:
        band(title)
        for key, st, srcs in rows:
            first = None
            for i, (file, place, frags) in enumerate(srcs):
                r = add_row(t, W, keep=(i < len(srcs) - 1))
                if i == 0:
                    first = r
                    rich(r.cells[0].paragraphs[0], str(C.NUM[key]), S)
                    rich(r.cells[1].paragraphs[0], st, S)
                p = r.cells[2].paragraphs[0]
                rich(p, file + ", ", S)
                rich(p, place, S, GREY)
                words(r.cells[3], frags, file in C.GERMAN)
            if len(srcs) > 1:
                first.cells[0].merge(r.cells[0])
                first.cells[1].merge(r.cells[1])
    band("Worked out from the rows above, so it stands in no file")
    for key, st, frm, how in C.WORKED:
        r = add_row(t, W)
        rich(r.cells[0].paragraphs[0], str(C.NUM[key]), S)
        rich(r.cells[1].paragraphs[0], st, S)
        nums = sorted(C.NUM[k] for k in frm)
        rich(r.cells[2].paragraphs[0], ("Worked out from row " if len(nums) == 1 else "Worked out from rows ") + ", ".join(map(str, nums)), S)
        rich(r.cells[3].paragraphs[0], how, S)
    band("Looked for and not found")
    for key, st, where, what in C.ABSENT:
        r = add_row(t, W)
        rich(r.cells[0].paragraphs[0], str(C.NUM[key]), S)
        rich(r.cells[1].paragraphs[0], st, S)
        rich(r.cells[2].paragraphs[0], where, S)
        rich(r.cells[3].paragraphs[0], what, S)
    KEEP_WORDS = True


# ---------------------------------------------------------------- the mail draft
def mail():
    doc = base("Mail draft to Brabant Leidingen", C.MAIL_SUBJECT, 10.5)
    head_foot(doc, "Draft for S. Adler, not sent", pages=False)
    for k, v in (("To", C.MAIL_TO), ("Subject", C.MAIL_SUBJECT)):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(1)
        rich(p, f"**{k}:** {v}")
    p.paragraph_format.space_after = Pt(12)
    ppr = p._element.get_or_add_pPr()
    bd = OxmlElement("w:pBdr")
    e = OxmlElement("w:bottom")
    for a, v in (("val", "single"), ("sz", "4"), ("space", "6"), ("color", LINE)):
        e.set(qn("w:" + a), v)
    bd.append(e)
    ppr.insert_element_before(bd, "w:shd", "w:tabs", "w:suppressAutoHyphens", "w:spacing", "w:ind", "w:jc", "w:rPr")
    for t in C.MAIL_OPEN:
        rich(doc.add_paragraph(), t)
    numbered(doc, C.MAIL_QUESTIONS)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    rich(p, C.MAIL_CLOSE[0])
    for t in C.MAIL_CLOSE[1:]:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        rich(p, t)
    out = RESULTS / "Mail_draft_Brabant_20261126.docx"
    doc.save(out)
    return out


# ---------------------------------------------------------------- the working record (skill contract, version 7)
def mail_text():
    lines = [C.plain(x) for x in C.MAIL_OPEN]
    lines += [f"{i}. {C.plain(q)}" for i, q in enumerate(C.MAIL_QUESTIONS, 1)]
    return "\n\n".join(lines) + "\n\n" + "\n".join(C.MAIL_CLOSE) + "\n"


MISSING_FROM = [(1, "the inquiry; our service report of 12 November 2026 names the regranulate"),
                (None, "their mail of 23 November 2026, which wants the conditions to apply"),
                (None, "their mails, or the missing pages of their conditions"),
                (2, "the inquiry, or our own drawing archive"),
                (1, "drawing SN-1907"),
                (1, "our own drawing archive"),
                (3, "their mail of 25 November 2026 announces it for next week")]


class NoAlias(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


def record():
    F, P = C.F, C.plain
    src = {k: "; ".join(f"{f}: {pl}" for f, pl, _ in s) for _, rows in C.GROUPS for k, _st, s in rows}
    note = f"; {C.DRW}: title block, Allgemeintoleranz"

    def spec(ch, nom, tol, basis, ref):
        return dict(characteristic=ch, nominal=nom, tolerance=tol, reading_basis=basis, source_ref=ref)

    common = dict(certifications_required=None, required_delivery=dt.date(2027, 1, 29), eau=None)
    lines = [
        dict(line_no=1, part_number="SN-1907", part_number_verbatim="SN-1907", description="Extruder screw 75 mm, for line M-19044",
             revision="B", quantities=[dict(qty=3, uom="each"), dict(qty=4, uom="each", note="price asked for in the first mail, open since the correction (question 2)")],
             material="1.8550, nitrided (list) or 1.8519, gas nitrided (drawing): open, question 1",
             specs=[spec("total length", "2910 mm", "ISO 2768 mK", "general_note", src["drw_len"] + note),
                    spec("flighted length", "2700 mm (36 D)", "ISO 2768 mK", "general_note", src["drw_len"] + note),
                    spec("outer diameter", "75 mm", "-0.10 / -0.14 mm", "printed_callout", src["drw_dia"]),
                    spec("nitriding depth", "0.5 mm", "+0.2 mm", "printed_callout", src["steel_drw"]),
                    spec("surface hardness", "900 HV", "minimum", "printed_callout", src["steel_drw"]),
                    spec("runout over the whole length", "0.04 (no unit printed)", "maximum", "printed_callout", src["drw_run"]),
                    spec("surface of the flights", "ground, Ra 0.4", "as printed", "printed_callout", src["drw_run"])],
             finish="gas nitrided, flights ground", **common, partial_delivery_wish="one screw before Christmas: not possible",
             geometry_inputs=[dict(name=C.DRW, type="drawing_pdf", revision="B", source_ref=src["drw_rev"])], geometry_path="C2",
             line_recommendation="bid", line_bid_decision="draft",
             field_sources=dict(part_number=src["p1_part"], quantities=src["p1_two"] + "; " + src["p1_three"],
                                material=src["steel_list"] + "; " + src["steel_drw"], required_delivery=src["delivery"], revision=src["drw_rev"])),
        dict(line_no=2, part_number="ZY-1907", part_number_verbatim="ZY-1907", description="Barrel 75 mm, for line M-19044", revision=None,
             quantities=[dict(qty=1, uom="each")], material="1.8550, nitrided", specs=[spec("bore", "75 mm", None, "from_text", src["p2_part"])],
             finish="nitrided", **common, geometry_inputs=[], geometry_path="none", line_recommendation=None, line_bid_decision="draft",
             field_sources=dict(part_number=src["p2_part"], quantities=src["p2_part"], material=src["p2_part"], required_delivery=src["delivery"])),
        dict(line_no=3, part_number=None, part_number_verbatim="sketch follows", description="Extruder screw 90 mm, length 3450 mm, for their second line, other make",
             revision=None, quantities=[dict(qty=1, uom="each")], material="as Pos 1 (so the same open point)",
             specs=[spec("total length", "3450 mm", None, "from_text", src["p3_part"] + "; " + src["p3_len"]),
                    spec("outer diameter", "90 mm", None, "from_text", src["p3_part"])],
             finish=None, **common, geometry_inputs=[dict(name="text in list and third mail", type="text_spec", revision=None, source_ref=src["p3_part"] + "; " + src["p3_len"])],
             geometry_path="A", line_recommendation="no_bid", line_bid_decision="draft",
             field_sources=dict(description=src["p3_part"], quantities=src["p3_part"], material=src["p3_part"], required_delivery=src["delivery"])),
    ]
    rec = dict(
        contract_version=7, site="ExtruRhein GmbH (the files name no site)", customer="Brabant Leidingen B.V.",
        contact="@@CONTACT@@", rfq_reference=None, received_at="2026-11-23T09:12:00+01:00", response_deadline=dt.date(2026, 12, 4),
        supersedes_rfq=None, payment="within 90 days after receipt of goods and invoice (their conditions, 8.1)", freight=None, packaging=None,
        liability="dates binding; 1 % of the order value per calendar day of delay, at most 15 % (their conditions, 7.1 and 7.2)",
        source_documents=[dict(name=C.M1, type="eml", pages=None), dict(name=C.LIST, type="xlsx", pages=1), dict(name=C.DRW, type="pdf", pages=1),
                          dict(name=C.M2, type="eml", pages=None), dict(name=C.M3, type="eml", pages=None),
                          dict(name=C.COND, type="pdf", pages=1, note="page 2 of 4; not attached to any of the three mails")],
        field_sources=dict(customer=src["mails"], contact=src["mails"], received_at=src["mails"], response_deadline=src["price"],
                           payment=src["c_pay"], liability=src["c_late"]),
        line_items=lines,
        missing_register=[dict(line_no=n, field=P(a), why_it_matters=P(b), should_have_come_from=w, settled_by=P(c))
                          for (n, w), (a, b, c) in zip(MISSING_FROM, C.NEVER)],
        ambiguous_register=[dict(line_no=n, field=a, values_found=[dict(value=P(x), source_ref=src[kx]), dict(value=P(y), source_ref=src[ky])], why_it_matters=w)
                            for n, kx, ky, (a, x, y, w, _who) in zip((1, 1, 1, 2), ("steel_list", "p1_two", "delivery", "p2_part"),
                                                                     ("steel_drw", "p1_three", "p1_xmas", "p2_ok"), C.TWO)],
        open_questions="@@MAIL@@",
        recommendation="partial", recommendation_provisional=True,
        recommendation_reasoning=[
            "Line 1 fits every length and diameter limit. Three 75 mm screws in 1.8550 were finished in October and November 2026 (orders 000000205208, 000000205279, 000000205306).",
            f"Line 1 can be kept for 29 January 2027 only in 1.8550 and with the order by 7 December 2026: back from hardening on {F['back3'].isoformat()}, {F['days_left']} working days left.",
            "Line 2 is not scored: no drawing in the package, and our service found the old barrel in order.",
            "Line 3 is outside the length limit of turning, hardening and measuring.",
            "No plant profile is set up. The check used Planning/Maschinen_und_Grenzen_2026.xlsx and the DZ2 plan.",
            "No cost history and no earlier quotes in the folder. The recommendation rests on capability and dates alone."],
        constraint_violations=[
            dict(line=3, constraint="largest length, DZ2", requested="3450 mm", plant_capability="3000 mm", source=src["dz2"], is_hard_disqualifier=True),
            dict(line=3, constraint="largest length, outside hardening shop", requested="3450 mm", plant_capability="3200 mm", source=src["hard"], is_hard_disqualifier=True),
            dict(line=3, constraint="largest length, measuring room", requested="3450 mm", plant_capability="3000 mm", source=src["meas"], is_hard_disqualifier=True),
            dict(line=1, constraint="one screw before Christmas", requested="before 24 December 2026",
                 plant_capability=f"not possible: at the hardening shop by {F['xmas_in'].isoformat()} needed", source=src["hard_days"] + "; " + src["plan"], is_hard_disqualifier=False),
            dict(line=1, constraint="29 January 2027 in steel 1.8519", requested="2027-01-29",
                 plant_capability=f"back from hardening on {F['alt_back'].isoformat()} at the earliest", source=src["st8519"] + "; " + src["hard_days"] + "; " + src["plan"], is_hard_disqualifier=False)],
        would_change_recommendation=[
            dict(question="1, steel for Pos 1", line=1, becomes="1.8519: no bid for 29 January 2027; bid only for a later date"),
            dict(question="2, number and split delivery", line=1, becomes="4 pieces: bid, but the fourth after 29 January. One piece enough on 29 January: bid with less risk"),
            dict(question="3, is the barrel needed", line=2, becomes="yes: size check with drawing ZY-1907, then bid or no bid; no: the line falls away"),
            dict(question="4, regranulate with sand", line=1, becomes="yes: Engineering checks an armoured screw first, then line 1 is scored again"),
            dict(question="5, complete conditions", line="all", becomes="bid only if the terms for late delivery and payment are settled")],
        hard_disqualifier_stopped=False, hard_disqualifier_note="line 3 only; no questions were drafted for it, lines 1 and 2 go on",
        inquiry_state="open", stale_since=None, answers_received=[], bid_decision_state="draft", bid_decision_by=None, bid_decision_at=None,
        bid_decision_basis=None, bid_decision_reset=None, questions_sent_at=None, questions_sent_by=None, paused_at_step=4,
        waiting_on="estimator: Gate 1, send the open questions", gates_passed=[])
    text = yaml.dump(rec, Dumper=NoAlias, allow_unicode=True, sort_keys=False, width=1000)
    text = text.replace("'@@CONTACT@@'", "{ name: J. Verhoeven, email: %s, phone: null }" % C.MAIL_TO)
    block = "|\n" + "\n".join(("  " + l) if l else "" for l in mail_text().rstrip("\n").splitlines())
    text = text.replace("'@@MAIL@@'", block)
    assert yaml.safe_load(text)["open_questions"].strip() == mail_text().strip()
    path = C.CASE / C.RECORD_REL
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def open_line():
    """One line in the skill's list of open inquiries, written with the skill's own script."""
    script = PLUGIN / "shared/scripts/plant_setup.py"
    spec = importlib.util.spec_from_file_location("plant_setup", script)
    ps = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ps)
    stale, k = dt.date(2026, 11, 23), 0
    while k < 5:                      # default of the skill: 5 business days from receipt, not set by the plant
        stale += dt.timedelta(1)
        k += stale.weekday() < 5
    line = ("- BRABANT-20261123 | Brabant Leidingen | file: inquiries/brabant-leidingen-20261123.intake.txt | paused_at_step: 4 | "
            f"waiting_on: estimator: Gate 1, send the open questions | stale_after: {stale.isoformat()} | bid_decision_state: draft")
    return ps.put("Open inquiries", line, "BRABANT-20261123", company="ExtruRhein GmbH", by="customer-inquiry-intake",
                  cwd=str(C.CASE), when=NOW.replace(tzinfo=dt.timezone(dt.timedelta(hours=1))))



if __name__ == "__main__":
    RESULTS.mkdir(exist_ok=True)
    print("intake sheet:", sheet())
    print("mail draft:  ", mail())
    print("record:      ", record())
    print("open line:   ", open_line())
    print("statements in the source table:", len(C.NUM), "of which from a file:", sum(len(r) for _, r in C.GROUPS),
          "worked out:", len(C.WORKED), "looked for and not found:", len(C.ABSENT))
    for k, n in C.NUM.items():
        print(f"  {n:>2}  {k}")
    print("\n--- mail as plain text ---\n" + mail_text())
    print("words in the mail:", len(mail_text().split()))
