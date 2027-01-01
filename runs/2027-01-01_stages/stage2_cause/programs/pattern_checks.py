"""Step 2 of the skill: the pattern checks on everything else that could explain the rejects. Plant time throughout."""
from parts import *
from scipy.stats import fisher_exact, mannwhitneyu
pd.set_option('display.width',250); pd.set_option('display.max_rows',500)
L=log_plant(); R=pd.read_pickle('runs.pkl'); S=pd.read_pickle('steps.pkl'); M=load_msgs('BAZ3'); M['t']=M.t_raw-M.t_raw.map(off)
F=load_fls(); CO=load_co(); C=load_coois()
P=R[R.res!='open'].copy(); P['bad']=(P.res=='bad')
Q=P[P.a>='2026-11-06 21:50'].copy(); FC=Q[Q.op=='OP20']; NA=Q[Q.op=='NA']
def auc(x,y):
    x=np.asarray(x,float);y=np.asarray(y,bool); a=x[y];b=x[~y]
    return np.mean([(i>b).mean()+0.5*(i==b).mean() for i in a])
print('runs with a result: all',len(P),' since first reject',len(Q),' first cuts',len(FC),'bad',FC.bad.sum(),' rework',len(NA),'bad',NA.bad.sum())

print('\n1. HOT HEAD (last 30 min >= 30.0) against result, all runs since 5 Oct')
hot=P.h_last30>=30; t=[[int((hot&P.bad).sum()),int((hot&~P.bad).sum())],[int((~hot&P.bad).sum()),int((~hot&~P.bad).sum())]]; print(t,'Fisher p=%.1e'%fisher_exact(t)[1])
hq=Q.h_last30>=30; t=[[int((hq&Q.bad).sum()),int((hq&~Q.bad).sum())],[int((~hq&Q.bad).sum()),int((~hq&~Q.bad).sum())]]; print('only since first reject',t,'Fisher p=%.1e'%fisher_exact(t)[1],' AUC %.2f'%auc(Q.h_last30,Q.bad))
rng=np.random.default_rng(1); a0=auc(Q.h_last30,Q.bad); y=Q.bad.values.copy(); n=0
for i in range(20000):
    rng.shuffle(y); n+=auc(Q.h_last30,y)>=a0
print('permutation test on the AUC (no threshold chosen): %d of 20000 shuffles as good'%n)
x=NA; h=x.h_last30>=30; print('rework only: hot %d bad of %d, cool %d bad of %d'%((h&x.bad).sum(),h.sum(),(~h&x.bad).sum(),(~h).sum()))

print('\n2. REWORK BY START TIME'); NA2=NA.assign(hr=NA.a.dt.hour+NA.a.dt.minute/60)
print(NA2[['Z','no','a','b','n','h_last30','res']].sort_values('a').to_string())
# first job of the day = running at 06:30 or started before 09:00
e=(NA2.hr<9)|(NA2.b.dt.hour<9); print('finished or started before 09:00: %d good of %d ; later: %d good of %d'%((e&~NA2.bad).sum(),e.sum(),(~e&~NA2.bad).sum(),(~e).sum()))

print('\n3. SHIFT in which the run ended (early 06-14, late 14-22)')
Q['shift']=np.where(Q.b.dt.hour<14,'early','late'); print(Q.groupby(['op','shift']).bad.agg(['sum','size']))
pre=P[P.a<'2026-10-29']; print('before the service, late shift:',int((pre.b.dt.hour>=14).sum()),'runs, bad',int(pre[pre.b.dt.hour>=14].bad.sum()))
early=Q[Q['shift']=='early']; h=early.h_last30>=30; print('inside the early shift: hot %d bad of %d, cool %d bad of %d'%((h&early.bad).sum(),h.sum(),(~h&early.bad).sum(),(~h).sum()))
late=Q[Q['shift']=='late']; h=late.h_last30>=30; print('inside the late shift: hot %d bad of %d, cool %d bad of %d'%((h&late.bad).sum(),h.sum(),(~h&late.bad).sum(),(~h).sum()))

print('\n4. PART TYPE, first cuts'); print(FC.groupby('typ').bad.agg(['sum','size'])); print(FC.groupby('typ').h_last30.describe().round(2))
for ty in ['Dornhalter','Werkzeugkopf']:
    d=Q[Q.typ==ty]; h=d.h_last30>=30; print(ty,'hot %d bad of %d, cool %d bad of %d'%((h&d.bad).sum(),h.sum(),(~h&d.bad).sum(),(~h).sum()))
print('drawings with a reject',Q[Q.bad].Z.nunique(),' customer orders',Q[Q.bad].kunde.nunique())

print('\n5. TOOL T14'); T=M[M.code==6002].t.reset_index(drop=True); print(T.to_string())
for tt in T:
    r=L[(L.t<=tt)].iloc[-1]; print('  ',tt,'log program',repr(r.PRG),'rpm',r.rpm,'load',r.load,'ST',r.ST)
Q['since_T14_h']=[ ((L.t>T[T<=b].max())&(L.t<=b)&(L.ST==2)).sum()/60 for b in Q.b]
print('running hours since last T14 message: bad median %.1f, ok median %.1f, AUC %.2f'%(Q[Q.bad].since_T14_h.median(),Q[~Q.bad].since_T14_h.median(),auc(Q.since_T14_h,Q.bad)))
seg=pd.cut(Q.b,[pd.Timestamp('2026-11-05 08:00'),T.iloc[6],pd.Timestamp('2026-11-21')],labels=['5 Nov to 12 Nov message','after 12 Nov message']); print(Q.groupby(seg,observed=True).bad.agg(['sum','size']))
print('T14 messages before the first rejected run started:',int((T<pd.Timestamp('2026-11-06 21:50')).sum()))

print('\n6. SPINDLE LOAD in the first step (same in every program, ~1195 rpm): dull tool or harder material would show here')
f=S[(S.pos==1)&(S.rpm.between(1150,1250))].merge(R[['Z','op','no','a','res']],on=['Z','op','no'],suffixes=('_s',''))
f['per']=np.where(f.a<pd.Timestamp('2026-10-29'),'before service',np.where(f.a<pd.Timestamp('2026-11-06 21:50'),'service to first reject','since first reject'))
print(f.groupby('per').load.agg(['mean','std','size']).round(2)); print('since first reject, bad %.1f ok %.1f'%(f[(f.per=='since first reject')&(f.res=='bad')].load.mean(),f[(f.per=='since first reject')&(f.res=='ok')].load.mean()))

print('\n7. PALLET MESSAGES 5204'); 
for tt in M[M.code==5204].t:
    k=R[(R.a<=tt)&(R.b>=tt)]; print('  ',tt,(k.Z.iloc[0]+' '+k.op.iloc[0]+' '+k.res.iloc[0]) if len(k) else 'between programs')

print('\n8. MEASURING ROOM: hours from end of program to start of measuring')
f3=F[F.Platz=='MESSR'].sort_values('t'); w=[]
for r in R.itertuples():
    an=f3[(f3['FA-Nr']==r.FA)&(f3.Art=='AN')&(f3.t>r.b)].t; w.append((an.min()-r.b).total_seconds()/3600 if len(an) else np.nan)
R['wait']=w; Q['wait']=R.loc[Q.index,'wait']; P['wait']=R.loc[P.index,'wait']
print('bad: min %.1f median %.1f ; ok: min %.1f median %.1f ; missing %d'%(Q[Q.bad].wait.min(),Q[Q.bad].wait.median(),Q[~Q.bad].wait.min(),Q[~Q.bad].wait.median(),Q.wait.isna().sum()))
fa3=set(R.FA); o=CO[(CO.Arbeitsplatz=='MESSR')&~CO.FA.isin(fa3)&(CO.tag>='2026-11-09')].merge(C[['FA','Materialkurztext']],on='FA'); print('parts from other machines measured since 9 Nov:',len(o),'rejected',int((o.na>0).sum())); print(o.groupby('Materialkurztext').agg(n=('FA','size'),bad=('na','sum')))

print('\n9. COLD RAW PART: hours from goods-in (WE) booking-off to start on BAZ3, first cuts')
we=F[(F.Platz=='WE')&(F.Art=='AB')].groupby('FA-Nr').t.max(); FC=FC.assign(we=[(r.a-we.get(r.FA,pd.NaT)).total_seconds()/3600 if r.FA in we else np.nan for r in FC.itertuples()])
print(FC[['Z','we','res']].sort_values('we').round(1).to_string()); d=FC.dropna(subset=['we']); print('AUC (short storage -> bad) %.2f'%(1-auc(d.we,d.bad)))

print('\n10. WRONG MACHINE IN THE BOOKING'); b=F[(F.Terminal=='T09')&(F.Platz!='BAZ3')|((F.Platz=='BAZ3')&(F.Terminal!='T09'))]; print(b.to_string())
k=R[(R.Z=='WK-4625')&(R.op=='OP20')]; print('BAZ3 log, program WK4625_OP20:',k.a.iloc[0],'to',k.b.iloc[0]); print(CO[(CO.FA=='FA-205432')&(CO.Vorgang=='0020')][['Buchungsdatum','FA','Vorgang','Arbeitsplatz']].to_string())
ap=load_ap(); ap=ap[ap['FA-Nr'].isin(fa3)]; print('work plan stations of the BAZ3 orders that are in the work package file:',ap.Platz.value_counts().to_dict())
bz1=F[(F.Platz=='BAZ1')&(F['FA-Nr'].isin(fa3))]; print('BAZ3 orders with a BAZ1 booking:',bz1['FA-Nr'].unique())

print('\n11. MESSAGE 7041 low flow: flow reading at the message')
m=M[M.code==7041]; fl=[L[(L.t<=x)&(L.t>x-pd.Timedelta(minutes=5))].flow.mean() for x in m.t]; print('messages',len(m),'class',m.cls.unique(),' first',m.t.iloc[0],' flow at first %.1f, highest flow at any message %.1f'%(fl[0],max(fl)))
x=L[(L.t>='2026-10-29 12:20')]; r10=x.set_index('t').flow.rolling(10).mean(); print('first time the 10-minute mean flow is under 16.0:',r10[r10<16].index[0]); print('messages per working day since 2 Nov %.1f'%(len(m)/m.t.dt.date.nunique()))
R.to_pickle('runs.pkl')
