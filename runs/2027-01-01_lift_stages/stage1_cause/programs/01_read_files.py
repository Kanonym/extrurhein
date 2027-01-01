"""Print everything that is in the two case files, cell by cell and line by line.

Nothing is interpreted here. Run again with:
    cd /srv/desk/s/scratch && python3 01_read_files.py | tee 01_read_files.txt
"""
import hashlib
import pathlib
import zipfile

import openpyxl

BASE = pathlib.Path("/srv/desk/s/Factory_files")
XLSX = BASE / "Maintenance" / "Wartungsliste_2026_Lift.xlsx"
CHAT = BASE / "Shift leaders" / "Teams-Export_Schichtuebergabe_Blech.txt"

print("FILES IN THE FOLDER")
for p in sorted(BASE.rglob("*")):
    if p.is_file() and "results" not in p.parts:
        print(" ", p.relative_to(BASE), p.stat().st_size, "bytes  sha256",
              hashlib.sha256(p.read_bytes()).hexdigest()[:16])

print("\nWORKBOOK PARTS")
with zipfile.ZipFile(XLSX) as z:
    for n in z.namelist():
        print(" ", n, z.getinfo(n).file_size)

wb = openpyxl.load_workbook(XLSX)
print("\nproperties:", "creator=", wb.properties.creator, "| lastModifiedBy=", wb.properties.lastModifiedBy,
      "| created=", wb.properties.created, "| modified=", wb.properties.modified, "| title=", wb.properties.title)
print("defined names:", list(wb.defined_names.keys()) if hasattr(wb.defined_names, "keys") else wb.defined_names)
for ws in wb.worksheets:
    print("\nSHEET", repr(ws.title), "state", ws.sheet_state, "dimension", ws.dimensions,
          "| merged", [str(m) for m in ws.merged_cells.ranges],
          "| hidden rows", [r for r, d in ws.row_dimensions.items() if d.hidden],
          "| hidden cols", [c for c, d in ws.column_dimensions.items() if d.hidden],
          "| filter", ws.auto_filter.ref)
    for row in ws.iter_rows():
        for c in row:
            if c.value is not None or c.comment:
                print("  %-5s %-10s %r%s%s" % (c.coordinate, c.data_type, c.value,
                      "  [format %s]" % c.number_format if c.number_format != "General" else "",
                      "  [COMMENT %r]" % c.comment.text if c.comment else ""))

print("\nCHAT EXPORT, line by line")
for i, line in enumerate(CHAT.read_text(encoding="utf-8-sig").splitlines(), 1):
    print("  %02d  %r" % (i, line))
