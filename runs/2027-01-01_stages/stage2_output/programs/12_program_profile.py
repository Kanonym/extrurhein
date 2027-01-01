# What a BAZ3 program looks like minute by minute: spindle speed, load and head temperature. Where in the program is the spindle hot?
import pandas as pd, numpy as np
d=pd.read_pickle('10_log.pkl'); r=d[d.PRG.notna()].copy()
pd.set_option('display.width',250)
for p in ['WK4472_OP20','WK4634_OP20','WK4488_OP20','DH3368_OP20','WK4638_NA','WK4639_OP20']:
    x=r[r.PRG==p].reset_index(drop=True); x['n']=x.index; x['bin']=x.n//15
    print('='*60,p,len(x),'min',x.t.min(),x.t.max(), x.ST.value_counts().to_dict())
    print(x.groupby('bin').agg(t=('t','first'),ST=('ST','max'),rpm=('rpm','median'),load=('load','median'),head=('head','median'),flow=('flow','median')).to_string())
