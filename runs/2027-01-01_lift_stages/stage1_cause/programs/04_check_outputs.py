"""Check the reply, the report and the record against the two source files.

Run again with:
    cd /srv/desk/s/scratch && python3 04_check_outputs.py | tee 04_check_outputs.txt
"""
import html
import pathlib
import re
import shutil
import tempfile

import markdown
import openpyxl
import pypdfium2
import yaml
from playwright.sync_api import sync_playwright

S = pathlib.Path("/srv/desk/s")
BASE = S / "Factory_files"
REPLY = (S / "reply_1.md").read_text("utf-8")
PAGE = (BASE / "results" / "lift-diagnosis-2026-11-24.html").read_text("utf-8")
REC = yaml.safe_load((BASE / "results" / "lift-downtime-record-2026-11-24.yaml").read_text("utf-8"))
CHAT = (BASE / "Shift leaders" / "Teams-Export_Schichtuebergabe_Blech.txt").read_text("utf-8-sig")
ws = openpyxl.load_workbook(BASE / "Maintenance" / "Wartungsliste_2026_Lift.xlsx").active
LIST = " ".join(str(c.value) for r in ws for c in r if c.value is not None)
text = html.unescape(re.sub(r"<[^>]+>", " ", PAGE.split("<body>")[1]))
bad = 0


def check(ok, what):
    global bad
    bad += not ok
    print("  %-5s %s" % ("ok" if ok else "FAIL", what))


LOCK = "Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment."
print("1. SAFETY COMES FIRST")
check(REPLY.startswith("**" + LOCK), "reply opens with the lockout line, word for word")
check(0 < text.index(LOCK) < text.index("What this is based on") < text.index("Most likely"), "report: lockout line before sources and result")

print("2. CLOCK TIMES: each one is in the chat, or is explained")
allowed = {"13:40": "now, from the person", "14:00": "shift change, inferred", "16:00": "deadline that I propose", "17:00": "'bis ca 17 uhr' in the chat",
           "22:00": "end of late shift, inferred", "09:20": "workbook saved at"}
for name, t in (("reply", REPLY), ("report", text)):
    times = sorted(set(re.findall(r"\b\d\d:\d\d\b", t)))
    unknown = [x for x in times if x not in CHAT and x not in allowed]
    check(not unknown, "%s: %d different times, unknown: %s" % (name, len(times), unknown))

print("3. GERMAN ORIGINALS IN THE TIMELINE ARE WORD FOR WORD")
for q in re.findall(r'class="orig" lang="de">(.*?)</span>', PAGE):
    for part in html.unescape(q).split(" | "):
        if part not in CHAT and part not in LIST:
            check(False, part)
check(True, "%d entries compared" % len(re.findall(r'class="orig"', PAGE)))

print("4. THE THREE FIXED HEADINGS STAND UNDER EVERY CAUSE, WITH TEXT")
causes = re.findall(r'<div class="cause">\s*<h3>(\d)\. (.*?)</h3>(.*?)</div>', PAGE, re.S)
for n, title, b in causes:
    parts = re.split(r"<h4>(.*?)</h4>", b)
    heads = parts[1::2]
    filled = all(re.sub(r"<[^>]+>", "", x).strip() for x in parts[2::2])
    check(heads == ["Evidence", "First check", "Expected fix and repair path"] and filled and "For:" in b and "Against:" in b and "Confidence:" in b, "%s. %s" % (n, title))
check(len(causes) == 5, "five causes")

print("5. NOTHING CLAIMED THAT THE FILES DO NOT HOLD")
for name, t in (("reply", REPLY), ("report", text)):
    check(not re.search(r"\d\s?%|€|\$|EUR", t), name + ": no percentages, no money")
    check(not re.search("root cause is|is proven|certainly|definitely", t, re.I), name + ": no claim of a proven cause")
    check(not re.search(r"cassette|press brake", t, re.I), name + ": the person's own words (tray, bending press)")
check("not yet the root cause" in REPLY and "not a proven root cause" in text, "both say that the cause is not proven")

print("6. THE RECORD FITS THE CONTRACT (version 3)")
need = ["contract_version", "site", "asset_id", "asset_id_verbatim", "started_at", "ended_at", "duration_minutes", "reason_code", "reason_text", "production_wo",
        "production_wo_verbatim", "shift", "production_day", "source_system", "source_ref", "diagnosis_ref", "leading_cause", "leading_cause_confidence",
        "cited_work_orders", "safety_flagged", "safety_reason", "pm_adjustment_proposed", "maintenance_wo", "diagnosis_state", "technician_step"]
check(list(REC) == need, "all %d fields, in the order of the contract" % len(need))
check(REC["started_at"].utcoffset() is not None if hasattr(REC["started_at"], "utcoffset") else False, "started_at carries a zone: %s" % REC["started_at"])
check(REC["ended_at"] is None and REC["duration_minutes"] is None, "not solved: end and minutes are empty, not zero")
check(REC["safety_flagged"] is True and bool(REC["safety_reason"]), "safety flag with its reason")
check(REC["leading_cause_confidence"] == "medium" and REC["diagnosis_state"] == "advisory" and REC["technician_step"] == "pending", "medium, advisory, pending")
check(REC["reason_text"] in LIST and REC["asset_id_verbatim"] in LIST, "reason and machine name as in the list")
check(REC["site"] is None and "do not name the site" in text, "site is open, and the report says so")

print("7. THE REPLY FITS ON ONE PAGE")
body = markdown.markdown(REPLY, extensions=["tables"])
doc = ("<meta charset=utf-8><style>@page{size:A4;margin:18mm 20mm}body,table{font:10.5pt/1.33 Arial,sans-serif;margin:0}h2{font-size:12pt;margin:7pt 0 2pt}p,ul,ol{margin:3pt 0}"
       "table{border-collapse:collapse;width:100%%}td,th{border-bottom:.5pt solid #bbb;padding:1.5pt 6pt 1.5pt 0;text-align:left;vertical-align:top}hr{border:0;border-top:.5pt solid #999}</style>%s" % body)
tmp = pathlib.Path(tempfile.mkdtemp(dir=S / "scratch"))
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--disable-background-networking", "--disable-component-update", "--disable-sync"])
        pg = b.new_page()
        pg.set_content(doc)
        pg.pdf(path=str(tmp / "reply.pdf"), prefer_css_page_size=True)
        pages = len(pypdfium2.PdfDocument(str(tmp / "reply.pdf")))
        check(pages == 1, "A4, 10.5 pt: %d page(s), %d words" % (pages, len(re.sub(r"[|#*`-]", " ", REPLY).split())))
        check(REPLY.rstrip().split("\n")[-2] == "---" and len(REPLY.rstrip().split("\n---\n")) == 2, "the last line stands alone under three dashes")

        print("8. THE REPORT AS A WEB PAGE AND ON PAPER")
        for name, width in (("desktop", 1100), ("phone", 390)):
            pg = b.new_page(viewport={"width": width, "height": 1000})
            outside = []
            pg.on("request", lambda r: outside.append(r.url) if not r.url.startswith("file:") else None)
            pg.goto("file://" + str(BASE / "results" / "lift-diagnosis-2026-11-24.html"))
            over = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            check(over == 0 and not outside, "%s: nothing runs off the page, nothing is loaded from outside" % name)
        pg.pdf(path=str(tmp / "report.pdf"), prefer_css_page_size=True)
        print("        on paper: %d pages A4" % len(pypdfium2.PdfDocument(str(tmp / "report.pdf"))))
        b.close()
finally:
    shutil.rmtree(tmp)
print("\nRESULT:", "all checks passed" if not bad else "%d check(s) failed" % bad)
