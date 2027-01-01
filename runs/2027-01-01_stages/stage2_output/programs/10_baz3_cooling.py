# BAZ3: coolant flow and spindle head temperature per day, before and after the service on 29 Oct (clock corrected).
import pandas as pd, glob, numpy as np
B='/srv/desk/e/Factory_files/'
d=pd.concat([pd.read_csv(f,sep=';',decimal=',',encoding='latin1') for f in sorted(glob.glob(B+'IT/Machine data/BAZ3_LOG_2026_KW*.csv'))],ignore_index=True)
d['tm']=pd.to_datetime(d.ZEIT,format='%d.%m.%Y %H:%M:%S')
d['t']=d.tm-pd.to_timedelta(np.where(d.tm<'2026-10-25',7,67),unit='m')     # plant time
d=d.rename(columns={'AI_016':'rpm','AI_017':'load','AI_018':'head','AI_021':'inlet','AI_022':'flow'})
d.to_pickle('10_log.pkl')
d['day']=d.t.dt.date
print('flow when the coolant pump runs: zero-flow minutes by status'); print(d.assign(z=d.flow==0).groupby(['ST','z']).size().unstack(fill_value=0))
r=d[d.ST==2]
g=r.groupby('day').agg(run_min=('ST','size'),flow_med=('flow','median'),flow_min=('flow','min'),flow_max=('flow','max'),head_med=('head','median'),head_max=('head','max'),inlet=('inlet','median'),rpm=('rpm','mean'),load=('load','mean')).round(2)
print(g.to_string())
d['W']=d.t.dt.isocalendar().week; r=d[d.ST==2]
print(r.groupby('W').agg(flow_med=('flow','median'),flow_mean=('flow','mean'),head_med=('head','median'),head_max=('head','max')).round(2).to_string())
s=pd.Timestamp('2026-10-29 10:10'); e=pd.Timestamp('2026-10-29 12:20')
bef=r[r.t<s]; aft=r[r.t>e]
print('before service: flow median',bef.flow.median(),'| last running day before', r[(r.t<s)&(r.t>'2026-10-28')].flow.median(),'| first running hours after (29 Oct)', r[(r.t>e)&(r.t<'2026-10-30')].flow.median(),'| 30 Oct', r[(r.t>='2026-10-30')&(r.t<'2026-10-31')].flow.median(),'| 2 Nov', r[(r.t>='2026-11-02')&(r.t<'2026-11-03')].flow.median())
print('change in percent, 20 Nov against before service:', round((r[r.t>='2026-11-20'].flow.median()/bef.flow.median()-1)*100,1))
x=d[(d.t>='2026-10-29 09:00')&(d.t<='2026-10-29 20:00')]; print(x.groupby([x.t.dt.hour,'ST'])[['flow','head','inlet']].median().to_string())
