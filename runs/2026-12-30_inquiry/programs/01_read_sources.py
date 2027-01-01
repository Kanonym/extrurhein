#!/usr/bin/env python3
"""Reads every file of the Brabant inquiry and prints it raw, nothing interpreted.

Also checks that the attachments inside the mails are the same files as the
loose copies in Customer/ (sha256).

Run: python3 01_read_sources.py | tee 01_read_sources.txt
"""
import csv
import email
import email.policy
import hashlib
import io
import pathlib

import openpyxl
import pdfplumber
import pypdf

CASE = pathlib.Path("/srv/cases/inquiry/Inquiry_Brabant")


def sha(b):
    return hashlib.sha256(b).hexdigest()[:16]


def head(t):
    print("\n" + "=" * 100 + "\n" + t + "\n" + "=" * 100)


def dump_xlsx(data, label):
    for values in (False, True):
        wb = openpyxl.load_workbook(io.BytesIO(data), data_only=values)
        print(f"-- {label} ({'cached values' if values else 'formulas/raw'}) sheets: "
              f"{[(ws.title, ws.sheet_state, ws.dimensions) for ws in wb.worksheets]}")
        p = wb.properties
        if not values:
            print(f"   properties: creator={p.creator!r} created={p.created} modified={p.modified} "
                  f"title={p.title!r} description={p.description!r}")
            print(f"   defined names: {list(wb.defined_names.keys())}")
        for ws in wb.worksheets:
            hidden_rows = [r for r, d in ws.row_dimensions.items() if d.hidden]
            hidden_cols = [c for c, d in ws.column_dimensions.items() if d.hidden]
            print(f"   [{ws.title}] merged={[str(m) for m in ws.merged_cells.ranges]} "
                  f"hidden rows={hidden_rows} hidden cols={hidden_cols}")
            for row in ws.iter_rows():
                for c in row:
                    if c.value is not None or c.comment:
                        extra = f"   COMMENT: {c.comment.text!r}" if c.comment else ""
                        fill = c.fill.fgColor.rgb if c.fill and c.fill.fill_type else None
                        print(f"   {ws.title}!{c.coordinate:<5} {c.value!r}"
                              f"  fmt={c.number_format!r}{'  fill=' + str(fill) if fill else ''}{extra}")


def dump_pdf(data, label):
    r = pypdf.PdfReader(io.BytesIO(data))
    print(f"-- {label}: {len(r.pages)} page(s), metadata {dict(r.metadata or {})}")
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for i, pg in enumerate(pdf.pages, 1):
            print(f"   page {i}: {pg.width:.0f} x {pg.height:.0f} pt, images={len(pg.images)}, "
                  f"lines={len(pg.lines)}, rects={len(pg.rects)}, curves={len(pg.curves)}, "
                  f"annots={len(pg.annots)}")
            print("   ---- text")
            for ln in (pg.extract_text(layout=False) or "").splitlines():
                print("   | " + ln)


head("1  MAILS")
loose = {p.name: p for p in (CASE / "Customer").iterdir()}
for p in sorted((CASE / "Customer").glob("*.eml")):
    m = email.message_from_bytes(p.read_bytes(), policy=email.policy.default)
    print(f"\n##### {p.name}")
    for k, v in m.items():
        print(f"{k}: {v}")
    for part in m.walk():
        if part.is_multipart():
            continue
        fn = part.get_filename()
        if fn:
            data = part.get_payload(decode=True)
            same = fn in loose and loose[fn].read_bytes() == data
            print(f"ATTACHMENT {fn}: {len(data)} bytes sha {sha(data)}; identical to Customer/{fn}: {same}")
        else:
            print(f"BODY ({part.get_content_type()}):")
            for ln in part.get_content().splitlines():
                print("   | " + ln)

head("2  EXCEL FILES")
for p in sorted(CASE.rglob("*.xlsx")):
    if "results" in p.parts:
        continue
    print(f"\n##### {p.relative_to(CASE)}  sha {sha(p.read_bytes())}")
    dump_xlsx(p.read_bytes(), p.name)

head("3  PDF FILES")
for p in sorted(CASE.rglob("*.pdf")):
    if "results" in p.parts:
        continue
    print(f"\n##### {p.relative_to(CASE)}  sha {sha(p.read_bytes())}")
    dump_pdf(p.read_bytes(), p.name)

head("4  SAP EXPORTS")
for p in sorted((CASE / "SAP").glob("*.csv")):
    print(f"\n##### {p.relative_to(CASE)}")
    raw = p.read_bytes()
    for enc in ("utf-8-sig", "cp1252"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    for i, row in enumerate(csv.reader(io.StringIO(txt), delimiter=";"), 1):
        print(f"   row {i}: {row}")
