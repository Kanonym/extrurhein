# Prints everything that is in the four source files, including what Excel and PDF viewers do not show
# (hidden sheets/rows/columns, comments, formulas, document properties, PDF metadata/annotations/attachments).
import os, hashlib, datetime
from openpyxl import load_workbook
BASE = "/srv/desk/aj/Factory_files"
print("== files ==")
for root, _, files in os.walk(BASE):
    if root.endswith("/results"): continue
    for f in sorted(files):
        p = os.path.join(root, f)
        b = open(p, "rb").read()
        print(os.path.relpath(p, BASE), len(b), "bytes", "sha256", hashlib.sha256(b).hexdigest()[:16])

xl = os.path.join(BASE, "Bending press", "Maschinenbuch_KANT1.xlsx")
for values in (False, True):
    wb = load_workbook(xl, data_only=values)
    print("\n== machine book, data_only=%s ==" % values)
    if not values:
        pr = wb.properties
        print("properties:", pr.creator, pr.lastModifiedBy, pr.created, pr.modified, pr.title, pr.description)
        print("defined names:", list(wb.defined_names.keys()) if hasattr(wb.defined_names, "keys") else wb.defined_names)
    for ws in wb.worksheets:
        print("-- sheet", repr(ws.title), "state", ws.sheet_state, "dims", ws.dimensions, "merged", ws.merged_cells.ranges,
              "filter", ws.auto_filter.ref)
        hid_r = [r for r, d in ws.row_dimensions.items() if d.hidden]
        hid_c = [c for c, d in ws.column_dimensions.items() if d.hidden]
        print("hidden rows", hid_r, "hidden columns", hid_c)
        for row in ws.iter_rows():
            vals = [c.value for c in row]
            if any(v is not None for v in vals):
                print(row[0].row, "|", " | ".join("" if v is None else str(v) for v in vals))
            for c in row:
                if c.comment: print("   COMMENT", c.coordinate, c.comment.text)
