# Prints every cell of the three Excel files, with cell addresses, comments and hidden sheets/rows.
import openpyxl, glob
base = "/srv/cases/lift/Lift/"
for f in ["IT/Aenderungen_FLS_2026.xlsx", "IT/Rechnerliste_Blech.xlsx", "Instandhaltung/Wartungsliste_2026_Lift.xlsx"]:
    wb = openpyxl.load_workbook(base + f)
    print("=" * 100)
    print(f, "| sheets:", [(ws.title, ws.sheet_state, ws.dimensions) for ws in wb.worksheets])
    for ws in wb.worksheets:
        print("--- sheet:", ws.title)
        hidden_r = [r for r, d in ws.row_dimensions.items() if d.hidden]
        hidden_c = [c for c, d in ws.column_dimensions.items() if d.hidden]
        print("hidden rows:", hidden_r, "hidden cols:", hidden_c)
        for row in ws.iter_rows():
            vals = [(c.coordinate, c.value) for c in row if c.value is not None]
            if vals:
                print(" | ".join(f"{a}={v}" for a, v in vals))
            for c in row:
                if c.comment:
                    print("   COMMENT", c.coordinate, c.comment.text)
