"""Shared helpers for the 8D: looking up quotes in the case files, and writing tables, texts and source numbers into Word.
Used by 16_build_8d.py. Nothing in here holds a case number."""
import re, subprocess, collections, email, email.policy
import openpyxl, docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

B = "/srv/cases/holes/CNC3_holes/"
MR = "Measuring room/"
INK, MUTE = RGBColor(0x1A, 0x1D, 0x21), RGBColor(0x5A, 0x62, 0x6B)
LINE = "C3C9D0"
nb = lambda x: re.sub(r"\b(WK|DH|KF|FA|S)-(\d{4})", "\\1\u2011\\2", x)      # part number that must not split at the line end

# ------------------------------------------------------------ quotes
_cache = {}; found = [0]
def lines(path):
    if path not in _cache:
        p = B + path; e = p.rsplit(".", 1)[-1]
        if e == "pdf": t = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True, check=True).stdout.splitlines()
        elif e == "xlsx": t = [" | ".join("" if c is None else str(c) for c in r) for r in openpyxl.load_workbook(p).active.iter_rows(values_only=True)]
        elif e == "docx": t = [x.text for x in docx.Document(p).paragraphs]
        elif e == "eml": t = email.message_from_bytes(open(p, "rb").read(), policy=email.policy.default).get_content().splitlines()
        else:
            raw = open(p, "rb").read()
            try: t = raw.decode("utf-8").splitlines()
            except UnicodeDecodeError: t = raw.decode("latin-1").splitlines()
        _cache[path] = [" ".join(x.split()) for x in t]
    return _cache[path]
def quote(path, q, ctx=None):
    """q may hold ' … ' for words left out; the pieces must stand in one line, or q must run on over a line break."""
    for l in lines(path):
        if ctx and ctx not in l: continue
        pos = 0
        for piece in q.split(" … "):
            i = l.find(piece, pos)
            if i < 0: break
            pos = i + len(piece)
        else: found[0] += 1; return q
    if " … " not in q and not ctx and q in " ".join(lines(path)): found[0] += 1; return q
    raise SystemExit("quote not found: %s | %s" % (path, q))
def Y(r, note=""):
    """r: a row of measurements.csv; quotes the value and the verdict of the Y position"""
    return (r["file"], quote(MR + r["file"], "%s %s" % (r["Y"], r["Y_verdict"]), "Position Aufnahmebohrung Y") + note, False)
def Q(path, *qs, ctx=None):
    return (path, "; ".join(quote(MR + path if re.match(r"\d{8}_[A-Z]{2}-", path) else path, q, ctx) for q in qs), False)
def N(where, words): return (where, words, True)          # computed, counted or searched: slanted

# ------------------------------------------------------------ Word
class Paper:
    def __init__(self, doc, body=10.5):
        self.doc, self.body, self.nums = doc, body, collections.OrderedDict()
        se = doc.settings.element
        before = {qn("w:" + x) for x in ("writeProtection", "view", "zoom", "removePersonalInformation", "removeDateAndTime", "doNotDisplayPageBoundaries", "displayBackgroundShape", "printPostScriptOverText", "printFractionalCharacterWidth", "printFormsData", "embedTrueTypeFonts", "embedSystemFonts", "saveSubsetFonts", "saveFormsData", "mirrorMargins", "alignBordersAndEdges", "bordersDoNotSurroundHeader", "bordersDoNotSurroundFooter", "gutterAtTop")}
        at = max([i for i, e in enumerate(se) if e.tag in before] + [-1]) + 1
        for k, tag in enumerate(("w:hideSpellingErrors", "w:hideGrammaticalErrors")):
            if se.find(qn(tag)) is None: se.insert(at + k, OxmlElement(tag))
    def ref(self, p, key, size):
        n = self.nums.setdefault(key, len(self.nums) + 1)
        h = OxmlElement("w:hyperlink"); h.set(qn("w:anchor"), "src%d" % n); h.set(qn("w:history"), "1")
        r = p.add_run("[%d]" % n); r.font.size = Pt(size); r.font.color.rgb = MUTE; r.font.bold = False
        p._p.remove(r._r); h.append(r._r); p._p.append(h)
    @staticmethod
    def put(p, text):
        r = p.add_run()
        for i, piece in enumerate(text.split("\u2011")):
            if i: r._r.append(OxmlElement("w:noBreakHyphen"))
            for part in re.split(r"([\t\n])", piece):
                if part in ("\t", "\n"): r._r.append(OxmlElement("w:tab" if part == "\t" else "w:br"))
                elif part: r.add_text(part)
        return r
    def rich(self, p, text, size=None, bold=False, color=None):
        """**bold** and {key} for a source number"""
        for tok in re.split(r"(\*\*.+?\*\*|\{[^}]+\})", text):
            if not tok: continue
            if tok[0] == "{": self.ref(p, tok[1:-1], (size or self.body) - 2); continue
            r = self.put(p, tok.strip("*") if tok.startswith("**") else tok); r.bold = True if (bold or tok.startswith("**")) else None
            if size: r.font.size = Pt(size)
            if color is not None: r.font.color.rgb = color
        return p
    def para(self, text, st="Normal", **k): return self.rich(self.doc.add_paragraph(style=st), text, **k)
    @staticmethod
    def shade(cell, hexcol):
        s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hexcol); cell._tc.get_or_add_tcPr().append(s)
    def table(self, widths, header=None, size=9, pad=40, box=False):
        t = self.doc.add_table(rows=0, cols=len(widths)); t.alignment = WD_TABLE_ALIGNMENT.LEFT; t.autofit = False
        pr = t._tbl.tblPr
        for tag in ("w:tblW", "w:tblBorders", "w:tblCellMar", "w:tblLayout"):
            e = pr.find(qn(tag))
            if e is not None: pr.remove(e)
        w = OxmlElement("w:tblW"); w.set(qn("w:w"), str(int(sum(widths) * 567))); w.set(qn("w:type"), "dxa")
        b = OxmlElement("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            x = OxmlElement("w:" + side); on = side in ("top", "bottom", "insideH") or box
            x.set(qn("w:val"), "single" if on else "nil"); x.set(qn("w:sz"), "4"); x.set(qn("w:space"), "0"); x.set(qn("w:color"), LINE); b.append(x)
        m = OxmlElement("w:tblCellMar")
        for side, v in (("top", pad), ("left", 70), ("bottom", pad), ("right", 70)):
            x = OxmlElement("w:" + side); x.set(qn("w:w"), str(v)); x.set(qn("w:type"), "dxa"); m.append(x)
        lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed")
        st = pr.find(qn("w:tblStyle")); jc = pr.find(qn("w:jc")); look = pr.find(qn("w:tblLook"))
        for e in list(pr): pr.remove(e)
        for e in (st, w, jc, b, lay, m, look):
            if e is not None: pr.append(e)
        for gc, wd in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths): gc.set(qn("w:w"), str(int(wd * 567)))
        t._w, t._size = widths, size
        if header:
            r = self.row(t, header, bold=True, fill="E9EDF2"); h = OxmlElement("w:tblHeader"); r._tr.get_or_add_trPr().append(h)
            for c in r.cells: c.paragraphs[0].paragraph_format.keep_with_next = True
        return t
    def row(self, t, cells, bold=False, fill=None, keep=False, italic=(), span=False):
        r = t.add_row(); cs = OxmlElement("w:cantSplit"); r._tr.get_or_add_trPr().append(cs)
        rc = r.cells
        if span: rc[0].merge(rc[-1]); rc = [r.cells[0]]
        for i, (c, text) in enumerate(zip(rc, cells)):
            if not span: c.width = Cm(t._w[i])
            p = c.paragraphs[0]; pf = p.paragraph_format; pf.space_before = pf.space_after = Pt(0); pf.line_spacing = 1.05; pf.keep_with_next = keep
            if text is not None: self.rich(p, text, t._size, bold)
            if i in italic:
                for run in p.runs: run.italic = True
            if fill: self.shade(c, fill)
        return r
    def gap(self, pt=6): p = self.doc.add_paragraph(); p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = Pt(pt); return p
    def picture(self, path, width, name, descr, keep=True):
        p = self.doc.add_paragraph(); p.paragraph_format.keep_with_next = keep; p.paragraph_format.space_after = Pt(0)
        dp = p.add_run().add_picture(path, width=Cm(width))._inline.docPr; dp.set("name", name); dp.set("descr", descr)
    def frame(self, sec, head, foot):
        hp = sec.header.paragraphs[0]; hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT; self.rich(hp, head, 8.5, color=MUTE)
        fp = sec.footer.paragraphs[0]; self.rich(fp, foot + " Page ", 8.5, color=MUTE); self.field(fp, "PAGE"); self.rich(fp, " of ", 8.5, color=MUTE); self.field(fp, "NUMPAGES")
    @staticmethod
    def field(p, code):
        for typ in ("begin", "code", "separate", "t", "end"):
            r = p.add_run(); r.font.size = Pt(8.5); r.font.color.rgb = MUTE
            if typ in ("begin", "separate", "end"): x = OxmlElement("w:fldChar"); x.set(qn("w:fldCharType"), typ)
            elif typ == "t": x = OxmlElement("w:t"); x.text = "1"
            else: x = OxmlElement("w:instrText"); x.set(qn("xml:space"), "preserve"); x.text = " %s " % code
            r._r.append(x)
    def sources(self, ST, widths):
        """The table at the end: one line per file, statement and number joined over its lines."""
        unused = [k for k in ST if k not in self.nums]
        if unused: raise SystemExit("statements without a place in the text: %s" % unused)
        t = self.table(widths, ["No.", "Statement", "File", "Words or numbers there"], size=8.5, pad=28); n_rows = 0
        for key, n in self.nums.items():
            text, fn = ST[key]; src = fn()
            for i, (path, words, counted) in enumerate(src):
                r = self.row(t, [str(n) if i == 0 else None, nb(text) if i == 0 else None, path.replace("017_Werkzeugkopf", "017_\nWerkzeugkopf").replace("Export_Schicht", "Export_\nSchicht").replace("Betriebsanleitung_Kap", "Betriebsanleitung_\nKap"), nb(words)], keep=i < len(src) - 1, italic=(3,) if counted else ()); n_rows += 1
                for c in r.cells[:2]:
                    if len(src) > 1:
                        vm = OxmlElement("w:vMerge")
                        if i == 0: vm.set(qn("w:val"), "restart")
                        pr = c._tc.get_or_add_tcPr(); pr.insert(list(pr).index(pr.find(qn("w:tcW"))) + 1, vm)
                if i == 0:
                    bs, be = OxmlElement("w:bookmarkStart"), OxmlElement("w:bookmarkEnd")
                    for x in (bs, be): x.set(qn("w:id"), str(n))
                    bs.set(qn("w:name"), "src%d" % n); pp = r._tr.findall(qn("w:tc"))[0].find(qn("w:p")); pp.insert(1 if pp.pPr is not None else 0, bs); pp.append(be)
        return len(self.nums), n_rows
