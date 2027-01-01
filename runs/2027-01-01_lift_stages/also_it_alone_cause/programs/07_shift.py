# How big is the shift, is it constant, does it depend on anything else than "Start ab"?
# A trip is "free" when the lift was idle and already had the order when "Start ab" (plus shift) came: then done - ab = shift + pure trip time.
import sys; sys.path.insert(0, "/srv/desk/q/scratch")
from common import *
import numpy as np
rng = np.random.default_rng(1)
O = sorted([o for o in load_orders() if o["done"]], key=lambda o: o["done"])
STEP = dt.datetime(2026, 11, 23, 17, 0); UPD = dt.datetime(2026, 11, 23, 22, 15)
STOP18 = (dt.datetime(2026, 11, 18, 10, 11), dt.datetime(2026, 11, 18, 10, 40))
for a, b in zip([None] + O[:-1], O): b["prev"] = a["done"] if a else None
def lag(o): return s(o["done"] - o["ab"])
def free(o, off):
    return o["prev"] is None or s(o["ab"] - o["prev"]) + off >= 0
before = [o for o in O if o["done"] < STEP and not (STOP18[0] <= o["done"] <= STOP18[1])]
after = [o for o in O if o["done"] >= STEP]
bf = [o for o in before if free(o, 0)]
print("trips before the gap:", len(before), "free:", len(bf), "| trips after the gap:", len(after))
b = np.array([lag(o) for o in bf]); print("free trips BEFORE: done - ab  n", len(b), "min", b.min(), "p5", np.percentile(b, 5), "median", np.median(b), "mean", round(b.mean(), 1), "p95", np.percentile(b, 95), "max", b.max())
off = 250.0
for _ in range(20):
    af = [o for o in after if free(o, off)]; a = np.array([lag(o) for o in af]); new = np.median(a) - np.median(b)
    if abs(new - off) < 0.01: break
    off = new
print("free trips AFTER : done - ab  n", len(a), "min", a.min(), "p5", np.percentile(a, 5), "median", np.median(a), "mean", round(a.mean(), 1), "p95", np.percentile(a, 95), "max", a.max())
bm = [a[rng.integers(0, len(a), len(a))].mean() - b[rng.integers(0, len(b), len(b))].mean() for _ in range(5000)]
bd = [np.median(a[rng.integers(0, len(a), len(a))]) - np.median(b[rng.integers(0, len(b), len(b))]) for _ in range(5000)]
print(f"SHIFT: difference of medians {np.median(a)-np.median(b):.1f} s, 95% [{np.percentile(bd,2.5):.1f}, {np.percentile(bd,97.5):.1f}] | difference of means {a.mean()-b.mean():.1f} s, 95% [{np.percentile(bm,2.5):.1f}, {np.percentile(bm,97.5):.1f}] | difference of minima {a.min()-b.min():.0f} s")
print("\nby route (free trips): median before / after / difference")
for r in sorted({(o["von"], o["nach"]) for o in O}):
    x = [lag(o) for o in bf if (o["von"], o["nach"]) == r]; y = [lag(o) for o in af if (o["von"], o["nach"]) == r]
    print(f"   {r[0]:>9}->{r[1]:<9} n {len(x):>3}/{len(y):<3} {np.median(x):>6.1f} {np.median(y):>6.1f}  diff of medians {np.median(y)-np.median(x):>6.1f}  diff of means {np.mean(y)-np.mean(x):>6.1f}")
print("\nby how early the order was sent (free trips after the gap)")
for name, f in (("sent <= 4 min ahead", lambda o: s(o["ab"] - o["sent"]) <= 240), ("sent 14-17 min ahead (laser)", lambda o: 800 <= s(o["ab"] - o["sent"]) <= 1100), ("sent the evening before", lambda o: s(o["ab"] - o["sent"]) > 3600)):
    x = [lag(o) for o in bf if f(o)]; y = [lag(o) for o in af if f(o)]
    print(f"   {name:<30} n {len(x)}/{len(y)}  median {np.median(x) if x else float('nan'):.1f} / {np.median(y) if y else float('nan'):.1f}")
print("\nbefore / after the software change of 23.11. 22:15 (both after the gap)")
x = np.array([lag(o) for o in af if o["done"] < UPD]); y = np.array([lag(o) for o in af if o["done"] > UPD])
allx = [o for o in after if o["done"] < UPD]; ally = [o for o in after if o["done"] > UPD]
bd = [y[rng.integers(0, len(y), len(y))].mean() - x[rng.integers(0, len(x), len(x))].mean() for _ in range(5000)]
print(f"   Monday 17:11 - 21:46: {len(allx)} trips, all later than 290 s: {all(lag(o) > 290 for o in allx)}; free n {len(x)} median {np.median(x):.1f} mean {x.mean():.1f}")
print(f"   Tuesday 06:09 - 13:24: {len(ally)} trips, all later than 290 s: {all(lag(o) > 290 for o in ally)}; free n {len(y)} median {np.median(y):.1f} mean {y.mean():.1f} | difference of means {y.mean()-x.mean():.1f} s, 95% [{np.percentile(bd,2.5):.1f}, {np.percentile(bd,97.5):.1f}]")
print("\ndrift: straight line through the free trips, seconds per hour")
for name, grp in (("before the gap", bf), ("after the gap", af)):
    t0 = grp[0]["done"]; h = np.array([s(o["done"] - t0) / 3600 for o in grp]); v = np.array([lag(o) for o in grp]); A = np.vstack([h, np.ones_like(h)]).T
    coef, res, *_ = np.linalg.lstsq(A, v, rcond=None); e = v - A @ coef; se = np.sqrt((e @ e) / (len(v) - 2) / ((h - h.mean()) ** 2).sum())
    print(f"   {name}: {coef[0]:+.3f} s/h (+- {1.96*se:.3f}) over {h[-1]:.0f} h")
last_ok = max(o["done"] for o in O if o["done"] < STEP); first_bad = min(o["done"] for o in after)
print("\nlast normal trip:", [(o["ta"], str(o["ab"]), str(o["done"]), lag(o)) for o in O if o["done"] == last_ok], "\nfirst late trip :", [(o["ta"], str(o["ab"]), str(o["done"]), lag(o)) for o in O if o["done"] == first_bad])
print("trips after the gap:", len(after), "| later than 290 s:", sum(lag(o) > 290 for o in after), "| smallest", min(lag(o) for o in after), "median", np.median([lag(o) for o in after]), "largest", max(lag(o) for o in after))
print("trips before the gap (without 18.11. stop):", len(before), "| later than 290 s:", sum(lag(o) > 290 for o in before), "| largest", max(lag(o) for o in before), "median", np.median([lag(o) for o in before]), "p95", np.percentile([lag(o) for o in before], 95))
