#!/usr/bin/env python3
"""Step 3: replay every trip against the rule in the manual (3.2 and 3.3).
A trip may start when: the order has arrived, the lift clock has reached START, the source is occupied, the target is
free, and the lift has finished the trip before. The program works out that moment from the log and compares it with
the real departure. If both agree for every trip, the rule explains every wait and no second cause is needed.
It also says which condition was the LAST to be met, i.e. what the lift was waiting for."""
import collections, statistics as st
from liftlog import *

E = read_events(); O = read_orders(E)

# 1. occupancy of the three stations over time, from the log alone
stat = collections.defaultdict(list)            # station -> [(t, occupied?, event, lhm)]
for e in E:
    if e["ev"] == "PLATZ_BELEGT": stat[e["info"]].append((e["t"], True, "put on by staff or machine", e["lhm"]))
    if e["ev"] == "PLATZ_FREI":   stat[e["info"]].append((e["t"], False, "taken off", e["lhm"]))
    if e["ev"] == "LHM_AB" and is_station(e["info"]): stat[e["info"]].append((e["t"], True, "brought by lift", e["lhm"]))

def since(station, want, t):
    """Since when has the station had the wanted state at time t? None = it does not have it, or not known."""
    s = None; state = None
    for (x, occ, ev, lhm) in stat[station]:
        if x > t: break
        if occ != state:
            state = occ; s = x
    return s if state == want else None

trips = [o for o in O.values() if "t_go" in o]
trips.sort(key=lambda o: (o["t_go"], int(o["id"])))
autos = [e["t"] for e in E if e["ev"] == "BETRIEBSART" and e["info"] == "Automatik"]

rows = []; prev_done = None; prev_day = None
for o in trips:
    cond = {"arrival of the order": o["t_in"], "START time on the lift clock": o["start"]}
    if is_station(o["q"]):
        x = since(o["q"], True, o["t_go"]);  cond["tray at the source"] = x
    if is_station(o["z"]):
        x = since(o["z"], False, o["t_go"]); cond["target free"] = x
    if prev_done and prev_day == o["t_go"].date():
        cond["lift busy with the trip before"] = prev_done + dt.timedelta(seconds=2)
    a = [x for x in autos if x <= o["t_go"] and x.date() == o["t_go"].date()]
    if a: cond["lift back in automatic"] = a[-1]
    unknown = [k for k, v in cond.items() if v is None]
    known = {k: v for k, v in cond.items() if v is not None}
    last = max(known, key=lambda k: known[k])
    rows.append(dict(o=o, expected=known[last], last=last, diff=(o["t_go"]-known[last]).total_seconds(), unknown=unknown, cond=known))
    prev_done = o.get("t_done", o["t_go"]); prev_day = o["t_go"].date()

if __name__ == "__main__":
    print("trips replayed:", len(rows), "| before:", sum(phase(r["o"]["t_go"]) == "before" for r in rows),
          "| after:", sum(phase(r["o"]["t_go"]) == "after" for r in rows))
    print("\nA. Real departure minus departure allowed by the rule, seconds")
    for ph in ("before", "after"):
        c = collections.Counter(int(r["diff"]) for r in rows if phase(r["o"]["t_go"]) == ph)
        print("   ", ph, dict(sorted(c.items())))
    print("\nB. Trips that do not fit within 2 s, all of them")
    odd = [r for r in rows if abs(r["diff"]) > 2]
    print("    count:", len(odd))
    for r in odd[:40]:
        o = r["o"]
        print("    %s line %d ID %s %s -> %s go %s expected %s (%+d s) last condition: %s | %s" % (
            o["go_file"], o["go_line"], o["id"], o["q"], o["z"], o["t_go"], r["expected"].time(), r["diff"], r["last"],
            {k: str(v.time()) for k, v in r["cond"].items()}))
    print("\nC. Conditions the log cannot show (station state not known):", [(r["o"]["id"], r["unknown"]) for r in rows if r["unknown"]])
    print("\nD. What the lift waited for last, before and after")
    for ph in ("before", "after"):
        c = collections.Counter(r["last"] for r in rows if phase(r["o"]["t_go"]) == ph); n = sum(c.values())
        print("   ", ph, "n =", n, {k: "%d (%.0f%%)" % (v, 100*v/n) for k, v in c.most_common()})
    print("\nE. Did the lift ever leave before START on its own clock?",
          sum(r["o"]["t_go"] < r["o"]["start"] for r in rows), "of", len(rows), "trips")
    print("\nF. Order of trips (3.3: earliest START first among the due ones). Departures that broke it:")
    bad = 0
    for r in rows:
        o = r["o"]; t = o["t_go"]
        for p in trips:
            if p["t_in"] <= t and p["start"] <= t and p["t_go"] > t and p["start"] < o["start"] and p["t_go"].date() == t.date():
                # was p possible at that moment?
                ok = (not is_station(p["q"]) or since(p["q"], True, t)) and (not is_station(p["z"]) or since(p["z"], False, t))
                if ok:
                    bad += 1; print("    ", t, "took", o["id"], "START", o["start"].time(), "although", p["id"], "START", p["start"].time(), "was due")
    print("    count:", bad)
