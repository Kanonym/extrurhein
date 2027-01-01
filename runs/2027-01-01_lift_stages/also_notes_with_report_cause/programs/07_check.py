#!/usr/bin/env python3
"""Last check of what goes out. Run: python3 07_check.py | tee 07_check.txt"""
import hashlib, html, json, os, pathlib, re
import yaml
from playwright.sync_api import sync_playwright
import pypdf
M = pathlib.Path("/srv/desk/m"); S = M / "scratch"; RES = M / "Factory_files/results"
ok = True
def say(name, good, more=""):
    global ok; ok &= bool(good); print(("OK   " if good else "FAIL ") + name + (" | " + str(more) if more != "" else ""))

# 1. input files untouched since the first read
first = dict(re.findall(r"^FILE (.+?) \| \d+ bytes \| sha256 (\w+)", (S / "01_dump_files.txt").read_text(encoding="utf-8"), re.M))
now = {str(p.relative_to(M / "Factory_files")): hashlib.sha256(p.read_bytes()).hexdigest()[:16]
       for p in (M / "Factory_files").rglob("*") if p.is_file() and "results" not in p.parts}
say("input files unchanged", first == now, "%d files" % len(now))

# 2. every clock time, date and duration in the texts exists in a source or in the computed file
D = json.loads((S / "02_timeline.json").read_text(encoding="utf-8"))
src = (S / "01_dump_files.txt").read_text(encoding="utf-8")
import pdfplumber                                                      # the text of the service report is not in the dump
with pdfplumber.open(M / "Factory_files/Maintenance/Servicebericht_20261123.pdf") as pdf:
    src += "\n" + "\n".join(q.extract_text() for q in pdf.pages)
known_t = set(re.findall(r"\b\d\d:\d\d\b", src)) | {"13:40"}
known_d = set(re.findall(r"\b\d\d\.\d\d\.", src))
known_dur = {m for v in D["figures"].values() for m in re.findall(r"\d+ h \d\d min|\d+ min", v["value"])}
reply = (M / "reply_1.md").read_text(encoding="utf-8")
rep_file = next(RES.glob("*.html")); page = rep_file.read_text(encoding="utf-8")
report = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<style>.*?</style>", " ", page, flags=re.S)))
example = {"10:00", "09:55", "10:05"}                                  # the example, labelled "not a measurement"
axis = {"%d:00" % h for h in range(15, 24)}                            # hours on the picture
for name, text in (("reply", reply), ("report", report)):
    t = set(re.findall(r"\b\d\d:\d\d\b", text)) - known_t - example - axis
    d = set(re.findall(r"\b\d\d\.\d\d\.", text)) - known_d
    u = set(re.findall(r"\d+ h \d\d min|\b\d+ min\b", text)) - known_dur
    say("%s: times, dates, durations all have a source" % name, not (t or d or u), (t, d, u) if (t or d or u) else "")
say("report: example is labelled", "Example, not a measurement" in report)
say("report: three headings for every cause", page.count("<h4>Evidence</h4>") == page.count("<h4>First check</h4>") == page.count("<h4>Expected fix and repair path</h4>") == 5)
say("report: nothing loaded from outside", not re.findall(r'(?:src|href)="http', page))

# 3. order and form of the reply
say("reply opens with the lockout line", reply.lstrip("*").startswith("Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment."))
tail = reply.rstrip("\n").split("\n---\n")
say("reply ends with one line under three dashes", len(tail) == 2 and "\n" not in tail[1].strip())
say("no long dashes, no emoji", not re.search(r"[\u2013\u2014\U0001F300-\U0001FAFF\u2600-\u27BF]", reply))
paths = re.findall(r"`(/srv/[^`]+)`", reply)
say("files named in the reply exist", all(pathlib.Path(p).is_file() for p in paths), paths)
rec = yaml.safe_load(next(RES.glob("*.yaml")).read_text(encoding="utf-8"))
say("record: open, not zero; advisory", rec["ended_at"] is None and rec["duration_minutes"] is None and rec["diagnosis_state"] == "advisory")

# 4. does it fit on one page? plain A4, 11 pt, 2 cm margin
def md(t):
    out, tbl, lst = [], False, None
    def inl(x):
        x = html.escape(x, quote=False); x = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", x); return re.sub(r"`(.+?)`", r"<code>\1</code>", x)
    for l in t.splitlines():
        if tbl and not l.startswith("|"): out.append("</table>"); tbl = False
        k = "ul" if l.startswith("- ") else "ol" if re.match(r"\d+\. ", l) else None
        if lst and k != lst: out.append("</%s>" % lst); lst = None
        if l.startswith("|"):
            if not tbl: out.append("<table>"); tbl = True
            if not re.match(r"^\|[-| ]+\|$", l): out.append("<tr>" + "".join("<td>%s</td>" % inl(c.strip()) for c in l.strip("|").split("|")) + "</tr>")
        elif l.startswith("### "): out.append("<h3>%s</h3>" % inl(l[4:]))
        elif k:
            if not lst: out.append("<%s>" % k); lst = k
            out.append("<li>%s</li>" % inl(re.sub(r"^(- |\d+\. )", "", l)))
        elif l == "---": out.append("<hr>")
        elif l.strip(): out.append("<p>%s</p>" % inl(l))
    return "\n".join(out)
(S / "preview" / "tmp").mkdir(parents=True, exist_ok=True)
os.environ["TMPDIR"] = str(S / "preview" / "tmp")              # the browser's short-lived files stay in this folder
doc = ("<!DOCTYPE html><meta charset=utf-8><style>@page{size:A4;margin:20mm}body{font:11pt/1.35 Arial,sans-serif;margin:0}p,ul,ol{margin:0 0 5pt}h3{font-size:12pt;margin:8pt 0 3pt}"
       "td{padding:1pt 12pt 1pt 0;vertical-align:top}table{margin-bottom:5pt}li{margin-bottom:2pt}ul,ol{padding-left:16pt}code{font-size:9pt;overflow-wrap:anywhere}</style>" + md(reply))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); pg = b.new_page()
    pg.set_content(doc); pg.pdf(path=str(S / "preview/reply.pdf"), prefer_css_page_size=True); b.close()
n = len(pypdf.PdfReader(S / "preview/reply.pdf").pages)
print("reply: %d words, %d page(s) of plain A4 at 11 pt" % (len(re.findall(r"\b[\w'.:-]+\b", reply)), n))
say("reply fits on one page", n == 1)
print("\nALL OK" if ok else "\nSOMETHING FAILED")
