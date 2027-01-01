# How long did the lift stand with an order that lacked ONLY the start time? Old PC against new PC.
import sys; sys.path.insert(0, "/srv/desk/i/scratch")
from liftlog import *
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
ev = events(); o = pd.read_pickle("/srv/desk/i/scratch/trips.pkl")
o["kind"] = o.apply(lambda r: ("pick up at " + r.q) if r.q.startswith("ST") else ("bring to " + r.z), axis=1)
o["day"] = o.fahrt.dt.strftime("%d.%m.")
# first trips after the restart (17:00 lift clock) had a queue from the swap: shown, but kept apart
o["queue"] = (o.ein >= datetime(2026,11,23,17,0)) & (o.ein <= datetime(2026,11,23,17,2))
n = o[~o.queue]
print("seconds in which only START was missing, per trip (queue right after the swap left out)")
print(n.groupby(["kind", "phase"]).only_clock.describe()[["count", "min", "50%", "mean", "max"]].round(0).to_string())

pu = n[n.q.str.startswith("ST") & n.src_t.notna()].copy()
# last worker report 'tray is there' before pick up
b = ev[ev.ev == "PLATZ_BELEGT"][["t", "info", "lhm"]]
pu["belegt"] = [b[(b["info"] == r.q) & (b.lhm == r.lhm) & (b.t <= r.fahrt)].t.max() for r in pu.itertuples()]
pu["tray_wait"] = (pu.fahrt - pu.belegt).dt.total_seconds()
print("\ntray reported at a station -> lift sets off, s")
print(pu.groupby(["q", "phase"]).tray_wait.describe()[["count", "min", "50%", "mean", "max"]].round(0).to_string())
print(pu.groupby(["phase"]).tray_wait.describe()[["count", "min", "50%", "mean", "max"]].round(0).to_string())
pu.to_pickle("/srv/desk/i/scratch/pickups.pkl")

# standstills: lift idle, at least one order ready except for START. Union of intervals, per day part
def union(iv):
    iv = sorted(iv); out = []
    for a, z in iv:
        if out and a <= out[-1][1]: out[-1][1] = max(out[-1][1], z)
        else: out.append([a, z])
    return out
iv = []
for r in o.itertuples():
    if r.start > r.ready: iv.append((r.ready, r.start, r.phase, r.day))
iv = pd.DataFrame(iv, columns=["a", "z", "phase", "day"])
res = []
for (d, ph), g in iv.groupby(["day", "phase"]):
    u = [(z - a).total_seconds() for a, z in union(list(zip(g.a, g.z)))]
    s = pd.Series(u)
    res.append(dict(day=d, phase=ph, standstills=len(s), over_2min=int((s > 120).sum()), over_4min=int((s > 240).sum()), median_s=s.median(), longest_s=s.max(), total_min=round(s.sum()/60, 1)))
print("\nstandstills with a ready order that lacked only the start time"); print(pd.DataFrame(res).to_string(index=False))
