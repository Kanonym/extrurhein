#!/usr/bin/env python3
"""Step 2: is there any transport in the five files?

Lists EVERY word with a digit in it, from every cell, line and sentence, and
says what it is. Then runs the searches that would find a transport: a tray
number, a transport or order number, a "from ... to ..." pair, a run with a
start and an end. Changes nothing.

Run:  python3 02_search_transports.py | tee 02_search_transports.txt
"""
import collections
import pathlib
import re

import openpyxl
import pdfplumber

ROOT = pathlib.Path("/srv/desk/n/Factory_files")
CHAT = ROOT / "Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt"
REPORT = ROOT / "Maintenance/Servicebericht_20261123.pdf"
BOOKS = [ROOT / "Maintenance/Wartungsliste_2026_Lift.xlsx",
         ROOT / "IT/Aenderungen_FLS_2026.xlsx",
         ROOT / "IT/Rechnerliste_Blech.xlsx"]

pieces = []   # (file, place, text)
for n, line in enumerate(CHAT.read_text(encoding="utf-8").splitlines(), 1):
    if line.strip():
        pieces.append((CHAT.name, "line %d" % n, line))
with pdfplumber.open(str(REPORT)) as pdf:
    for pn, page in enumerate(pdf.pages, 1):
        for n, line in enumerate((page.extract_text() or "").splitlines(), 1):
            pieces.append((REPORT.name, "page %d line %d" % (pn, n), line))
for b in BOOKS:
    wb = openpyxl.load_workbook(b)
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None:
                    pieces.append((b.name, "%s!%s" % (ws.title, c.coordinate), str(c.value)))

print("text pieces read: %d" % len(pieces))
per_file = collections.Counter(p[0] for p in pieces)
for f, n in per_file.items():
    print("  %-46s %3d" % (f, n))

KIND = [
    ("date", re.compile(r"^\[?\d{1,2}\.\d{1,2}\.(\d{2}|\d{4})\]?$")),
    ("time of day", re.compile(r"^\d{1,2}:\d{2}\]?$")),
    ("hours booked", re.compile(r"^\d,\d$")),
    ("year", re.compile(r"^20\d{2}$")),
    ("program version", re.compile(r"^\d+\.\d+(\.\d+)?,?$")),
    ("fault code", re.compile(r"^E-\d+:?$")),
    ("shelf compartment", re.compile(r"^\d-\d{2}$")),
    ("serial number of the lift", re.compile(r"^PLB-\d{2}-\d{4},?$")),
    ("name of a place or computer", re.compile(r"^(LASER1|KANT2|SCHWEISS1|PC-LASER-1|PC-KANT-2|PC-SCHWEISS-1)$")),
    ("number of a work step in the report", re.compile(r"^[1-6]\.$")),
]
print("\nEVERY WORD WITH A DIGIT, AND WHAT IT IS")
found = collections.OrderedDict()
for f, place, text in pieces:
    for w in re.findall(r"\S*\d\S*", text):
        found.setdefault((w.strip("[],"), ), []).append((f, place, text))
unknown = []
kinds = collections.Counter()
for (w,), where in found.items():
    kind = next((k for k, rx in KIND if rx.match(w)), None)
    if kind is None and re.match(r"^\d+$", w) and any(re.search(r"(kantbank 2|bis ca 17 uhr)", t, re.I) for _, _, t in where):
        kind = "number in a sentence (bending press 2 / 5 pm)"
    kinds[kind or "NOT EXPLAINED"] += 1
    if kind is None:
        unknown.append((w, where))
    print("  %-16s %-46s %d x, e.g. %s, %s" % (w, kind or "NOT EXPLAINED", len(where), where[0][0], where[0][1]))
print("\nkinds of numbers:", dict(kinds))
print("numbers I could not explain:", [u[0] for u in unknown])

print("\nSEARCHES THAT WOULD FIND A TRANSPORT")
SEARCH = [
    ("tray number (Kassette 12, Kassette Nr. 12, K-012, K012)", r"\bKassetten?\s*(?:Nr\.?\s*)?\d+|\bK[-_ ]?\d{1,4}\b"),
    ("transport or order number (TA-1234, FA 1234, Auftrag 1234, any run of 4+ digits that is no year, date or serial number)",
     r"\b(?:TA|TR|FA|AU|AB|WO|Auftrag|Transport|Fahrt)[-_ ]?(?:Nr\.?\s*)?\d+|(?<![\d.\-])\b(?!20\d\d\b)\d{4,}\b(?![.\-])"),
    ("from ... to ... (von Laser nach Kantbank)", r"\bvon\b.{1,40}\bnach\b|->|→"),
    ("words for a run or a transport", r"Fahrt|Fahrweg|Transport|Kassette"),
]
for name, rx in SEARCH:
    hits = [(f, p, t) for f, p, t in pieces if re.search(rx, t, re.I if "words" in name else 0)]
    print("\n  %s\n    pattern: %s\n    hits: %d" % (name, rx, len(hits)))
    for h in hits:
        print("      %s, %s: %s" % h)
