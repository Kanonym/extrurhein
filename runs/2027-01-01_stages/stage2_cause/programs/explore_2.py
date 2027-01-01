"""Daily view of the spindle cooling and the spindle head, on corrected (plant) time."""
from common import *
L=load_log(); M=load_msgs('BAZ3')
off=lambda t: pd.Timedelta(minutes=7) if t<pd.Timestamp('2026-10-25') else pd.Timedelta(minutes=67)
L['t']=L.t_raw-L.t_raw.map(off); L['d']=L.t.dt.date
M['t']=M.t_raw-M.t_raw.map(off); M['d']=M.t.dt.date
run=L[L.ST==2]
g=L.groupby('d').agg(run_h=('ST',lambda s:(s==2).sum()/60),flow_med=('flow','median'),flow_min=('flow','min'),flow_max=('flow','max'),supply=('supply','mean'),head_start=('head','first'),head_mean=('head','mean'),head_max=('head','max'),load_mean=('load','mean'))
g['n7041']=M[M.code==7041].groupby('d').size()
g['n7041']=g.n7041.fillna(0).astype(int)
print(g.round(2).to_string())
print('total 7041',(M.code==7041).sum(), 'first',M[M.code==7041].t.min(),'last',M[M.code==7041].t.max())
# around the service
s=L[(L.t>='2026-10-28 21:30')&(L.t<='2026-10-29 17:00')]
print(s.set_index('t')[['PRG','ST','rpm','load','head','supply','flow']].iloc[::6].to_string())
