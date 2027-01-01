#!/usr/bin/env python3
"""Read every input file of the case completely and print what stands in it.

Run:  cd /srv/cases/offers/scratch && python3 01_read_files.py | tee 01_read_files.txt

Mails: headers, decoded body, attachments (with SHA-256, compared with the file
in Request/). PDFs: metadata, text per page. XLSX: every sheet with its state,
every filled cell with its address, comments, hidden rows and columns, merged
cells, formulas AND cached values. CSV: decoded, with line numbers.
"""
import email
import email.policy
import hashlib
import pathlib
import warnings

import openpyxl
import pdfplumber
import pypdf

warnings.filterwarnings("ignore")
ROOT = pathlib.Path("/srv/cases/offers/Filter_offers")
SKIP = {"results", "plant-setup"}


def sha(b):
    return hashlib.sha256(b).hexdigest()[:16]


def head(p):
    print("\n" + "=" * 100)
    print("FILE %s  (%d bytes, sha256 %s)" % (p.relative_to(ROOT), p.stat().st_size, sha(p.read_bytes())))
    print("=" * 100)


def show_pdf(p):
    r = pypdf.PdfReader(str(p))
    print("metadata:", {k: str(v) for k, v in (r.metadata or {}).items()})
    print("pages:", len(r.pages))
    for i, pg in enumerate(r.pages, 1):
        if pg.get("/Annots"):
            for a in pg["/Annots"]:
                a = a.get_object()
                print("page %d annotation: %s %s" % (i, a.get("/Subtype"), a.get("/Contents")))
    with pdfplumber.open(str(p)) as pdf:
        for i, pg in enumerate(pdf.pages, 1):
            print("--- page %d, images %d" % (i, len(pg.images)))
            print(pg.extract_text(layout=True))
            for n, t in enumerate(pg.extract_tables(), 1):
                print("--- page %d, table %d" % (i, n))
                for row in t:
                    print("   ", row)


def show_eml(p):
    m = email.message_from_bytes(p.read_bytes(), policy=email.policy.default)
    for h in m.keys():
        print("%s: %s" % (h, m[h]))
    print()
    for part in m.walk():
        if part.is_multipart():
            continue
        name = part.get_filename()
        if name:
            data = part.get_payload(decode=True)
            print("[attachment %s, %d bytes, sha256 %s]" % (name, len(data), sha(data)))
            twin = ROOT / "Request" / name
            if twin.exists():
                print("[identical with Request/%s: %s]" % (name, twin.read_bytes() == data))
        else:
            print(part.get_content())


def show_xlsx(p):
    wf = openpyxl.load_workbook(str(p))
    wv = openpyxl.load_workbook(str(p), data_only=True)
    print("properties: creator=%r modified=%r title=%r" % (wf.properties.creator, wf.properties.modified, wf.properties.title))
    print("defined names:", list(wf.defined_names.keys()) if hasattr(wf.defined_names, "keys") else wf.defined_names)
    for ws in wf.worksheets:
        vs = wv[ws.title]
        print("--- sheet %r, state %s, range %s, merged %s" % (ws.title, ws.sheet_state, ws.dimensions, [str(x) for x in ws.merged_cells.ranges]))
        hid_r = [k for k, d in ws.row_dimensions.items() if d.hidden]
        hid_c = [k for k, d in ws.column_dimensions.items() if d.hidden]
        print("    hidden rows %s, hidden columns %s" % (hid_r, hid_c))
        for row in ws.iter_rows():
            for c in row:
                if c.value is None and c.comment is None:
                    continue
                v = vs[c.coordinate].value
                extra = "" if v == c.value else "   [cached value: %r]" % (v,)
                com = "" if c.comment is None else "   [COMMENT: %r]" % c.comment.text
                print("    %-5s %r  (format %s)%s%s" % (c.coordinate, c.value, c.number_format, extra, com))


def show_csv(p):
    b = p.read_bytes()
    for enc in ("utf-8", "cp1252"):
        try:
            t = b.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    print("decoded as", enc)
    for i, line in enumerate(t.splitlines(), 1):
        print("line %d: %s" % (i, line))


for p in sorted(ROOT.rglob("*")):
    if not p.is_file() or p.relative_to(ROOT).parts[0] in SKIP:
        continue
    head(p)
    {".pdf": show_pdf, ".eml": show_eml, ".xlsx": show_xlsx, ".csv": show_csv}.get(
        p.suffix.lower(), lambda q: print("NOT READ: unknown type"))(p)
