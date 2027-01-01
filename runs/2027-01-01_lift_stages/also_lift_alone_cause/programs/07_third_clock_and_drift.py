#!/usr/bin/env python3
"""Step 7:
A. How far must the lift clock be moved so that nobody works during the breaks any more? An estimate of the clock
   error that uses neither the order computer nor the START times.
B. Trays brought by the lift and left standing over a break: when was the tray taken off after the break?
C. Was the lift clock kept in step before the stop? Drift with standard error, catch-up orders left out.
D. The size of the step, as exact as the log allows."""
import collections, math, statistics as st
from liftlog import *
E = read_events(); O = read_orders(E)
ORD = [o for o in O.values() if "t_in" in o]
tod = lambda t: t.hour*3600 + t.minute*60 + t.second
H = lambda h, m: h*3600 + m*60
BREAKS = {"ST01": [(H(11,0), H(11,30)), (H(18,0), H(18,30))], "ST02": [(H(11,30), H(12,0)), (H(18,30), H(19,0))], "ST03": [(H(12,0), H(12,30)), (H(19,0), H(19,30))]}
pick = {(o["q"], o["t_up"]) for o in ORD if "t_up" in o and is_station(o["q"])}
human = [e for e in E if e["ev"] == "PLATZ_BELEGT" or (e["ev"] == "PLATZ_FREI" and not any((e["info"], e["t"]-dt.timedelta(seconds=k)) in pick for k in range(0, 4)))]
bef = [e for e in human if phase(e["t"]) == "before"]; aft = [e for e in human if phase(e["t"]) == "after"]
inside = lambda L, x: sum(a < tod(e["t"])+x < b for e in L for a, b in BREAKS[e["info"]])

print("A. People at a station during its own break, if x seconds are added to the lift clock")
z = [x for x in range(-900, 901) if inside(aft, x) == 0]
runs = [];
for x in z:
    if runs and x == runs[-1][1]+1: runs[-1][1] = x
    else: runs.append([x, x])
print("   since the stop: x with nobody at work in a break: ", ["%s to %s" % (mmss(a), mmss(b)) for a, b in runs])
for x in (0, 60, 120, 180, 240, 250, 300): print("      x = %s -> %d events inside a break" % (mmss(x), inside(aft, x)))
zb = [x for x in range(-900, 901) if inside(bef, x) == 0]
print("   week before, same test: x from %s to %s" % (mmss(min(zb)), mmss(max(zb))))
nb = sum(1 for s in BREAKS for a, b in BREAKS[s] for d in sorted({e["t"].date() for e in E}) if (d < SERVICE_ON.date()) or (d == SERVICE_ON.date() and b < tod(SERVICE_ON)))
print("   station breaks observed before the stop:", nb, "| since the stop: 6 (3 on Monday evening, 3 today)")
hit = sum(any(e["info"] == s and e["t"].date() == d and a < tod(e["t"]) < b for e in aft) for s in BREAKS for a, b in BREAKS[s] for d in {e["t"].date() for e in aft})
print("   breaks with someone at work inside, lift clock: before 0 of %d, since the stop %d of 6" % (nb, hit))
p = math.comb(6, hit)*math.comb(nb, 0)/math.comb(nb+6, hit)
print("   chance of that if nothing had changed (Fisher, one-sided): %.5f = 1 in %d" % (p, round(1/p)))

print("\nB. Trays the lift brought and nobody took off until after the break")
off = []
for o in ORD:
    if "t_down" in o and is_station(o["z"]):
        f = [e["t"] for e in E if e["ev"] == "PLATZ_FREI" and e["info"] == o["z"] and e["lhm"] == o["lhm"] and e["t"] >= o["t_down"]]
        off.append((o, f[0], (f[0]-o["t_down"]).total_seconds()))
norm = [s for o, f, s in off if s < 600]
print("   normal case: taken off after median %d s, longest %d s (n=%d)" % (st.median(norm), max(norm), len(norm)))
for o, f, s in off:
    if s >= 600:
        x = 250 if phase(o["t_down"]) == "after" else 0
        end = [b for a, b in BREAKS[o["z"]] if a-600 < tod(o["t_down"]) < b]
        txt = "break ends %02d:%02d, taken off %s after the end" % (end[0]//3600, end[0]%3600//60, mmss(tod(f)-end[0])) if end else "not a break: night, or program restart"
        print("   %s %s tray %s brought %s, taken off %s (%s later). %s%s" % (o["t_down"].date(), o["z"], o["lhm"], o["t_down"].time(), f.time(), mmss(s), txt,
              " | with 4:10 added: brought %s, taken off %s = %s after the end" % ((o["t_down"]+dt.timedelta(seconds=x)).time(), (f+dt.timedelta(seconds=x)).time(), mmss(tod(f)+x-end[0])) if x and end else ""))

print("\nC. Drift of the lift clock against the order computer, from the planned ST01 orders")
PLAN = {"fetch": 870, "bring": 1020}
pts = {"before": [], "after": []}; left = []
for o in ORD:
    if "ST01" not in (o["q"], o["z"]) or o["start"].date() != o["t_in"].date(): continue
    v = (o["start"]-o["t_in"]).total_seconds() - PLAN["fetch" if o["q"] == "ST01" else "bring"]
    if v < -60 or 60 < v < 200 : left.append((o["id"], str(o["t_in"]), v)); continue
    pts[phase(o["t_in"])].append((o["t_in"], v))
print("   left out, sent in a hurry at a start-up (shorter lead than planned):", left)
for ph in ("before", "after"):
    P = pts[ph]; t0 = P[0][0]; X = [(t-t0).total_seconds()/86400 for t, v in P]; Y = [v for t, v in P]
    mx, my = st.mean(X), st.mean(Y); sxx = sum((x-mx)**2 for x in X); b = sum((x-mx)*(y-my) for x, y in zip(X, Y))/sxx
    res = [y-my-b*(x-mx) for x, y in zip(X, Y)]; se = math.sqrt(sum(r*r for r in res)/(len(X)-2)/sxx)
    print("   %-6s n=%d over %.1f days: offset min %d, median %.0f, max %d s | drift %+.2f s per day, 95%% range %+.2f to %+.2f" % (ph, len(P), X[-1], min(Y), st.median(Y), max(Y), b, b-1.96*se, b+1.96*se))

print("\nD. Size of the step. An order needs 0 s or a little more to arrive, so the largest value is the clock difference")
mb = max(v for t, v in pts["before"]); ma = max(v for t, v in pts["after"])
print("   before: %d s | since the stop: %d s = %s | step %s" % (mb, ma, mmss(ma), mmss(ma-mb)))
print("   last order before the stop: %s | first order after it: %s (lift clock)" % (max(o["t_in"] for o in ORD if o["t_in"] < PROG_END), min(o["t_in"] for o in ORD if o["t_in"] > PROG_END)))
print("   program stopped for %s by the lift clock" % mmss((PROG_START-PROG_END).total_seconds()))
