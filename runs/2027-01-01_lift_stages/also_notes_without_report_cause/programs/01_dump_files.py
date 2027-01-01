"""Print every file the person gave, completely: every sheet, every cell, and everything a
spreadsheet can hide (hidden sheets, rows, columns, comments, formulas, file properties).
Reads only /srv/desk/r/Factory_files. Changes nothing."""
import pathlib, zipfile
import openpyxl

ROOT = pathlib.Path("/srv/desk/r/Factory_files")

for p in sorted(ROOT.rglob("*")):
    if not p.is_file() or "results" in p.relative_to(ROOT).parts:
        continue
    print("=" * 110)
    print("FILE", p.relative_to(ROOT), "-", p.stat().st_size, "bytes")
    if p.suffix == ".txt":
        raw = p.read_bytes()
        txt = raw.decode("utf-8-sig")
        for i, line in enumerate(txt.splitlines(), 1):
            print(f"{i:>3} | {line}")
        continue
    if p.suffix == ".xlsx":
        with zipfile.ZipFile(p) as z:
            print("parts in the file:", ", ".join(z.namelist()))
        wb = openpyxl.load_workbook(p)            # formulas as written
        pr = wb.properties
        print("properties: creator=%r lastModifiedBy=%r created=%s modified=%s title=%r" % (
            pr.creator, pr.lastModifiedBy, pr.created, pr.modified, pr.title))
        print("defined names:", list(wb.defined_names.keys()) if hasattr(wb.defined_names, "keys") else wb.defined_names)
        for ws in wb.worksheets:
            print("-" * 110)
            print(f"SHEET {ws.title!r} state={ws.sheet_state} size={ws.dimensions}"
                  f" hidden rows={[r for r, d in ws.row_dimensions.items() if d.hidden]}"
                  f" hidden cols={[c for c, d in ws.column_dimensions.items() if d.hidden]}"
                  f" merged={[str(m) for m in ws.merged_cells.ranges]}")
            for row in ws.iter_rows():
                for c in row:
                    if c.value is not None or c.comment:
                        print(f"  {c.coordinate:<5} {type(c.value).__name__:<9} {c.value!r}"
                              + (f"   COMMENT: {c.comment.text!r}" if c.comment else ""))
