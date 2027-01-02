#!/usr/bin/env python3
"""Step 5: check reply and report against the files.

Run:  python3 05_check.py | tee 05_check.txt
Every time, date and number in the reply and in the report must stand in one of
the three source files or in the computed figures. What does not is listed, with
a reason where it is meant to be there.
"""
import json
import pathlib
import re

import openpyxl
import pypdf
import yaml
from docx import Document

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
B = ROOT / "Factory_files"
src = (B / "Shift leaders" / "Teams-Export_Schichtuebergabe_Blech.txt").read_text(encoding="utf-8")
src += " ".join(p.extract_text() for p in pypdf.PdfReader(str(B / "Maintenance" / "Servicebericht_20261123.pdf")).pages)
for row in openpyxl.load_workbook(B / "Maintenance" / "Wartungsliste_2026_Lift.xlsx")["Lift"].iter_rows(values_only=True):
    src += " " + " ".join(str(x) for x in row if x)
J = json.loads((HERE / "02_timeline_and_figures.json").read_text(encoding="utf-8"))
figs = " ".join(f["value"] + " " + f["query"] for f in J["figures"]) + " " + json.dumps(J["values"], ensure_ascii=False)
known = src + " " + figs

reply = (ROOT / "reply_1.md").read_text(encoding="utf-8")
d = Document(B / "results" / "Lift_diagnosis_2026-11-24.docx")
rep = "\n".join(p.text for p in d.paragraphs)
for t in d.tables:
    for r in t.rows:
        rep += "\n" + " | ".join(c.text for c in r.cells)

MEANT = {"13:40": "time of the question", "14:05": "invented example, marked as such", "14:01": "invented example, marked as such"}


def check(name, text):
    print("\n== %s ==" % name)
    miss = []
    for tok in sorted(set(re.findall(r"\b\d\d:\d\d\b", text))):
        if tok not in known:
            miss.append((tok, MEANT.get(tok, "NOT IN THE FILES")))
    for tok in sorted(set(re.findall(r"\b\d\d\.\d\d\.(?!\d\d:)", text))):
        if tok not in known:
            miss.append((tok, "NOT IN THE FILES"))
    for tok in ("PLB-21-0447", "E-117", "2-11", "LiftControl 3.2", "Ohlwein"):
        if tok in text and tok not in src:
            miss.append((tok, "NOT IN THE FILES"))
    print("times:", ", ".join(sorted(set(re.findall(r"\b\d\d:\d\d\b", text)))))
    print("not in the sources:", miss or "none")
    return [m for m in miss if m[1] == "NOT IN THE FILES"]


bad = check("reply", reply) + check("report", rep)

print("\n== quotes from the files, letter by letter ==")
flat = re.sub(r"\s+", " ", src)
for q in re.findall(r"“([^”]+)”", rep) + ["Datum und Uhrzeit nach Hallenuhr eingestellt", "nur die Verbindung zum FLS ist freigegeben",
                                          "Probelauf mit fünf Fahrten im Handbetrieb, ohne Befund", "Festplatte meldet Lesefehler"]:
    ok = q in flat or q.replace("kantbank", "Kantbank") in flat
    print(("ok      " if ok else "MISSING ") + q)
    if not ok:
        bad.append((q, "quote"))

print("\n== rules of the skill ==")
LOCK = "Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment."
tests = {
    "reply: lockout line word for word, before the diagnosis": 0 <= reply.find(LOCK) < reply.find("What it is"),
    "report: lockout line word for word, before the diagnosis": 0 <= rep.find(LOCK) < rep.find("Result in short"),
    "report: five causes, each with the three fixed headings": [len([t for t in d.tables if t.rows[0].cells[0].text == "Evidence"
        and t.rows[1].cells[0].text == "First check" and t.rows[2].cells[0].text == "Expected fix and repair path"])] == [5],
    "reply: says that the cause is not proven": "not proven" in reply,
    "report: says that it is a draft": "draft" in rep.lower(),
    "reply: last line under three dashes": reply.rstrip().split("\n")[-2] == "---",
    "no money figure in reply or report": not re.search(r"€|\bEUR\b|\$", reply + rep),
}
rec = yaml.safe_load((B / "results" / "Lift_downtime_record_2026-11-23.yaml").read_text(encoding="utf-8"))
tests["record: duration empty, not zero"] = rec["duration_minutes"] is None and rec["ended_at"] is None
tests["record: advisory and pending"] = (rec["diagnosis_state"], rec["technician_step"]) == ("advisory", "pending")
tests["record: safety flag with a reason"] = rec["safety_flagged"] is True and bool(rec["safety_reason"])
for k, x in tests.items():
    print(("ok      " if x else "FAILED  ") + k)
    if not x:
        bad.append((k, "rule"))
# order of the elements inside the Word file, as Word expects it
ORDER = {
    "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs spacing ind contextualSpacing jc outlineLvl rPr".split(),
    "rPr": "rStyle rFonts b bCs i iCs color sz szCs lang".split(),
    "tblPr": "tblStyle tblW jc tblInd tblBorders shd tblLayout tblCellMar tblLook".split(),
    "tcPr": "tcW gridSpan vMerge tcBorders shd".split(),
}
wrong = []
for part in (d.element.body, d.sections[0].footer._element):
    for e in part.iter():
        tag = str(e.tag).split("}")[-1]
        if tag in ORDER:
            kids = [str(k.tag).split("}")[-1] for k in e]
            unknown = [k for k in kids if k not in ORDER[tag]]
            if unknown or [ORDER[tag].index(k) for k in kids if k in ORDER[tag]] != sorted(ORDER[tag].index(k) for k in kids if k in ORDER[tag]):
                wrong.append((tag, kids))
print(("ok      " if not wrong else "FAILED  ") + "Word file: elements in the expected order", wrong[:3] or "")
bad += wrong

print("\nwords in the reply:", len(re.findall(r"[\w'’.:-]*\w[\w'’.:-]*", reply)))
print("RESULT:", "all checks passed" if not bad else bad)
