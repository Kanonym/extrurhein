# The data behind the report as an Excel file: cost sheet with empty rate fields, weeks, CNC 3 runs, stops, all figures.
import json, csv
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
F = json.load(open('21_figures.json')); WK = json.load(open('21_weeks.json')); runs = pd.read_pickle('19_runs.pkl')
OUT = '/srv/desk/e/Factory_files/results/CNC-figures-week-47.xlsx'
CNC = {'BAZ1': 'CNC 1', 'DZ2': 'CNC 2', 'BAZ3': 'CNC 3'}
wb = Workbook(); H = Font(name='Calibri', size=11, bold=True, color='FFFFFF'); HF = PatternFill('solid', fgColor='1F5C8B'); IN = PatternFill('solid', fgColor='FFF4CC'); B = Font(name='Calibri', size=11, bold=True)
thin = Side(style='thin', color='D6D9DD'); wrap = Alignment(wrap_text=True, vertical='top')
def sheet(name, head, rows, widths, note=None):
    ws = wb.create_sheet(name); r0 = 1
    if note: ws.cell(1, 1, note).alignment = Alignment(wrap_text=False); r0 = 3
    for i, h in enumerate(head, 1):
        c = ws.cell(r0, i, h); c.font = H; c.fill = HF; c.alignment = Alignment(wrap_text=True, vertical='center')
    for r, row in enumerate(rows, r0 + 1):
        for i, x in enumerate(row, 1):
            c = ws.cell(r, i, x); c.border = Border(bottom=thin); c.alignment = Alignment(vertical='top', wrap_text=isinstance(x, str) and len(x) > 30)
    for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(r0 + 1, 2); ws.auto_filter.ref = f'A{r0}:{get_column_letter(len(head))}{r0+len(rows)}'; return ws
# --- cost
ws = wb.active; ws.title = 'Cost'
ws['A1'] = 'What week 47 cost, up to Friday 20 November 2026, 14:00'; ws['A1'].font = Font(name='Calibri', size=14, bold=True)
ws['A2'] = 'No file holds a price. Fill in the four yellow fields. Until then no euro figure is shown.'
ws['A4'] = 'Rates'; ws['B4'] = 'Value'; ws['C4'] = 'Unit'; ws['D4'] = 'Who would have it'
for i, (a, u, w) in enumerate([('Hourly rate CNC 3', '€ per hour', 'Controlling'), ('Hourly rate CNC 1', '€ per hour', 'Controlling'), ('One measurement in the measuring room', '€ each', 'Controlling'), ('Material of one tool head', '€ each', 'Controlling, Purchasing')], 5):
    ws.cell(i, 1, a); c = ws.cell(i, 2); c.fill = IN; c.number_format = '#,##0.00'; c.border = Border(left=thin, right=thin, top=thin, bottom=thin); ws.cell(i, 3, u); ws.cell(i, 4, w)
ws['A11'] = 'Loss this week'; ws['B11'] = 'Amount'; ws['C11'] = 'Unit'; ws['D11'] = 'Euros'; ws['E11'] = 'Source'
rows = [(f'CNC 3: {F["rew_n.47"]} reworks, with set-up', F['rew_h.47'], 'hours', '=IF(ISNUMBER(B5),B12*B5,"rate missing")', 'FLS bookings, second and later sign-ons'),
        ('CNC 1: one stop on Thursday', F['stop_min.47'] / 60, 'hours', '=IF(ISNUMBER(B6),B13*B6,"rate missing")', 'Stop list, 85 minutes'),
        ('Repeat measurements', F['remeasure.47'], 'measurements', '=IF(ISNUMBER(B7),B14*B7,"rate missing")', 'FLS bookings, measuring room')]
for r, row in enumerate(rows, 12):
    for i, x in enumerate(row, 1): ws.cell(r, i, x)
ws['A15'] = 'Sum this week'; ws['D15'] = '=IF(COUNT(D12:D14)=3,SUM(D12:D14),"rates missing")'
ws['A17'] = 'Only if the three blocked tool heads are scrapped'; ws['B17'] = 'Amount'; ws['C17'] = 'Unit'; ws['D17'] = 'Euros'; ws['E17'] = 'Source'
for r, row in enumerate([('CNC 3 hours already in them', F['blocked_h'], 'hours', '=IF(ISNUMBER(B5),B18*B5,"rate missing")', 'FLS bookings. Two of the nine reworks above are in here too: do not add the two sums'),
                         ('Material of the three', F['blocked'], 'tool heads', '=IF(ISNUMBER(B8),B19*B8,"rate missing")', 'Yield list, sheet Nacharbeit und Sperre BAZ3'),
                         ('CNC 3 hours to make them again', F['remake_h'], 'hours', '=IF(ISNUMBER(B5),B20*B5,"rate missing")', 'Standard time 330 minutes each')], 18):
    for i, x in enumerate(row, 1): ws.cell(r, i, x)
ws['A22'] = 'Not in here: the delay of lines 26-111 and 26-112, and scrap. No file shows contract penalties or a scrap count, so both are unknown, not zero.'
for r in (4, 11, 17):
    for c in range(1, 6):
        x = ws.cell(r, c); x.font = H; x.fill = HF
for r in list(range(12, 16)) + [18, 19, 20]:
    ws.cell(r, 2).number_format = '0.0' if ws.cell(r, 3).value == 'hours' else '0'; ws.cell(r, 4).number_format = '#,##0 "€"'; ws.cell(r, 4).alignment = Alignment(horizontal='right'); ws.cell(r, 5).alignment = Alignment(wrap_text=True, vertical='top', indent=1); ws.cell(r, 3).alignment = Alignment(indent=1)
ws['A15'].font = B; ws['D15'].font = B
for c, w in zip('ABCDE', (50, 12, 15, 26, 62)): ws.column_dimensions[c].width = w
# --- weeks
sheet('Weeks', ['Week', 'Machine', 'Plan new parts', 'New parts finished', 'Reworks', 'Rework hours', 'Hours with a job', 'Shift hours', 'Service hours', 'Fault stops', 'Fault minutes', 'First checks', 'Right first time', 'Availability %', 'Performance %', 'Quality %', 'OEE %'],
      [[f'KW {r["KW"]}', f'{CNC[r["M"]]} ({r["M"]})', r['plan'], r['neu'], r['rew'] if r['M'] == 'BAZ3' else None, r['rework_h'], r['lauf'], r['bel'], r['service_h'], r['stop_n'], r['stop_min'], r['first'], r['ok'], r['avail'], r['perf'], r['qual'], r['oee']] for r in WK],
      [9, 15, 10, 10, 10, 10, 11, 9, 9, 9, 9, 9, 10, 12, 12, 10, 9], 'KW 47 is up to Friday 14:00 (72 of 80 hours). One week of CNC 2 alone gives no usable OEE: its jobs take 16 to 19 hours.')
# --- runs
res = {'ok': 'good', 'not ok': 'not good', 'open': 'not known'}
sheet('CNC 3 runs', ['Order (FLS)', 'Drawing', 'Part', 'Run', 'Start', 'End', 'Program minutes', 'Spindle at the end °C', 'Spindle maximum °C', 'Coolant flow l/min', 'Measuring result'],
      [[r.FA, r.Z, {'Werkzeugkopf': 'tool head', 'Dornhalter': 'die holder'}[r.Teil], r.run, r.start.to_pydatetime(), r.end.to_pydatetime(), r['min'], r.head_end, r.head_max, r.flow, 'on the machine' if r.Z == 'WK-4639' else res[r.result]] for _, r in runs.sort_values('start').iterrows()],
      [14, 11, 12, 11, 17, 17, 10, 12, 12, 11, 15], 'Times are plant time: the clock of CNC 3 is corrected by 7 minutes until 23 October and 67 minutes since 26 October.')
for row in wb['CNC 3 runs'].iter_rows(min_row=4, min_col=5, max_col=6):
    for c in row: c.number_format = 'dd.mm.yyyy hh:mm'
# --- stops
import openpyxl, re
L = list(openpyxl.load_workbook('/srv/desk/e/Factory_files/Factory management/Stillstaende_Mechanik_2026.xlsx', data_only=True)['ab Oktober'].values)[1:]
al = []
for l in open('/srv/desk/e/Factory_files/IT/Machine data/MELDUNGEN_BAZ1_EXPORT.txt', encoding='latin1'):
    k = re.match(r'(\d{8}) (\d{6})\s+4417\s+STOERUNG (KOMMT|GEHT)', l)
    if k: al.append(pd.to_datetime(k[1] + k[2], format='%Y%m%d%H%M%S'))
ctrl = [(al[i], al[i + 1]) for i in range(0, len(al), 2)]
rows = [[CNC[m], f'{d} {a}', f'{d} {b}', int(n), g, t, 'stop list'] for d, m, a, b, n, g, t in L]
listed = {pd.to_datetime(x[1], format='%d.%m.%Y %H:%M') for x in rows}
for s, e in ctrl:
    if not any(abs((s - y).total_seconds()) < 600 for y in listed):
        rows.append(['CNC 1', f'{s:%d.%m.%Y %H:%M}', f'{e:%d.%m.%Y %H:%M}', F['stop.unlisted'] if s.normalize() != e.normalize() else round((e - s).total_seconds() / 60, 1), 'Störung', 'Werkstückspannung nicht bestätigt', 'controller only, not in the stop list'])
rows.sort(key=lambda r: pd.to_datetime(r[1], format='%d.%m.%Y %H:%M'))
sheet('Stops', ['Machine', 'From', 'To', 'Minutes in shift time', 'Kind', 'Text', 'Source'], rows, [10, 18, 18, 12, 12, 38, 38], 'The stop list starts at 15 minutes. Short alarms of CNC 1 come from its controller.')
# --- figures
R = list(csv.reader(open('21_figures.csv', encoding='utf-8')))
def n(x):
    try: return float(x) if '.' in x else int(x)
    except ValueError: return x
sheet('Figures', ['id', 'Figure', 'Value', 'Unit', 'Source', 'Filter or calculation'], [[r[0], r[1], n(r[2]), r[3], r[4], r[5]] for r in R[1:]], [24, 62, 12, 15, 40, 60], 'Every number in the report and in the short answer, with where it comes from.')
for w in wb.worksheets:
    w.page_setup.orientation = 'landscape'; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
wb.save('xl_raw.xlsx')
# LibreOffice opens and saves it once, so that the formula results are stored in the file and show in any viewer
import subprocess, shutil, os
os.makedirs('xl_out', exist_ok=True)
subprocess.run(['soffice', '-env:UserInstallation=file:///srv/desk/e/scratch/lo_tmp', '--headless', '--convert-to', 'xlsx:Calc MS Excel 2007 XML', '--outdir', 'xl_out', 'xl_raw.xlsx'], check=True, capture_output=True)
shutil.copyfile('xl_out/xl_raw.xlsx', OUT); print(OUT, [(w.title, w.max_row) for w in wb.worksheets])
