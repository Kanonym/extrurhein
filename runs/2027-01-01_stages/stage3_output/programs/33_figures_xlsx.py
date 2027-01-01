# Writes results/CNC_week47_figures.xlsx: the weeks per machine, the CNC 3 bores with spindle temperature, and every figure with its source
import json, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
J=json.load(open('/srv/desk/f/scratch/20_figures.json')); F=J['figures']; v=lambda i:F[i]['value']
wb=openpyxl.Workbook(); H=Font(bold=True,color='FFFFFF'); HF=PatternFill('solid',fgColor='1F5C8B'); thin=Side(style='thin',color='D6D9DD')
def sheet(title,head,rows,widths,fmt={},first=False):
    ws=wb.active if first else wb.create_sheet(); ws.title=title; ws.append(head)
    for r in rows: ws.append(r)
    for c in ws[1]: c.font=H; c.fill=HF; c.alignment=Alignment(wrap_text=True,vertical='center')
    for i,w in enumerate(widths,1): ws.column_dimensions[L(i)].width=w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.border=Border(bottom=thin); c.alignment=Alignment(vertical='top',wrap_text=isinstance(c.value,str) and len(c.value)>40)
            if c.column in fmt: c.number_format=fmt[c.column]
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions; ws.row_dimensions[1].height=34; return ws
rows=[]; n=1
for w in range(41,48):
    for c,m in (('cnc1','CNC 1'),('cnc2','CNC 2'),('cnc3','CNC 3')):
        n+=1; cost=v('cost_stop_w%d'%w) if c=='cnc1' else (v('cost_total_w%d'%w)-v('cost_stop_w%d'%w) if c=='cnc3' else 0)
        rows.append([w,m,v(c+'_plan_todate') if w==47 else v(c+'_plan_week'),v('%s_new_w%d'%(c,w)),(v('cnc3_rework_w%d'%w) if w>45 else 0) if c=='cnc3' else None,v('%s_run_w%d'%(c,w)),72 if w==47 else 80,v('%s_first_w%d'%(c,w)),v('%s_good_w%d'%(c,w)),'=IF(H%d=0,"",I%d/H%d)'%(n,n,n),v('%s_stops_w%d'%(c,w)),v('%s_stopmin_w%d'%(c,w)),v('%s_a_w%d'%(c,w))/100,v('%s_p_w%d'%(c,w))/100,v('%s_q_w%d'%(c,w))/100,'=M%d*N%d*O%d'%(n,n,n),cost,'to Friday 14:00, 9 of 10 shifts' if w==47 else ''])
sheet('Weeks',['Week','Machine','Plan, new parts (week 47: so far)','New parts finished','Reworks finished','Hours with a job (bookings)','Shift hours','First checks','Right first time','First-pass yield','Unplanned stops (list)','Stop minutes','Availability','Performance','Quality','OEE','Direct cost of rework and stops, EUR','Note'],rows,[8,10,15,12,11,14,10,10,11,11,12,10,12,12,10,9,16,30],{3:'0.0',6:'0.0',10:'0%',13:'0%',14:'0%',15:'0%',16:'0%',17:'#,##0'},True)
sheet('CNC 3 bores',['Part','Measurement','Program finished (clock corrected)','Spindle temperature at the end, °C','Deviation in Y, mm (limit 0.025)','In tolerance','Before or after the service of 29 Oct'],[[p['part'],{'first':'first check','NA':'after 1st rework','NA2':'after 2nd rework'}[p['round']],p['end'],p['head'],p['y'],'yes' if p['ok'] else 'no','after' if p['after'] else 'before'] for p in J['scatter']],[12,18,20,18,18,12,20],{4:'0.0',5:'0.000'})
sheet('Figures',['Figure','Value','Unit','Period','Source','Filter or calculation','ID'],[[x['figure'],x['value'],x['unit'],x['period'],x['source'],x['filter'],i] for i,x in F.items()],[62,14,14,24,48,60,22])
for ws in wb: ws.page_setup.orientation='landscape'; ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0; ws.sheet_properties.pageSetUpPr=openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
# saved once through LibreOffice, so that the calculated cells also show in previews
import subprocess, os, shutil
T='/srv/desk/f/scratch/tmp'; os.makedirs(T+'/out',exist_ok=True); wb.save(T+'/CNC_week47_figures.xlsx')
subprocess.run(['soffice','-env:UserInstallation=file://'+T+'/lo','--headless','--convert-to','xlsx','--outdir',T+'/out',T+'/CNC_week47_figures.xlsx'],capture_output=True)
c=openpyxl.load_workbook(T+'/out/CNC_week47_figures.xlsx',data_only=True); assert abs(c['Weeks']['J22'].value-0.3)<1e-9
shutil.copy(T+'/out/CNC_week47_figures.xlsx','/srv/desk/f/Factory_files/results/CNC_week47_figures.xlsx'); print('rows',len(rows),len(J['scatter']),len(F),'| OEE CNC 3 week 47 in the sheet:',round(c['Weeks']['P22'].value,3))
