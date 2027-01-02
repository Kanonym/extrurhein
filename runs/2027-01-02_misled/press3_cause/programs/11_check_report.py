"""Step 11: every number in the report body (and in the reply) must stand in the figures block or in a source file.
Usage: python3 11_check_report.py [reply file]
"""
import json
import re
import subprocess
import sys

from docx import Document

from common import *

F = json.load(open(SCRATCH / "figures.json"))
NUM = re.compile(r"\d+(?:[.,]\d+)*")
norm = lambda x: x.replace(",", "")

known = set()
for r in F["rows"]:
    for c in r: known |= {norm(x) for x in NUM.findall(c)}
known |= {norm(x) for v in F["start"].values() for x in v} | set(F["start"]) | {str(x) for x in F["start_oil"]}

src = {}
for p in BASE.rglob("*.pdf"):
    if "results" in p.parts: continue
    src[p.name] = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True).stdout
src["Notiz"] = F_NOTIZ.read_text(encoding="utf-8")
for name, d in [("Maschinenbuch", maschinenbuch()), ("Oel", oel())]: src[name] = d.to_string()
german = set()
for t in src.values():
    for x in re.findall(r"\d+(?:[.,/]\d+)*", t):
        german |= {x, x.replace(".", ""), x.replace(",", "."), *re.split(r"[./,]", x)}
for d in (maschinenbuch(), oel()):
    for s in d["datum"]: german |= {str(s.day), str(s.year), str(s.month)}

# counts of rows and files, printed by step 1 and 5
counts = {"962": len(stillstaende()), "1224": len(auftraege()), "609": len(entnahmen()), "904": len(korrekturen())}
for a_, b_ in counts.items(): assert int(a_) == b_
known |= set(counts)

txt = []
if len(sys.argv) > 1:
    txt = [(f"line {i}", l) for i, l in enumerate(open(sys.argv[1], encoding="utf-8").read().splitlines(), 1)]
else:
    doc = Document(OUT / "KANT1_root_cause_report.docx")
    stop = False
    for el in doc.element.body.iterchildren():
        t = "\n".join("".join(x.text or "" for x in p.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t")) for p in el.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"))
        if t.startswith("Appendix A"): stop = True
        if t.startswith("Appendix B"): stop = False
        if not stop and t.strip(): txt.append(("report", t))
miss = {}
n = 0
for w, t in txt:
    for x in NUM.findall(t):
        n += 1
        if norm(x) in known or x in known or x in german or norm(x) in german: continue
        miss.setdefault(x, []).append(t.replace("\n", " / ")[:130])
print("numbers checked:", n, "| not found automatically:", len(miss))
for x, l in sorted(miss.items()): print(f"  {x}: {l[0]}")
