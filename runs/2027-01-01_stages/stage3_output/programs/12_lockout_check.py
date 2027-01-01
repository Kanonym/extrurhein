# The plugin's lockout check cannot read German headers and looks for English words ("seized", "jam", "stuck").
# This writes the stop list, the maintenance list and the daily output once more with the headers it knows, text kept in German
# with an English gloss for the words it looks for, and then runs the check on those copies. The plant's files are not touched.
import openpyxl, csv, datetime as dt, os, subprocess, sys, re
B='/srv/desk/f/Factory_files/'; O='/srv/desk/f/scratch/lockout_exports'; os.makedirs(O,exist_ok=True)
D=dt.datetime
gloss={'klemmt':'jammed'}   # only word in the three lists that means a machine part was stuck; "gesperrt/verklemmt/fest/blockiert/Crash" searched below
def g(t):
    t=t or ''; return t+''.join(' [%s]'%e for k,e in gloss.items() if k in t)
nm=lambda m:{'BAZ1':'CNC 1 (BAZ1)','DZ2':'CNC 2 (DZ2)','BAZ3':'CNC 3 (BAZ3)'}.get(m,m)
rows=list(openpyxl.load_workbook(B+'Factory management/Stillstaende_Mechanik_2026.xlsx').active.iter_rows(values_only=True))[1:]
with open(O+'/downtime.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['asset_id','started_at','ended_at','duration_minutes','reason_code','reason_text'])
    for r in rows:
        d=D.strptime(r[0],'%d.%m.%Y').strftime('%Y-%m-%d'); w.writerow([nm(r[1]),d+'T'+r[2],d+'T'+r[3],r[4],r[5],g(r[6])])
mr=list(openpyxl.load_workbook(B+'Maintenance/Wartungsliste_2026.xlsx').active.iter_rows(values_only=True))[1:]
with open(O+'/maintenance.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['maintenance_wo','asset_id','opened_date','closed_date','status','type','close_out_note'])
    for i,r in enumerate(mr,2):
        n=re.findall(r'\d+',r[0]); d='2026-%02d-%02d'%(int(n[1]),int(n[0]))
        openq='Techniker' in (r[5] or '')     # "Techniker fruehestens KW 50": the repair is still to come, so the entry is open
        typ='preventive' if re.search('wartung|geschmiert|matten|Filter$|UVV|gereinigt|nachgef',r[2],re.I) else 'repair'
        w.writerow(['Wartungsliste row %d'%i,nm(r[1]),d,'' if openq else d,'open' if openq else 'closed',typ,g(r[2])+('; '+r[5] if r[5] else '')])
tb=list(openpyxl.load_workbook(B+'Factory management/Tagesbericht_Mechanik_2026.xlsx')['Tage'].iter_rows(values_only=True))[1:]
with open(O+'/output.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['production_day','asset_id','work_order','qty_good','qty_scrap'])
    for i,r in enumerate(tb): w.writerow([D.strptime(r[0],'%d.%m.%Y').strftime('%Y-%m-%d'),nm(r[2]),'day %s'%r[0],r[3],0])
txt=' '.join(str(c) for r in rows+mr for c in r if c)
print('words for a stuck or crashed machine in the two lists:',re.findall(r'\w*(?:klemm|blockier|festgefahr|festgefress|gefressen|crash|kollision|verkeilt)\w*',txt,re.I))
P='PLUGIN/skills/morning-plant-pulse/scripts/pulse_compute.py'
r=subprocess.run([sys.executable,'-I',P,'--exports',O,'--safety-only','--run-time','2026-11-20T14:00:00+01:00','--tz','Europe/Berlin'],capture_output=True,text=True)
print(r.stdout); print(r.stderr[-800:]); print('exit',r.returncode)
