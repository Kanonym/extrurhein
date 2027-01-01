# Converts the shift leaders' stop list and the daily output to the column names the plugin's lockout check knows.
# Nothing is interpreted: same rows, same words, only headers and date format change.
import openpyxl, csv, os
B='/srv/desk/e/Factory_files/Factory management/'; O='/srv/desk/e/scratch/lockout_input/'; os.makedirs(O,exist_ok=True)
iso=lambda d:'-'.join(reversed(d.split('.')))
ws=openpyxl.load_workbook(B+'Stillstaende_Mechanik_2026.xlsx',data_only=True)['ab Oktober']
with open(O+'downtime_20261120.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['asset_id','started_at','ended_at','duration_minutes','reason_code','reason_text'])
    for d,m,v,b,mi,g,t in list(ws.values)[1:]:
        w.writerow([m,f'{iso(d)}T{v}:00+01:00' if iso(d)>='2026-10-25' else f'{iso(d)}T{v}:00+02:00',f'{iso(d)}T{b}:00+01:00' if iso(d)>='2026-10-25' else f'{iso(d)}T{b}:00+02:00',mi,g,t])
ws=openpyxl.load_workbook(B+'Tagesbericht_Mechanik_2026.xlsx',data_only=True)['Tage']
with open(O+'output_20261120.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['work_order','asset_id','production_day','qty_good'])
    for i,r in enumerate(list(ws.values)[1:],2): w.writerow([f'row {i}',r[2],iso(r[0]),r[3]])
print(open(O+'downtime_20261120.csv',encoding='utf-8').read())
