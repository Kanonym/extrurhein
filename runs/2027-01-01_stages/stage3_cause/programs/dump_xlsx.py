# Prints every sheet, cell, comment, hidden row/column of the workbooks given on the command line.
import sys, openpyxl
for p in sys.argv[1:]:
    print("=" * 30, p)
    wb = openpyxl.load_workbook(p)
    for ws in wb.worksheets:
        print("--- sheet", ws.title, ws.dimensions, "state:", ws.sheet_state)
        hr = [r for r, d in ws.row_dimensions.items() if d.hidden]
        hc = [c for c, d in ws.column_dimensions.items() if d.hidden]
        if hr or hc:
            print("   hidden rows", hr, "hidden cols", hc)
        for row in ws.iter_rows():
            vals = [("" if c.value is None else str(c.value)) for c in row]
            if any(vals):
                print(row[0].row, "|", " | ".join(vals))
        for row in ws.iter_rows():
            for c in row:
                if c.comment:
                    print("   COMMENT", c.coordinate, c.comment.text)
