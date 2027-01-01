# How big is the shift, is it constant, and does the lift itself drive slower?
# Orders are split by whether the lift was free when the order became due.
#   "free"   = the lift had finished the previous trip before the order's start time (plus the shift, after the swap)
#   "queued" = the order was already due when the previous trip ended, so done-to-done is one pure trip time
from common import *
import numpy as np
d = pd.read_pickle("/srv/desk/o/scratch/orders.pkl")
e = d[d.done.notna()].sort_values("done").reset_index(drop=True)
e["prev_done"] = e.done.shift(1)
e["prev_end"] = e.Nach.shift(1)          # where the lift stood after the previous trip
e["after"] = e.sent >= SWAP_A
fault = (e.Meldung != "")                 # the red-lamp fault of 18.11.
e["route"] = e.Von + ">" + e.Nach
e["empty_from"] = e.prev_end
def split(off):
    due = e.start_ab + pd.to_timedelta(np.where(e.after, off, 0), unit="s")
    gap = (due - e.prev_done).dt.total_seconds()
    return due, gap
base = e[~e.after & ~fault]
def trip(x): return (x.done - x.prev_done).dt.total_seconds()
# iterate: offset = median difference of free orders per route
off = 250.0
for _ in range(6):
    due, gap = split(off)
    e["gap"] = gap
    free = e[(e.gap > 0) & ~fault]
    b = free[~free.after].groupby("route").late.median(); a = free[free.after].groupby("route").late.median()
    n = free[free.after].groupby("route").size()
    off_new = float(((a - b) * n).sum() / n.sum())
    if abs(off_new - off) < .01: break
    off = off_new
print("shift estimated from orders that found the lift free, weighted over the six routes: %.1f s = %s" % (off, mmss(off)))
tab = pd.DataFrame({"n_before": free[~free.after].groupby("route").size(), "median_before_s": b, "n_after": n, "median_after_s": a, "shift_s": a-b}).round(1)
print(tab.to_string())
fb, fa = free[~free.after].late, free[free.after].late
print("\nfree orders, done - start_ab: before n=%d min %d median %.0f p95 %.0f max %d | after n=%d min %d median %.0f p95 %.0f max %d" % (len(fb), fb.min(), fb.median(), fb.quantile(.95), fb.max(), len(fa), fa.min(), fa.median(), fa.quantile(.95), fa.max()))
# bootstrap interval for the shift
rng = np.random.default_rng(1)
bs = []
for _ in range(2000):
    s = 0; w = 0
    for r in tab.index:
        x = free[(~free.after) & (free.route == r)].late.to_numpy(); y = free[(free.after) & (free.route == r)].late.to_numpy()
        s += (np.median(rng.choice(y, len(y))) - np.median(rng.choice(x, len(x)))) * len(y); w += len(y)
    bs.append(s/w)
print("95%% interval of the shift (bootstrap): %.0f to %.0f s" % tuple(np.percentile(bs, [2.5, 97.5])))
# by route type residual and drift over time
fr = free[free.after].copy(); fr["shift"] = fr.late - fr.route.map(b)
for lab, lo, hi in [("new PC, technician still there", SWAP_A, SWAP_B), ("17:20 to 20:00", SWAP_B, T("2026-11-23 20:00")), ("20:00 to FLS update", T("2026-11-23 20:00"), UPD_B),
                    ("after FLS update, to power cycle 07:19", UPD_B, POWER), ("power cycle to 08:41 (light barrier cleaned)", POWER, T("2026-11-24 08:41")), ("08:41 to 11:00", T("2026-11-24 08:41"), T("2026-11-24 11:00")), ("11:00 to end of file", T("2026-11-24 11:00"), NOW)]:
    g = fr[(fr.done >= lo) & (fr.done < hi)]
    print("%-46s n=%3d  shift median %s (%.0f s)  min %s max %s" % (lab, len(g), mmss(g["shift"].median()), g["shift"].median() if len(g) else float('nan'), mmss(g["shift"].min()), mmss(g["shift"].max())))
h = (fr.done - fr.done.min()).dt.total_seconds()/3600
c = np.polyfit(h, fr["shift"], 1); res = fr["shift"] - np.polyval(c, h); se = np.sqrt((res**2).sum()/(len(h)-2)/((h-h.mean())**2).sum())
print("drift of the shift: %.2f s per hour, +/- %.2f (95%%), over %.1f h" % (c[0], 1.96*se, h.max()))
# does the delay depend on how long the order had been known? (would point to "wait x minutes after receipt")
print("\nshift by lead time (start_ab - sent), free orders after the swap")
fr["leadbin"] = pd.cut(fr["lead"], [0, 90, 240, 900, 1100, 1e6], labels=["under 1:30", "3:00 to 4:00", "14:30", "16:59", "over night (8 h)"])
print(fr.groupby("leadbin", observed=True)["shift"].agg(["count", "median", "min", "max"]).to_string())
print("\nshift by place and direction"); print(fr.groupby(["dir", "station"])["shift"].agg(["count", "median", "min", "max"]).to_string())
# pure trip time
q = e[(e.gap < -20) & ~fault].copy(); q["trip"] = trip(q)
q = q[q.trip < 400]
print("\npure trip time when the next order was already due (done to done), seconds")
print(q.groupby(["after"]).trip.agg(["count", "median", "min", "max"]).to_string())
print(q.groupby(["dir", "after"]).trip.agg(["count", "median", "min", "max"]).to_string())
e.to_pickle("/srv/desk/o/scratch/e.pkl")
