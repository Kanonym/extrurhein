# Two charts for the report. Colours from the plugin's house palette (drawing blue) plus an orange that stays apart in grey print; marker shape repeats the colour.
import sys; sys.path.insert(0, '/srv/desk/aa/scratch')
from load import *
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
have = {f.name for f in fm.fontManager.ttflist}; font = next((n for n in ('Arial','Liberation Sans','DejaVu Sans') if n in have), 'DejaVu Sans')
plt.rcParams.update({'font.family': font, 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#8A9096', 'axes.labelcolor': '#1A1D21', 'xtick.color': '#4A5056', 'ytick.color': '#4A5056', 'text.color': '#1A1D21'})
BLUE, ORANGE, INK, MUTE, RED = '#1F5C8B', '#D9772B', '#1A1D21', '#6B7177', '#A93226'
d = joined(); d['n'] = range(1, len(d)+1); C = d[d.canada]; S = d[~d.canada]

fig, ax = plt.subplots(figsize=(6.9, 3.25), dpi=220)
ax.axhspan(LSL, USL, color='#EEF1F4', zorder=0)
ax.axhline(USL, color=RED, lw=1.1, zorder=1); ax.axhline(LSL, color=RED, lw=1.1, zorder=1)
ax.scatter(S.n, S.mx, s=11, c=BLUE, marker='o', lw=0, zorder=3); ax.scatter(C.n, C.mx, s=13, c=ORANGE, marker='^', lw=0, zorder=3)
first = d.groupby('day').n.first()
ax.set_xticks(first.values); ax.set_xticklabels([f'{x.day}.{x.month}.' for x in first.index], fontsize=8); ax.set_xlim(-2, 296); ax.set_ylim(25.000, 25.0228)
ax.set_yticks([25.002, 25.006, 25.010, 25.015, 25.020]); ax.set_yticklabels(['25.002','25.006','25.010','25.015','25.020'])
ax.set_ylabel('Bigger seat of each axle, mm'); ax.set_xlabel('Axles in the order they were made (tick = first axle of the day)')
ax.text(3, USL+.00025, 'upper limit 25.015', color=RED, fontsize=8, va='bottom'); ax.text(3, LSL-.00025, 'lower limit 25.002', color=RED, fontsize=8, va='top')
ax.text(91, 25.0204, 'Canada axles,\nnew steel H-4902', color='#A8540F', fontsize=9, fontweight='bold', ha='right', va='center')
ax.text(3, 25.0042, 'Stock axles, old steel H-4471', color=BLUE, fontsize=9, fontweight='bold', va='center')
fig.tight_layout(pad=.4); fig.savefig('/srv/desk/aa/scratch/chart1_run.png'); plt.close(fig)

fig, ax = plt.subplots(figsize=(6.9, 3.35), dpi=220)
ax.axvspan(43, 46, color='#EEF1F4', zorder=0)
rng = np.random.default_rng(1); jit = lambda x: x + rng.uniform(-.00012, .00012, len(x))
ax.scatter(S.load, jit(S['mean']), s=13, c=BLUE, marker='o', lw=0, alpha=.65, zorder=3); ax.scatter(C.load, jit(C['mean']), s=15, c=ORANGE, marker='^', lw=0, alpha=.75, zorder=3)
for q, col in ((S, BLUE), (C, '#A8540F')):
    k, b = np.polyfit(q.load, q['mean'], 1); x = np.array([q.load.min(), q.load.max()]); ax.plot(x, k*x+b, color=col, lw=2, zorder=4)
mx, my, cx, cy = S.load.mean(), S['mean'].mean(), C.load.mean(), C['mean'].mean(); k = (cy-my)/(cx-mx); x = np.array([39.6, 47.6]); ax.plot(x, my+k*(x-mx), color=MUTE, lw=1.2, ls=(0,(4,3)), zorder=2)
ax.text(47.75, my+k*(47.6-mx)-.0001, 'If force made the axles\nbigger, the dots would\nclimb along this line', color='#4A5056', fontsize=8, va='center')
a, c = S[(S.load>=43)&(S.load<46)]['mean'].mean(), C[(C.load>=43)&(C.load<46)]['mean'].mean()
ax.annotate('', xy=(45.75, c-.0002), xytext=(45.75, a+.0001), arrowprops=dict(arrowstyle='<->', color=INK, lw=1.2), zorder=5); ax.text(47.2, 25.0121, f'same load (43 to 46 %),\nstill {c-a:.4f} mm bigger', fontsize=8.5, va='center', zorder=6)
ax.text(38.6, 25.0172, 'Canada axles,\nnew steel H-4902', color='#A8540F', fontsize=9, fontweight='bold', va='center'); ax.text(46.15, 25.0089, 'Stock axles, old steel H-4471', color=BLUE, fontsize=9, fontweight='bold', va='center')
ax.set_xlim(38.3, 51); ax.set_ylim(25.003, 25.0215); ax.set_yticks([25.005, 25.010, 25.015, 25.020]); ax.set_yticklabels(['25.005','25.010','25.015','25.020'])
ax.set_ylabel('Mean of both seats, mm'); ax.set_xlabel('Spindle load of the axle, %')
fig.tight_layout(pad=.4); fig.savefig('/srv/desk/aa/scratch/chart2_load.png'); plt.close(fig)
print('font', font, '| charts written: chart1_run.png, chart2_load.png')
print('chart 1: dots above the upper limit', int((d.mx > USL+1e-9).sum()), '(all Canada:', int((C.mx > USL+1e-9).sum()), ')')
