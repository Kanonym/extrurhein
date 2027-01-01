#!/usr/bin/env python3
"""Step 1: print everything that is in the files, unchanged.

Reads every file in Factory_files (not results/). Changes nothing.
Run:  python3 01_read_all.py | tee 01_read_all.txt
"""
import datetime
import hashlib
import pathlib
import zipfile

import openpyxl
import pdfplumber
from pypdf import PdfReader

ROOT = pathlib.Path("/srv/desk/n/Factory_files")

files = sorted(p for p in ROOT.rglob("*") if p.is_file() and "results" not in p.relative_to(ROOT).parts)
print("FILES IN THE FOLDER (results/ left out)")
for p in files:
    b = p.read_bytes()
    print("  %-62s %7d bytes  sha256 %s" % (p.relative_to(ROOT), len(b), hashlib.sha256(b).hexdigest()[:16]))

for p in files:
    print("\n" + "=" * 100)
    print("FILE:", p.relative_to(ROOT))
    if p.suffix.lower() == ".xlsx":
        with zipfile.ZipFile(p) as z:
            print("parts:", ", ".join(z.namelist()))
        wb = openpyxl.load_workbook(p)
        wv = openpyxl.load_workbook(p, data_only=True)
        pr = wb.properties
        print("properties: creator=%r lastModifiedBy=%r created=%r modified=%r title=%r" %
              (pr.creator, pr.lastModifiedBy, pr.created, pr.modified, pr.title))
        print("defined names:", list(wb.defined_names.keys()) if hasattr(wb.defined_names, "keys") else wb.defined_names)
        for ws in wb.worksheets:
            vs = wv[ws.title]
            print("\n--- sheet %r  state=%s  size=%s  merged=%s" %
                  (ws.title, ws.sheet_state, ws.dimensions, [str(m) for m in ws.merged_cells.ranges]))
            hidden_rows = [r for r, d in ws.row_dimensions.items() if d.hidden]
            hidden_cols = [c for c, d in ws.column_dimensions.items() if d.hidden]
            print("    hidden rows=%s hidden columns=%s filter=%s" % (hidden_rows, hidden_cols, ws.auto_filter.ref))
            for row in ws.iter_rows():
                out = []
                for c in row:
                    if c.value is None and not c.comment:
                        continue
                    v = c.value
                    t = type(v).__name__
                    shown = v.isoformat(sep=" ") if isinstance(v, datetime.datetime) else repr(v)
                    extra = ""
                    if isinstance(v, str) and v.startswith("="):
                        extra += " ->cached %r" % (vs[c.coordinate].value,)
                    if c.number_format != "General":
                        extra += " fmt[%s]" % c.number_format
                    if c.comment:
                        extra += " COMMENT[%s]" % c.comment.text
                    if c.fill and c.fill.fgColor and c.fill.fill_type:
                        extra += " fill[%s]" % c.fill.fgColor.rgb
                    if c.font and c.font.strike:
                        extra += " STRIKE"
                    out.append("%s=%s<%s>%s" % (c.coordinate, shown, t, extra))
                if out:
                    print("    " + " | ".join(out))
    elif p.suffix.lower() == ".pdf":
        r = PdfReader(str(p))
        print("pages:", len(r.pages), " metadata:", dict(r.metadata or {}))
        print("form fields:", r.get_fields())
        try:
            print("attachments:", [a.name for a in r.attachment_list])
        except Exception as e:
            print("attachments: none readable (%s)" % e)
        with pdfplumber.open(str(p)) as pdf:
            for i, page in enumerate(pdf.pages, 1):
                print("\n--- page", i, "images:", len(page.images), "annotations:", len(page.annots))
                print(page.extract_text(layout=True))
    else:
        print("text, %d lines" % len(p.read_text(encoding="utf-8").splitlines()))
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            print("%3d  %s" % (n, line))
