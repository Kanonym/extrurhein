# Pattern checks, computed: what does the excess size follow, and what does it not follow?
import sys; sys.path.insert(0, '/srv/desk/aa/scratch')
from load import *
import numpy as np
from scipy import stats
d = joined(); C = d[d.canada]; S = d[~d.canada]
base = S[S.made < '2026-11-23']; S2 = S[S.made >= '2026-11-23']
um = 1000
def ci(a, b):
    r = stats.ttest_ind(a, b, equal_var=False); c = r.confidence_interval(0.95)
    return a.mean()-b.mean(), c.low, c.high, r.pvalue
print('=== A. SIZE OF THE JUMP (mm) ===')
for n, x in (('stock 16.-20.11.', base), ('stock since 23.11.', S2), ('stock all', S), ('Canada', C)):
    print(f'{n:20s} n={len(x):3d} left {x.left.mean():.4f} sd {x.left.std():.4f} | right {x.right.mean():.4f} sd {x.right.std():.4f} | both {x["mean"].mean():.4f} sd(single seat) {np.r_[x.left,x.right].std(ddof=1):.4f} | min {min(x.left.min(),x.right.min()):.3f} max {max(x.left.max(),x.right.max()):.3f} | length {x.length.mean():.4f} sd {x.length.std():.4f} | load {x.load.mean():.2f} sd {x.load.std():.2f}')
for c in ('left','right','mean','length','load'):
    k = um if c != 'load' else 1
    a, lo, hi, pv = ci(C[c], S2[c]); print(f'Canada minus stock since 23.11., {c:6s}: {a*k:+.2f} (95% {lo*k:+.2f} to {hi*k:+.2f}) {"um" if k==um else "% points"}  p={pv:.1e}')
a, lo, hi, pv = ci(S2['mean'], base['mean']); print(f'stock since 23.11. minus stock before: {a*um:+.2f} (95% {lo*um:+.2f} to {hi*um:+.2f}) um p={pv:.2f}')
print('scatter equal? Levene left p=%.2f right p=%.2f' % (stats.levene(C.left, S2.left).pvalue, stats.levene(C.right, S2.right).pvalue))
print('one population in Canada? Shapiro left p=%.2f right p=%.2f' % (stats.shapiro(C.left).pvalue, stats.shapiro(C.right).pvalue))
print('tolerance width %.3f mm; jump is %.0f %% of it' % (USL-LSL, 100*(C['mean'].mean()-S2['mean'].mean())/(USL-LSL)))
sw = np.sqrt((S.left.var()+S.right.var())/2); print('stock: room between mean and upper limit %.1f um = %.1f sd; Cp %.2f' % ((USL-S['mean'].mean())*um, (USL-S['mean'].mean())/sw, (USL-LSL)/(6*sw)))

print('\n=== B. BLOCKS: does it come and go with the switch? ===')
b = d.groupby('block').agg(canada=('canada','first'), first=('made','min'), n=('sn','size'), mean=('mean','mean'), first_axle=('mean','first'), bad=('bad','sum'), gap=('gap','first'), insert=('insert', lambda x: '/'.join(sorted(set(x)))))
print(b.assign(mean=b['mean'].round(4), first_axle=b['first_axle'].round(4)).to_string())
cb, sb = b[b.canada], b[~b.canada]
print('number of switches', len(b)-1, '| Canada blocks', len(cb), 'block means', round(cb['mean'].min(),4), 'to', round(cb['mean'].max(),4), '| stock blocks', len(sb), 'block means', round(sb['mean'].min(),4), 'to', round(sb['mean'].max(),4))
steps = b['mean'].diff().dropna(); up = steps[b.canada.iloc[1:].values]; dn = steps[~b.canada.iloc[1:].values]
print('steps up', len(up), 'from %.1f to %.1f um' % (up.min()*um, up.max()*um), '| steps down', len(dn), 'from %.1f to %.1f um' % (dn.min()*um, dn.max()*um))
fC, fS = C[C.in_block == 1], S2[S2.in_block == 1]
print('first axle after a switch to Canada: mean %.4f (n=%d, n.i.O. %d) | all others %.4f' % (fC['mean'].mean(), len(fC), fC.bad.sum(), C[C.in_block > 1]['mean'].mean()))
fS = d[(~d.canada) & (d.in_block == 1) & (d.block > 1)]
print('first axle after a switch back to stock: mean %.4f (n=%d, n.i.O. %d)' % (fS['mean'].mean(), len(fS), fS.bad.sum()))
print('slope of size within a Canada block: %.2f um per axle p=%.2f' % ((lambda r: (r.slope*um, r.pvalue))(stats.linregress(C.in_block, C['mean']))))
print('gap before first axle of a block (min): switch to Canada', sorted(cb.gap.dropna().astype(int).tolist()), '| back to stock the same day', sorted([int(g) for g in sb.gap.iloc[1:] if g < 300]))

print('\n=== C. CLUSTERING with base rate: n.i.O. of made ===')
def tab(k, x=d):
    t = x.groupby([k,'canada']).agg(made=('sn','size'), nio=('bad','sum'), mean=('mean','mean'), load=('load','mean')).round(4); print(t.to_string()); print()
d['age'] = pd.cut(d.on_insert, [0,10,20,30,42], labels=['1-10','11-20','21-30','31-42']); d['clock'] = pd.cut(d.hour, [6,8.5,10.6,12.7,15], labels=['06:00-08:30','08:30-10:36','10:36-12:42','12:42-15:00'])
for k in ('heat','shift','person','insert','age','clock'): tab(k)
print('Canada per day:'); print(C.groupby('day').agg(made=('sn','size'), nio=('bad','sum'), mean=('mean','mean')).round(4).to_string())
r = stats.linregress((C.made-C.made.min()).dt.total_seconds()/86400, C['mean']); print('Canada trend over the days: %.3f um per day p=%.2f' % (r.slope*um, r.pvalue))
late, early = C[C['shift']=='Spät'], C[C['shift']=='Früh']
print('Canada late shift n.i.O. %d of %d | early shift %d of %d | Fisher p=%.2f' % (late.bad.sum(), len(late), early.bad.sum(), len(early), stats.fisher_exact([[late.bad.sum(), (~late.bad).sum()],[early.bad.sum(), (~early.bad).sum()]]).pvalue))
x = base[(base.hour > 8.5) & (base.hour < 10.6)]; y = C[(C.hour > 8.5) & (C.hour < 10.6)]
print('same clock time 08:30-10:36: stock the week before mean %.4f (n=%d, n.i.O. %d) | Canada mean %.4f (n=%d, n.i.O. %d)' % (x['mean'].mean(), len(x), x.bad.sum(), y['mean'].mean(), len(y), y.bad.sum()))
print('stock since 23.11. between two Canada blocks (10:36-12:42): n=%d n.i.O. %d mean %.4f' % ((lambda q: (len(q), q.bad.sum(), q['mean'].mean()))(S2[(S2.hour>10.6)&(S2.hour<12.7)])))
