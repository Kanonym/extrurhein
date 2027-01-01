"""Does every trip start when the manual (3.2, 3.3) says it should, by the lift's own clock?
And how far ahead of the planned start does each order arrive?"""
import collections
import datetime as dt
import statistics as st
from lift_common import read_logs, parse_order, hms

rows, _ = read_logs()
by = collections.OrderedDict()
for r in rows:
    if r["id"] is not None:
        by.setdefault(r["id"], {})[r["event"]] = r

SWAP_END = dt.datetime(2026, 11, 23, 16, 48, 10)   # PROGRAMMSTART on the new PC

# who is on which transfer place, from the light barrier lines and the lift's own lines
# a trip may start when: START reached, source occupied, destination free, lift not on another trip
trips = []
for i, e in by.items():
    q, z, s = parse_order(e["AUFTRAG_EIN"]["info"])
    trips.append({"id": i, "q": q, "z": z, "start": s, "in": e["AUFTRAG_EIN"]["t"],
                  "go": e["FAHRT_START"]["t"] if "FAHRT_START" in e else None,
                  "up": e["LHM_AUF"]["t"] if "LHM_AUF" in e else None,
                  "down": e["LHM_AB"]["t"] if "LHM_AB" in e else None,
                  "end": e["FERTIG"]["t"] if "FERTIG" in e else None,
                  "lhm": e["AUFTRAG_EIN"]["lhm"]})

# state of each station over time
state_events = collections.defaultdict(list)      # station -> [(t, 'occ'/'free', tray, source)]
for r in rows:
    if r["event"] == "PLATZ_BELEGT":
        state_events[r["info"]].append((r["t"], "occ", r["lhm"], "PLATZ_BELEGT"))
    elif r["event"] == "PLATZ_FREI":
        state_events[r["info"]].append((r["t"], "free", r["lhm"], "PLATZ_FREI"))
    elif r["event"] == "LHM_AB" and r["info"].startswith("ST"):
        state_events[r["info"]].append((r["t"], "occ", r["lhm"], "LHM_AB"))


def since(station, want, before):
    """time since when the station has been in the wanted state, seen at 'before'."""
    last = None
    cur = "free"
    t0 = dt.datetime(2026, 11, 16, 0, 0)
    for t, s, tray, src in state_events[station]:
        if t > before:
            break
        if s != cur:
            cur, t0 = s, t
    return t0 if cur == want else None


done = sorted((t for t in trips if t["go"]), key=lambda t: t["go"])
prev_end = None
res = collections.Counter()
late = []
for n, t in enumerate(done):
    reasons = {"start": t["start"], "received": t["in"]}
    if n and done[n - 1]["end"]:
        reasons["lift busy"] = done[n - 1]["end"] + dt.timedelta(seconds=2)
    if t["q"].startswith("ST"):
        s = since(t["q"], "occ", t["go"])
        if s is None:
            print("source not occupied at start:", t)
        else:
            reasons["source occupied"] = s
    if t["z"].startswith("ST"):
        s = since(t["z"], "free", t["go"])
        if s is None:
            print("target not free at start:", t["id"], t["z"], t["go"])
        else:
            reasons["target free"] = s
    due = max(reasons.values())
    why = [k for k, v in reasons.items() if v == due]
    diff = (t["go"] - due).total_seconds()
    t["why"], t["diff"] = why, diff
    res[(why[0], diff)] += 1
    if diff != 0:
        late.append((diff, t["id"], t["go"], why, t["q"], t["z"]))
print("trips started:", len(done))
print("start minus the moment all conditions were met, in seconds, by last condition:")
for k, v in sorted(res.items(), key=lambda x: -x[1])[:40]:
    print("   ", k, v)
print("not at once:", len(late))
for l in late[:40]:
    print("   ", l)

early = [t for t in done if t["go"] < t["start"]]
print("started before the planned start:", len(early))

print("\nahead = planned start minus time of arrival at the lift")
for name, cond in (("before the swap", lambda t: t["in"] < SWAP_END), ("after the swap", lambda t: t["in"] >= SWAP_END)):
    for kind in ("ST01 first", "ST02 first", "ST03 first", "to ST01", "to ST02", "to ST03"):
        sel = []
        for t in trips:
            if not cond(t):
                continue
            if t["start"].date() != t["in"].date():
                continue
            k = (t["q"] + " first") if t["q"].startswith("ST") else ("to " + t["z"])
            if k == kind:
                sel.append((t["start"] - t["in"]).total_seconds())
        if sel:
            print("   %-16s %-11s n=%4d  min %s  median %s  max %s" % (name, kind, len(sel), hms(min(sel)), hms(st.median(sel)), hms(max(sel))))
