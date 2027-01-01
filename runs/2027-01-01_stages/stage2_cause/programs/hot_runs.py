"""Every run with its head temperature in the last 30 min, sorted; also the runs before the first reject, and the three open parts."""
import pandas as pd, numpy as np
pd.set_option('display.width',250); pd.set_option('display.max_rows',500)
R=pd.read_pickle('runs.pkl')
c=['Z','op','no','a','b','n','res','h_first','h_last60','h_last30','h_last10','h_max','flow']
s=lambda d:d[c].assign(**{k:d[k].map('{:.2f}'.format) for k in ['h_first','h_last60','h_last30','h_last10','h_max','flow']}).to_string()
pre=R[R.a<'2026-10-29'].sort_values('h_last30',ascending=False)
print('BEFORE THE SERVICE, runs',len(pre),'bad',(pre.res=='bad').sum()); print(s(pre.head(12)))
mid=R[(R.a>='2026-10-29')&(R.a<'2026-11-06 21:50')].sort_values('h_last30',ascending=False)
print('\nSERVICE TO FIRST REJECT, runs',len(mid),'bad',(mid.res=='bad').sum()); print(s(mid))
print('\nOPEN (no result yet)'); print(s(R[R.res=='open']))
for lim in [29.5,29.75,30.0,30.25,30.5,31.0,31.5]:
    d=R[R.res!='open']
    for nm,q in {'all':d,'after service':d[d.a>='2026-10-29'],'first cuts after service':d[(d.a>='2026-10-29')&(d.op=='OP20')],'from first reject':d[d.a>='2026-11-06 21:50']}.items():
        h=q[q.h_last30>=lim]; k=q[q.h_last30<lim]
        print(f"limit {lim:5.2f} {nm:26s} hot: {(h.res=='bad').sum():2d} bad of {len(h):2d}    cool: {(k.res=='bad').sum():2d} bad of {len(k):2d}")
