# Replay: a lift that starts each order at "Start ab" + X (own clock X behind), or as soon as the trip before is finished.
# Only X is free. Trip time is the median of the free trips in KW47. Which X explains which trips?
import sys; sys.path.insert(0, "/srv/desk/q/scratch")
from common import *
import numpy as np
O = sorted([o for o in load_orders() if o["done"]], key=lambda o: o["done"])
STEP = dt.datetime(2026, 11, 23, 17, 0)
STOP18 = (dt.datetime(2026, 11, 18, 10, 11), dt.datetime(2026, 11, 18, 10, 40))
def resid(group, X, trip):
    out = []
    for o in group:
        ready = o["ab"] + dt.timedelta(seconds=X)
        start = max([ready, o["acc"]] + ([o["prev"]] if o["prev"] else []))
        out.append(s(o["done"] - start) - trip)
    return np.array(out)
for a, b in zip([None] + O[:-1], O): b["prev"] = a["done"] if a else None
before = [o for o in O if o["done"] < STEP and not (STOP18[0] <= o["done"] <= STOP18[1])]
after = [o for o in O if o["done"] >= STEP]
trip = float(np.median([s(o["done"] - max(o["ab"], o["prev"] or o["ab"])) for o in before]))
print("median trip time, KW47 and Monday until 15:48:", trip, "s")
for name, g in (("before the gap", before), ("after the gap", after)):
    print("\n" + name, "n", len(g))
    for X in (0, 60, 120, 180, 220, 240, 245, 250, 255, 260, 280, 300):
        r = resid(g, X, trip); print(f"   X = {X:>3} s: median error {np.median(r):>7.1f}  mean abs error {np.abs(r).mean():>6.1f}  within +-20 s: {int((np.abs(r)<=20).sum())}/{len(r)}")
    best = min(range(-60, 400), key=lambda X: np.abs(resid(g, X, trip)).mean()); r = resid(g, best, trip)
    print(f"   best X = {best} s, mean abs error {np.abs(r).mean():.1f} s, worst {r.min():.0f}/{r.max():.0f}, within +-30 s {int((np.abs(r)<=30).sum())}/{len(r)}")
# does the lift drive slower? back-to-back trips: time from one 'done' to the next when the next was already due
print("\nback-to-back trips (next order already due when the trip before ended): seconds from 'done' to 'done'")
for name, g, X in (("before", before, 0), ("after", after, 250)):
    v = [s(o["done"] - o["prev"]) for o in g if o["prev"] and s(o["prev"] - o["ab"]) - X >= 0 and o["prev"].date() == o["done"].date()]
    print(f"   {name}: n {len(v)} min {min(v):.0f} median {np.median(v):.1f} max {max(v):.0f}")
# the two orders that were still open in the export: what the constant shift predicts
fa = np.array([s(o["done"] - o["ab"]) for o in after if o["prev"] and s(o["ab"] - o["prev"]) + 250 >= 0])
lo, mid, hi = np.percentile(fa, [2.5, 50, 97.5])
print(f"\nfree trips after the gap: done = Start ab + {lo:.0f} / {mid:.0f} / {hi:.0f} s (2.5 % / median / 97.5 %)")
for o in load_orders():
    if not o["done"]: print("   open:", o["ta"], o["kas"], o["von"], "->", o["nach"], "start ab", o["ab"], "| lift starts about", (o["ab"] + dt.timedelta(seconds=250)).time(), "| 'Fertig gemeldet' expected", (o["ab"] + dt.timedelta(seconds=float(lo))).time().replace(microsecond=0), "-", (o["ab"] + dt.timedelta(seconds=float(hi))).time().replace(microsecond=0), "| normal would be", (o["ab"] + dt.timedelta(seconds=43)).time(), "-", (o["ab"] + dt.timedelta(seconds=75)).time())
