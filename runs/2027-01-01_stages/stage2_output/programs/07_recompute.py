# Rebuilds new parts finished, reworks, run time and first yield per machine and week from FLS, the BAZ3 log and SAP,
# and compares them with the management lists (Tagesbericht, Ausbeute, Stillstaende).
import pandas as pd, numpy as np, glob, openpyxl
B='/srv/desk/e/Factory_files/'
NOW=pd.Timestamp('2026-11-20 14:00')
b=pd.read_csv(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',sep=';',dtype=str,encoding='latin1'); b['line']=b.index+2
b['t']=pd.to_datetime(b.Buchung,format='%d.%m.%Y %H:%M')
o=pd.read_csv(B+'Factory management/SAP/COOIS_FAUF_EXPORT.csv',sep=';',dtype=str,encoding='latin1'); o['FA']='FA-'+o.Auftrag.str[-6:]
z=dict(zip(o.FA,o.Zeichnung)); txt=dict(zip(o.FA,o.Materialkurztext)); ka=dict(zip(o.FA,o.Kundenauftrag))
# the tool head booked on BAZ1 from BAZ3's terminal belongs to BAZ3
b['M']=b.Platz; b.loc[(b.Platz=='BAZ1')&(b.Terminal=='T09'),'M']='BAZ3'
print('moved BAZ1 -> BAZ3 (terminal T09):'); print(b[(b.Platz=='BAZ1')&(b.Terminal=='T09')][['line','Buchung','FA-Nr','Bezeichnung','Art','Terminal']].to_string(index=False))

def shift_minutes(s,e):
    """minutes of [s,e] that lie inside 06:00-22:00, Monday to Friday"""
    tot=0; day=s.normalize()
    while day<=e.normalize():
        if day.weekday()<5:
            a=max(s,day+pd.Timedelta(hours=6)); z_=min(e,day+pd.Timedelta(hours=22))
            if z_>a: tot+=(z_-a).total_seconds()/60
        day+=pd.Timedelta(days=1)
    return tot
# sequence of jobs per machine: each sign-on starts a job; a job ends at its own sign-off, at the latest when the next one signs on
jobs=[]
for m in ['BAZ1','DZ2','BAZ3']:
    x=b[b.M==m].sort_values(['t','line'])
    openj={}
    L=[]
    for _,r in x.iterrows():
        if r.Art=='AN':
            L.append(dict(M=m,FA=r['FA-Nr'],AN=r.t,AB=pd.NaT,lineAN=r.line)); openj.setdefault(r['FA-Nr'],[]).append(len(L)-1)
        else:
            q=openj.get(r['FA-Nr'],[])
            if q: L[q.pop(0)]['AB']=r.t
            else: L.append(dict(M=m,FA=r['FA-Nr'],AN=pd.NaT,AB=r.t,lineAN=r.line))
    jobs+=L
j=pd.DataFrame(jobs)
j['Zeichnung']=j.FA.map(z); j['Teil']=j.FA.map(txt); j['Auftrag']=j.FA.map(ka)
j=j.sort_values(['M','AN','lineAN'],na_position='first').reset_index(drop=True)
j['key']=j.AN.fillna(pd.Timestamp('2026-10-05 06:00'))
j['nextAN']=j.groupby('M').key.shift(-1)
j['nr']=j.groupby(['M','FA']).cumcount()    # 0 = new part, 1.. = rework
j['end']=j[['AB','nextAN']].min(axis=1)     # late sign-offs are cut at the next sign-on
j['ABlate']=(j.AB>j.nextAN)
j['noAB']=j.AB.isna()&j.nextAN.notna(); j['open']=j.AB.isna()&j.nextAN.isna()
j.loc[j.open,'end']=NOW
j.to_pickle('07_jobs.pkl')
pd.set_option('display.width',250)
print('\njobs without sign-off (not the one running now):'); print(j[j.noAB][['M','FA','Teil','Zeichnung','AN','nextAN']].to_string(index=False))
print('\njobs running now:'); print(j[j.open][['M','FA','Teil','Zeichnung','Auftrag','AN']].to_string(index=False))
print('\nlate sign-offs (signed off after the next job had signed on):', j.ABlate.sum(), 'of', len(j)); print(j.groupby('M').ABlate.agg(['sum','size']))
# run time = union of the job intervals inside the shift
def union(x,s,e):
    iv=sorted((max(a,s),min(c,e)) for a,c in zip(x.key, x.AB.fillna(x.nextAN).fillna(NOW)) if min(c,e)>max(a,s))
    tot=0; cur=None
    for a,c in iv:
        if cur is None: cur=[a,c]
        elif a<=cur[1]: cur[1]=max(cur[1],c)
        else: tot+=shift_minutes(*cur); cur=[a,c]
    if cur: tot+=shift_minutes(*cur)
    return tot
wk=[('KW %d'%k, pd.Timestamp('2026-10-05')+pd.Timedelta(weeks=i)) for i,k in enumerate(range(41,48))]
rows=[]
for k,mo in wk:
    s=mo+pd.Timedelta(hours=6); e=min(mo+pd.Timedelta(days=4,hours=22),NOW)
    for m in ['BAZ1','DZ2','BAZ3']:
        x=j[j.M==m]; fin=x[(x.end>=s)&(x.end<=e)&~x.open]
        rows.append(dict(W=k,M=m,neu=(fin.nr==0).sum(),nacharbeit=(fin.nr>0).sum(),lauf_h=round(union(x,s,e)/60,1)))
R=pd.DataFrame(rows)
# management lists
wb=openpyxl.load_workbook(B+'Factory management/Tagesbericht_Mechanik_2026.xlsx',data_only=True); W=pd.DataFrame(list(wb['Wochen'].values)[1:],columns=[c.value for c in wb['Wochen'][1]])
f=lambda v:float(str(v).replace(',','.')) if v not in (None,'') else 0
W=W.assign(ist=W['Ist Neuteile'].map(f),na=W['Nacharbeiten'].map(f),lz=W['Laufzeit h'].map(f),bz=W['Belegungszeit h'].map(f),soll=W['Soll Neuteile'].map(f))
Q=R.merge(W[['Woche','Maschine','soll','ist','na','lz','bz']],left_on=['W','M'],right_on=['Woche','Maschine']).drop(columns=['Woche','Maschine'])
Q['d_neu']=Q.neu-Q.ist; Q['d_na']=Q.nacharbeit-Q.na; Q['d_lz']=(Q.lauf_h-Q.lz).round(1)
print('\nmy count from FLS (left) against the weekly list (right)'); print(Q.to_string(index=False))
