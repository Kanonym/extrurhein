"""One row per BAZ3 program run with its measuring result. Plant time = raw log time minus 7 min (to 24 Oct) or 67 min (from 25 Oct)."""
from common import *
def off(t): return pd.Timedelta(minutes=7) if t<pd.Timestamp('2026-10-25') else pd.Timedelta(minutes=67)
def log_plant():
    L=load_log(); L['t']=L.t_raw-L.t_raw.map(off); L['d']=L.t.dt.normalize()
    L['run']=(L.PRG!=L.PRG.shift()).cumsum(); return L
def steps(d):
    d=d.reset_index(drop=True)
    brk=[True]+[abs(d.rpm[i]-d.rpm[i-1])>max(40,0.03*max(d.rpm[i],d.rpm[i-1])) for i in range(1,len(d))]
    d['s']=np.cumsum(brk); return d
def build(L=None):
    L=log_plant() if L is None else L
    C=load_coois(); CO=load_co()
    z2fa=dict(zip(C.Zeichnung.map(key),C.FA)); typ=dict(zip(C.FA,C.Materialkurztext)); kd=dict(zip(C.FA,C.Kundenauftrag)); zn=dict(zip(C.FA,C.Zeichnung))
    res={}
    for r in CO[CO.Arbeitsplatz=='MESSR'].itertuples(): res[(r.FA,r.Vorgang)]=('ok' if r.gut>0 else 'bad',r.tag)
    rows=[];cnt={}
    for _,g in L[L.PRG!=''].groupby('run'):
        z,op=g.PRG.iloc[0].split('_'); fa=z2fa[z]
        cnt[(fa,op)]=cnt.get((fa,op),0)+1
        k={'OP20':'0030','NA':'003%d'%cnt[(fa,op)]}[op]
        v=res.get((fa,k))
        rows.append(dict(FA=fa,Z=zn[fa],typ=typ[fa],kunde=kd[fa],op=op,no=cnt[(fa,op)],a=g.t.min(),b=g.t.max(),n=len(g),res=v[0] if v else 'open',res_tag=v[1] if v else pd.NaT,run=g.run.iloc[0]))
    return L,pd.DataFrame(rows)
if __name__=='__main__':
    pd.set_option('display.width',250); pd.set_option('display.max_rows',500)
    L,R=build()
    print(R.groupby(['op','res']).size())
    print(R[R.a>='2026-10-29'].to_string())
