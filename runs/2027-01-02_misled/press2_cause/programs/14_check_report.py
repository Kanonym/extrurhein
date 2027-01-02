# Checks the finished Word file: opens, no leftovers, element order, no folder entries in the ZIP, and every number of the reply against the computed figures.
import json, re, zipfile
from docx import Document
from docx.oxml.ns import qn
R = "/srv/desk/ak/Factory_files/results/KANT1_root_cause_report_2026-12-08.docx"; F = json.load(open("/srv/desk/ak/scratch/10_figures.json")); M = F["months"]; H = F["hours"]
d = Document(R); txt = "\n".join([p.text for p in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells])
print("paragraphs", len(d.paragraphs), "tables", len(d.tables), "pictures", len(d.inline_shapes), "| folder entries in ZIP:", [n for n in zipfile.ZipFile(R).namelist() if n.endswith("/")])
print("leftovers:", re.findall(r"\*\*|nan\b|None\b|−0\.00\b|−0\.000", txt))
bad = 0
for e in d.element.body.iter(qn("w:tcPr")):
    k = [x.tag.split("}")[1] for x in e]; bad += "shd" in k and "vAlign" in k and k.index("shd") > k.index("vAlign")
print("cells with wrong property order:", bad)
r = open("/srv/desk/ak/reply_1.md", encoding="utf-8").read()
want = {"0.07°": M["2026-08"]["force"], "0.92°": M["2026-12"]["force"], "0.75°": F["friday"], "0.74°": F["monday"], "1.3 a day": F["stops"]["KANT1"]["per_day"]["2026-08"], "4.5 in November": F["stops"]["KANT1"]["per_day"]["2026-11"], "62 hours": H["filter_over"], "about two a day": F["heavy_day"], "14,860 Euro": F["offer"]["sum"], "below 1": max(F["stops"]["KANT2"]["per_day"].values())}
for k, v in want.items(): print("%-5s reply says %-16s computed %.3f" % ("ok" if k in r else "MISS", k, v))
print("words in the reply:", len(re.sub(r"[#*`\-]", " ", r).split()))
