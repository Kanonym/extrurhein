#!/usr/bin/env python3
"""Step 1: print everything that is in the three files, including anything hidden.

Run:  python3 01_read_files.py | tee 01_read_files.txt
Reads only. Nothing is changed.
"""
import pathlib
import sys
import zipfile

import openpyxl

BASE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/srv/desk/u/Factory_files")
XLSX = BASE / "Maintenance" / "Wartungsliste_2026_Lift.xlsx"
PDF = BASE / "Maintenance" / "Servicebericht_20261123.pdf"
CHAT = BASE / "Shift leaders" / "Teams-Export_Schichtuebergabe_Blech.txt"


def head(t):
    print("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


head("FILES IN THE FOLDER (results/ left out)")
for p in sorted(BASE.rglob("*")):
    if p.is_file() and "results" not in p.relative_to(BASE).parts:
        print(f"{p.stat().st_size:>7} bytes  {p.relative_to(BASE)}")

head("WORKBOOK: " + XLSX.name)
with zipfile.ZipFile(XLSX) as z:
    print("parts:", ", ".join(z.namelist()))
wb = openpyxl.load_workbook(XLSX)
pr = wb.properties
print("properties: creator=%r lastModifiedBy=%r created=%s modified=%s title=%r" %
      (pr.creator, pr.lastModifiedBy, pr.created, pr.modified, pr.title))
print("defined names:", list(wb.defined_names.keys()) if hasattr(wb.defined_names, "keys") else wb.defined_names)
for ws in wb.worksheets:
    print("\n--- sheet %r state=%s size=%s" % (ws.title, ws.sheet_state, ws.dimensions))
    hid_r = [r for r, d in ws.row_dimensions.items() if d.hidden]
    hid_c = [c for c, d in ws.column_dimensions.items() if d.hidden]
    print("hidden rows:", hid_r, " hidden columns:", hid_c, " merged:", [str(m) for m in ws.merged_cells.ranges],
          " filter:", ws.auto_filter.ref)
    for row in ws.iter_rows():
        vals = []
        for c in row:
            if c.value is not None:
                vals.append("%s=%r" % (c.coordinate, c.value))
            if c.comment:
                vals.append("%s COMMENT=%r" % (c.coordinate, c.comment.text))
        if vals:
            print(" | ".join(vals))

head("PDF: " + PDF.name)
try:
    import pypdf
    rd = pypdf.PdfReader(str(PDF))
    print("pages:", len(rd.pages), " metadata:", dict(rd.metadata or {}))
    for i, pg in enumerate(rd.pages, 1):
        print("--- page", i, " annotations:", len(pg.get("/Annots", []) or []))
        print(pg.extract_text())
except ImportError:
    print("pypdf not installed; the PDF was read by eye (one page)")

head("CHAT: " + CHAT.name)
print(CHAT.read_text(encoding="utf-8"))
