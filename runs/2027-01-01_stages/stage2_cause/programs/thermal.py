"""Does the lower flow explain the hotter head, or is it just more work on the machine?
Model per minute: T[i+1]=T[i] + a*load + b*rpm/1000 + c - k*(T[i]-Ts).  Fitted on the days BEFORE the service, then run on the days after
with the same cooling ("as if the flow were still 21 l/min") and compared with what was measured. Then k is fitted day by day and set against the flow."""
from parts import *
from scipy.optimize import least_squares
L=log_plant()
days={d:g.reset_index(drop=True) for d,g in L.groupby('d')}
def sim(p,g,k=None):
    a,b,c,k0=p; k=k0 if k is None else k
    T=np.empty(len(g)); T[0]=g['head'].iloc[:3].mean(); ld=g.load.values; rp=g.rpm.values/1000; ts=20.0; t=g.t.values.astype('datetime64[m]').astype(float)
    for i in range(1,len(g)):
        dt=min(t[i]-t[i-1],1.0) if t[i]-t[i-1]<2 else None
        T[i]=g['head'].iloc[i] if dt is None else T[i-1]+a*ld[i-1]+b*rp[i-1]+c-k*(T[i-1]-ts)
    return T
SV=pd.Timestamp('2026-10-29')
pre=[g for d,g in days.items() if d<SV]; post={d:g for d,g in days.items() if d>SV}
res=least_squares(lambda p: np.concatenate([sim(p,g)-g['head'].values for g in pre]),[0.003,0.01,0.01,0.02])
p=res.x; e=res.fun
print('fit before service: a,b,c,k=',p.round(5),' RMSE %.2f °C over %d min, %d days'%(np.sqrt(np.mean(e**2)),len(e),len(pre)))
print('time constant 1/k = %.0f min'%(1/p[3]))
rows=[]
for d,g in days.items():
    if d==SV: continue
    T=sim(p,g); kd=least_squares(lambda k: sim(p,g,k[0])-g['head'].values,[p[3]]).x[0]
    Tk=sim(p,g,kd)
    rows.append((d.date(),(g.ST==2).sum()/60,g.load.mean(),g.flow.mean(),g['head'].rolling(5).mean().max(),pd.Series(T).rolling(5).mean().max(),kd,np.sqrt(np.mean((Tk-g['head'].values)**2))))
D=pd.DataFrame(rows,columns=['day','run_h','load','flow','max_measured','max_if_cooling_as_before','k_day','rmse_k'])
D['excess']=D.max_measured-D.max_if_cooling_as_before
print(D.round(4).to_string())
A=D[pd.to_datetime(D.day)>SV]; B=D[pd.to_datetime(D.day)<SV]
print('before: excess of daily peak mean %.2f sd %.2f'%(B.excess.mean(),B.excess.std()),' after: last 10 working days mean %.2f'%A.tail(10).excess.mean())
print('k against flow, all days: r=%.3f'%np.corrcoef(D.k_day,D.flow)[0,1],' slope, intercept',np.polyfit(D.flow,D.k_day,1).round(6))
D.to_pickle('thermal.pkl'); np.save('thermal_p.npy',p); np.save('thermal_rmse.npy',np.sqrt(np.mean(e**2)))
# counterfactual: per run, the temperature in the last 30 min if the flow had stayed as before
R=pd.read_pickle('runs.pkl'); L['Tcf']=np.nan
for d,g in days.items():
    L.loc[L.d==d,'Tcf']=sim(p,g)
# nights: the simulation starts each day at the measured first value
cf=[]
for r in R.itertuples():
    g=L[L.run==r.run]; cf.append(g.Tcf.iloc[-30:].mean())
R['cf_last30']=cf
q=R[R.a>='2026-11-06 21:50']
print('runs from first reject on: measured >=30.0:',(q.h_last30>=30).sum(),' with cooling as before >=30.0:',(q.cf_last30>=30).sum(),' highest counterfactual %.1f'%q.cf_last30.max(), 'of',len(q))
R.to_pickle('runs.pkl')
