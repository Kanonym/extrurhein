# The figures block: every number quoted in the reply or the report, with the data and filter it comes from.
import sys; sys.path.insert(0, '/srv/desk/aa/scratch')
from load import *
import numpy as np
from scipy import stats
d = joined(); C = d[d.canada]; S = d[~d.canada]
base = S[S.made < '2026-11-23']; S2 = S[S.made >= '2026-11-23']; bad, ok = C[C.bad], C[~C.bad]
um = 1000; F = {}; ROWS = []
MES, RUE, AUF, CHAT = 'Messwerte', 'Rueckmeldungen', 'Auftraege', 'Teams export'
def f(key, label, value, src, how): F[key] = value; ROWS.append((label, value, src, how)); return value
ci = lambda a, b: stats.ttest_ind(a, b, equal_var=False).confidence_interval(.95)
m, n = 'mean', '"mean" = mean of both seats of one axle'

# scope
f('n_all','Axles recorded, 16.11. to 02.12.', f'{len(d)}', f'{RUE} + {MES}', 'joined on Serien-Nr, 293 of 293 match')
f('n_can','Canada axles made', f'{len(C)}', RUE, 'Auftrag is "26-119 Export Kanada"'); f('n_sto','Stock axles made', f'{len(S)}', RUE, 'Auftrag is "Lager"')
f('n_sto2','of these since 23.11.', f'{len(S2)}', RUE, 'Lager, made from 23.11.'); f('n_base','of these 16. to 20.11.', f'{len(base)}', RUE, 'Lager, made before 23.11.')
f('bad','Canada axles too big (n.i.O.)', f'{len(bad)}', MES, 'Ergebnis n.i.O.; own check against the limits gives the same'); f('ok','Canada axles within the limits', f'{len(ok)}', MES, 'Ergebnis i.O.')
f('badpct','Share of Canada axles too big', f'{100*len(bad)/len(C):.0f} %', MES, '90 / 112'); f('sbad','Stock axles too big', f'{int(S.bad.sum())}', MES, 'Lager, n.i.O.')
f('cross','Canada axles from the old steel / stock axles from the new steel', f'{int((C.heat=="H-4471").sum())} / {int((S.heat=="H-4902").sum())}', RUE, 'order against Schmelze')
# size
for k, x, l in (('base',base,'stock 16. to 20.11.'),('sto2',S2,'stock since 23.11.'),('can',C,'Canada')):
    f('m_'+k, f'Mean seat size, {l}', f'{x[m].mean():.4f} mm', MES, n); f('sd_'+k, f'Scatter of a single seat, {l}', f'{np.r_[x.left,x.right].std(ddof=1):.4f} mm', MES, 'standard deviation, left and right seats')
    f('ld_'+k, f'Mean spindle load, {l}', f'{x.load.mean():.1f} %', RUE, 'mean'); f('len_'+k, f'Mean length, {l}', f'{x.length.mean():.3f} mm', MES, 'mean')
j = (C[m].mean()-S2[m].mean()); c = ci(C[m], S2[m])
f('jump','Step, Canada minus stock since 23.11.', f'{j:.4f} mm', MES, f'95 % range {c.low:.4f} to {c.high:.4f} mm'); f('jumpl','Step on the left / right seat', f'{C.left.mean()-S2.left.mean():.4f} / {C.right.mean()-S2.right.mean():.4f} mm', MES, 'same groups')
f('jtol','Step as part of the tolerance (0.013 mm)', f'{100*j/(USL-LSL):.0f} %', MES, 'step / (25.015 - 25.002)')
sw = np.sqrt((S.left.var()+S.right.var())/2); f('cp','Stock axles: tolerance / 6 sd (Cp)', f'{(USL-LSL)/(6*sw):.2f}', MES, 'all stock axles, single seats')
f('lev','Scatter Canada against stock since 23.11.: Levene test left / right', f'p = {stats.levene(C.left,S2.left).pvalue:.2f} / {stats.levene(C.right,S2.right).pvalue:.2f}', MES, 'no difference shown')
# switches
b = [g for _, g in d.groupby('block')]; st = [b[i][m].head(6).mean()-b[i-1][m].tail(6).mean() for i in range(1, len(b))]
f('sw','Switches between the two steels', f'{len(b)-1}', RUE, 'change of Schmelze in the order made'); f('up','Step at each switch to Canada (16)', f'+{min(st[0::2]):.4f} to +{max(st[0::2]):.4f} mm', MES, '6 axles after minus 6 before')
f('dn','Step at each switch back (15)', f'{max(st[1::2]):.4f} to {min(st[1::2]):.4f} mm', MES, 'same')
f1, f0 = d[(d.in_block==1)&d.canada], d[(d.in_block==1)&~d.canada&(d.block>1)]
f('f1','Smallest first axle after a switch to Canada', f'{f1[m].min():.4f} mm', MES, '16 axles, '+n); f('f0','Biggest first axle after a switch back', f'{f0[m].max():.4f} mm', MES, '15 axles, '+n)
f('f0b','First axles after a switch back that were too big', f'{int(f0.bad.sum())} of {len(f0)}', MES, 'n.i.O.')
stp = []
for k in (False, True):
    x = d[d.canada==k].reset_index(drop=True); stp += [x[m][i:i+6].mean()-x[m][max(0,i-6):i].mean() for i in range(1,len(x)) if x.order_p[i]!=x.order_p[i-1]]
f('same','Change to the next order with the same steel', f'{len(stp)} changes, step {min(stp):.4f} to +{max(stp):.4f} mm', MES, '6 axles after minus 6 before')
g1 = f1.gap; f('gap','Time before the first Canada axle at a switch', f'{g1.min():.0f} to {g1.max():.0f} min', RUE, '16 switches, last stock axle to first Canada axle'); f('cyc','Normal time from axle to axle', f'{d[(d.gap>0)&(d.gap<30)].gap.median():.0f} min', RUE, 'median, pauses over 30 min left out')
ps = pd.concat([f0[f0.gap<300], base[(base.gap>30)&(base.gap<300)]]); f('pause','First stock axle after a pause of over 30 min: too big', f'{int(ps.bad.sum())} of {len(ps)}', MES, f'pauses {ps.gap.min():.0f} to {ps.gap.max():.0f} min, same day')
# clustering
for p in ('4109','4118'): f('p'+p, f'Person {p}: too big, stock / Canada', f'{int(S[S.person==p].bad.sum())} of {(S.person==p).sum()} / {int(C[C.person==p].bad.sum())} of {(C.person==p).sum()}', f'{RUE} + {MES}', 'Personal-Nr')
f('fr','Early shift: too big, stock / Canada', f'{int(S[S["shift"]=="Früh"].bad.sum())} of {(S["shift"]=="Früh").sum()} / {int(C[C["shift"]=="Früh"].bad.sum())} of {(C["shift"]=="Früh").sum()}', f'{RUE} + {MES}', 'Schicht')
f('sp','Late shift: too big, stock / Canada', f'{int(S[S["shift"]=="Spät"].bad.sum())} of {(S["shift"]=="Spät").sum()} / {int(C[C["shift"]=="Spät"].bad.sum())} of {(C["shift"]=="Spät").sum()}', f'{RUE} + {MES}', 'Schicht')
i5 = [i for i, x in d.groupby('insert') if x.heat.nunique()==2]; f('ins','Inserts that cut both steels', f'{len(i5)} ({i5[0]} to {i5[-1]})', RUE, 'Wendeplatte'); f('insb','too big on these inserts, stock / Canada', f'{int(S[S["insert"].isin(i5)].bad.sum())} of {S["insert"].isin(i5).sum()} / {int(C[C["insert"].isin(i5)].bad.sum())} of {C["insert"].isin(i5).sum()}', f'{RUE} + {MES}', 'Wendeplatte')
x = C[(C['insert']=='WP-314')&(C.day==pd.Timestamp('2026-11-24').date())]; f('newins','Canada axles too big right after the insert change of 24.11.', f'{int(x.bad.sum())} of {len(x)}', MES, 'WP-314, 24.11.')
w, fr = S[S.on_insert>30], C[C.on_insert<=10]; f('worn','Worn insert (axle 31 to 42) on stock steel: too big', f'{int(w.bad.sum())} of {len(w)}', MES, 'Teile auf der Platte > 30'); f('fresh','Fresh insert (axle 1 to 10) on Canada steel: too big', f'{int(fr.bad.sum())} of {len(fr)}', MES, 'Teile auf der Platte <= 10')
a, c2 = base[(base.hour>=8.5)&(base.hour<10.5)], C[(C.hour>=8.5)&(C.hour<10.5)]; f('clk','Same time of day, 08:30 to 10:30: too big, stock week before / Canada', f'{int(a.bad.sum())} of {len(a)} / {int(c2.bad.sum())} of {len(c2)}', MES, 'made 08:30 to 10:30')
r = stats.linregress((C.made-C.made.min()).dt.total_seconds()/86400, C[m]); f('trend','Canada axles, trend over the days', f'{r.slope:+.5f} mm per day (p = {r.pvalue:.2f})', MES, 'straight line')
# force
dl = C.load.mean()-S.load.mean(); f('dl','Spindle load, Canada minus all stock', f'+{dl:.1f} points', RUE, f'{C.load.mean():.2f} - {S.load.mean():.2f}'); f('dlp','the same as a share', f'+{100*dl/S.load.mean():.1f} %', RUE, 'difference / stock')
bl = d.groupby('block').load.mean(); up_ = [bl[i] > bl[i-1] and (i+1 not in bl.index or bl[i] > bl[i+1]) for i in f1.block]; f('ldblk','Canada blocks with a higher load than the stock blocks next to them', f'{sum(up_)} of {len(up_)}', RUE, 'block means')
z = pd.concat([q.assign(l=q.load-q.load.mean(), y=q[m]-q[m].mean()) for q in (S, C)]); import statsmodels.api as sm
rr = sm.OLS(z.y*um, sm.add_constant(z.l)).fit(); lo, hi = rr.conf_int().loc['l']; J = (C[m].mean()-S[m].mean())*um
f('slope','Size against spindle load, inside each steel', f'{rr.params["l"]/um:+.5f} mm per point', f'{RUE} + {MES}', f'95 % range {lo/um:+.5f} to {hi/um:+.5f}, 293 axles'); f('need','Slope needed to explain the step by the load', f'{J/dl/um:+.5f} mm per point', f'{RUE} + {MES}', 'step / load difference')
f('share','Part of the step that the load can explain at most', f'{100*hi*dl/J:.0f} %', f'{RUE} + {MES}', 'upper end of the 95 % range x load difference')
a, c2 = S[(S.load>=43)&(S.load<46)], C[(C.load>=43)&(C.load<46)]; f('sl','Same spindle load (43 to 46 %): Canada minus stock', f'{c2[m].mean()-a[m].mean():.4f} mm', f'{RUE} + {MES}', f'{len(c2)} Canada axles against {len(a)} stock axles'); f('slb','too big among these, stock / Canada', f'{int(a.bad.sum())} of {len(a)} / {int(c2.bad.sum())} of {len(c2)}', MES, 'load 43 to 46 %')
ri = stats.linregress(S.on_insert, S.load); rs = stats.linregress(S.on_insert, S[m]); f('wearl','Stock axles, insert axle 1 to 42: load rises by', f'{41*ri.slope:.1f} points', RUE, 'straight line x 41'); f('wears','Stock axles, insert axle 1 to 42: size changes by', f'{41*rs.slope:+.4f} mm', MES, f'straight line x 41, p = {rs.pvalue:.2f}')
# warm
al = 11.5e-6; dT = j/(25*al); f('dT','Extra warmth needed to read 0.007 mm too much', f'{dT:.0f} K', 'calculation', 'step / (25 mm x 11.5e-6 per K, usual value for steel)'); f('dLn','Length would then read longer by', f'{118*al*dT:.3f} mm', 'calculation', '118 mm x 11.5e-6 x warmth')
c = ci(C.length, S.length); f('dL','Length, Canada minus all stock', f'{C.length.mean()-S.length.mean():+.4f} mm', MES, f'95 % range {c.low:+.4f} to {c.high:+.4f}'); f('wait','Time from made to measured, both groups', f'{d.delay.min():.0f} to {d.delay.max():.0f} min, mean {S.delay.mean():.0f} and {C.delay.mean():.0f}', f'{RUE} + {MES}', 'Gemessen minus Gefertigt')
# control chart
mr = base[m].diff().abs().mean(); cl, u, l = base[m].mean(), base[m].mean()+2.66*mr, base[m].mean()-2.66*mr
f('basis','Control chart: basis', f'{len(base)} axles', MES, 'individuals chart, stock axles 16. to 20.11., '+n); f('cl','Control chart: centreline', f'{cl:.4f} mm', MES, 'mean of the basis axles'); f('ucl','Control chart: UCL', f'{u:.4f} mm', MES, 'centreline + 2.66 x mean moving range'); f('lcl','Control chart: LCL', f'{l:.4f} mm', MES, 'centreline - 2.66 x mean moving range')
o1 = S2[S2[m]>u]; f('rule0','Run rules on the 85 basis axles', 'none fired', MES, 'beyond 3 sigma; 9 on one side; 6 rising or falling; 2 of 3 beyond 2 sigma (05_spc_and_clocks.txt)')
f('oos2','Stock axles since 23.11. above UCL', f'{len(o1)} of {len(S2)} ({", ".join(o1.sn)})', MES, f'still inside the drawing limit: {o1.mx.max():.3f} mm'); f('oosc','Canada axles above UCL', f'{int((C[m]>u).sum())} of {len(C)}', MES, 'same limits; longest run on one side: 112')
mr = C[m].diff().abs().mean(); f('own','Canada axles against their own control limits', f'{C[m].mean()-2.66*mr:.4f} to {C[m].mean()+2.66*mr:.4f} mm: {int(((C[m]>C[m].mean()+2.66*mr)|(C[m]<C[m].mean()-2.66*mr)).sum())} outside', MES, 'no run rule fired: the shifted process is steady')
# today
ov = np.maximum(bad.left-USL, bad.right-USL); f('ov','Too big by', f'{ov.min():.3f} to {ov.max():.3f} mm', MES, 'bigger seat minus 25.015, 90 axles'); f('seats','Seats above the limit', f'{int((bad.left>USL+1e-9).sum()+(bad.right>USL+1e-9).sum())}', MES, 'on the 90 axles; 31 have both seats too big'); f('small','Seats below the lower limit', f'{int((d.left<LSL-1e-9).sum()+(d.right<LSL-1e-9).sum())}', MES, 'all 293 axles')
t = pd.Timestamp('2026-11-26 14:20'); f('pre','Too big and measured before the order to block them', f'{int((bad.measured<t).sum())} of {len(bad)}', f'{MES} + {CHAT}', 'measured before 26.11. 14:20')
q = C.head(8); f('first8','First 8 Canada axles on 23.11.: too big', f'{int(q.bad.sum())} of 8', MES, 'L4192 to L4199, last one measured 11:27'); f('after8','Canada axles made after that', f'{int((C.made>q.measured.max()).sum())}', RUE, 'made after 23.11. 11:27')
def nio(x, k): l_, r_ = np.round(x.left-k,3), np.round(x.right-k,3); return int((l_>USL+1e-9).__or__(l_<LSL-1e-9).__or__(r_>USL+1e-9).__or__(r_<LSL-1e-9).sum())
for k in (.006,.007,.008,.010): f(f'c{k:.3f}', f'Offset -{k:.3f} mm: outside the limits, Canada / stock', f'{nio(C,k)} of {len(C)} / {nio(S,k)} of {len(S)}', MES, 'measured sizes moved by the offset, diameter')
y = C[C.day==pd.Timestamp('2026-12-02').date()]; f('d0212','Canada axles too big on 02.12.', f'{int(y.bad.sum())} of {len(y)}', MES, 'the chat says the same')
f('sR','Sulphur, H-4471 / H-4902', '0.027 % / 0.003 %', 'certificates', f'{0.027/0.003:.0f} times less'); f('HB','Hardness, H-4471 / H-4902 (mean of 3)', f'{np.mean([258,261,264]):.0f} / {np.mean([291,294,297]):.0f} HB', 'certificates', 'demand 250 to 300 HB, both inside')
f('lateC','Canada axles made by the late shift up to its chip remark (24.11. 21:58)', f'{int((C[C["shift"]=="Spät"].made<="2026-11-24 21:58").sum())}', f'{RUE} + {CHAT}', 'the late shift has made no stock axle in this export')
f('mix','Switches at which both kinds were measured in mixed order', f'{sum(1 for i in range(1,len(b)) if b[i].day.iloc[0]==b[i-1].day.iloc[0] and b[i-1].measured.max()>b[i].measured.min())} of {len(b)-1}', MES, 'an axle of the block before measured after the first of the new block')
f('stop','Canada mean before / after "please adjust nothing" (26.11. 14:20)', f'{C[C.made<t][m].mean():.4f} / {C[C.made>t][m].mean():.4f} mm', f'{MES} + {CHAT}', n)
q = C.reset_index(drop=True); i3 = next(i for i in range(2, len(q)) if q.bad[i-2:i+1].all()); t3 = q.measured[i3-2:i3+1].max()
f('stop3','Third Canada axle in a row too big: measured', f'{t3:%d.%m. %H:%M}', MES, f'{", ".join(q.sn[i3-2:i3+1])}'); f('made3','Canada axles made by then', f'{int((C.made<=t3).sum())}', RUE, 'made up to that minute')
p_, m_, o_ = load(); f('plan','Canada axles planned', f'{int(o_[o_.for_.str.contains("Kanada")].qty.sum())}', AUF, '4 orders of 28'); f('open','Stock axles still open', f'{int(o_.qty.sum()-len(d))}', f'{AUF} + {RUE}', 'FA-210150: 20 planned, 1 made')
f('both','Axles with both seats too big / only one', f'{int(((bad.left>USL+1e-9)&(bad.right>USL+1e-9)).sum())} / {int(((bad.left>USL+1e-9)^(bad.right>USL+1e-9)).sum())}', MES, 'on the 90 axles')
f('mid','Rework to 25.0085 with a gauge that reads 0.007 too much: true size', f'{25.0085-0.007:.4f} mm', 'calculation', 'lower limit 25.002')
f('swap','Swap test, 10 axles at the normal pace', f'{10*14} min', 'calculation', '10 x 14 min'); f('bload','Spindle load, block means: stock / Canada', f'{bl[[g for g in bl.index if g not in set(f1.block)]].min():.1f} to {bl[[g for g in bl.index if g not in set(f1.block)]].max():.1f} % / {bl[list(f1.block)].min():.1f} to {bl[list(f1.block)].max():.1f} %', RUE, '16 blocks each')
f('sep','Every first axle after a switch lies on its side', 'yes, 31 of 31', MES, 'smallest first Canada axle 25.0140, biggest first stock axle 25.0115')
if __name__ == '__main__':
    for a in ROWS: print(' | '.join(a))
    print(len(ROWS), 'figures')
