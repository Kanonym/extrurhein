# First look at the files: dtypes, gaps, codes, value ranges. No conclusions here.
import pandas as pd, glob, os
B='/srv/desk/b/Factory_files/'
logs=[]
for f in sorted(glob.glob(B+'IT/Machine data/BAZ3_LOG_*.csv')):
    d=pd.read_csv(f,sep=';',decimal=',',encoding='latin1',dtype={'PRG':str},keep_default_na=False)
    d['file']=os.path.basename(f); logs.append(d)
L=pd.concat(logs,ignore_index=True)
L['t']=pd.to_datetime(L.ZEIT,format='%d.%m.%Y %H:%M:%S')
print(L.dtypes); print(len(L)); print(L.ST.value_counts())
for c in ['AI_016','AI_017','AI_018','AI_021','AI_022']:
    L[c]=pd.to_numeric(L[c],errors='coerce')
print(L[['AI_016','AI_017','AI_018','AI_021','AI_022']].describe())
print(L[['AI_016','AI_017','AI_018','AI_021','AI_022']].isna().sum())
# per day first / last stamp and gaps
L['d']=L.t.dt.date
g=L.groupby('d').t.agg(['min','max','count'])
print(g.to_string())
dt=L.t.diff().dt.total_seconds()/60
print('gaps inside a day:')
m=(dt!=1)&(L.d==L.d.shift())
print(L[m][['t','PRG','ST']].assign(prev=L.t.shift()[m],gap_min=dt[m]).to_string())
print('ST=9 rows'); s=L[L.ST==9]; print(s.t.min(), s.t.max(), len(s)); print(s.groupby('d').t.agg(['min','max','count']))
print('programs',L.PRG.nunique()); print(L.groupby('PRG',sort=False).t.agg(['min','max','count']).to_string())
