"""Head temperature at different moments of the program against the measuring result."""
from parts import *
pd.set_option('display.width',280); pd.set_option('display.max_rows',500)
L,R=build()
S=pd.read_pickle('steps.pkl')
feat=[]
for r in R.itertuples():
    g=L[L.run==r.run].reset_index(drop=True); s=steps(g); cut=s[s.rpm>0]
    last=cut[cut.s==cut.s.max()]
    nz=cut.groupby('s').agg(rpm=('rpm','median'),load=('load','mean'),h=('head','mean'),n=('n' if 'n' in cut else 'rpm','size'))
    fin=cut[cut.load<20] ; l45=cut[(cut.rpm>1000)&(cut.rpm<1080)]
    low=nz[nz.load<16]
    feat.append(dict(run=r.run,h_first=g['head'].iloc[:5].mean(),h_mean=g['head'].mean(),h_max=g['head'].rolling(5,min_periods=1).mean().max(),h_last10=g['head'].iloc[-10:].mean(),h_last30=g['head'].iloc[-30:].mean(),h_last60=g['head'].iloc[-60:].mean(),
        h_laststep=last['head'].mean(), h_1045=l45['head'].mean() if len(l45) else np.nan, h_lowload=cut[cut.s.isin(low.index)]['head'].mean() if len(low) else np.nan,
        flow=g.flow.mean(),flow_last=g.flow.iloc[-30:].mean(),load=g.load.mean(),supply=g.supply.mean()))
R=R.merge(pd.DataFrame(feat),on='run')
R.to_pickle('runs.pkl')
P=R[R.res!='open'].copy(); P['y']=(P.res=='bad').astype(int)
def auc(x,y):
    x=np.asarray(x,float);y=np.asarray(y); k=~np.isnan(x); x=x[k];y=y[k]
    a=x[y==1];b=x[y==0]
    return np.mean([(i>b).mean()+0.5*(i==b).mean() for i in a]) if len(a) and len(b) else np.nan
cols=['h_first','h_mean','h_max','h_last10','h_last30','h_last60','h_laststep','h_1045','h_lowload','flow','flow_last','load','n','supply']
sets={'all runs':P,'all first cuts':P[P.op=='OP20'],'first cuts from 29 Oct':P[(P.op=='OP20')&(P.a>='2026-10-29')],'first cuts measured since 9 Nov, machined from 6 Nov 21:50':P[(P.op=='OP20')&(P.a>='2026-11-06 21:50')],'rework only':P[P.op=='NA'],'first cuts + rework from 6 Nov 21:50':P[P.a>='2026-11-06 21:50']}
for k,d in sets.items():
    print('\n==',k,'n=',len(d),'bad=',d.y.sum())
    for c in cols:
        b=d[d.y==1][c];o=d[d.y==0][c]
        print(f"  {c:11s} AUC {auc(d[c],d.y):.2f}   bad {b.min():.1f}..{b.max():.1f}   ok {o.min():.1f}..{o.max():.1f}")
print(P[P.a>='2026-11-06 21:50'].sort_values('h_last30')[['Z','op','no','a','b','n','res']+cols].round(2).to_string())
