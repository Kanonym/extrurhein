# Numbers for today's decisions: blocked axles, rework, offset what-if, size of the tests.
import sys; sys.path.insert(0, '/srv/desk/aa/scratch')
from load import *
import numpy as np
from scipy import stats
d = joined(); C = d[d.canada].copy(); S = d[~d.canada]
um = 1000; r3 = lambda x: np.round(x, 3)
print('=== WHAT BREAKS THE PAIR "Canada order = heat H-4902"? ==='); print(pd.crosstab(d.for_, d.heat).to_string())
print('\n=== THE CANADA AXLES ===')
bad, ok = C[C.bad], C[~C.bad]
over_l, over_r = (bad.left-USL).clip(lower=0), (bad.right-USL).clip(lower=0); ov = np.maximum(over_l, over_r)
print('made', len(C), '| n.i.O.', len(bad), '= %.0f %%' % (100*len(bad)/len(C)), '| i.O.', len(ok))
print('above the limit by: min %.3f max %.3f median %.3f mm' % (ov.min(), ov.max(), ov.median()), '|', {f'{k:.3f}': int(v) for k, v in r3(ov).value_counts().sort_index().items()})
b = (over_l > 1e-9) & (over_r > 1e-9); print('both seats too big', int(b.sum()), '| only left', int(((over_l > 1e-9) & ~(over_r > 1e-9)).sum()), '| only right', int((~(over_l > 1e-9) & (over_r > 1e-9)).sum()), '| seats to rework', int((over_l > 1e-9).sum()+(over_r > 1e-9).sum()))
print('seats below the lower limit:', int(((C.left < LSL-1e-9)|(C.right < LSL-1e-9)).sum()), '| n.i.O. for length:', int(((bad.length-118).abs() > .1+1e-9).sum()))
print('i.O. axles: mean %.4f, larger seat min %.3f max %.3f' % (ok['mean'].mean(), ok.mx.min(), ok.mx.max()), '| i.O. per order', ok.groupby('order_p').size().to_dict(), '| n.i.O. per order', bad.groupby('order_p').size().to_dict())
t = pd.Timestamp('2026-11-26 14:20'); print('n.i.O. axles measured before the order to block them (26.11. 14:20):', int((bad.measured < t).sum()), '| after:', int((bad.measured >= t).sum()))
f = C.head(8); print('first 8 Canada axles on 23.11.: n.i.O.', int(f.bad.sum()), 'of 8, last of them measured', f.measured.max(), '| Canada axles made after that:', int((C.made > f.measured.max()).sum()))
print('\n=== WHAT IF THE OFFSET IS CHANGED (applied to the measured axles) ===')
def nio(x, k): 
    l, r = r3(x.left-k), r3(x.right-k); return int(((l > USL+1e-9)|(l < LSL-1e-9)|(r > USL+1e-9)|(r < LSL-1e-9)).sum())
for k in (0.005, 0.006, 0.007, 0.008, 0.010): print(f'offset -{k:.3f} mm: Canada n.i.O. {nio(C,k):3d} of {len(C)} | stock n.i.O. {nio(S,k):3d} of {len(S)}')
print('\n=== WHAT IF THE GAUGE READS 0.007 TOO MUCH ON CANADA AXLES ===')
print('then n.i.O. would be', nio(C, 0.007), 'of', len(C), '; reworked to 25.015 by the gauge, they would truly sit at', r3(USL-0.007), '; reworked to the middle 25.0085, truly at %.4f, lower limit %.3f' % (25.0085-0.007, LSL))
print('\n=== HOW MANY AXLES DOES THE SWAP TEST NEED? ===')
rng = np.random.default_rng(2207); c, s = C['mean'].values, S['mean'].values
for n in (3, 5):
    k = sum(rng.choice(c, n, replace=False).min() > rng.choice(s, n, replace=False).max() for _ in range(20000))
    w = [rng.choice(c, n, replace=False).mean()-rng.choice(s, n, replace=False).mean() for _ in range(20000)]
    print(f'{n}+{n} axles: all new-steel axles bigger than all old-steel axles in {100*k/20000:.1f} % of draws from the real data; difference of the two means lies between {min(w)*um:.1f} and {max(w)*um:.1f} um')
print('per axle 14 min: 10 axles = %d min' % (10*14))
print('\n=== FRESH INSERT ON 24.11. ==='); x = C[(C['insert'] == 'WP-314') & (C.day == pd.Timestamp('2026-11-24').date())]; print('Canada axles with the new insert that day:', len(x), 'n.i.O.', int(x.bad.sum()))
