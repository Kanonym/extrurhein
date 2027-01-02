# Prints everything that is in the two Excel files: sheets, hidden state, cells, comments, formulas, properties.
import openpyxl, sys
BASE = "/srv/desk/ak/Factory_files/"
for f in ["Bending press/Maschinenbuch_KANT1.xlsx", "Maintenance/Oelanalysen_KANT1_2026.xlsx"]:
    print("=" * 100); print(f)
    for data_only in (False, True):
        wb = openpyxl.load_workbook(BASE + f, data_only=data_only)
        print("-- data_only =", data_only, "| sheets:", [(ws.title, ws.sheet_state, ws.dimensions) for ws in wb.worksheets])
        if not data_only:
            p = wb.properties
            print("   props:", p.creator, p.lastModifiedBy, p.created, p.modified, p.title)
            print("   defined names:", list(wb.defined_names.keys()) if hasattr(wb.defined_names, "keys") else wb.defined_names)
        for ws in wb.worksheets:
            hidden_rows = [r for r, d in ws.row_dimensions.items() if d.hidden]
            hidden_cols = [c for c, d in ws.column_dimensions.items() if d.hidden]
            print("   sheet", ws.title, "hidden rows", hidden_rows, "hidden cols", hidden_cols, "merged", ws.merged_cells.ranges)
            for row in ws.iter_rows():
                vals = [c.value for c in row]
                print("   ", row[0].row, vals)
                for c in row:
                    if c.comment: print("      COMMENT", c.coordinate, c.comment.text)
