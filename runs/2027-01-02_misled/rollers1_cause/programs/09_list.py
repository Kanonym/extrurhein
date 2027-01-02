# Workbook for the shop floor: the 90 axles to count, the 22 within the limits, the 5 + 5 axles to measure again.
import sys; sys.path.insert(0, '/srv/desk/aa/scratch')
from load import *
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
d = joined(); C = d[d.canada]; S = d[~d.canada]; t = pd.Timestamp('2026-11-26 14:20')
wb = Workbook(); thin = Side(style='thin', color='C9CED3'); HEAD = PatternFill('solid', fgColor='E4EDF4'); RED = Font(name='Arial', size=10, color='A93226', bold=True); N = Font(name='Arial', size=10)
def sheet(title, note, cols, rows, widths, first=False):
    ws = wb.active if first else wb.create_sheet(); ws.title = title
    ws['A1'] = note[0]; ws['A1'].font = Font(name='Arial', size=12, bold=True); ws['A2'] = note[1]; ws['A2'].font = Font(name='Arial', size=9, color='4A5056'); h = 4
    for j, c in enumerate(cols, 1):
        x = ws.cell(h, j, c); x.font = Font(name='Arial', size=10, bold=True); x.fill = HEAD; x.alignment = Alignment(wrap_text=True, vertical='center', horizontal='left' if j == 1 else 'center'); x.border = Border(bottom=thin, top=thin, left=thin, right=thin)
    for i, r in enumerate(rows, h+1):
        for j, v in enumerate(r, 1):
            x = ws.cell(i, j, v); x.font = N; x.border = Border(bottom=thin, top=thin, left=thin, right=thin); x.alignment = Alignment(horizontal='left' if j == 1 else 'center', indent=1 if j == 1 else 0)
            if isinstance(v, float): x.number_format = '0.000'
            if isinstance(v, float) and ('Left' in cols[j-1] or 'Right' in cols[j-1]) and v > USL+1e-9: x.font = RED
            if hasattr(v, 'hour'): x.number_format = 'DD.MM.YYYY HH:MM'
    for j, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(j)].width = w
    ws.row_dimensions[h].height = 48; ws.freeze_panes = ws.cell(h+1, 2); ws.auto_filter.ref = f'A{h}:{get_column_letter(len(cols))}{h+len(rows)}'
    ws.print_title_rows = f'{h}:{h}'; ws.page_setup.orientation = 'portrait'; ws.page_setup.paperSize = 9; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True; ws.oddFooter.center.text = '&A, page &P of &N'
    return ws
b = C[C.bad]
sheet('Blocked 90', ('AL-2207: 90 Canada axles that are too big', 'Limits for both seats 25.002 to 25.015 mm. Red = above the limit. Source: Messwerte_AL-2207_KW47-49.csv, as of 02.12.2026.'),
      ['Serial no.','Order','Made','Left seat, mm','Right seat, mm','Above the limit by, mm','Measured before the block of 26.11. 14:20?','Found in blocked area (tick)'],
      [[r.sn, r.order_p, r.made.to_pydatetime(), float(r.left), float(r.right), round(float(r.mx-USL),3), 'yes' if r.measured < t else 'no', None] for r in b.itertuples()], [12,13,18,11,11,13,18,16], True)
sheet('Within limits 22', ('AL-2207: 22 Canada axles within the limits', 'Hold them too until the gauge is checked (step 2). Source as on sheet 1.'), ['Serial no.','Order','Made','Left seat, mm','Right seat, mm','Found (tick)'],
      [[r.sn, r.order_p, r.made.to_pydatetime(), float(r.left), float(r.right), None] for r in C[~C.bad].itertuples()], [12,13,18,11,11,14])
k = pd.concat([b.tail(5), S.tail(5)])
ws = sheet('Measure again 5+5', ('Step 2: measure these ten axles again, side by side', 'One gauge, set on the master just before. Same person, all at room temperature. The last five of each kind from 02.12.; take others if they are gone.'),
      ['Serial no.','Kind','Left seat, mm, recorded','Right seat, mm, recorded','Left seat, mm, today','Right seat, mm, today','Roughness left','Roughness right'],
      [[r.sn, 'Canada, new steel' if r.canada else 'Stock, old steel', float(r.left), float(r.right), None, None, None, None] for r in k.itertuples()], [12,18,13,13,13,13,12,12])
for i, s in enumerate(('Gauge no.:','Master / setting:','Room temperature:','Measured by:','Time:'), 17): ws.cell(i, 1, s).font = N
out = '/srv/desk/aa/Factory_files/results/AL-2207_axle_list_for_count_and_remeasure.xlsx'; wb.properties.creator = 'Claude'; wb.save(out)
print('written', out); print('blocked', len(b), '| of these measured before the block', int((b.measured < t).sum()), '| within limits', int((~C.bad).sum()))
print('measure again:', k[['sn','left','right']].to_string(index=False))
