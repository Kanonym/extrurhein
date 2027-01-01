#!/usr/bin/env python3
"""Step 0: print the text of the PDFs, the Excel files (with hidden parts and
comments) and the chat export. Reads only.
Run: python3 00_read_documents.py | tee 00_read_documents.txt
"""
import glob, os, subprocess
import openpyxl

ROOT = "/srv/desk/l/Factory_files"
for p in sorted(glob.glob(ROOT + "/*/*.pdf")):
    print("=====", os.path.relpath(p, ROOT))
    print(subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout)
for p in sorted(glob.glob(ROOT + "/*/*.xlsx")):
    if "/results/" in p:
        continue
    wb = openpyxl.load_workbook(p)
    print("=====", os.path.relpath(p, ROOT), "| saved", wb.properties.modified)
    for ws in wb:
        hid = [r for r, d in ws.row_dimensions.items() if d.hidden] + [c for c, d in ws.column_dimensions.items() if d.hidden]
        print("--- sheet", ws.title, ws.dimensions, ws.sheet_state, "hidden rows/columns:", hid)
        for row in ws.iter_rows():
            v = [str(c.value) for c in row if c.value is not None]
            if v:
                print("   ", row[0].row, " | ".join(v))
            for c in row:
                if c.comment:
                    print("    comment", c.coordinate, c.comment.text)
for p in sorted(glob.glob(ROOT + "/*/*.txt")):
    print("=====", os.path.relpath(p, ROOT))
    print(open(p, encoding="utf-8").read())
