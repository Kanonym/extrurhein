# Prints every cell of every Excel file in the folder, incl. comments, formulas, hidden sheets/rows/columns.
import openpyxl, glob, os
base='/srv/desk/f/Factory_files'
for p in sorted(glob.glob(base+'/**/*.xlsx', recursive=True)):
    print('='*110); print(os.path.relpath(p,base))
    wbf=openpyxl.load_workbook(p, data_only=False)
    wbv=openpyxl.load_workbook(p, data_only=True)
    pr=wbf.properties
    print('   props: creator=%s modified=%s title=%s'%(pr.creator,pr.modified,pr.title))
    for ws in wbf.worksheets:
        wv=wbv[ws.title]
        hidr=[r for r,d in ws.row_dimensions.items() if d.hidden]; hidc=[c for c,d in ws.column_dimensions.items() if d.hidden]
        print('-'*100); print('SHEET',ws.title,ws.dimensions,'state=',ws.sheet_state,'hidden rows',hidr,'hidden cols',hidc,'merged',[str(m) for m in ws.merged_cells.ranges])
        for row in ws.iter_rows():
            vals=[]
            for c in row:
                v=c.value
                if v is None: vals.append(''); continue
                if isinstance(v,str) and v.startswith('='):
                    v='%s -> %s'%(v, wv[c.coordinate].value)
                vals.append(str(v))
                if c.comment: vals[-1]+=' [[COMMENT: %s]]'%c.comment.text
            if any(vals): print('%3d | '%row[0].row+' | '.join(vals))
