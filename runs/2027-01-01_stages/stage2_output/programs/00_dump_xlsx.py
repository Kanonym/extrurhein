# Prints every sheet of every Excel file, cell by cell, with formulas, comments and hidden state.
import openpyxl, glob, sys
files = sorted(glob.glob('/srv/desk/e/Factory_files/**/*.xlsx', recursive=True))
for f in files:
    if '/results/' in f: continue
    print('='*110); print(f)
    wb = openpyxl.load_workbook(f)            # formulas
    wv = openpyxl.load_workbook(f, data_only=True)
    print('props:', wb.properties.creator, '|', wb.properties.lastModifiedBy, '|', wb.properties.created, '|', wb.properties.modified)
    for ws in wb.worksheets:
        v = wv[ws.title]
        print('-'*100); print('SHEET', repr(ws.title), ws.dimensions, 'state=', ws.sheet_state, 'merged=', list(map(str, ws.merged_cells.ranges)))
        hidr=[r for r,d in ws.row_dimensions.items() if d.hidden]; hidc=[c for c,d in ws.column_dimensions.items() if d.hidden]
        if hidr or hidc: print('HIDDEN rows', hidr, 'cols', hidc)
        for row in ws.iter_rows():
            vals=[]
            for c in row:
                x=c.value
                if x is None: vals.append(''); continue
                s=str(x)
                if isinstance(x,str) and x.startswith('='): s=f'{x} -> {v[c.coordinate].value}'
                vals.append(s)
                if c.comment: print('   COMMENT', c.coordinate, c.comment.text)
            if any(vals): print(row[0].row, ' | '.join(vals))
