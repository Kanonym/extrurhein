"""More checks: the 44 small delays, the order of due trips (manual 3.3), base position (3.4),
trip times by day, the clock difference by several independent ways, drift."""
import collections
import datetime as dt
import statistics as st
from lift_common import read_logs, parse_order, hms

rows, _ = read_logs()
by = collections.OrderedDict()
for r in rows:
    if r["id"] is not None:
        by.setdefault(r["id"], {})[r["event"]] = r
SWAP = dt.datetime(2026, 11, 23, 16, 48, 10)

T = []
for i, e in by.items():
    q, z, s = parse_order(e["AUFTRAG_EIN"]["info"])
    T.append(dict(id=i, q=q, z=z, start=s, inn=e["AUFTRAG_EIN"]["t"], lhm=e["AUFTRAG_EIN"]["lhm"],
                  go=e.get("FAHRT_START", {}).get("t"), up=e.get("LHM_AUF", {}).get("t"),
                  down=e.get("LHM_AB", {}).get("t"), end=e.get("FERTIG", {}).get("t")))
go = sorted((t for t in T if t["go"]), key=lambda t: t["go"])

# 1. the small delays: is the lift on its way to the base position?
base = [r["t"] for r in rows if r["event"] == "GRUNDSTELLUNG"]
n = 0
expl = 0
rest = []
for a, t in zip(go, go[1:]):
    due = max(t["start"], t["inn"], a["end"] + dt.timedelta(seconds=2))
    d = (t["go"] - due).total_seconds()
    if d > 0:
        n += 1
        b = [x for x in base if a["end"] < x <= t["go"]]
        if b and (t["go"] - b[-1]).total_seconds() in (0, 1, 2):
            expl += 1
        else:
            rest.append((t["id"], d, t["q"], t["go"], b[-1:] ))
print("trips that start later than planned start / end of trip before:", n, "| base position reached 0-2 s before:", expl)
for r in rest:
    print("   other reason:", r)

# 2. rule 3.3: among orders that are due, the earliest planned start goes first
viol = []
for k, t in enumerate(go):
    for u in go[k + 1:k + 12]:
        if u["inn"] < t["go"] and u["start"] < t["start"] and u["start"] <= t["go"]:
            viol.append((t["id"], t["start"], t["go"], u["id"], u["start"], u["go"], u["q"], u["z"], t["q"], t["z"]))
print("\na later planned start went first although an earlier one was due:", len(viol))
for v in viol[:30]:
    print("   ", v)

# 3. base position after half a minute
b = []
for r, p in ((rows[i], rows[:i]) for i in range(1, len(rows)) if rows[i]["event"] == "GRUNDSTELLUNG"):
    f = [x for x in p[-12:] if x["event"] in ("FERTIG", "BETRIEBSART")]
    if f:
        b.append((r["t"] - f[-1]["t"]).total_seconds())
print("\nbase position after end of last trip (s):", collections.Counter(b).most_common(8))

# 4. times per trip, by day
print("\nday        trips  start->up  up->down  start->end   (median seconds)")
for d in sorted({t["go"].date() for t in go}):
    s = [t for t in go if t["go"].date() == d and t["end"]]
    print(d, "%5d" % len(s), *["%9.0f" % st.median([(t[y] - t[x]).total_seconds() for t in s]) for x, y in (("go", "up"), ("up", "down"), ("go", "end"))])
for name, c in (("old PC", lambda t: t["go"] < SWAP), ("new PC", lambda t: t["go"] >= SWAP)):
    s = [t for t in go if c(t) and t["end"] and t["id"] != 47954]
    print(name, len(s), "start->end: median", st.median([(t["end"] - t["go"]).total_seconds() for t in s]), "max", max((t["end"] - t["go"]).total_seconds() for t in s))

# 5. the clock: planned start minus arrival, for the ST01 orders (sent at a fixed time ahead)
print("\nST01 pick-up orders: planned start minus arrival")
for name, c in (("old PC", lambda t: t["inn"] < SWAP), ("new PC", lambda t: t["inn"] >= SWAP)):
    s = [(t["start"] - t["inn"]).total_seconds() for t in T if t["q"] == "ST01" and c(t) and t["start"].date() == t["inn"].date()]
    print("   ", name, sorted(collections.Counter(s).items()))
print("\nby order kind, one by one after the swap:")
for t in T:
    if t["inn"] >= SWAP and t["q"] == "ST01":
        print("   ", t["id"], t["inn"], "start", t["start"], hms(t["start"] - t["inn"]))

# 6. a second way: the seconds of the arrival time. Planned starts are on :00 or :30.
def phase(ts):
    return (ts.second + 60 * ts.minute) % 30
print("\narrival second within the half minute, ST01 pick-up orders:")
for name, c in (("old PC", lambda t: t["inn"] < SWAP), ("new PC", lambda t: t["inn"] >= SWAP)):
    print("   ", name, sorted(collections.Counter(phase(t["inn"]) for t in T if t["q"] == "ST01" and c(t)).items()))
