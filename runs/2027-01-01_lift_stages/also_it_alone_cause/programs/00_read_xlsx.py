# Prints every sheet, every cell, every comment, and hidden state of the two workbooks in IT/.
import openpyxl, glob, zipfile, sys
for f in sorted(glob.glob("/srv/desk/q/Factory_files/IT/*.xlsx")):
    print("=" * 100); print(f)
    z = zipfile.ZipFile(f); print("parts:", [i.filename for i in z.infolist()])
    wb = openpyxl.load_workbook(f)
    print("props:", wb.properties.creator, "| created", wb.properties.created, "| modified", wb.properties.modified, "| by", wb.properties.lastModifiedBy, "| title", wb.properties.title)
    for ws in wb.worksheets:
        print("-" * 100); print("sheet:", ws.title, "state:", ws.sheet_state, "dims:", ws.dimensions, "merged:", ws.merged_cells.ranges)
        hidden_cols = [k for k, d in ws.column_dimensions.items() if d.hidden]
        hidden_rows = [k for k, d in ws.row_dimensions.items() if d.hidden]
        print("hidden columns:", hidden_cols, "hidden rows:", hidden_rows)
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None:
                    print(f"{c.coordinate}\t{type(c.value).__name__}\t{c.value!r}" + (f"\tCOMMENT: {c.comment.text!r}" if c.comment else ""))
