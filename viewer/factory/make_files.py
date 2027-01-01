"""python3 viewer/factory/make_files.py  ->  viewer/factory/data/*.js
Turns every file of out/company into something a browser can show, so that the page can open all of them without a server and without a database.

One script per place (a SharePoint site, an order on the file server, a mailbox), loaded when somebody opens it, and index.js with all names.
PDFs become small drawings, Excel and CSV become tables, mails and texts stay text. Long files are cut, with the number of lines left out.
"""
import base64, collections, email, glob, html, io, json, os, re, shutil, sys
from email import policy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from words import FOLDER, SITE_EN, what
here = os.path.dirname(os.path.abspath(__file__)); CO = os.path.normpath(f"{here}/../../out/company"); OUT = f"{here}/data"
ROWS, LINES = 60, 60                       # how much of a table or a text is shown
KEEP = {}                                  # path -> words: lines with these words are shown even if they stand further down (filled by asks.py)


def area(p):
    """the script a file goes into"""
    a = p.split("/")
    if a[0] == "SharePoint": return "sp-" + a[1]
    if a[0] == "Postfaecher": return "mail-" + a[1]
    if a[0] == "SAP_Exporte": return "sap"
    if a[0] == "FLS_MES_Export": return "mes"
    if a[0] == "Fileserver_fs01": return "fs-" + ("E" if a[2].startswith("E-") else a[2] if a[1] == "Auftraege" else a[1])
    return "top"


# ---------------------------------------------------------------- PDF pages as small drawings
def svg(path):
    import pdfplumber
    out = []
    with pdfplumber.open(path) as d:
        when = d.metadata.get("CreationDate", "")
        for pg in d.pages[:3]:
            if pg.images: out.append(picture(path, pg.page_number - 1)); continue
            W, H = float(pg.width), float(pg.height); s = []; n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
            def col(c):
                if c is None: return "#000"
                c = [float(x) for x in (c if isinstance(c, (list, tuple)) else [c])]
                if len(c) == 1: c = c * 3
                if len(c) == 4: c = [(1 - x) * (1 - c[3]) for x in c[:3]]
                return "#" + "".join(f"{round(x * 255):02x}" for x in c)
            for r in pg.rects:
                fill = col(r["non_stroking_color"]) if r.get("fill") else "none"; edge = f' stroke="{col(r["stroking_color"])}" stroke-width="{n(r["linewidth"] or .5)}"' if r.get("stroke") else ""
                if fill != "none" or edge: s.append(f'<rect x="{n(r["x0"])}" y="{n(r["top"])}" width="{n(r["width"])}" height="{n(r["height"])}" fill="{fill}"{edge}/>')
            for l in pg.lines: s.append(f'<path d="M{n(l["x0"])} {n(l["top"] if l["pts"][0][1] == l["top"] or l["top"] == l["bottom"] else l["bottom"])}L{n(l["x1"])} {n(l["bottom"] if l["pts"][0][1] == l["top"] or l["top"] == l["bottom"] else l["top"])}" stroke="{col(l["stroking_color"])}" stroke-width="{n(l["linewidth"] or .5)}"/>')
            for c in pg.curves:
                pts = c["pts"]; f = col(c["non_stroking_color"]) if c.get("fill") else "none"
                s.append(f'<path d="M{"L".join(n(x) + " " + n(y) for x, y in pts)}" fill="{f}" stroke="{col(c["stroking_color"]) if c.get("stroke") else "none"}" stroke-width="{n(c["linewidth"] or .5)}"/>')
            for up in (True, False):
                w = pg.filter(lambda o: o["object_type"] == "char" and o["upright"] == up)
                if not w.chars: continue
                if up:
                    for x in w.extract_words(keep_blank_chars=True, use_text_flow=False, x_tolerance=1.5, extra_attrs=["fontname", "size", "non_stroking_color"]):
                        b = ' font-weight="700"' if "Bold" in x["fontname"] else ""; i = ' font-style="italic"' if "Oblique" in x["fontname"] or "Italic" in x["fontname"] else ""; k = col(x["non_stroking_color"]); base = x["bottom"] - x["size"] * .21
                        s.append(f'<text x="{n(x["x0"])}" y="{n(base)}" font-size="{n(x["size"])}"{b}{i}{"" if k in ("#000", "#000000") else f""" fill="{k}" """.rstrip()}>{html.escape(x["text"], quote=False)}</text>')
                else:
                    g = collections.defaultdict(list)
                    for c in w.chars: g[round(c["x0"])].append(c)
                    for L in g.values():
                        L.sort(key=lambda c: -c["bottom"]); a = L[0]; s.append(f'<text transform="translate({n(a["x1"] - a["size"] * .21)} {n(a["bottom"])}) rotate(-90)" font-size="{n(a["size"])}">{html.escape("".join(c["text"] for c in L), quote=False)}</text>')
            ys = sorted(o["bottom"] for k in ("chars", "rects", "lines", "curves") for o in getattr(pg, k) if o["bottom"] - o["top"] < H * .8); end = next((a for a, b in zip(ys, ys[1:] + [H]) if b - a > 130 and a > 90), H - 26) + 26      # the empty rest of a page is left out
            out.append(f'<svg viewBox="0 0 {n(W)} {n(min(end, H))}" font-family="Helvetica,Arial,sans-serif">{"".join(s)}</svg>')
    m = re.search(r"(\d{4})(\d\d)(\d\d)(\d\d)(\d\d)", when or ""); return out, "-".join(m.groups()[:3]) + " " + ":".join(m.groups()[3:]) if m else ""


def picture(path, k):
    """a scanned page stays a picture"""
    import pypdfium2
    im = pypdfium2.PdfDocument(path)[k].render(scale=1.15).to_pil().convert("L"); b = io.BytesIO(); im.save(b, "WEBP", quality=42); return dict(w=base64.b64encode(b.getvalue()).decode())


# ---------------------------------------------------------------- tables, mails, texts
def cut(L, need, most, head=1):
    """the first lines, and the lines that hold the words in need with two neighbours; a number stands for lines left out"""
    if len(L) <= (90 if need else most): return L                     # a short file stays whole, its lines are only marked
    want = set(range(min(most, len(L))))
    for w in need:
        for i, x in enumerate(L):
            if w in (x if isinstance(x, str) else ";".join(str(c) for c in x)): want |= {j for j in range(i - 2, i + 3) if head <= j < len(L)}
    if need and len(L) > most: want = {i for i in want if i < 12 or any(abs(i - j) <= 2 for w in need for j, x in enumerate(L) if w in (x if isinstance(x, str) else ";".join(str(c) for c in x)))}
    out, last = [], -1
    for i in sorted(want):
        if i - last > 1: out.append(i - last - 1)
        out.append(L[i]); last = i
    if last < len(L) - 1: out.append(len(L) - 1 - last)
    return out


def view(p):
    """(what the page shows, day of the last change)"""
    f = f"{CO}/{p}"; e = p.rsplit(".", 1)[-1].lower(); need = KEEP.get(p, ())
    if e == "pdf": v, d = svg(f); return dict(v=v), d
    if e == "eml":
        m = email.message_from_bytes(open(f, "rb").read(), policy=policy.default); d = m["Date"].datetime if m["Date"] else None
        if not d: return dict(m=[str(m["From"] or ""), str(m["To"]), "not sent, a draft", str(m["Subject"]), m.get_body(("plain",)).get_content().strip(), [a.get_filename() for a in m.iter_attachments()]]), ""
        return dict(m=[str(m["From"]), str(m["To"]), f"{d:%d.%m.%Y %H:%M}", str(m["Subject"]), m.get_body(("plain",)).get_content().strip(), [a.get_filename() for a in m.iter_attachments()]]), f"{d:%Y-%m-%d %H:%M}"
    if e == "xlsx":
        from openpyxl import load_workbook
        w = load_workbook(f); T = []
        for s in w:
            R = [["" if c is None else str(c) for c in r] for r in s.iter_rows(values_only=True)]
            while R and not any(R[-1]): R.pop()
            T.append([s.title, cut(R, need, ROWS)])
        return dict(t=T), f"{w.properties.modified:%Y-%m-%d %H:%M}"
    if e == "docx":
        import docx
        d = docx.Document(f); B = []
        for b in d.element.body.iterchildren():
            if b.tag.endswith("}p"): t = "".join(x.text or "" for x in b.iter() if x.tag.endswith("}t")); st = b.find(".//{*}pStyle"); t and B.append([("h" if st is not None and re.search("ead|itle|itel", st.values()[0]) else "p"), t])
            elif b.tag.endswith("}tbl"): B.append(["t", [["".join(x.text or "" for x in c.iter() if x.tag.endswith("}t")) for c in r.iter("{*}tc")] for r in b.iter("{*}tr")]])
        return dict(d=B), f"{d.core_properties.modified:%Y-%m-%d %H:%M}"
    raw = open(f, "rb").read(); s = raw.decode("utf-8") if e in ("md",) or p.startswith("SharePoint") else raw.decode("cp1252", "replace")
    if e == "csv": return dict(t=[["", cut([x.split(";") for x in s.splitlines()], need, ROWS)]]), "2026-11-20 14:00"
    return dict(x=cut(s.splitlines(), need, LINES, 0)), ""


def write():
    import contextlib, logging
    logging.disable(logging.WARNING); shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT); A = collections.defaultdict(dict); I = collections.defaultdict(list)
    for r, D, F in os.walk(CO):
        D.sort()
        for n in sorted(F):
            p = os.path.relpath(os.path.join(r, n), CO); v, d = view(p); A[area(p)][p] = v; I[os.path.dirname(p)].append([n, os.path.getsize(f"{CO}/{p}"), d, what(p, v["m"][3] if "m" in v else None)])
    # a program, a drawing or a station file of an order was last changed when the order was released
    free = {p.split("/")[2]: next(x[2] for x in I[p] if x[2]) for p in I if p.startswith("Fileserver_fs01/Auftraege/") and p.count("/") > 2 and any(x[2] for x in I[p])}
    def order(p):                    # a program belongs to the order in its head, whatever folder it lies in
        m = re.search(rb"AUFTRAG ([^\s)]+)", open(f"{CO}/{p}", "rb").read(300)) if p.endswith(".nc") else None; return m.group(1).decode() if m else p.split("/")[2]
    for p, L in I.items():
        for x in L:
            m = re.search(r"Import_(\d{4})(\d\d)(\d\d)", x[0])
            x[2] = x[2] or ("-".join(m.groups()) + " 02:00" if m else free.get(order(f"{p}/{x[0]}"), "") if p.startswith("Fileserver_fs01/Auftraege/") else "2026-11-20 14:00")
    js = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    for a, v in A.items(): open(f"{OUT}/{a}.js", "w", encoding="utf-8").write(f"FILE_({js(a)},{{\n" + ",\n".join(f"{js(k)}:{js(x)}" for k, x in v.items()) + "\n});\n")
    open(f"{OUT}/index.js", "w", encoding="utf-8").write("INDEX_({\n" + ",\n".join(f"{js(k)}:{js([area(k + '/x')] + [v])}" for k, v in sorted(I.items())) + "\n}," + js(FOLDER | SITE_EN) + ");\n")
    n = sum(map(len, I.values())); print(n, "files in", len(A) + 1, "scripts,", round(sum(os.path.getsize(x) for x in glob.glob(f"{OUT}/*.js")) / 1e6, 1), "MB; largest:", *sorted(((os.path.getsize(x) // 1000, os.path.basename(x)) for x in glob.glob(f"{OUT}/*.js")), reverse=True)[:4]); return n


if __name__ == "__main__":
    sys.path.insert(0, here)
    import asks
    KEEP.update(asks.keep()); write()
