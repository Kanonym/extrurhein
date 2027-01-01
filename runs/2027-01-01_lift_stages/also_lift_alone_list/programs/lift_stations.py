#!/usr/bin/env python3
"""Station signals (PLATZ_BELEGT / PLATZ_FREI) against the orders, and the reason for every late start.
    python3 lift_stations.py | tee lift_stations.txt
"""
import collections
import datetime as dt
import statistics as st

from lift_read import ORDER_KINDS, load, orders

ev, _ = load()
o = orders(ev)
one = lambda d, k: d[k][0] if d[k] else None
S = lambda a, b: int((b - a).total_seconds())
STOP = dt.datetime(2026, 11, 23, 15, 50, 25)


def q(v):
    v = sorted(v)
    n = len(v)
    return f"n={n:4d} min={v[0]:5d} median={st.median(v):7.1f} p90={v[int(.9*(n-1))]:5d} max={v[-1]:6d}"


# --- link every station signal to one order -------------------------------------------------
used = set()
link = {}
for i, d in o.items():
    a, f, up, dn, fe = (one(d, k) for k in ORDER_KINDS)
    r = {"belegt": None, "frei_pick": None, "frei_station": None}
    if a["q"].startswith("ST"):
        # the tray was put down here by the lift before; the station reports it again when it is done with it
        before = (f or ev[-1])["seq"]
        c = [e for e in ev if e["kind"] == "PLATZ_BELEGT" and e["lhm"] == a["lhm"] and e["info"] == a["q"] and e["seq"] < before + 1]
        prev = [x for x in o.values() if one(x, "LHM_AB") and one(x, "LHM_AB")["lhm"] == a["lhm"] and one(x, "LHM_AB")["seq"] < before]
        last_dn = max((one(x, "LHM_AB")["seq"] for x in prev), default=-1)
        c = [e for e in c if e["seq"] > last_dn]
        r["belegt"] = c
        if up:
            r["frei_pick"] = [e for e in ev[up["seq"]:up["seq"] + 6] if e["kind"] == "PLATZ_FREI" and e["lhm"] == a["lhm"] and e["info"] == a["q"]]
    if a["z"].startswith("ST") and dn:
        nxt = [one(x, "LHM_AUF")["seq"] for x in o.values() if one(x, "LHM_AUF") and one(x, "LHM_AUF")["lhm"] == a["lhm"] and one(x, "LHM_AUF")["seq"] > dn["seq"]]
        end = min(nxt, default=len(ev))
        r["frei_station"] = [e for e in ev[dn["seq"]:end] if e["kind"] == "PLATZ_FREI" and e["lhm"] == a["lhm"] and e["info"] == a["z"]]
    link[i] = r
    for k in r:
        for e in (r[k] or []):
            if e["seq"] in used:
                print("   signal used twice:", e["raw"], i)
            used.add(e["seq"])

print("== 1. station signals without an order, and orders without a signal")
for e in ev:
    if e["kind"] in ("PLATZ_BELEGT", "PLATZ_FREI") and e["seq"] not in used:
        print("   signal without order:", e["file"], e["line"], e["raw"])
for i, d in o.items():
    a, f, up, dn, fe = (one(d, k) for k in ORDER_KINDS)
    r = link[i]
    if a["q"].startswith("ST") and len(r["belegt"]) != 1:
        print("   PLATZ_BELEGT count", len(r["belegt"]), "for", i, a["raw"], "start", f and f["time"])
    if a["q"].startswith("ST") and up and len(r["frei_pick"]) != 1:
        print("   PLATZ_FREI after pick-up count", len(r["frei_pick"]), "for", i, a["raw"])
    if a["z"].startswith("ST") and dn and len(r["frei_station"]) != 1:
        print("   PLATZ_FREI after put-down count", len(r["frei_station"]), "for", i, a["raw"])

print("\n== 2. how long a tray stands at a station place, seconds on the lift's own clock")
for name, fn in (
    ("ready at station -> picked up (PLATZ_BELEGT -> LHM_AUF)", lambda i, d: (d_bel(i), one(d, "LHM_AUF"))),
    ("put down -> taken by the station (LHM_AB -> PLATZ_FREI)", lambda i, d: (one(d, "LHM_AB"), d_fre(i))),
    ("ready at station -> planned start", lambda i, d: (d_bel(i), {"time": one(d, "AUFTRAG_EIN")["start"]})),
):
    def d_bel(i):
        return link[i]["belegt"][0] if link[i]["belegt"] else None

    def d_fre(i):
        return link[i]["frei_station"][0] if link[i]["frei_station"] else None
    g = collections.defaultdict(list)
    for i, d in o.items():
        x, y = fn(i, d)
        if x and y:
            a = one(d, "AUFTRAG_EIN")
            s = a["q"] if a["q"].startswith("ST") else a["z"]
            g[(s, "before" if a["time"] <= STOP else "after ")].append((S(x["time"], y["time"]), i))
    print("  ", name)
    for k in sorted(g):
        v = [x[0] for x in g[k]]
        print("      ", k, q(v), " longest:", sorted(g[k], reverse=True)[:4])

print("\n== 3. why a trip started later than its planned start")
# state of the lift and the places, walked through event by event
reason = collections.Counter()
detail = []
trips = [(one(d, "FAHRT_START"), one(d, "FERTIG"), i) for i, d in o.items() if one(d, "FAHRT_START")]
trips.sort(key=lambda x: x[0]["seq"])
free_from = {}
prev_end = None
for f, fe, i in trips:
    a = one(o[i], "AUFTRAG_EIN")
    w = S(a["start"], f["time"])
    r = []
    if w > 0:
        if prev_end and prev_end > a["start"]:
            r.append("lift busy")
        b = link[i]["belegt"][0]["time"] if link[i]["belegt"] else None
        if b and b > a["start"]:
            r.append("tray not ready at station")
        if a["z"].startswith("ST"):
            fr = [e for e in ev if e["kind"] == "PLATZ_FREI" and e["info"] == a["z"] and e["seq"] < f["seq"]]
            if fr and fr[-1]["time"] > a["start"]:
                r.append("target place not free")
        if a["time"] > a["start"]:
            r.append("order came after its start time")
        reason[tuple(r)] += 1
        detail.append((w, i, r, a["start"], f["time"]))
    prev_end = fe["time"] if fe else None
for k, n in reason.most_common():
    print("  ", n, k)
print("   longest waits:")
for x in sorted(detail, reverse=True)[:25]:
    print("     ", x[0], x[1], x[2], "planned", x[3], "started", x[4])

print("\n== 4. rule 3.3: was the due order with the earliest start time always taken first?")
viol = 0
for f, fe, i in trips:
    a = one(o[i], "AUFTRAG_EIN")
    for j, d in o.items():
        if j == i:
            continue
        aj, fj = one(d, "AUFTRAG_EIN"), one(d, "FAHRT_START")
        if aj["seq"] < f["seq"] and aj["start"] < a["start"] and aj["start"] <= f["time"] and (fj is None or fj["seq"] > f["seq"]):
            viol += 1
            print("   ", i, "started", f["time"], "planned", a["start"], "| but", j, "planned", aj["start"], "was waiting; it started", fj and fj["time"])
print("   cases:", viol)

print("\n== 5. rule 3.2: target free and source occupied at the start of each trip")
occ = {}
n = 0
for e in ev:
    if e["kind"] == "PLATZ_BELEGT":
        occ[e["info"]] = e["lhm"]
    elif e["kind"] == "PLATZ_FREI":
        occ[e["info"]] = None
    elif e["kind"] == "LHM_AB" and e["info"].startswith("ST"):
        occ[e["info"]] = e["lhm"]
    elif e["kind"] == "FAHRT_START":
        a = one(o[e["id"]], "AUFTRAG_EIN")
        if a["q"].startswith("ST") and occ.get(a["q"]) != a["lhm"]:
            n += 1
            print("   source does not show the tray:", e["id"], e["time"], a["q"], "holds", occ.get(a["q"]), "order says", a["lhm"])
        if a["z"].startswith("ST") and occ.get(a["z"]):
            n += 1
            print("   target occupied:", e["id"], e["time"], a["z"], "holds", occ.get(a["z"]))
print("   cases:", n)

print("\n== 6. GRUNDSTELLUNG: seconds after the last FERTIG")
c = collections.Counter()
last = None
for e in ev:
    if e["kind"] == "FERTIG":
        last = e["time"]
    if e["kind"] == "GRUNDSTELLUNG":
        c[S(last, e["time"]) if last else None] += 1
print("  ", c.most_common(8))
