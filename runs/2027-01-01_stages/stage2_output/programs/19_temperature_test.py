# Tests the cooling lead on every CNC 3 run since 9 Nov, first runs AND reworks: spindle head temperature in the last 20 program minutes against the measuring result.
import pandas as pd, numpy as np
B='/srv/desk/e/Factory_files/'; d=pd.read_pickle('10_log.pkl'); j=pd.read_pickle('07_jobs.pkl')
b=pd.read_csv(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',sep=';',dtype=str,encoding='latin1'); b['t']=pd.to_datetime(b.Buchung,format='%d.%m.%Y %H:%M')
r=d[(d.ST==2)&d.PRG.notna()].copy(); r['Z']=r.PRG.str.replace(r'^([A-Z]{2})(\d{4})_.*',r'\1-\2',regex=True); r['op']=r.PRG.str.split('_').str[1]
k=j[(j.M=='BAZ3')].copy(); k['s']=k.AN.fillna(pd.Timestamp('2026-10-05 06:00'))
rows=[]
for _,x in k.iterrows():
    y=r[(r.Z==x.Zeichnung)&(r.op==('NA' if x.nr>0 else 'OP20'))&(r.t>=x.s-pd.Timedelta(minutes=10))&(r.t<=x.end+pd.Timedelta(minutes=10))].sort_values('t')
    if not len(y): continue
    lot=k[(k.FA==x.FA)]; later=lot[lot.nr>x.nr]
    res='not ok' if len(later) else None
    m=b[(b['FA-Nr']==x.FA)&(b.Platz=='MESSR')&(b.t>=x.end-pd.Timedelta(minutes=1))]; m=m[m.t<(later.s.min() if len(later) else pd.Timestamp('2030-01-01'))]
    done=(m.Art=='AB').any()
    if res is None: res=('not ok' if x.FA in ('FA-204762','FA-205432','FA-205489') else 'ok') if done else 'open'
    rows.append(dict(FA=x.FA,Z=x.Zeichnung,Teil=x.Teil,run='first' if x.nr==0 else f'rework {x.nr}',start=y.t.min(),end=y.t.max(),min=len(y),head_end=round(y['head'].tail(20).mean(),1),head_max=y['head'].max(),flow=round(y.flow.median(),1),result=res))
q=pd.DataFrame(rows); q.to_pickle('19_runs.pkl'); pd.set_option('display.width',220)
z=q[q.end>='2026-11-06 12:00']; print(z.to_string(index=False))
c=q[q.end>='2026-11-06 17:00']; c=c[c.result!='open']; c=c[~((c.run=='first')&(c.Z.isin(['DH-3504'])))]
since=c[[not (a=='first' and FA in ('FA-205421',)) for a,FA in zip(c.run,c.FA)]]
for lim in (29.5,30.0,30.5):
    print('limit',lim); print(since.assign(hot=since.head_end>=lim).groupby(['run' if False else since.run.eq('first').map({True:'first run',False:'rework'}),'hot','result']).size().unstack(fill_value=0).to_string())
print('all runs since 9 Nov checks together, limit 30'); print(since.assign(hot=since.head_end>=30).groupby(['hot','result']).size().unstack(fill_value=0).to_string())
print('before 9 Nov: first runs ending at 30 or more and their result'); w=q[(q.run=='first')&(q.end<'2026-11-06 17:00')]; print(w.assign(hot=w.head_end>=30).groupby(['hot','result']).size().unstack(fill_value=0).to_string()); print(w[w.head_end>=29.5][['Z','end','head_end','result']].to_string(index=False))
# spindle head now, and how fast it cools without a program
print('\nnow:', d.tail(1)[['t','PRG','head','flow']].to_string(index=False))
x=d.copy(); x['blk']=(x.ST!=x.ST.shift()).cumsum(); out=[]
for g,y in x[x.ST==1].groupby('blk'):
    y=y[y.t.dt.date==y.t.iloc[0].date()]
    if len(y)>=45 and y.t.iloc[0]>=pd.Timestamp('2026-10-30') : out.append((y.t.iloc[0],len(y),y['head'].iloc[0],y['head'].iloc[min(15,len(y)-1)],y['head'].iloc[min(30,len(y)-1)],y['head'].iloc[min(59,len(y)-1)],y['head'].iloc[-1]))
print('\ncooling with no program running (minutes, head at start, after 15, 30, 60 min, end)'); print(pd.DataFrame(out,columns=['start','min','h0','h15','h30','h60','hend']).to_string(index=False))
