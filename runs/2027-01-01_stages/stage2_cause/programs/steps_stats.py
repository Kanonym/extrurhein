"""Which speed levels occur in which program type, and where in the program."""
from parts import *
L,R=build()
allr=[]
for r in R.itertuples():
    g=steps(L[L.run==r.run]); 
    s=g[g.rpm>0].groupby('s').agg(a=('t','min'),n=('t','size'),rpm=('rpm','median'),load=('load','mean'),lsd=('load','std'),h_mean=('head','mean'),h_end=('head','last'),flow=('flow','mean')).reset_index(drop=True)
    s['pos']=np.arange(1,len(s)+1); s['N']=len(s); s['FA']=r.FA;s['Z']=r.Z;s['op']=r.op;s['no']=r.no;s['res']=r.res;s['typ']=r.typ
    allr.append(s)
S=pd.concat(allr); S['lev']=pd.cut(S.rpm,[0,800,970,1080,1170,1240,1450,1800,2700,3900,5300,6500,6900,7900,9100],labels=['?','945','1045','1145','1195','1395','1695','2595','3795','5195','6400','6800','7790','8895'])
pd.set_option('display.width',250); pd.set_option('display.max_rows',500)
t=S.groupby(['op','lev'],observed=True).agg(steps=('n','size'),runs=('Z','nunique'),min_pos=('pos','min'),max_pos=('pos','max'),mean_load=('load','mean'),dur=('n','mean'))
t['from_end_min']=S.assign(e=S.N-S.pos).groupby(['op','lev'],observed=True).e.min(); t['from_end_max']=S.assign(e=S.N-S.pos).groupby(['op','lev'],observed=True).e.max()
print(t.round(1).to_string())
print('runs per op',S.groupby('op').apply(lambda d:d[['FA','no']].drop_duplicates().shape[0],include_groups=False))
# which level occurs in EVERY run?
S['key']=S.FA+S.op+S.no.astype(str)
k=S.groupby('op').key.nunique()
print((S.drop_duplicates(['key','lev']).groupby(['op','lev'],observed=True).size()/S.op.map(k).groupby(S.op).first()).unstack(0).round(2) if False else S.drop_duplicates(['key','lev']).groupby(['lev','op'],observed=True).size().unstack())
S.to_pickle('steps.pkl')
# first step in every run
f=S[S.pos==1]; print('first step level'); print(f.groupby(['op','lev'],observed=True).size())
print('first step load by op'); print(f.groupby('op').load.describe().round(1))
l=S[S.pos==S.N]; print('last step level'); print(l.groupby(['op','lev'],observed=True).size())
# second to last
