# Control chart (individuals) on the seat size, limits from the stock axles before the Canada order; run rules; clock checks.
import sys; sys.path.insert(0, '/srv/desk/aa/scratch')
from load import *
import numpy as np
d = joined(); C = d[d.canada]; S = d[~d.canada]
base = S[S.made < '2026-11-23']; S2 = S[S.made >= '2026-11-23']
def limits(x):
    mr = x.diff().abs().dropna().mean(); return x.mean(), x.mean()+2.66*mr, x.mean()-2.66*mr, mr/1.128
def rules(x, cl, s):
    z = ((x-cl)/s).values; side = np.sign(np.where(np.abs(z) < 1e-9, 0, z)); out = {}
    out['1 point beyond 3 sigma'] = int((np.abs(z) > 3).sum())
    run = best = 0; prev = 0
    for v in side:
        run = run+1 if (v == prev and v != 0) else (1 if v != 0 else 0); prev = v; best = max(best, run)
    out['longest run on one side (rule: 9)'] = best
    df = np.sign(np.diff(x.values)); run = best = 0; prev = 0
    for v in df:
        run = run+1 if (v == prev and v != 0) else (1 if v != 0 else 0); prev = v; best = max(best, run)
    out['longest steady rise or fall, steps (rule: 5 steps = 6 points)'] = best
    out['2 of 3 beyond 2 sigma, same side'] = int(sum(1 for i in range(2, len(z)) if max((z[i-2:i+1] > 2).sum(), (z[i-2:i+1] < -2).sum()) >= 2))
    return out
for col, name in (('mean','mean of both seats per axle'), ('left','left seat'), ('right','right seat')):
    cl, u, l, s = limits(base[col]); print(f'--- {name}: basis individuals chart, {len(base)} stock axles 16.-20.11. | centreline {cl:.4f} UCL {u:.4f} LCL {l:.4f} sigma {s:.4f}')
    for n, x in (('stock 16.-20.11. (basis)', base), ('stock since 23.11.', S2), ('Canada', C)):
        v = x[col]; print(f'   {n:26s} n={len(v):3d} above UCL {int((v>u).sum()):3d} below LCL {int((v<l).sum())} | {rules(v, cl, s)}')
cl, u, l, s = limits(C['mean']); print(f'--- Canada against its own limits (is the shifted process itself steady?): centreline {cl:.4f} UCL {u:.4f} LCL {l:.4f} sigma {s:.4f} | {rules(C["mean"], cl, s)}')
cl, u, l, s = limits(base['load']); print(f'--- spindle load: centreline {cl:.2f} UCL {u:.2f} LCL {l:.2f} %')
for n, x in (('stock 16.-20.11.', base), ('stock since 23.11.', S2), ('Canada', C)): print(f'   {n:26s} above UCL {int((x.load>u).sum())} of {len(x)}')

print('\n=== CLOCKS ===')
print('measured before made:', int((d.delay < 0).sum()), 'of', len(d), '| waiting time', d.delay.min(), 'to', d.delay.max(), 'min')
print('shift name against the clock (late shift from 14:00): wrong', int(((d.made.dt.hour >= 14) != (d['shift'] == 'Spät')).sum()), 'of', len(d))
print('measured on another day than made:', int((d.made.dt.date != d.measured.dt.date).sum()))
print('axles made after 14:00 per day:', d[d.made.dt.hour >= 14].groupby('day').size().to_dict())
print('last axle of each day before 23.11.:', base.groupby('day').made.max().dt.strftime('%H:%M').to_dict())
late = d[d['shift'] == 'Spät']; print('late shift axles in total', len(late), '| from the old steel', int((~late.canada).sum()), '| made by the late shift up to the chip remark 24.11. 21:58:', int((late.made <= '2026-11-24 21:58').sum()))
x = d.sort_values('measured'); print('minutes in which more than one axle was booked as measured:', int((d.groupby('measured').size() > 1).sum()), '| of these with both steels in the same minute:', int((d.groupby('measured').canada.nunique() > 1).sum()))
# are both steels measured side by side in time?
k = 0
for i in range(2, int(d.block.max())+1):
    a, b = d[d.block == i-1], d[d.block == i]
    if a.day.iloc[-1] == b.day.iloc[0] and a.measured.max() > b.measured.min(): k += 1
print('switches where an axle of the block before was measured after the first axle of the new block:', k)
t = pd.Timestamp('2026-11-26 14:20')
print('before/after "bitte nichts verstellen" (26.11. 14:20): stock %.4f / %.4f | Canada %.4f / %.4f' % (S2[S2.made<t]['mean'].mean(), S2[S2.made>t]['mean'].mean(), C[C.made<t]['mean'].mean(), C[C.made>t]['mean'].mean()))
print('pauses over 30 min inside 16.-20.11. and the axle after it: ', [(str(r.made)[5:16], int(r.gap), round(r['mean'],4)) for _, r in base[(base.gap > 30) & (base.gap < 300)].iterrows()])
g = d[(d.gap > 0) & (d.gap < 30)].gap; print('normal step from axle to axle: median %.0f min' % g.median())
