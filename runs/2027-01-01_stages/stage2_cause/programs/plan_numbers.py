"""Numbers for the plan: warm-up and cool-down in the present state, control chart of the flow, open parts, queue, cost of rework in machine hours."""
from parts import *
pd.set_option('display.width',250); pd.set_option('display.max_rows',500)
L=log_plant(); R=pd.read_pickle('runs.pkl'); p=np.load('thermal_p.npy'); D=pd.read_pickle('thermal.pkl')
SV=pd.Timestamp('2026-10-29'); C=load_coois(); F=load_fls()

print('A. WARM-UP: minutes from 06:00 until the 5-minute mean first reaches 28 / 29 / 30 C')
for d,g in L.groupby('d'):
    if d<pd.Timestamp('2026-11-09'): continue
    m=g.set_index('t')['head'].rolling(5).mean(); out=[]
    for lim in (28,29,30):
        x=m[m>=lim]; out.append(int((x.index[0]-(d+pd.Timedelta(hours=6))).total_seconds()/60) if len(x) else None)
    print('  ',d.date(),out,' share of running minutes at or above 30: %.0f %%'%(100*((g['head']>=30)&(g.ST==2)).sum()/(g.ST==2).sum()))
b=L[(L.d<SV)]; print('before the service: running minutes at or above 30.0:',int(((b['head']>=30)&(b.ST==2)).sum()),'of',int((b.ST==2).sum()),' highest single reading %.1f'%b['head'].max())

print('\nB. COOL-DOWN of the idle head, model with the cooling of this week')
k=D.tail(5).k_day.mean(); a_,b_,c_,k0=p; now=L['head'].iloc[-5:].mean(); print('k this week %.4f per min (before service %.4f), head now %.1f C'%(k,k0,now))
Teq=20+c_/k
for h in (1,1.5,2,2.5,3,4): print('   after %.1f h idle: %.1f C'%(h,Teq+(now-Teq)*np.exp(-k*60*h)))
# check the model against real idle stretches
idle=[];L['idle']=(L.ST==1); L['blk']=(L.idle!=L.idle.shift()).cumsum()
for _,g in L[L.idle].groupby(['d','blk']):
    if len(g)>=90 and g['head'].iloc[0]>25: idle.append((g.t.iloc[0],len(g),g['head'].iloc[0],g['head'].iloc[60],g['head'].iloc[89]))
print('   real idle stretches over 90 min that began warm (start, min, at 0, 60, 90 min):'); print(pd.DataFrame(idle).round(1).to_string(header=False))

print('\nC. A COLD REWORK in the present state (model): head at the end of the last 30 min')
na=R[(R.op=='NA')]; ld=na.load.median(); rp=np.median([L[L.run==r].rpm.mean() for r in na.run]); n=int(na.n.median()); print('   typical rework: %d min, load %.0f %%, %.0f 1/min'%(n,ld,rp))
for T0 in (20.5,22,24,25,26):
    for nn in (n,166):
        T=T0; tr=[]
        for i in range(nn): T=T+a_*ld+b_*rp/1000+c_-k*(T-20); tr.append(T)
        print('   start %.1f C, %d min: last 30 min at %.1f C'%(T0,nn,np.mean(tr[-30:])))

print('\nD. CONTROL CHART of the cooling flow: individuals, one point = median of a working day, limits from the 18 days before the service')
f=L[(L.ST!=9)].groupby('d').flow.median(); b=f[f.index<SV]; mr=b.diff().abs().dropna().mean(); cl=b.mean(); ucl=cl+2.66*mr; lcl=cl-2.66*mr
aft=L[(L.t>='2026-10-29 12:20')].groupby('d').flow.median()
print('   centreline %.2f  UCL %.2f  LCL %.2f  (n=%d days, mean moving range %.2f)'%(cl,ucl,lcl,len(b),mr)); print('   points outside before the service:',int(((b>ucl)|(b<lcl)).sum()),' after:',int((aft<lcl).sum()),'of',len(aft),' first:',aft.index[0].date(),'%.1f'%aft.iloc[0])
run=0
for i in range(1,len(aft)):
    run=run+1 if aft.iloc[i]<aft.iloc[i-1] else 0
    if run==5: print('   trend rule (6 falling in a row) fires on',aft.index[i].date()); break
print('   today %.1f = %.0f %% of the centreline'%(aft.iloc[-1],100*aft.iloc[-1]/cl))
s0=L[(L.t>='2026-10-29 06:00')&(L.t<'2026-10-29 10:10')].flow; s1=L[(L.t>='2026-10-29 12:20')&(L.t<'2026-10-29 16:11')].flow
print('   29 Oct, last 4 h before the service: %.2f (min %.1f) ; first 4 h after: %.2f (max %.1f) ; machine idle in both'%(s0.mean(),s0.min(),s1.mean(),s1.max()))
print('   supply temperature: before %.2f, since the service %.2f'%(L[L.t<'2026-10-29 10:10'].supply.mean(),L[L.t>='2026-10-29 12:20'].supply.mean()))
print('\nE. CONTROL CHART of the head temperature (last 30 min of each run), limits from the 47 runs before the service')
h=R[R.a<SV].sort_values('a').h_last30; mr=h.diff().abs().dropna().mean(); print('   centreline %.2f UCL %.2f LCL %.2f n=%d ; highest run before the service %.2f'%(h.mean(),h.mean()+2.66*mr,h.mean()-2.66*mr,len(h),h.max()))

print('\nF. BANDS, all 104 runs with a result'); P=R[R.res!='open']
for lo,hi in ((0,28.5),(28.5,30),(30,31.5),(31.5,99)): q=P[(P.h_last30>=lo)&(P.h_last30<hi)]; print('   %.1f to %.1f C: %d bad of %d'%(lo,hi,(q.res=='bad').sum(),len(q)))
for w in ('h_last10','h_last30','h_last60','h_laststep'): q=P[P[w]>=30]; k2=P[P[w]<30]; print('   window %-10s >=30.0: %d bad of %d ; below: %d bad of %d'%(w,(q.res=='bad').sum(),len(q),(k2.res=='bad').sum(),len(k2)))
Q=P[P.a>='2026-11-06 21:50']; rise=Q.h_last30-Q.h_first
au=lambda x:np.mean([(i>x[Q.res=='ok']).mean()+.5*(i==x[Q.res=='ok']).mean() for i in x[Q.res=='bad']]); print('   AUC since first reject: level %.2f, rise during the run %.2f'%(au(Q.h_last30),au(rise)))
print('   first run ever at or above 30.0:',P[P.h_last30>=30].sort_values('b')[['Z','op','b','h_last30','res']].head(4).to_string())

print('\nG. OPEN PARTS'); print(R[R.res=='open'][['Z','op','a','b','h_last30','h_max']].round(2).to_string())
print('   measuring bookings today:'); print(F[(F.Platz=='MESSR')&(F.t>='2026-11-20')][['Buchung','FA-Nr','Art']].to_string())

print('\nH. REWORK on BAZ3: runs',len(R[R.op=='NA']),' hours %.1f'%(R[R.op=='NA'].n.sum()/60),' share of all running minutes since 9 Nov %.0f %%'%(100*L[(L.t>='2026-11-09')&L.PRG.str.endswith('_NA')].shape[0]/((L.t>='2026-11-09')&(L.ST==2)).sum()))

print('\nI. QUEUE: die heads and mandrel holders not yet started on BAZ3')
done=set(R.FA); q=C[C.Materialkurztext.isin(['Werkzeugkopf','Dornhalter'])&~C.FA.isin(done)&C.Systemstatus.str.contains('FREI|EROF')]; we=F[(F.Platz=='WE')].groupby('FA-Nr').t.max(); q=q.assign(goods_in=q.FA.map(we)); print(q[['FA','Zeichnung','Materialkurztext','Kundenauftrag','Eckstarttermin','Eckendtermin','Systemstatus','goods_in']].to_string())
print('orders of line 26-113 that ran on BAZ3 so far:',int((R.kunde=='26-113').sum()))
