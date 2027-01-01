#!/usr/bin/env python3
"""Step 2: do the two clocks agree? The lift writes the arrival of an order with ITS clock, the order computer writes
the start time with ITS OWN clock. So 'START minus arrival' (the lead) shows every change between the two clocks.
Also: the order computer sends the planned orders for ST01 on a fixed beat (every full and half minute).
The position of that beat in the lift's log is a second, independent measure."""
import collections, statistics as st
from liftlog import *

E = read_events(); O = read_orders(E)
orders = [o for o in O.values() if "t_in" in o]
print("orders accepted (AUFTRAG_EIN):", len(orders), "| without AUFTRAG_EIN line in the files:",
      [o["id"] for o in O.values() if "t_in" not in o])

def kind(o):
    s = o["q"] if is_station(o["q"]) else o["z"]
    d = "fetch from" if is_station(o["q"]) else "bring to"
    return d + " " + s

def lead(o): return (o["start"] - o["t_in"]).total_seconds()

print("\nA. Lead = START minus arrival, per kind of order, before and after the service stop (min:s)")
print("%-18s %-7s %5s %8s %8s %8s" % ("kind", "phase", "n", "min", "median", "max"))
G = collections.defaultdict(list)
for o in orders:
    G[(kind(o), phase(o["t_in"]))].append(lead(o))
overnight = [o for o in orders if o["start"].date() != o["t_in"].date()]
for k in sorted(G):
    v = [x for x in G[k] if x < 3600]           # without the last orders of a day, which carry a start on the next morning
    print("%-18s %-7s %5d %8s %8s %8s" % (k[0], k[1], len(v), mmss(min(v)), mmss(st.median(v)), mmss(max(v))))
print("left out above: %d orders with a start on the next working day" % len(overnight))
for o in overnight:
    print("    %s  %s  %s -> %s  START %s" % (o["t_in"], o["id"], o["q"], o["z"], o["start"]))

print("\nB. Shift of the lead, after minus before")
for k in sorted({k[0] for k in G}):
    b = [x for x in G[(k, "before")] if x < 3600]; a = [x for x in G[(k, "after")] if x < 3600]
    print("%-18s by minimum %s | by median %s | by maximum %s" % (k, mmss(min(a)-min(b)), mmss(st.median(a)-st.median(b)), mmss(max(a)-max(b))))

print("\nC. The sending beat: second of arrival, modulo 30 s, of the planned ST01 orders")
for ph in ("before", "after"):
    c = collections.Counter((o["t_in"].second % 30) for o in orders if kind(o).endswith("ST01") and phase(o["t_in"]) == ph)
    print("   ", ph, dict(sorted(c.items())), "n =", sum(c.values()))

print("\nD. Offset per half day, from the planned ST01 orders. START is on the beat and the plan is a fixed number of")
print("   half minutes ahead, so offset = lead minus the planned lead (14:30 fetch, 17:00 bring). 0 = clocks agree.")
PLAN = {"fetch from ST01": 870, "bring to ST01": 1020}
H = collections.defaultdict(list)
for o in orders:
    if kind(o) in PLAN and o not in overnight:
        H[(o["t_in"].date(), "am" if o["t_in"].hour < 14 else "pm", phase(o["t_in"]))].append(lead(o) - PLAN[kind(o)])
for k in sorted(H, key=lambda k: (k[0], k[1], k[2] == "after")):
    v = H[k]; print("   ", k[0], k[1], "%-6s" % k[2], "n=%3d  min %4d s  median %6.1f s  max %4d s" % (len(v), min(v), st.median(v), max(v)))
allb = [x for k, v in H.items() if k[2] == "before" for x in v]; alla = [x for k, v in H.items() if k[2] == "after" for x in v]
print("    BEFORE: n=%d min %d median %.1f max %d | AFTER: n=%d min %d median %.1f max %d | step by median %.1f s, by min %d s, by max %d s" % (
    len(allb), min(allb), st.median(allb), max(allb), len(alla), min(alla), st.median(alla), max(alla),
    st.median(alla)-st.median(allb), min(alla)-min(allb), max(alla)-max(allb)))

print("\nE. Last orders before and first orders after the service stop")
bef = [o for o in orders if o["t_in"] < PROG_END][-4:]; aft = [o for o in orders if o["t_in"] > PROG_END][:6]
for o in bef + aft:
    print("    %s line %4d  %s  ID %s  %-5s -> %-5s START %s  lead %s" % (phase(o["t_in"]), o["in_line"], o["t_in"], o["id"], o["q"], o["z"], o["start"].time(), mmss(lead(o))))

print("\nF. Is it a step or a drift? Straight line through the offset, seconds per day")
def slope(pts):
    mx = st.mean(p[0] for p in pts); my = st.mean(p[1] for p in pts)
    return sum((x-mx)*(y-my) for x, y in pts) / sum((x-mx)**2 for x, y in pts)
t0 = orders[0]["t_in"]
for ph in ("before", "after"):
    pts = [((o["t_in"]-t0).total_seconds()/86400, lead(o)-PLAN[kind(o)]) for o in orders if kind(o) in PLAN and o not in overnight and phase(o["t_in"]) == ph]
    print("    %-6s n=%d  over %.1f days  slope %+.2f s per day" % (ph, len(pts), pts[-1][0]-pts[0][0], slope(pts)))

print("\nG. Did the restart this morning (07:10 to 07:13) change anything?")
for name, sel in (("after stop, before restart", lambda t: PROG_END < t < RESTART_END), ("after restart", lambda t: t > RESTART_END)):
    v = [lead(o)-PLAN[kind(o)] for o in orders if kind(o) in PLAN and o not in overnight and sel(o["t_in"])]
    print("    %-27s n=%2d  min %d  median %.1f  max %d s" % (name, len(v), min(v), st.median(v), max(v)))
