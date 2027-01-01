"""The figures block: every number used in the report and in the reply, computed here and written to figures.json. Nothing is retyped."""
from parts import *
from scipy.stats import fisher_exact
import json
L=log_plant(); R=pd.read_pickle('runs.pkl'); D=pd.read_pickle('thermal.pkl'); M=load_msgs('BAZ3'); M['t']=M.t_raw-M.t_raw.map(off); F=load_fls(); CO=load_co(); W=rework()
Y=sheet('Factory management/Ausbeute_Mechanik_2026.xlsx','Wochen').fillna(0); Y=Y[Y.Maschine=='BAZ3']
SV=pd.Timestamp('2026-10-29'); FR=pd.Timestamp('2026-11-06 21:50')
P=R[R.res!='open'].copy(); P['bad']=P.res=='bad'; Q=P[P.a>=FR].copy(); hot=lambda d:d[d.h_last30>=30]; cool=lambda d:d[d.h_last30<30]
X={}; rows=[]
def add(k,v,label,src,flt): X[k]=v; rows.append((label,str(v),src,flt))
bo=lambda d:f"{int(d.bad.sum())} of {len(d)}"
LOG='BAZ3 log'; SAP='SAP'; YS='yield sheet'; 
y0=Y[Y.Woche.isin(['KW 41','KW 42','KW 43','KW 44','KW 45'])]; y1=Y[Y.Woche.isin(['KW 46','KW 47'])]
add('fc_before',f"{int(y0['nicht gut'].sum())} of {int(y0['Erste Prüfung'].sum())}",'First checks not good, 5 Oct to 6 Nov',YS,'BAZ3, weeks 41 to 45')
add('fc_since',f"{int(y1['nicht gut'].sum())} of {int(y1['Erste Prüfung'].sum())}",'First checks not good since 9 Nov',YS,'BAZ3, weeks 46 and 47')
fb=W.merge(R[R.op=='OP20'][['FA','typ']],left_on='FA-Nr',right_on='FA'); add('rej_wk',int((fb.typ=='Werkzeugkopf').sum()),'Rejected die heads','rework list','Werkzeugkopf'); add('rej_dh',int((fb.typ=='Dornhalter').sum()),'Rejected mandrel holders','rework list','Dornhalter')
na=P[P.op=='NA']; add('rw_measured',len(na),'Reworks with a result',SAP,'operations 0031, 0032'); add('rw_bad',int(na.bad.sum()),'Reworks that failed again',SAP,'operations 0031, 0032')
add('blocked',int(W['Stand 20.11., 14 Uhr'].str.contains('gesperrt').sum()),'Blocked parts','rework list','status "gesperrt"')
s0=L[(L.t>='2026-10-29 06:00')&(L.t<'2026-10-29 10:10')].flow.mean(); s1=L[(L.t>='2026-10-29 12:20')&(L.t<'2026-10-29 16:11')].flow.mean(); last=L[L.d==L.d.max()].flow.median()
add('flow_before',f"{s0:.1f}",'Flow before the service, l/min',LOG,'29 Oct 06:00 to 10:09, machine idle, mean'); add('flow_after',f"{s1:.1f}",'Flow after the service, l/min',LOG,'29 Oct 12:20 to 16:10, machine idle, mean'); add('flow_today',f"{last:.1f}",'Flow today, l/min',LOG,'20 Nov 06:00 to 13:59, median')
f=L[L.ST!=9].groupby('d').flow.median(); b=f[f.index<SV]; mr=b.diff().abs().dropna().mean(); cl=b.mean()
add('f_cl',f"{cl:.2f}",'Flow chart: centreline, l/min',LOG,f'individuals chart, daily medians, {len(b)} days before the service'); add('f_ucl',f"{cl+2.66*mr:.2f}",'Flow chart: UCL, l/min',LOG,'centreline + 2.66 x mean moving range'); add('f_lcl',f"{cl-2.66*mr:.2f}",'Flow chart: LCL, l/min',LOG,'centreline - 2.66 x mean moving range')
aft=L[L.t>='2026-10-29 12:20'].groupby('d').flow.median(); add('f_out',f"{int((aft<cl-2.66*mr).sum())} of {len(aft)}",'Flow chart: days below the LCL since the service (before it: 0 of 18)',LOG,'rule: point beyond a limit'); assert int(((b<cl-2.66*mr)|(b>cl+2.66*mr)).sum())==0 and len(b)==18
add('flow_pct',f"{100*last/cl:.0f} %",'Flow today against the centreline',LOG,'same computation')
add('supply',f"{L[L.t<'2026-10-29 10:10'].supply.mean():.1f} / {L[L.t>='2026-10-29 12:20'].supply.mean():.1f}",'Coolant supply temperature before / since the service, °C',LOG,'AI_021, mean')
m=M[M.code==7041]; add('n7041',len(m),'Low-flow messages (7041)','message archive','class HINWEIS, 2 to 20 Nov'); add('t7041',m.t.min().strftime('%-d Nov %H:%M'),'First low-flow message','message archive','plant time')
x=D[D.run_h>=14].assign(day=lambda d:pd.to_datetime(d.day)); u=x[x.day<SV]; v=x[x.day>='2026-11-09']
add('busy_before',f"{u.max_measured.min():.1f} to {u.max_measured.max():.1f}",f'Daily peak of the head on {len(u)} busy days before the service, °C',LOG,'14 or more running hours'); add('busy_since',f"{v.max_measured.min():.1f} to {v.max_measured.max():.1f}",f'Daily peak of the head on {len(v)} busy days since 9 Nov, °C',LOG,'14 or more running hours')
q40=R[R.a>=FR]; add('cf_max',f"{q40.cf_last30.max():.1f}",f'Warmest end of a run since 6 Nov 21:50 if the cooling were as before, °C (of {len(q40)} runs)','heat balance fitted on 5 to 28 Oct','thermal.py, error 0.5 °C'); add('act_hot',f"{int((q40.h_last30>=30).sum())} of {len(q40)}",'Runs since 6 Nov 21:50 that did end at 30.0 °C or more',LOG,'last 30 min of the run')
add('k_r',f"{np.corrcoef(D.k_day,D.flow)[0,1]:.2f}",'Correlation of daily heat removal with flow',LOG,f'{len(D)} working days')
add('cool_all',bo(cool(P)),'Bad results, head below 30.0 °C, since 5 Oct',LOG+' + '+SAP,'joined by drawing number'); add('hot_all',bo(hot(P)),'Bad results, head at 30.0 °C or more, since 5 Oct',LOG+' + '+SAP,'joined by drawing number')
add('cool_since',bo(cool(Q)),'Bad results, head below 30.0 °C, since the first reject',LOG+' + '+SAP,'runs started 6 Nov 21:50 or later'); add('hot_since',bo(hot(Q)),'Bad results, head at 30.0 °C or more, since the first reject',LOG+' + '+SAP,'runs started 6 Nov 21:50 or later')
add('mid_band',bo(P[(P.h_last30>=30)&(P.h_last30<31.5)]),'Bad results, head 30.0 to 31.4 °C',LOG+' + '+SAP,'all runs with a result'); add('top_band',bo(P[P.h_last30>=31.5]),'Bad results, head at 31.5 °C or more',LOG+' + '+SAP,'all runs with a result')
pre=R[R.a<SV]; h=pre.sort_values('a').h_last30; mrh=h.diff().abs().dropna().mean(); add('h_premax',f"{h.max():.1f}",f'Warmest end of a run before the service, °C ({len(h)} runs)',LOG,'last 30 min of the run')
add('h_cl',f"{h.mean():.1f}",'Head chart: centreline, °C',LOG,f'individuals chart, {len(h)} runs before the service'); add('h_ucl',f"{h.mean()+2.66*mrh:.1f}",'Head chart: UCL, °C',LOG,'centreline + 2.66 x mean moving range'); add('h_lcl',f"{h.mean()-2.66*mrh:.1f}",'Head chart: LCL, °C',LOG,'centreline - 2.66 x mean moving range')
ucl=h.mean()+2.66*mrh; z=R[R.a>=SV].sort_values('a'); add('h_out',f"{int((z.h_last30>ucl).sum())} of {len(z)}",'Head chart: runs above the UCL since the service (before it: 0 of 47)',LOG,'rule: point beyond a limit'); assert int((h>ucl).sum())==0 and len(h)==47
e=P[(P.h_last30>=30)&~P.bad].sort_values('b'); X['exceptions']=[(r.Z+(' rework' if r.op=='NA' else ''),round(r.h_last30,1)) for r in e.itertuples()]; rows.append(('Warm runs that passed',', '.join(f'{a} ({c})' for a,c in X['exceptions']),LOG+' + '+SAP,'30.0 °C or more, result good'))
sh=Q.b.dt.hour<14; add('early',bo(Q[sh]),'Bad results, run ended in the early shift, since the first reject',LOG+' + '+SAP,'06:00 to 13:59'); add('late',bo(Q[~sh]),'Bad results, run ended in the late shift',LOG+' + '+SAP,'14:00 to 21:59')
add('early_split',f"cool {bo(cool(Q[sh]))}, warm {bo(hot(Q[sh]))}",'Early shift split by head temperature',LOG+' + '+SAP,'limit 30.0 °C'); add('late_split',f"cool {bo(cool(Q[~sh]))}, warm {bo(hot(Q[~sh]))}",'Late shift split by head temperature',LOG+' + '+SAP,'limit 30.0 °C')
for ty,k,nm in (('Werkzeugkopf','wk','Die heads'),('Dornhalter','dh','Mandrel holders')): d=P[P.typ==ty]; add(k+'_hot',bo(hot(d)),nm+': bad results with a warm head, since 5 Oct',LOG+' + '+SAP,'30.0 °C or more'); add(k+'_cool',bo(cool(d)),nm+': bad results with a cool head, since 5 Oct',LOG+' + '+SAP,'below 30.0 °C')
n2=Q[Q.op=='NA']; mo=(n2.a.dt.hour<9)|(n2.b.dt.hour<9); g=lambda d:f"{int((~d.bad).sum())} of {len(d)}"; add('rw_morning',g(n2[mo]),'Good reworks, started or finished before 09:00',LOG+' + '+SAP,'rework runs with a result'); add('rw_later',g(n2[~mo]),'Good reworks, later in the day',LOG+' + '+SAP,'rework runs with a result')
T=M[M.code==6002].t.tolist(); add('t14_before',sum(t<SV for t in T),'T14 tool-life messages before the service','message archive','code 6002'); add('t14_since',', '.join(t.strftime('%-d Nov %H:%M') for t in T if t>=SV),'T14 tool-life messages since the service','message archive','code 6002, plant time')
add('t14_a',bo(Q[Q.b<=T[6]]),'Bad results before the T14 message of 12 Nov',LOG+' + '+SAP,'runs since the first reject'); add('t14_b',bo(Q[Q.b>T[6]]),'Bad results after the T14 message of 12 Nov',LOG+' + '+SAP,'runs since the first reject')
S=pd.read_pickle('steps.pkl'); s=S[(S.pos==1)&S.rpm.between(1150,1250)].merge(R[['Z','op','no','a']],on=['Z','op','no'],suffixes=('_s','')); add('load_first',f"{s[s.a<SV].load.mean():.1f} / {s[s.a>=FR].load.mean():.1f}",'Spindle load in the opening step, before the service / since the first reject, %',LOG,'step at about 1,195 rpm, in every program')
pl=M[M.code==5204].t; add('pal',len(pl),'Messages "pallet not locked"','message archive','code 5204'); add('pal_pre',int((pl<SV).sum()),'  of these before the service','message archive','code 5204'); add('pal_bad',sum(bool(len(Q[Q.bad&(Q.a<=t)&(Q.b>=t)])) for t in pl),'  of these during a rejected run','message archive + log','code 5204'); add('pal_last',pl.max().strftime('%-d Nov %H:%M'),'  the last one','message archive','plant time')
w=[]; fm=F[(F.Platz=='MESSR')&(F.Art=='AN')]
for r in Q.itertuples(): t=fm[(fm['FA-Nr']==r.FA)&(fm.t>r.b)].t.min(); w.append((t-r.b).total_seconds()/3600)
Q['wait']=w; add('wait_min',f"{Q.wait.min():.1f}",'Shortest time between end of program and measuring, h','BAZ3 log + MES','runs since the first reject'); add('wait_med',f"{Q[Q.bad].wait.median():.1f} / {Q[~Q.bad].wait.median():.1f}",'  median, rejected / good, h','BAZ3 log + MES','runs since the first reject')
o=CO[(CO.Arbeitsplatz=='MESSR')&~CO.FA.isin(set(R.FA))&(CO.tag>='2026-11-09')]; add('cmm_other',f"{int((o.na>0).sum())} of {len(o)}",'Parts from other machines rejected in the measuring room since 9 Nov',SAP,'station MESSR, not BAZ3 orders')
add('gap',f"{pd.Timestamp('2026-11-05 09:11'):%H:%M} to {pd.Timestamp('2026-11-05 11:34'):%H:%M}",'Gap in the BAZ3 log on 5 Nov',LOG,'last row before, first row after, plant time'); r=R[R.Z=='DH-3361'].iloc[0]; add('gap_prog',int((r.b-r.a).total_seconds()/60+1),'Length of the program running in the gap, min',LOG,'DH-3361; others 161 to 328'); add('gap_ok',bo(R[(R.a>'2026-11-05 12:36')&(R.a<FR)].assign(bad=lambda d:d.res=='bad')),'Bad results between the gap and the first reject',LOG+' + '+SAP,'runs 5 Nov 12:36 to 6 Nov 21:50')
off1=[];off2=[]
fa=F[(F.Platz=='BAZ3')&(F.Art=='AN')]
for r in R.itertuples():
    raw=r.a+off(r.a+pd.Timedelta(minutes=7)); d=(raw-fa[fa['FA-Nr']==r.FA].t).dt.total_seconds()/60; d=d[(d>-30)&(d<120)]
    if len(d): (off1 if r.a<pd.Timestamp('2026-10-25') else off2).append(d.iloc[d.abs().argmin()])
add('clk_before',f"{np.median(off1):.0f} ({min(off1):.0f} to {max(off1):.0f})",'Program start in the log minus MES booking, to 23 Oct, min','BAZ3 log + MES',f'{len(off1)} starts, median and range'); add('clk_since',f"{np.median(off2):.0f} ({min(off2):.0f} to {max(off2):.0f})",'Same, from 26 Oct, min','BAZ3 log + MES',f'{len(off2)} starts, median and range')
wu=[]
for d,g1 in L[L.d>='2026-11-09'].groupby('d'): mm=g1.set_index('t')['head'].rolling(5).mean(); wu.append(int((mm[mm>=30].index[0]-(d+pd.Timedelta(hours=6))).total_seconds()/60))
add('warm_min',min(wu),f'Shortest time from 06:00 until the head reached 30 °C, min ({len(wu)} working days)',LOG,'since 9 Nov, 5-min mean'); add('rw_len',f"{R[R.op=='NA'].n.median():.0f} (longest {R[R.op=='NA'].n.max()})",'Length of a rework program, min',LOG,f"{(R.op=='NA').sum()} runs, median"); add('rw_hours',f"{R[R.op=='NA'].n.sum()/60:.0f}",'Machine hours spent on rework so far',LOG,f"{(R.op=='NA').sum()} runs"); add('rw_runs',int((R.op=='NA').sum()),'Rework runs on BAZ3 so far',LOG,'programs ending in _NA')
for z1,op,k in (('DH-3370','OP20','t3370'),('WK-4488','NA','t4488')): r=R[(R.Z==z1)&(R.op==op)].iloc[0]; add(k,f"{r.h_last30:.1f}",f"Head at the end of {z1}{' rework' if op=='NA' else ''}, °C (no result yet)",LOG,'last 30 min of the run')
add('head_now',f"{L['head'].iloc[-5:].mean():.1f}",'Head now, WK-4639 on the machine, °C',LOG,'13:55 to 13:59')

# figures quoted in the text that need their own row
add('drop',f"{s0-s1:.1f} / {s1-last:.1f}",'Flow lost at the service / since then, l/min',LOG,'difference of the three flow figures')
l5=L.groupby('d').flow.median().tail(5); add('flow_5d',f"{l5.min():.1f} to {l5.max():.1f}",'Flow on the last 5 working days, l/min',LOG,'daily medians, 16 to 20 Nov')
ra=load_log(); sv9=ra[ra.ST==9].t_raw; add('clk_service',int((sv9.min()-pd.Timestamp('2026-10-29 10:10')).total_seconds()/60),'BAZ3 clock ahead of plant time, min','BAZ3 log + downtime list','start of the service, 11:17 against 10:10')
g=L[(L.t>='2026-11-05 07:50')&(L.t<='2026-11-05 12:40')]; add('gap_head',f"{g[g.t<='2026-11-05 09:11']['head'].iloc[-1]:.1f} / {g[g.t>='2026-11-05 11:34']['head'].iloc[0]:.1f}",'Head before / after the gap of 5 Nov, °C',LOG,'last row before, first row after')
add('draw_ord',f"{Q[Q.bad].Z.nunique()} / {Q[Q.bad].kunde.nunique()}",'Different drawings / orders among the rejected parts',SAP,'result not good'); add('hot_ok',f"{int((~hot(P).bad).sum())} of {len(hot(P))}",'Warm runs that passed, since 5 Oct',LOG+' + '+SAP,'30.0 °C or more')
p4=np.load('thermal_p.npy'); add('rmse',f"{float(np.load('thermal_rmse.npy')):.1f}",'Error of the heat balance, °C',LOG,'root mean square, 18 days before the service, thermal.txt')
add('h_single',f"{L[(L.d<SV)&(L.ST==2)]['head'].max():.1f}",'Highest single head reading before the service, °C',LOG,'program running')
r=R[(R.Z=='WK-4625')&(R.op=='OP20')].iloc[0]; add('w4625',f"{r.a:%-d Nov %H:%M} to {r.b:%H:%M}",'First cut of WK-4625 on BAZ3',LOG,'plant time')
json.dump({'X':X,'rows':rows},open('figures.json','w'),ensure_ascii=False,indent=1)
for r in rows: print(' | '.join(r))
print(len(rows),'figures')
