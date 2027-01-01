# Rival: does the spindle itself produce more heat (bearing)? Then the load at high speed and light cut should rise. And does the rise of the head fit the loss of flow?
from common import *
import numpy as np
from scipy import stats
d = pd.read_pickle("/srv/desk/c/scratch/log_exp.pkl"); S0, S1 = pd.Timestamp("2026-10-29 10:10"), pd.Timestamp("2026-10-29 12:20")
for lab, q in [("8,700-9,000 rpm, light cut", d[(d.rpm.between(8700, 9000)) & (d.load < 17)]), ("7,700-7,950 rpm, light cut", d[(d.rpm.between(7700, 7950)) & (d.load < 17)]), ("1,030-1,060 rpm, seat hole", d[(d.rpm.between(1030, 1060)) & (d.load < 20)]), ("950-1,700 rpm, roughing", d[(d.rpm.between(930, 1710)) & (d.load > 35)])]:
    b, a = q[q.t < S0], q[q.t > S1]; l = q[q.t > "2026-11-16"]; db, da = b.groupby("day").load.mean(), a.groupby("day").load.mean()
    print(f"{lab:30s} spindle load before {b.load.mean():5.1f} %  after {a.load.mean():5.1f} %  last week {l.load.mean():5.1f} %   (daily means: t-test p = {stats.ttest_ind(db, da).pvalue:.2f}, n = {len(db)}/{len(da)} days)")
# steady state: head minus supply temperature after more than 6 running hours, against flow
d["cum"] = d.groupby("day").run.cumsum(); s = d[(d.cum > 360) & (d.run == 1)].groupby("day").agg(rise=("thead", "mean"), sup=("tsupply", "mean"), flow=("flow", "mean")); s["rise"] -= s["sup"]
x, y = np.log(s.flow), np.log(s.rise); r = stats.linregress(x, y); print("\nhead minus coolant temperature in long runs: %.1f K at %.1f l/min (October), %.1f K at %.1f l/min (last week)" % (s[s.index < S0.date()].rise.mean(), s[s.index < S0.date()].flow.mean(), s[s.index >= pd.Timestamp("2026-11-16").date()].rise.mean(), s[s.index >= pd.Timestamp("2026-11-16").date()].flow.mean()))
print("rise ~ flow^%.2f, r = %.2f, n = %d days" % (r.slope, r.rvalue, len(s)))
