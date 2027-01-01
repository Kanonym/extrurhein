"""Step 1 of the skill: are the clocks aligned? Offsets of the BAZ3 log against FLS and against the downtime list."""
from common import *
L=load_log(); F=load_fls(); C=load_coois(); M=load_msgs('BAZ3')
z2fa=dict(zip(C.Zeichnung.map(key),C.FA))
# one "run" = consecutive log rows with the same program name
L['run']=(L.PRG!=L.PRG.shift()).cumsum()
R=L[L.PRG!=''].groupby('run').agg(PRG=('PRG','first'),a=('t_raw','min'),b=('t_raw','max'),n=('PRG','size')).reset_index(drop=True)
R['z']=R.PRG.str.split('_').str[0]; R['op']=R.PRG.str.split('_').str[1]; R['FA']=R.z.map(z2fa)
print('program runs',len(R),' without an order number:',R.FA.isna().sum())
print('BAZ3 bookings by type'); print(F[F.Platz=='BAZ3'].Art.value_counts())
f=F[F.Platz=='BAZ3'].sort_values('t')
rows=[]
for _,r in R.iterrows():
    g=f[f['FA-Nr']==r.FA]
    an=g[g.Art=='AN'].t; ab=g[g.Art=='AB'].t
    # nearest booking inside +-4 h of the raw log time
    da=(r.a-an).dt.total_seconds()/60; db=(r.b-ab).dt.total_seconds()/60
    rows.append((r.PRG,r.a,r.b,da[da.abs()<240].abs().min() if len(da) else None, da.loc[da.abs().idxmin()] if len(da) else None, db.loc[db.abs().idxmin()] if len(db) else None))
D=pd.DataFrame(rows,columns=['PRG','a','b','x','start_minus_AN','end_minus_AB'])
D['period']=np.where(D.a<pd.Timestamp('2026-10-25'),'before 25 Oct','after 25 Oct')
pd.set_option('display.width',200)
print(D.drop(columns='x').to_string())
print(D.groupby('period')[['start_minus_AN','end_minus_AB']].describe().T.to_string())
