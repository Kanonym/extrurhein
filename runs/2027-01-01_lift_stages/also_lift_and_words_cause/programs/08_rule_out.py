# What else could hold the lift? Compare the week before with the time after the swap.
import sys; sys.path.insert(0, "/srv/desk/i/scratch")
from liftlog import *
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
ev = events(); o = pd.read_pickle("/srv/desk/i/scratch/trips.pkl")
# 1 drive, chain, guides: pure driving times
o["to_source"] = (o.auf - o.fahrt).dt.total_seconds(); o["to_dest"] = (o.ab - o.auf).dt.total_seconds()
print("driving times, s"); print(o.groupby("phase")[["to_source", "to_dest"]].describe().round(1).T.to_string())
o["trip_s"] = (o.ab - o.fahrt).dt.total_seconds()
# like for like: same rack place and same station
o["route"] = o.q + ">" + o.z
b = o[o.phase == "old PC"].groupby("route").to_dest.mean(); n = o[o.phase == "new PC"].copy()
n["ref"] = n.route.map(b); k = n[n.ref.notna()]
print("same route, loaded leg, new minus old PC: n=%d mean %+.2f s, sd %.2f" % (len(k), (k.to_dest - k.ref).mean(), (k.to_dest - k.ref).std()))
# 2 light barriers and link to the order computer: tray reported -> order is in
be = ev[ev.ev == "PLATZ_BELEGT"][["t", "info", "lhm"]].reset_index(drop=True)
d = ev[ev.ev == "AUFTRAG_EIN"]
rows = []
for x in be.itertuples():
    if x.info == "ST01": continue                       # ST01 orders are sent ahead, not on the report
    m = d[(d.q == x.info) & (d.lhm == x.lhm) & (d.t >= x.t)]
    if len(m): rows.append((x.t, x.info, (m.t.iloc[0] - x.t).total_seconds()))
r = pd.DataFrame(rows, columns=["t", "st", "s"]); r["phase"] = ["new PC" if t > SWAP_NEW else "old PC" for t in r.t]
r = r[r.s < 600]
print("\ntray reported -> order from the order computer received, s"); print(r.groupby(["st", "phase"]).s.describe()[["count", "min", "50%", "max"]].to_string())
# 3 faults and modes after the swap
a = ev[ev.t > SWAP_NEW]
print("\nafter the swap: faults", int((a.ev == "STOERUNG").sum()), "| mode entries", a[a.ev == "BETRIEBSART"][["t", "info"]].values.tolist())
print("faults in all files:", ev[ev.ev == "STOERUNG"][["t", "info"]].values.tolist())
# 4 program version in the log
print("program starts:", ev[ev.ev == "PROGRAMMSTART"][["t", "info"]].values.tolist(), "| header lines:", {open(p, encoding="ascii").readline().strip() for p in glob.glob(BASE + "*.log")})
# 5 Monday before the swap (new colleague at the laser since the morning)
mon = o[(o.fahrt > datetime(2026, 11, 23)) & (o.phase == "old PC")]
print("Monday 23.11. before the swap: trips", len(mon), "| longest time with only START missing: %.0f s" % mon.only_clock.max())
# 6 who is affected: share of pick-ups after the swap with a tray wait above 4 min, by station and by shift
p = pd.read_pickle("/srv/desk/i/scratch/pickups.pkl")
p["long"] = p.tray_wait > 240
p["shift"] = ["late 23.11." if t < datetime(2026, 11, 24) else "early 24.11." for t in p.fahrt]
print("\npick-ups after the swap that waited more than 4 min"); q = p[p.phase == "new PC"]
print(q.groupby(["shift", "q"]).long.agg(["sum", "count"]).to_string()); print("all:", int(q.long.sum()), "of", len(q), "| old PC:", int(p[p.phase == "old PC"].long.sum()), "of", int((p.phase == "old PC").sum()))
print(p[(p.phase == "old PC") & p.long][["id", "belegt", "start", "fahrt", "tray_wait"]].to_string())
# 7 after the trip: new tray lies at a station until a worker takes it
f = []
fr = ev[ev.ev == "PLATZ_FREI"]
for x in o[o.z.str.startswith("ST")].itertuples():
    m = fr[(fr["info"] == x.z) & (fr.t > x.ab)]
    if len(m): f.append((x.id, x.z, x.ab, m.t.iloc[0], (m.t.iloc[0] - x.ab).total_seconds(), x.phase))
f = pd.DataFrame(f, columns=["id", "st", "ab", "frei", "s", "phase"])
print("\ntray delivered -> taken by the worker, s"); print(f.groupby(["st", "phase"]).s.describe()[["count", "50%", "max"]].to_string())
print(f[f.s > 120].to_string())
