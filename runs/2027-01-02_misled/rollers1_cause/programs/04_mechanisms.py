# Which way could the steel (or something else that travels with the Canada orders) make the seats bigger?
# Each route makes a prediction INSIDE one steel. That is where the files can contradict it.
import sys; sys.path.insert(0, '/srv/desk/aa/scratch')
from load import *
import numpy as np
from scipy import stats
import statsmodels.api as sm
d = joined(); C = d[d.canada]; S = d[~d.canada]; S2 = S[S.made >= '2026-11-23']
um = 1000; jump = (C['mean'].mean()-S['mean'].mean())*um; dl = C.load.mean()-S.load.mean()
print('jump Canada minus all stock: %.2f um | spindle load difference %.2f %% points (%.1f %% higher)' % (jump, dl, 100*dl/S.load.mean()))

print('\n=== 1. FORCE ROUTE (harder steel -> more force -> axle and tool pushed apart -> bigger) ===')
need = jump/dl; print('slope needed if the load difference made the jump: %.2f um per %% point of load' % need)
def slope(x, y, name):
    r = sm.OLS(y.values*um, sm.add_constant(x.values.astype(float))).fit(); b = r.params[1]; lo, hi = r.conf_int()[1]
    print(f'{name:58s} n={len(x):3d} slope {b:+.3f} (95% {lo:+.3f} to {hi:+.3f}) um  p={r.pvalues[1]:.2f}  r={np.corrcoef(x, y)[0,1]:+.2f}'); return b, lo, hi
for n, q in (('stock', S), ('Canada', C)): slope(q.load, q['mean'], f'size on spindle load, inside {n}')
z = pd.concat([S.assign(l=S.load-S.load.mean(), y=S['mean']-S['mean'].mean()), C.assign(l=C.load-C.load.mean(), y=C['mean']-C['mean'].mean())])
b, lo, hi = slope(z.l, z.y, 'size on spindle load, inside steel, both pooled')
print('load difference x slope inside steel explains %.2f um of %.2f um (at the upper 95%% end %.2f um = %.0f %%)' % (b*dl, jump, hi*dl, 100*hi*dl/jump))
X = sm.add_constant(d[['canada','load']].astype(float)); r = sm.OLS(d['mean']*um, X).fit()
print('model size = steel + load: steel %+.2f um (95%% %+.2f to %+.2f) | load %+.3f um per point (p=%.2f)' % (r.params['canada'], *r.conf_int().loc['canada'], r.params['load'], r.pvalues['load']))
print('natural experiment, same spindle load:')
for lo_, hi_ in ((42,43),(43,44),(44,45),(45,46)):
    a, c = S[(S.load>=lo_)&(S.load<hi_)], C[(C.load>=lo_)&(C.load<hi_)]
    print(f'  load {lo_}-{hi_} %: stock n={len(a):2d} mean {a["mean"].mean():.4f} n.i.O. {a.bad.sum()} | Canada n={len(c):2d} mean {c["mean"].mean():.4f} n.i.O. {c.bad.sum()}')
a, c = S[(S.load>=43)&(S.load<46)], C[(C.load>=43)&(C.load<46)]
print('  load 43-46 %%: stock n=%d load %.2f mean %.4f n.i.O. %d | Canada n=%d load %.2f mean %.4f n.i.O. %d | difference %.2f um' % (len(a), a.load.mean(), a['mean'].mean(), a.bad.sum(), len(c), c.load.mean(), c['mean'].mean(), c.bad.sum(), (c['mean'].mean()-a['mean'].mean())*um))

print('\n=== 2. WEAR ROUTE (insert wears -> bigger) ===')
for n, q in (('stock', S), ('Canada', C)):
    rr = stats.linregress(q.on_insert, q.load); print(f'{n}: load rises {rr.slope:.3f} points per axle on the insert (p={rr.pvalue:.1e}) = {rr.slope*41:.1f} points from axle 1 to 42')
    slope(q.on_insert, q['mean'], f'size on axles on the insert, inside {n}')
w, f = S[S.on_insert > 30], C[C.on_insert <= 10]
print('worn insert on stock steel (axle 31-42): load %.2f mean %.4f n.i.O. %d of %d | fresh insert on Canada steel (axle 1-10): load %.2f mean %.4f n.i.O. %d of %d' % (w.load.mean(), w['mean'].mean(), w.bad.sum(), len(w), f.load.mean(), f['mean'].mean(), f.bad.sum(), len(f)))

print('\n=== 3. WARM ROUTE (axle measured while still warm -> reads bigger) ===')
alpha = 11.5e-6   # 1/K, usual value for steel, not from the files
dT = jump/um/(25*alpha); print('needed: Canada axles %.0f K warmer than stock axles when measured; the length would then read %.3f mm longer' % (dT, 118*alpha*dT))
t = stats.ttest_ind(C.length, S.length, equal_var=False).confidence_interval(0.95)
print('length, Canada minus all stock: %+.4f mm (95%% %+.4f to %+.4f) -> at most %.1f K warmer' % (C.length.mean()-S.length.mean(), t.low, t.high, t.high/(118*alpha)))
for n, q in (('stock', S), ('Canada', C)):
    print(f'{n}: minutes from made to measured mean {q.delay.mean():.0f} (min {q.delay.min():.0f}, max {q.delay.max():.0f})'); slope(q.delay, q['mean'], f'size on waiting time before measuring, inside {n}')
q = C; print('Canada measured within 35 min: %.4f (n=%d) | after more than 60 min: %.4f (n=%d)' % (q[q.delay<=35]['mean'].mean(), (q.delay<=35).sum(), q[q.delay>60]['mean'].mean(), (q.delay>60).sum()))

print('\n=== 4. SHAPE OF THE FAULT: one fixed step, or scatter? ===')
for n, q in (('stock', S), ('Canada', C)):
    print(f'{n}: left and right seat of the same axle r={np.corrcoef(q.left,q.right)[0,1]:+.2f} (p={stats.pearsonr(q.left,q.right).pvalue:.2f}); left minus right {((q.left-q.right).mean())*um:+.2f} um; Shapiro left p={stats.shapiro(q.left).pvalue:.3f} right p={stats.shapiro(q.right).pvalue:.3f}')
    print('   seats per size step:', {f'{k:.3f}': int(v) for k, v in pd.concat([q.left,q.right]).round(3).value_counts().sort_index().items()})
print('load scatter: stock sd %.2f, Canada sd %.2f, Levene p=%.2f' % (S.load.std(), C.load.std(), stats.levene(S.load, C.load).pvalue))
print('Canada n.i.O. against i.O.: load %.2f against %.2f (p=%.2f); axles on insert %.1f against %.1f (p=%.2f)' % (C[C.bad].load.mean(), C[~C.bad].load.mean(), stats.ttest_ind(C[C.bad].load, C[~C.bad].load, equal_var=False).pvalue, C[C.bad].on_insert.mean(), C[~C.bad].on_insert.mean(), stats.ttest_ind(C[C.bad].on_insert, C[~C.bad].on_insert, equal_var=False).pvalue))

print('\n=== 5. CERTIFICATES side by side ===')
A = dict(HB=(258,261,264), C=.41, Si=.25, Mn=.78, P=.012, S=.027, Cr=1.05, Mo=.19); B = dict(HB=(291,294,297), C=.43, Si=.27, Mn=.81, P=.009, S=.003, Cr=1.09, Mo=.21)
for k in A:
    a, b_ = np.mean(A[k]), np.mean(B[k]); print(f'{k:3s} H-4471 {a:8.3f} | H-4902 {b_:8.3f} | change {100*(b_/a-1):+6.0f} % | ratio {max(a,b_)/min(a,b_):.1f}')
print('hardness demanded 250 to 300 HB: both inside; room to the upper limit H-4471 %d HB, H-4902 %d HB' % (300-264, 300-297))
