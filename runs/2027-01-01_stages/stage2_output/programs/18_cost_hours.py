# Cost in hours, this week and last week: rework on CNC 3, extra measuring, the blocked parts, the stop on CNC 1.
import pandas as pd
B='/srv/desk/e/Factory_files/'; j=pd.read_pickle('07_jobs.pkl')
def sh(s,e):
    tot=0; day=s.normalize()
    while day<=e.normalize():
        if day.weekday()<5:
            a=max(s,day+pd.Timedelta(hours=6)); z=min(e,day+pd.Timedelta(hours=22))
            if z>a: tot+=(z-a).total_seconds()/60
        day+=pd.Timedelta(days=1)
    return tot
b=pd.read_csv(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',sep=';',dtype=str,encoding='latin1'); b['t']=pd.to_datetime(b.Buchung,format='%d.%m.%Y %H:%M')
k=j[j.M=='BAZ3'].copy(); k['s']=k.AN.fillna(pd.Timestamp('2026-10-05 06:00')); k['min']=[sh(s,e) for s,e in zip(k.s,k.end)]
W={46:('2026-11-09 06:00','2026-11-13 22:00'),47:('2026-11-16 06:00','2026-11-20 14:00')}
for w,(a,z) in W.items():
    a,z=pd.Timestamp(a),pd.Timestamp(z); r=k[k.nr>0]; h=sum(sh(max(s,a),min(e,z)) for s,e in zip(r.s,r.end) if min(e,z)>max(s,a)); print('KW',w,'rework on CNC 3 inside the week:',h,'min =',round(h/60,1),'h; share of',sh(a,z)/60,'h:',round(h/sh(a,z)*100,1),'%; equals',round(h/295,1),'new parts at the mean standard of 295 min')
# extra measuring = second and third measurements
m=b[b.Platz=='MESSR'].sort_values('t'); rows=[]
for fa,x in m.groupby('FA-Nr'):
    an=list(x[x.Art=='AN'].t); ab=list(x[x.Art=='AB'].t)
    if fa in set(k[k.nr>0].FA):
        for i,s in enumerate(an):
            e=[y for y in ab if y>=s]; rows.append((fa,i+1,s,e[0] if e else pd.NaT,sh(s,e[0]) if e else None))
M=pd.DataFrame(rows,columns=['FA','n','s','e','min']); M['W']=M.s.dt.isocalendar().week; print('\nmeasurements of parts that went to rework'); print(M.to_string(index=False)); print('extra measurements (2nd, 3rd) per week'); print(M[M.n>1].groupby('W')['min'].agg(['size','sum']).assign(h=lambda y:(y['sum']/60).round(1)).to_string())
bl=k[k.FA.isin(['FA-204762','FA-205432','FA-205489'])].groupby(['FA','Zeichnung','Auftrag'])['min'].agg(['size','sum']); bl['h']=(bl['sum']/60).round(1); print('\nmachine time already in the three blocked tool heads'); print(bl.to_string()); print('sum h',round(bl['sum'].sum()/60,1)); print('to make them again at standard: 3 x 330 min =',3*330/60,'h')
print('CNC 1 stop this week: 85 min in the list = ',round(85/60,1),'h; controller 88.5 min')
