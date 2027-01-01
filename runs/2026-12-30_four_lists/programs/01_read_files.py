"""Reads every file in One_folder and prints it, so that the reading can be repeated.
Run:  python3 01_read_files.py | tee 01_read_files.txt
"""
import email
import pathlib
from email import policy

import openpyxl

ROOT = pathlib.Path("/srv/cases/folder/One_folder")

for p in sorted(ROOT.rglob("*")):
    if p.is_file() and "results" not in p.parts:
        print("FILE", p.relative_to(ROOT), p.stat().st_size, "bytes")

print("\n=== IT/Rechner_und_Netz_Blech.xlsx")
wb = openpyxl.load_workbook(ROOT / "IT/Rechner_und_Netz_Blech.xlsx")
print("sheets:", [(ws.title, ws.sheet_state, ws.dimensions) for ws in wb.worksheets])
print("defined names:", list(wb.defined_names.keys()) if hasattr(wb.defined_names, "keys") else wb.defined_names)
for ws in wb.worksheets:
    print("\n--- sheet:", ws.title, "| state:", ws.sheet_state, "| merged:", ws.merged_cells.ranges)
    hidden_rows = [i for i, d in ws.row_dimensions.items() if d.hidden]
    hidden_cols = [i for i, d in ws.column_dimensions.items() if d.hidden]
    print("hidden rows:", hidden_rows, "hidden columns:", hidden_cols)
    for row in ws.iter_rows():
        for c in row:
            if c.value is not None:
                print(f"{c.coordinate}: {c.value!r}" + (f"   [comment: {c.comment.text!r}]" if c.comment else ""))

for name in ["Ohlwein/20261126_Antwort_Ohlwein.eml", "Works council/20261125_Antwort_Betriebsrat.eml"]:
    print("\n===", name)
    m = email.message_from_bytes((ROOT / name).read_bytes(), policy=policy.default)
    for h, v in m.items():
        print(f"{h}: {v}")
    print("attachments:", [a.get_filename() for a in m.iter_attachments()])
    print(m.get_body().get_content())
