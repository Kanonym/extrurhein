# BAZ3 controller log: coverage per day, gaps, status codes, weekly signal levels.
import pandas as pd, glob
fs=sorted(glob.glob('/srv/desk/e/Factory_files/IT/Machine data/BAZ3_LOG_2026_KW*.csv'))
d=pd.concat([pd.read_csv(f,sep=';',decimal=',',encoding='latin1').assign(file=f[-8:-4]) for f in fs],ignore_index=True)
d['t']=pd.to_datetime(d.ZEIT,format='%d.%m.%Y %H:%M:%S')
print(d.dtypes); print(d.shape, d.t.min(), d.t.max(), 'duplicates', d.t.duplicated().sum())
print(d.ST.value_counts(dropna=False))
print(d.groupby('file').agg(rows=('t','size'),first=('t','min'),last=('t','max')))
d['day']=d.t.dt.date
print(d.groupby('day').agg(rows=('t','size'),first=('t',lambda x:x.min().strftime('%H:%M')),last=('t',lambda x:x.max().strftime('%H:%M')),run=('ST',lambda x:(x==2).sum()),ready=('ST',lambda x:(x==1).sum()),service=('ST',lambda x:(x==9).sum())).to_string())
g=d.t.diff(); gg=d[g>pd.Timedelta(minutes=1)].assign(prev=d.t.shift(),gap=g); print('gaps inside a day >1 min:'); x=gg[gg.prev.dt.date==gg.t.dt.date][['prev','t','gap','file']]; print(x.to_string())
print('null per column', d.isna().sum().to_dict())
print(d[['AI_016','AI_017','AI_018','AI_021','AI_022']].describe().to_string())
r=d[(d.ST==2)]
print('running minutes only, mean per week'); print(r.groupby('file')[['AI_016','AI_017','AI_018','AI_021','AI_022']].mean().round(2).to_string())
print('max head temperature per week'); print(r.groupby('file')['AI_018'].max())
print(d.PRG.nunique()); print(d.PRG.value_counts().head(20)); print(sorted(d.PRG.dropna().unique())[-60:])
