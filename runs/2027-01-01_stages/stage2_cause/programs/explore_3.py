"""Run-length view of the program steps: one step = same speed level between two speed-0 minutes (tool change)."""
from common import *
L=load_log()
off=lambda t: pd.Timedelta(minutes=7) if t<pd.Timestamp('2026-10-25') else pd.Timedelta(minutes=67)
L['t']=L.t_raw-L.t_raw.map(off)
L['run']=(L.PRG!=L.PRG.shift()).cumsum()
def steps(d):
    d=d.reset_index(drop=True)
    lvl=(d.rpm/50).round()*50
    # new step when level moves by more than 3 %
    brk=[True]+[abs(d.rpm[i]-d.rpm[i-1])>max(40,0.03*max(d.rpm[i],d.rpm[i-1])) for i in range(1,len(d))]
    d['s']=np.cumsum(brk)
    return d.groupby('s').agg(a=('t','min'),n=('t','size'),rpm=('rpm','median'),load=('load','mean'),lmax=('load','max'),h0=('head','first'),h1=('head','last'),flow=('flow','mean')).reset_index(drop=True)
runs=[g for _,g in L[L.PRG!=''].groupby('run')]
want=['WK4470_OP20','WK4572_OP20','DH3435_OP20','WK4481_OP20','WK4623_OP20','WK4623_NA','DH3367_OP20','DH3367_NA','WK4625_NA','WK4486_OP20','WK4486_NA','WK4638_NA','WK4488_OP20','WK4488_NA','DH3514_OP20','DH3514_NA']
for g in runs:
    p=g.PRG.iloc[0]
    if p in want:
        print('\n###',p,g.t.min(),'->',g.t.max(),len(g),'min')
        print(steps(g).round(1).to_string())
