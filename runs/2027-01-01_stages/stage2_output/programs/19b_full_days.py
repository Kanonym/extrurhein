# Counter-check: is the spindle hotter only because CNC 3 had fewer pauses? Compare days with a full 16 hours of work, and the same hour of the day.
import pandas as pd, openpyxl
d=pd.read_pickle('10_log.pkl'); B='/srv/desk/e/Factory_files/'
T=pd.DataFrame(list(openpyxl.load_workbook(B+'Factory management/Tagesbericht_Mechanik_2026.xlsx',data_only=True)['Tage'].values)[1:],columns=['Datum','W','M','neu','na','lauf','stop','bem']); T=T[T.M=='BAZ3']; T['day']=pd.to_datetime(T.Datum,format='%d.%m.%Y'); T['lauf']=T.lauf.str.replace(',','.').astype(float)
g=d.groupby(d.t.dt.normalize()).agg(run_min=('ST',lambda s:(s==2).sum()),flow=('flow',lambda s:s[s>0].median()),head_max=('head','max')); x=T.set_index('day').join(g)[['lauf','run_min','flow','head_max']]
full=x[x.lauf>=15.9]; print(full.to_string())
b=full[full.index<'2026-10-29']; n=full[full.index>='2026-11-16']; print('full days before the service:',len(b),'peak',b.head_max.min(),'to',b.head_max.max(),'| this week:',len(n),'peak',n.head_max.min(),'to',n.head_max.max())
x['after']=x.index>'2026-10-29'; w=x[x.run_min>600]; print('days with more than 10 h program time, correlation flow / peak temperature:',round(w.flow.corr(w.head_max),2),'| run minutes / peak temperature:',round(w.run_min.corr(w.head_max),2),'| only after 29 Oct flow/peak:',round(w[w.after].flow.corr(w[w.after].head_max),2))
import numpy as np
A=np.column_stack([np.ones(len(w)),w.flow,w.run_min/60]); c,_,_,_=np.linalg.lstsq(A,w.head_max,rcond=None); print('peak temperature = %.1f %+.2f x flow %+.2f x program hours'%tuple(c))
