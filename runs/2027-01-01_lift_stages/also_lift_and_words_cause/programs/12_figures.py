# Every figure quoted in the reply and the report, printed once from the data
import sys; sys.path.insert(0, "/srv/desk/i/scratch")
from liftlog import *
ev = events(); o = pd.read_pickle("/srv/desk/i/scratch/trips.pkl"); p = pd.read_pickle("/srv/desk/i/scratch/pickups.pkl")
home = ev[ev.ev == "GRUNDSTELLUNG"].t
old, new = o[o.phase == "old PC"], o[o.phase == "new PC"]
print("log files", ev.file.nunique(), "| events", len(ev), "| automatic trips", len(o), "= old PC", len(old), "+ new PC", len(new))
print("trips that left before START:", int((o.fahrt < o.start).sum()))
direct = (o.rest <= 2); homerun = (~direct) & ((o.start - o.prev).dt.total_seconds().between(32, 50))
print("departure within 2 s of the last condition:", int(direct.sum()), "| lift was still on its way home:", int(homerun.sum()), "| unexplained:", int((~direct & ~homerun).sum()))
print("largest wait for the home run:", o[homerun].rest.max(), "s")
print("new PC trips where only the clock was missing at some point:", int((new.only_clock > 0).sum()), "of", len(new))
def union(iv):
    out = []
    for a, z in sorted(iv):
        if out and a <= out[-1][1]: out[-1][1] = max(out[-1][1], z)
        else: out.append([a, z])
    return [(z - a).total_seconds() for a, z in out]
def stands(g): return union([(r.ready, r.start) for r in g.itertuples() if r.start > r.ready])
so = []; [so.extend(stands(g)) for _, g in old.groupby(old.fahrt.dt.date)]
sn = []; [sn.extend(stands(g)) for _, g in new.groupby(new.fahrt.dt.date)]
for n, s in (("old PC", so), ("new PC", sn)):
    print("standstills with a ready order,", n, ": n=%d, over 2 min=%d, over 4 min=%d, longest=%d s, sum=%.0f min" % (len(s), sum(x > 120 for x in s), sum(x > 240 for x in s), max(s), sum(s)/60))
a = p[p.phase == "old PC"].tray_wait; b = p[p.phase == "new PC"].tray_wait
print("tray reported -> lift sets off: old median %.0f s (n=%d), new median %.0f s (n=%d), new min %.0f max %.0f" % (a.median(), len(a), b.median(), len(b), b.min(), b.max()))
print("old PC tray waits above 2 min:", sorted(a[a > 120].astype(int).tolist()))
OFF = timedelta(seconds=250)
print("\nexample, order 49560 (tray 0101 at ST03), lift clock -> plus 250 s")
for r in ev[(ev.lhm == "0101") & (ev.t > datetime(2026, 11, 24, 9, 24)) & (ev.t < datetime(2026, 11, 24, 9, 33))].itertuples(): print("  ", r.t.time(), "->", (r.t + OFF).time(), r.ev, r.info if isinstance(r.info, str) else "")
print("   home", [str(t.time()) + " -> " + str((t + OFF).time()) for t in home if datetime(2026, 11, 24, 9, 26) < t < datetime(2026, 11, 24, 9, 33)])
f = new.sort_values("fahrt").iloc[0]; print("first trip on the new PC:", f.id, "order in", f.ein, "START", f.start, "left", f.fahrt)
l = old.sort_values("fahrt").iloc[-1]; print("last trip on the old PC:", l.id, "order in", l.ein, "START", l.start, "left", l.fahrt)
