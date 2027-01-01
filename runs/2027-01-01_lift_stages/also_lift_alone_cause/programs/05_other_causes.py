#!/usr/bin/env python3
"""Step 5: look for anything else that changed at the service stop. Each block is an attempt to kill the clock
explanation or to find a second cause."""
import collections, importlib, statistics as st
from liftlog import *
rc = importlib.import_module("03_rule_check")
E, O, rows = rc.E, rc.O, rc.rows
ORD = [o for o in O.values() if "t_in" in o]

print("A. Mechanics: seconds from departure to pick-up and from pick-up to set-down")
for name, a, b in (("departure -> pick-up", "t_go", "t_up"), ("pick-up -> set-down", "t_up", "t_down")):
    for ph in ("before", "after"):
        v = [(o[b]-o[a]).total_seconds() for o in ORD if a in o and b in o and phase(o["t_go"]) == ph]
        vv = sorted(v)
        print("   %-22s %-6s n=%4d  min %3d  median %4.1f  p95 %3d  max %4d" % (name, ph, len(v), min(v), st.median(v), vv[int(.95*len(vv))], max(v)))
print("   trips above 120 s:", [(o["id"], str(o["t_go"]), (o["t_down"]-o["t_up"]).total_seconds()) for o in ORD if "t_down" in o and (o["t_down"]-o["t_go"]).total_seconds() > 120])

print("\nB. Faults and modes in all seven files (every line that is not a normal transport line)")
for e in E:
    if e["ev"] in ("STOERUNG", "QUITTIERT", "BETRIEBSART", "PROGRAMMENDE", "PROGRAMMSTART", "FAHRT_HAND"):
        print("    %s %-14s %s" % (e["t"], e["ev"], e["info"]))
print("   fault lines (STOERUNG) since the service stop:", sum(e["ev"] == "STOERUNG" and e["t"] > PROG_END for e in E),
      "| E-131 (no connection to the order computer) in all files:", sum("E-131" in e["info"] for e in E),
      "| E-109 (light barrier) in all files:", sum("E-109" in e["info"] for e in E))

print("\nC. Network and order computer: seconds from 'tray put on ST02 or ST03' to 'order arrives'")
put = collections.defaultdict(list)
for e in E:
    if e["ev"] == "PLATZ_BELEGT": put[(e["info"], e["lhm"])].append(e["t"])
lat = collections.defaultdict(list)
for o in ORD:
    if o["q"] in ("ST02", "ST03"):
        c = [t for t in put[(o["q"], o["lhm"])] if t <= o["t_in"]]
        if c and (o["t_in"]-c[-1]).total_seconds() < 120: lat[phase(o["t_in"])].append((o["t_in"]-c[-1]).total_seconds())
for ph in ("before", "after"): print("   %-6s n=%d min %d median %.1f max %d s" % (ph, len(lat[ph]), min(lat[ph]), st.median(lat[ph]), max(lat[ph])))

print("\nD. Blocked stations: how long a tray brought by the lift stayed on the station")
stay = []
for o in ORD:
    if "t_down" in o and is_station(o["z"]):
        f = [e["t"] for e in E if e["ev"] == "PLATZ_FREI" and e["info"] == o["z"] and e["lhm"] == o["lhm"] and e["t"] >= o["t_down"]]
        stay.append(((f[0]-o["t_down"]).total_seconds() if f else None, o))
for ph in ("before", "after"):
    v = [s for s, o in stay if s is not None and phase(o["t_down"]) == ph]
    print("   %-6s n=%d median %d s, longer than 2 min: %s" % (ph, len(v), st.median(v), [(o["id"], o["z"], "tray " + o["lhm"], str(o["t_down"]), mmss(s)) for s, o in stay if s is not None and s > 120 and phase(o["t_down"]) == ph]))
print("   never logged as taken off:", [(o["id"], o["z"], o["lhm"], str(o["t_down"])) for s, o in stay if s is None])
print("   trips for which 'target free' was the last condition:", sum(r["last"] == "target free" for r in rows), "of", len(rows))

print("\nE. Planning setting: the planned lead for ST01 and the size of the step")
print("   START times not on a full or half minute:", sum(o["start"].second not in (0, 30) for o in ORD), "of", len(ORD))
print("   step 250 s / 30 s =", 250/30, "-> not a whole number of half minutes, so not a changed lead in the order computer alone")

print("\nF. Seconds on the lift clock at a departure out of standstill (START was the last condition)")
for ph in ("before", "after"):
    c = collections.Counter(r["o"]["t_go"].second % 30 == 0 for r in rows if phase(r["o"]["t_go"]) == ph and r["last"].startswith("START"))
    print("   %-6s exactly on :00 or :30: %d, a few seconds later (drive home in progress): %d" % (ph, c[True], c[False]))

print("\nG. First and last lines made by people or machines at the stations, per day (not by the lift, not by the order computer)")
for d in sorted({e["t"].date() for e in E}):
    L = [e for e in E if e["t"].date() == d and (e["ev"] == "PLATZ_BELEGT" or e["ev"] == "PLATZ_FREI")]
    A = [e for e in E if e["t"].date() == d]
    print("   %s first %s %s %s | first line of the file %s %s | last station line %s | last line %s" % (d, L[0]["t"].time(), L[0]["ev"], L[0]["info"], A[0]["t"].time(), A[0]["ev"], L[-1]["t"].time(), A[-1]["t"].time()))

print("\nH. Shelf book-keeping: was the tray really in the slot the order named? (a wrong slot would show a changed set-up)")
where = {}; wrong = []; known = 0
for o in sorted([o for o in ORD if "t_up" in o], key=lambda o: o["t_up"]):
    if not is_station(o["q"]):
        if o["lhm"] in where:
            known += 1
            if where[o["lhm"]] != o["q"]: wrong.append((o["id"], o["lhm"], o["q"], where[o["lhm"]], str(o["t_up"])))
    if "t_down" in o: where[o["lhm"]] = o["z"]
    if "up_at" in o and o["up_at"] != o["q"]: wrong.append((o["id"], "picked up at", o["up_at"], "ordered", o["q"]))
    if "down_at" in o and o["down_at"] != o["z"]: wrong.append((o["id"], "set down at", o["down_at"], "ordered", o["z"]))
print("   checked", known, "| wrong:", wrong)

print("\nI. Orders per hour of automatic operation, before and after")
import importlib as _i
n_b = sum(phase(o["t_in"]) == "before" for o in ORD); n_a = sum(phase(o["t_in"]) == "after" for o in ORD)
print("   orders before %d, after %d, open at the end of the file: %s" % (n_b, n_a, [(o["id"], o["q"], o["z"], str(o["start"]), "under way" if "t_go" in o else "waiting") for o in ORD if "t_done" not in o]))
