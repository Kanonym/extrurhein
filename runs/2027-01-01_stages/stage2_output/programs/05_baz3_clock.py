# Is the BAZ3 clock right? Compares (1) the log's first/last minute with the shift, (2) the controller's service
# messages with the shift leaders' list, (3) program start/end in the log with FLS sign-on/sign-off, before and after 25 Oct.
import pandas as pd, glob, re
B='/srv/desk/e/Factory_files/'
fs=sorted(glob.glob(B+'IT/Machine data/BAZ3_LOG_2026_KW*.csv'))
d=pd.concat([pd.read_csv(f,sep=';',decimal=',',encoding='latin1') for f in fs],ignore_index=True)
d['t']=pd.to_datetime(d.ZEIT,format='%d.%m.%Y %H:%M:%S')
b=pd.read_csv(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',sep=';',dtype=str,encoding='latin1')
b['t']=pd.to_datetime(b.Buchung,format='%d.%m.%Y %H:%M')
o=pd.read_csv(B+'Factory management/SAP/COOIS_FAUF_EXPORT.csv',sep=';',dtype=str,encoding='latin1')
o['FA']='FA-'+o.Auftrag.str[-6:]
z=dict(zip(o.FA,o.Zeichnung))
r=d[(d.ST==2)&d.PRG.notna()].copy()
# separate runs of one program: new block when program changes
r['blk']=(r.PRG!=r.PRG.shift()).cumsum()
runs=r.groupby('blk').agg(PRG=('PRG','first'),start=('t','min'),end=('t','max'),n=('t','size')).reset_index(drop=True)
runs['Zeichnung']=runs.PRG.str.replace(r'^([A-Z]{2})(\d{4})_.*',r'\1-\2',regex=True); runs['op']=runs.PRG.str.split('_').str[1]
first=runs[runs.op=='OP20'].groupby('Zeichnung').agg(s=('start','min'),e=('end','max')).reset_index()
b3=b[(b.Platz=='BAZ3')|(b.Terminal=='T09')].copy(); b3['Zeichnung']=b3['FA-Nr'].map(z)
an=b3[b3.Art=='AN'].groupby('Zeichnung').t.min().rename('an'); ab=b3[b3.Art=='AB'].groupby('Zeichnung').t.min().rename('ab')
m=first.merge(an,on='Zeichnung',how='left').merge(ab,on='Zeichnung',how='left')
m['start_minus_AN']=(m.s-m.an).dt.total_seconds()/60; m['end_minus_AB']=(m.e-m.ab).dt.total_seconds()/60
m['after']=m.s>=pd.Timestamp('2026-10-25')
print('Program start in the log minus FLS sign-on, minutes (setup time sits in here):'); print(m.groupby('after').start_minus_AN.describe().round(1).to_string())
print('Program end in the log minus FLS sign-off, minutes (late sign-offs are negative):'); print(m.groupby('after').end_minus_AB.describe().round(1).to_string())
# a program cannot end after the sign-off: the largest positive value shows the clock error
print(m.sort_values('s')[['Zeichnung','s','an','start_minus_AN','e','ab','end_minus_AB']].to_string())
print('log first/last minute per day before/after:', d[d.t<'2026-10-25'].t.dt.strftime('%H:%M').min(), d[d.t<'2026-10-25'].t.dt.strftime('%H:%M').max(),'|', d[d.t>='2026-10-25'].t.dt.strftime('%H:%M').min(), d[d.t>='2026-10-25'].t.dt.strftime('%H:%M').max())
s=d[d.ST==9]; print('service status in log:', s.t.min(), s.t.max(), len(s),'min; shift leaders list 29.10. 10:10 to 12:20')
