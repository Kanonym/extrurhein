# Where CNC 3's hours went: new parts, rework, in between. Two sources: FLS (sign-on to next sign-on/sign-off) and the controller log.
import pandas as pd, numpy as np
d=pd.read_pickle('10_log.pkl'); j=pd.read_pickle('07_jobs.pkl'); NOW=pd.Timestamp('2026-11-20 14:00')
std={'Werkzeugkopf':330,'Dornhalter':260,'Grundrahmen':430,'Abzugsrahmen':330,'Kopfflansch':300,'Zylinder':980,'Schnecke':1150}
def sh(s,e):
    tot=0; day=s.normalize()
    while day<=e.normalize():
        if day.weekday()<5:
            a=max(s,day+pd.Timedelta(hours=6)); z=min(e,day+pd.Timedelta(hours=22))
            if z>a: tot+=(z-a).total_seconds()/60
        day+=pd.Timedelta(days=1)
    return tot
d['W']=d.t.dt.isocalendar().week; d['kind']=np.where(d.ST==9,'service',np.where(d.ST==1,'no program',np.where(d.PRG.fillna('').str.endswith('_NA'),'rework','new part')))
p=d.groupby(['W','kind']).size().unstack(fill_value=0); p['total']=p.sum(axis=1); print('controller log, minutes per week'); print(p.to_string()); print((p/60).round(1).to_string()); print((p.div(p.total,axis=0)*100).round(1).to_string())
# program minutes per rework and per new part
r=d[(d.ST==2)]; q=r.groupby('PRG').agg(min=('ST','size'),s=('t','min'),e=('t','max'),W=('W','last')).reset_index()
na=q[q.PRG.str.endswith('_NA')]; print('\nrework programs (one or two reworks under one name)'); print(na.to_string(index=False)); 
# single rework blocks from the log
x=r[r.PRG.str.endswith('_NA')].copy(); x['blk']=((x.PRG!=x.PRG.shift())|(x.t.diff()>pd.Timedelta(minutes=90))).cumsum(); bl=x.groupby('blk').agg(PRG=('PRG','first'),s=('t','min'),e=('t','max'),min=('ST','size')); bl['W']=bl.s.dt.isocalendar().week; print('\nrework blocks in the log'); print(bl.to_string()); 
# FLS hours on the machine per job, inside the shift
b=j[j.M=='BAZ3'].copy(); b['s']=b.AN.fillna(pd.Timestamp('2026-10-05 06:00'))
b['onmach']=[sh(s,e) for s,e in zip(b.s,b.end)]; b['std']=np.where(b.nr>0,140,b.Teil.map(std)); b['W']=b.end.dt.isocalendar().week; b.loc[b.open,'W']=99
# split jobs across weeks for hours
rows=[]
for w in range(41,48):
    mo=pd.Timestamp('2026-10-05')+pd.Timedelta(weeks=w-41); a=mo+pd.Timedelta(hours=6); z=min(mo+pd.Timedelta(days=4,hours=22),NOW)
    for k,nm in [(0,'new'),(1,'rework')]:
        xx=b[(b.nr>0)==bool(k)]; rows.append((w,nm,sum(sh(max(s,a),min(e,z)) for s,e in zip(xx.s,xx.end) if min(e,z)>max(s,a))/60))
t=pd.DataFrame(rows,columns=['W','k','h']).pivot(index='W',columns='k',values='h').round(1); t['in shift']=[80]*6+[72]; t['empty']=(t['in shift']-t.new-t.rework).round(1); print('\nFLS: hours on CNC 3 by week (late sign-offs cut at the next sign-on)'); print(t.to_string())
rw=b[b.nr>0][['FA','Zeichnung','nr','s','end','onmach','W']]; print('\nreworks in FLS'); print(rw.to_string(index=False)); print(rw.groupby('W').onmach.agg(['size','sum']).assign(h=lambda y:(y['sum']/60).round(1)).to_string())
n=b[(b.nr==0)&~b.open].copy(); n['ratio']=(n.onmach/n['std']).round(2); print('\nnew parts: minutes on machine against standard, by type'); print(n.groupby('Teil').agg(n=('FA','size'),med=('onmach','median'),mean=('onmach','mean'),std=('std','first')).round(0).to_string()); print('\nlongest'); print(n.sort_values('ratio',ascending=False).head(12)[['FA','Zeichnung','Teil','s','end','onmach','std','ratio','W']].to_string(index=False))
print('\nthis week new parts'); print(n[n.W==47][['FA','Zeichnung','Teil','s','end','onmach','std','ratio']].to_string(index=False))
n.to_pickle('13_new.pkl'); rw.to_pickle('13_rework.pkl')
y=d[(d.PRG=='WK4631_OP20')]; print('\nWK4631 program, half-hour steps'); y=y.reset_index(drop=True); print(y.groupby(y.index//30).agg(t=('t','first'),rpm=('rpm','median'),load=('load','median'),head=('head','median')).to_string())
