# What did it cost? Trips per hour in the same hours of the day, real time (new PC: lift clock + 250 s).
import sys; sys.path.insert(0, "/srv/desk/i/scratch")
from liftlog import *
pd.set_option("display.width", 220)
OFF = timedelta(seconds=250)
ev = events(); o = pd.read_pickle("/srv/desk/i/scratch/trips.pkl")
o["real"] = [t + OFF if t > SWAP_NEW else t for t in o.fahrt]
def count(d, a, z):
    t0 = datetime(2026, 11, d) + timedelta(hours=a); t1 = datetime(2026, 11, d) + timedelta(hours=z)
    return int(((o.real >= t0) & (o.real < t1)).sum())
last = ev.t.iloc[-1] + OFF
print("last entry in the logs, lift clock", ev.t.iloc[-1], "= real", last)
print("\nmorning 06:00-13:00 real time"); m = {d: count(d, 6, 13) for d in (16, 17, 18, 19, 20, 23, 24)}; print(m)
ref = [m[d] for d in (16, 17, 19, 20, 23)]; print("  reference without 18.11. (E-117 that morning): mean %.1f, range %d-%d -> 24.11.: %d = %+.0f %%" % (sum(ref)/5, min(ref), max(ref), m[24], 100*(m[24]/(sum(ref)/5)-1)))
print("evening 18:00-21:30 real time"); e = {d: count(d, 18, 21.5) for d in (16, 17, 18, 19, 20, 23)}; print(e)
r2 = [e[d] for d in (16, 17, 18, 19, 20)]; print("  reference 16.-20.11.: mean %.1f, range %d-%d -> 23.11.: %d = %+.0f %%" % (sum(r2)/5, min(r2), max(r2), e[23], 100*(e[23]/(sum(r2)/5)-1)))
# turn-round per station: tray brought to the station -> same place served again
for st in ("ST01", "ST02", "ST03"):
    for ph in ("old PC", "new PC"):
        g = o[(o.phase == ph) & (o.z == st)].sort_values("fahrt"); d = g.ab.diff().dt.total_seconds()/60
        d = d[(d < 60)]
        print(st, ph, "time between two deliveries, min: median %.1f mean %.1f n=%d" % (d.median(), d.mean(), len(d)))
# standstills of the lift (no trip) while a worker's tray lies ready at a station
p = pd.read_pickle("/srv/desk/i/scratch/pickups.pkl"); n = p[p.phase == "new PC"]; b = p[p.phase == "old PC"]
bx = b[~b.id.isin([47956, 47961])]
print("\ntray ready -> lift sets off: old PC median %.0f s, max %.0f s without the two trays of the E-117 stop (n=%d) | new PC median %.0f s, min %.0f, max %.0f s (n=%d)" % (bx.tray_wait.median(), bx.tray_wait.max(), len(bx), n.tray_wait.median(), n.tray_wait.min(), n.tray_wait.max(), len(n)))
print("difference of the medians: %.0f s" % (n.tray_wait.median() - bx.tray_wait.median()))
# What if the lift clock had been right? START would have been reached 250 s earlier on the lift clock
n2 = n.copy(); n2["start_c"] = n2.start - OFF
n2["dep_c"] = n2[["ready", "start_c"]].max(axis=1)
print("pick-ups on the new PC, replayed with the clock 250 s ahead: tray wait median %.0f s, max %.0f s" % ((n2.dep_c - n2.belegt).dt.total_seconds().median(), (n2.dep_c - n2.belegt).dt.total_seconds().max()))
print("of these, trips then held by a busy lift or place instead of the clock:", int((n2.ready > n2.start_c).sum()), "of", len(n2))
