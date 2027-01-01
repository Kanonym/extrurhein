# Checks before writing: (1) does the temperature lead survive other definitions and a split by part type, (2) other changes at the same time,
# (3) daily report against FLS day by day, (4) fine plan against what really ran, (5) measuring sign-offs missing, (6) parts ready to run tonight.
import pandas as pd, numpy as np, openpyxl, re
B='/srv/desk/e/Factory_files/'; d=pd.read_pickle('10_log.pkl'); q=pd.read_pickle('19_runs.pkl'); j=pd.read_pickle('07_jobs.pkl'); parts=pd.read_pickle('11_parts.pkl')
b=pd.read_csv(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',sep=';',dtype=str,encoding='latin1'); b['t']=pd.to_datetime(b.Buchung,format='%d.%m.%Y %H:%M')
r=d[(d.ST==2)&d.PRG.notna()].copy(); r['Z']=r.PRG.str.replace(r'^([A-Z]{2})(\d{4})_.*',r'\1-\2',regex=True)
s=q[(q.start>='2026-11-06 16:00')&(q.result!='open')].copy(); print('runs measured since 9 Nov:',len(s), s.result.value_counts().to_dict())
def temp(x,f): 
    y=r[(r.Z==x.Z)&(r.t>=x.start)&(r.t<=x.end)].sort_values('t')['head']; return f(y)
defs={'last 10 min':lambda y:y.tail(10).mean(),'last 20 min':lambda y:y.tail(20).mean(),'last 60 min':lambda y:y.tail(60).mean(),'maximum':lambda y:y.max(),'mean of whole run':lambda y:y.mean()}
for n,f in defs.items():
    v=s.apply(lambda x:temp(x,f),axis=1); ok=v[s.result=='ok']; no=v[s.result=='not ok']; lo=no.min(); print(f'{n:18s} ok median {ok.median():.1f}  not ok median {no.median():.1f}  coolest not-ok {lo:.1f}; good below that: {(ok<lo).sum()}, good above: {(ok>=lo).sum()}, not ok: {len(no)}')
s['hot']=s.head_end>=30; print(s.groupby(['Teil','hot','result']).size().unstack(fill_value=0).to_string())
s['shift']=np.where(s.end.dt.hour<14,'early','late'); print(s.groupby(['shift','hot','result']).size().unstack(fill_value=0).to_string())
# inlet temperature, tool T14 warnings
print('inlet temperature while running, before/after 29 Oct:', d[(d.ST==2)&(d.t<'2026-10-29 10:00')].inlet.median(), d[(d.ST==2)&(d.t>'2026-10-29 12:20')].inlet.median())
print('head temperature while running, median before service / this week:', d[(d.ST==2)&(d.t<'2026-10-29 10:00')]['head'].median(), d[(d.ST==2)&(d.t>='2026-11-16')]['head'].median())
# daily report against FLS
T=pd.DataFrame(list(openpyxl.load_workbook(B+'Factory management/Tagesbericht_Mechanik_2026.xlsx',data_only=True)['Tage'].values)[1:],columns=['Datum','W','M','neu','na','lauf','stop','bem']); T['day']=pd.to_datetime(T.Datum,format='%d.%m.%Y')
x=j[~j.open].copy(); x['day']=x.end.dt.normalize(); c=x.groupby(['day','M']).agg(neu=('nr',lambda v:(v==0).sum()),na=('nr',lambda v:(v>0).sum())).reset_index()
m=T.merge(c,on=['day','M'],how='left',suffixes=('_l','_f')).fillna({'neu_f':0,'na_f':0,'na_l':0}); m['dn']=m.neu_f-m.neu_l.astype(float); m['dr']=m.na_f-m.na_l.astype(float); print('\ndaily report against FLS: days with a difference in new parts:',(m.dn!=0).sum(),'in reworks:',(m.dr!=0).sum(),'of',len(m)); print(m[(m.dn!=0)|(m.dr!=0)][['Datum','M','neu_l','neu_f','na_l','na_f','bem']].to_string(index=False))
# fine plan against sign-ons
P=list(openpyxl.load_workbook(B+'Factory management/Feinplan_KW47.xlsx',data_only=True)['KW 47'].values); hd=P[0]; res=[]
for row in P[1:]:
    if row[0] in ('BAZ1','DZ2','BAZ3'):
        for i,cell in enumerate(row[1:]):
            day=pd.Timestamp(2026,11,16)+pd.Timedelta(days=i); plan=sorted(re.findall(r'FA-\d+',cell or '')); y=b[(b.Platz==row[0])&(b.Art=='AN')&(b.t.dt.normalize()==day)]; act=sorted(y['FA-Nr']); res.append((row[0],day.date(),plan==act,plan,act))
print('\nfine plan equals the sign-ons of the day:',sum(z[2] for z in res),'of',len(res)); [print('  differs',z) for z in res if not z[2]]
# measuring sign-offs missing for CNC 3 parts
miss=parts[parts.m_an.notna()&parts.m_ab.isna()]; print('\nfirst measuring without sign-off:',miss[['FA','Zeichnung','m_an']].to_string(index=False)); nm=parts[parts.m_an.isna()]; print('no measuring at all in FLS:',nm[['FA','Zeichnung','AN','open']].to_string(index=False))
# ready for CNC 3 tonight
o=pd.read_csv(B+'Factory management/SAP/COOIS_FAUF_EXPORT.csv',sep=';',dtype=str,encoding='latin1'); o['FA']='FA-'+o.Auftrag.str[-6:]; op=o[~o.Systemstatus.str.contains('GLFT')&o.Materialkurztext.isin(['Werkzeugkopf','Dornhalter'])]
we=b[(b.Platz=='WE')].groupby(['FA-Nr','Art']).t.last().unstack(); op=op.join(we,on='FA'); op=op[~op.FA.isin(j[j.M=='BAZ3'].FA)]; print('\nopen CNC 3 orders not started, goods receipt done?'); print(op[['FA','Zeichnung','Kundenauftrag','Eckendtermin','AN','AB']].to_string(index=False))
print('messages 7041 since 2 Nov, all weeks:', sum('7041' in l for l in open(B+'IT/Machine data/MELDUNGEN_BAZ3_EXPORT.txt',encoding='latin1')))
import zipfile; 
for f in ['Tagesbericht_Mechanik_2026','Ausbeute_Mechanik_2026','Stillstaende_Mechanik_2026','Feinplan_KW47']: print(f, re.findall(r'<dcterms:modified[^>]*>([^<]+)',zipfile.ZipFile(B+'Factory management/'+f+'.xlsx').read('docProps/core.xml').decode()))
