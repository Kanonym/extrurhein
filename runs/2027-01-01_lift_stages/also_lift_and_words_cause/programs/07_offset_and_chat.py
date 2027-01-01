# (1) Size and stability of the difference between the two clocks.  (2) Chat messages as a third clock.
import sys; sys.path.insert(0, "/srv/desk/i/scratch")
from liftlog import *
pd.set_option("display.width", 220)
ev = events(); o = orders(ev)
# Orders 'pick up at ST01' are sent a fixed time ahead (868 to 870 s on every old-PC day): the sharpest ruler
r = o[o.q == "ST01"].copy(); r["lead"] = (r.start - r.ein).dt.total_seconds()
r = r[(r.lead < 2000) & (r.lead > 600)]
r["phase"] = ["new PC" if t > SWAP_NEW else "old PC" for t in r.ein]
print("ruler: pick-ups at ST01, lead in s"); print(r.groupby([r.ein.dt.strftime("%d.%m."), "phase"]).lead.agg(["count", "min", "max", "mean"]).round(2).to_string())
m = r.groupby("phase").lead.mean(); off = m["new PC"] - m["old PC"]
print("difference order computer minus lift clock: %.1f s" % off)
new = r[r.phase == "new PC"]
print("first and last on the new PC:", new.ein.iloc[0], new.lead.iloc[0], "|", new.ein.iloc[-1], new.lead.iloc[-1], "-> change in %.1f h: %+.0f s" % ((new.ein.iloc[-1]-new.ein.iloc[0]).total_seconds()/3600, new.lead.iloc[-1]-new.lead.iloc[0]))
restart = datetime(2026, 11, 24, 7, 10, 10)
n = o[(o.ein > datetime(2026, 11, 24))].copy(); n["lead"] = (n.start - n.ein).dt.total_seconds()
for k in ("ST01", "ST02", "ST03"):
    a = n[(n.q == k) & (n.ein < restart)].lead; b = n[(n.q == k) & (n.ein > restart)].lead
    print("24.11. restart 07:10, pick-ups at", k, "before: n=%d %s..%s" % (len(a), a.min(), a.max()), "| after: n=%d %s..%s" % (len(b), b.min(), b.max()))

OFF = timedelta(seconds=round(off))
trips = o[o.fahrt.notna()][["id", "q", "z", "fahrt", "fertig"]].sort_values("fahrt")
belegt = ev[ev.ev == "PLATZ_BELEGT"]
def state(a, z):
    """what the lift did between lift-clock times a and z"""
    d = trips[(trips.fahrt <= z) & (trips.fertig >= a)]
    drive = "drives: " + ", ".join("%d %s->%s %s-%s" % (x.id, x.q, x.z, x.fahrt.time(), x.fertig.time()) for x in d.itertuples()) if len(d) else "stands"
    wait = []
    for x in o.itertuples():
        if x.q.startswith("ST") and pd.notna(x.fahrt):
            bt = belegt[(belegt["info"] == x.q) & (belegt.lhm == x.lhm) & (belegt.t <= x.fahrt)].t.max()
            if pd.notna(bt) and bt <= z and x.fahrt >= a and x.ein <= z: wait.append("%s tray %s since %s, leaves %s" % (x.q, x.lhm, bt.time(), x.fahrt.time()))
    return drive + " | waiting: " + ("; ".join(wait) or "none")
chat = [("18.11.2026 10:14", "Lift rot!!"), ("18.11.2026 10:35", "geht wieder"), ("24.11.2026 06:38", "Lift steht, Kassette liegt am Laser ... faehrt er dann doch"),
        ("24.11.2026 07:19", "Lift mal aus und ein gemacht"), ("24.11.2026 07:52", "hat nix gebracht, schon wieder"), ("24.11.2026 09:31", "Lift steht wieder, alle warten")]
print("\nchat minute against the lift log")
for c, txt in chat:
    t = datetime.strptime(c, "%d.%m.%Y %H:%M"); e = t + timedelta(seconds=59)
    print("\n", c, txt)
    print("   if the lift clock were right:  ", state(t, e))
    if t > SWAP_NEW: print("   if the lift clock is %d s behind (lift log %s-%s):" % (OFF.seconds, (t-OFF).time(), (e-OFF).time()), state(t-OFF, e-OFF))
