#!/usr/bin/env python3
"""Dump every input file in full, including things a person does not see at first
glance: hidden sheets / rows / columns, cell comments, formulas, file properties.
Reads only. Run: python3 -I 01_dump_files.py | tee 01_dump_files.txt
"""
import datetime as dt
import hashlib
import pathlib
import zipfile

import openpyxl

ROOT = pathlib.Path("/srv/desk/m/Factory_files")

for p in sorted(ROOT.rglob("*")):
    if not p.is_file() or "results" in p.parts:
        continue
    raw = p.read_bytes()
    print("=" * 100)
    print("FILE", p.relative_to(ROOT), "|", len(raw), "bytes | sha256", hashlib.sha256(raw).hexdigest()[:16])
    if p.suffix == ".xlsx":
        with zipfile.ZipFile(p) as z:
            print("  parts:", [i.filename for i in z.infolist()])
        wb = openpyxl.load_workbook(p)            # formulas as text
        pr = wb.properties
        print("  creator:", pr.creator, "| lastModifiedBy:", pr.lastModifiedBy,
              "| created:", pr.created, "| modified:", pr.modified, "| title:", pr.title)
        print("  defined names:", list(wb.defined_names.keys()) if hasattr(wb.defined_names, "keys") else wb.defined_names)
        for ws in wb.worksheets:
            print("-" * 100)
            print("  SHEET", repr(ws.title), "| state:", ws.sheet_state, "| dims:", ws.dimensions,
                  "| autofilter:", ws.auto_filter.ref, "| merged:", [str(m) for m in ws.merged_cells.ranges])
            hid_r = [r for r, d in ws.row_dimensions.items() if d.hidden]
            hid_c = [c for c, d in ws.column_dimensions.items() if d.hidden]
            print("  hidden rows:", hid_r, "| hidden cols:", hid_c)
            for row in ws.iter_rows():
                vals = []
                for c in row:
                    v = c.value
                    if isinstance(v, (dt.datetime, dt.date, dt.time)):
                        v = v.isoformat()
                    vals.append("" if v is None else str(v))
                    if c.comment:
                        print("    COMMENT", c.coordinate, repr(c.comment.text))
                if any(vals):
                    print("   ", row[0].row, "|", " | ".join(vals))
    elif p.suffix == ".txt":
        print("  encoding check utf-8 ok:", bool(raw.decode("utf-8")))
        for i, line in enumerate(raw.decode("utf-8").splitlines(), 1):
            print("   ", i, "|", line)
    elif p.suffix == ".pdf":
        import re
        print("  PDF header:", raw[:8])
        print("  info strings:", re.findall(rb"/(?:Producer|Creator|CreationDate|ModDate|Author|Title)\s*\([^)]*\)", raw))
        print("  pages:", raw.count(b"/Type /Page") - raw.count(b"/Type /Pages"))
