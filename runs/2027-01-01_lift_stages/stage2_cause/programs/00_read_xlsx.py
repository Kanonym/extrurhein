# Prints every sheet, every cell, every comment, hidden rows/cols and defined names of the three workbooks.
import openpyxl, pathlib
base = pathlib.Path("/srv/desk/o/Factory_files")
for f in sorted(base.rglob("*.xlsx")):
    if "results" in f.parts: continue
    wb = openpyxl.load_workbook(f)
    print("=" * 100); print(f.relative_to(base)); 
    p = wb.properties
    print("properties:", "creator", p.creator, "| lastModifiedBy", p.lastModifiedBy, "| created", p.created, "| modified", p.modified, "| title", p.title)
    for ws in wb.worksheets:
        print("-" * 100); print("sheet:", ws.title, "state:", ws.sheet_state, "dims:", ws.dimensions, "merged:", ws.merged_cells.ranges)
        hid = [r for r, d in ws.row_dimensions.items() if d.hidden]; hidc = [c for c, d in ws.column_dimensions.items() if d.hidden]
        print("hidden rows:", hid, "hidden cols:", hidc)
        for row in ws.iter_rows():
            vals = []
            for c in row:
                vals.append("" if c.value is None else str(c.value))
                if c.comment: vals[-1] += "  [[comment: %s]]" % c.comment.text
            print(row[0].row, "|", " | ".join(vals))
