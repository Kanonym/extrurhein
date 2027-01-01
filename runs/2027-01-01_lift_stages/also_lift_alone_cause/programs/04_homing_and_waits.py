#!/usr/bin/env python3
"""Step 4:
A. Are the small delays of up to 17 s explained by the drive to home position (manual 3.4)?
B. How long does a tray stand on a station before the lift leaves to fetch it, before and after?
C. Standstills: the lift is idle, in automatic, and a tray with an accepted order is standing on a station.
D. What would the waits be with the lift clock 4:10 further on? Test of the explanation, not a promise."""
import collections, importlib, statistics as st
from liftlog import *
rc = importlib.import_module("03_rule_check")
E, O, rows = rc.E, rc.O, rc.rows
SHIFT = 250

def q(v, p):
    v = sorted(v); k = (len(v)-1)*p; i = int(k); j = min(i+1, len(v)-1)
    return v[i] + (v[j]-v[i])*(k-i)

print("A. Departures 1 to 17 s late: seconds between the last GRUNDSTELLUNG line and the START time")
home = [e["t"] for e in E if e["ev"] == "GRUNDSTELLUNG"]
late = [r for r in rows if r["diff"] >= 1]
gap = []
for r in late:
    s = r["expected"]; h = max(x for x in home if x <= r["o"]["t_go"])
    gap.append(((s-h).total_seconds(), r["diff"], (r["o"]["t_go"]-h).total_seconds()))
print("   late departures:", len(late), "| START fell 0 to 20 s after a GRUNDSTELLUNG line:", sum(0 <= g[0] <= 20 for g in gap))
print("   drive to home position ended (departure minus GRUNDSTELLUNG line), s: min %d max %d" % (min(g[2] for g in gap), max(g[2] for g in gap)))
print("   not explained that way:", [(r["o"]["id"], g) for r, g in zip(late, gap) if not 0 <= g[0] <= 20])

print("\nB. Tray on the station until the lift leaves to fetch it (PLATZ_BELEGT -> FAHRT_START), min:s")
put = collections.defaultdict(list)
for e in E:
    if e["ev"] == "PLATZ_BELEGT": put[(e["info"], e["lhm"])].append(e["t"])
W = collections.defaultdict(list); nofind = []
for o in O.values():
    if "t_go" not in o or not is_station(o["q"]): continue
    c = [t for t in put[(o["q"], o["lhm"])] if t <= o["t_go"]]
    if not c or (o["t_go"]-c[-1]).total_seconds() > 6*3600 or c[-1].date() != o["t_go"].date():
        nofind.append((o["id"], o["q"], str(o["t_go"]), [str(x) for x in c[-1:]])); continue
    o["t_put"] = c[-1]
    # only trays put on and fetched on the same side of the service stop
    if phase(o["t_put"]) != phase(o["t_go"]): nofind.append((o["id"], o["q"], str(o["t_go"]), ["tray put on before the stop, fetched after it: " + str(c[-1])])); continue
    W[(o["q"], phase(o["t_go"]))].append((o["t_go"]-o["t_put"]).total_seconds())
print("   %-5s %-7s %4s %6s %6s %6s %6s" % ("", "", "n", "min", "median", "p90", "max"))
for s in ("ST01", "ST02", "ST03", "all"):
    for ph in ("before", "after"):
        v = W[(s, ph)] if s != "all" else [x for k in W for x in W[k] if k[1] == ph]
        print("   %-5s %-7s %4d %6s %6s %6s %6s" % (s, ph, len(v), mmss(min(v)), mmss(st.median(v)), mmss(q(v, .9)), mmss(max(v))))
print("   not counted:", nofind)
over = lambda ph, s: sum(x > s for k in W for x in W[k] if k[1] == ph)
for lim in (120, 180, 240):
    nb = sum(len(W[k]) for k in W if k[1] == "before"); na = sum(len(W[k]) for k in W if k[1] == "after")
    print("   waited longer than %d min: before %d of %d, after %d of %d" % (lim//60, over("before", lim), nb, over("after", lim), na))

print("\nC. Standstills: lift idle although a tray with an accepted order stands on a station")
busy = sorted((o["t_go"], o["t_done"]) for o in O.values() if "t_done" in o)
iv = []
for o in O.values():
    if "t_put" not in o or phase(o["t_put"]) != phase(o["t_go"]): continue
    a = max(o["t_put"], o["t_in"]); b = o["t_go"]
    for x, y in busy:                       # cut out the time in which the lift was on another trip
        if y <= a: continue
        if x >= b: break
        if x > a: iv.append((a, min(x, b), o["id"]))
        a = max(a, y)
        if a >= b: break
    if a < b: iv.append((a, b, o["id"]))
iv.sort(); M = []
for a, b, i in iv:
    if M and a <= M[-1][1]: M[-1] = (M[-1][0], max(M[-1][1], b), M[-1][2] + [i])
    else: M.append((a, b, [i]))
M = [m for m in M if (m[1]-m[0]).total_seconds() >= 5]
def hours(ph):
    """observed time of the lift in automatic, first to last line of each day, without the service stop and the restart"""
    tot = 0
    days = sorted({e["t"].date() for e in E})
    for d in days:
        L = [e["t"] for e in E if e["t"].date() == d]; a, b = L[0], L[-1]
        if d == SERVICE_ON.date():
            tot += (SERVICE_ON - a).total_seconds() if ph == "before" else (b - AUTO_ON).total_seconds()
        elif (d < SERVICE_ON.date()) == (ph == "before"):
            tot += (b-a).total_seconds() - ((RESTART_START-RESTART_END).total_seconds() if d == RESTART_END.date() else 0)
    return tot/3600
for ph in ("before", "after"):
    d = [(m[1]-m[0]).total_seconds() for m in M if phase(m[0]) == ph]; h = hours(ph)
    print("   %-6s standstills %4d  median %s  p90 %s  longest %s  sum %.1f h in %.1f h observed = %.1f min per hour | 3 min and longer: %d" % (
        ph, len(d), mmss(st.median(d)), mmss(q(d, .9)), mmss(max(d)), sum(d)/3600, h, sum(d)/60/h, sum(x >= 180 for x in d)))
aft = [m for m in M if phase(m[0]) == "after"]
print("   after the stop, Monday evening %d, today %d; the last three:" % (sum(m[0].day == 23 for m in aft), sum(m[0].day == 24 for m in aft)))
for m in aft[-3:]: print("      %s to %s  %s  order %s" % (m[0], m[1].time(), mmss((m[1]-m[0]).total_seconds()), m[2]))
print("   a typical one, line by line: see LiftControl_20261124.log lines 605 to 608")

print("\nD. Test: waits after the stop if the lift clock were 4:10 further on (START reached 250 s earlier)")
for s in ("ST01", "ST02", "ST03"):
    v = []
    for o in O.values():
        if o.get("q") == s and "t_put" in o and phase(o["t_go"]) == "after" and phase(o["t_put"]) == "after":
            v.append((max(o["start"] - dt.timedelta(seconds=SHIFT), o["t_put"], o["t_in"]) - o["t_put"]).total_seconds())
    b = W[(s, "before")]; a = W[(s, "after")]
    print("   %s  week before: median %s | now: median %s | now, recalculated with the clock right: median %s, max %s" % (
        s, mmss(st.median(b)), mmss(st.median(a)), mmss(st.median(v)), mmss(max(v))))
