#!/usr/bin/env python3
"""Step 6: WHICH of the two clocks moved? The log holds a third clock: people. They come to work, go on a break and
come back by the clock on the wall, not by the lift and not by the order computer. If the lift clock is the slow one,
the staff seem to come back from the break 'too early' in the lift's log since Monday evening, by about 4 minutes.

Station events made by people: PLATZ_BELEGT (tray put on) and PLATZ_FREI after a delivery (tray taken off).
PLATZ_FREI within 3 s after the lift picked a tray up is made by the lift and is left out."""
import collections, statistics as st
from liftlog import *
E = read_events(); O = read_orders(E)
pick = {(o["q"], o["t_up"]) for o in O.values() if "t_up" in o and is_station(o["q"])}
human = []
for e in E:
    if e["ev"] == "PLATZ_BELEGT": human.append(e)
    elif e["ev"] == "PLATZ_FREI" and not any((e["info"], e["t"]-dt.timedelta(seconds=k)) in pick for k in range(0, 4)): human.append(e)
tod = lambda t: t.hour*3600 + t.minute*60 + t.second
hms = lambda s: "%02d:%02d:%02d" % (s//3600, s % 3600//60, s % 60)
print("station events made by people:", len(human), "| before:", sum(phase(e["t"]) == "before" for e in human), "| after:", sum(phase(e["t"]) == "after" for e in human))
bef = [e for e in human if phase(e["t"]) == "before"]; aft = [e for e in human if phase(e["t"]) == "after"]
days_b = sorted({e["t"].date() for e in bef})

print("\nA. Times of day at which NO person touched the station on any day before the stop (gaps of 20 min and more)")
quiet = {}
for s in ("ST01", "ST02", "ST03"):
    x = sorted(tod(e["t"]) for e in bef if e["info"] == s)
    g = [(a, b) for a, b in zip(x, x[1:]) if b-a >= 20*60 and a > 6.5*3600]
    quiet[s] = g
    print("   ", s, [(hms(a), hms(b), mmss(b-a)) for a, b in g], "events:", len(x))

print("\nB. Every event of the days before, in the five minutes around the ends of these quiet times")
for s in quiet:
    for a, b in quiet[s]:
        near = sorted((hms(tod(e["t"])), str(e["t"].date()), e["ev"]) for e in bef if e["info"] == s and b <= tod(e["t"]) <= b+300)
        prev = sorted((hms(tod(e["t"])), str(e["t"].date()), e["ev"]) for e in bef if e["info"] == s and a-300 <= tod(e["t"]) <= a)
        print("   ", s, hms(a), "to", hms(b)); print("        last ones before:", prev[-4:]); print("        first ones after: ", near[:6])

print("\nC. Events since the stop that fall INTO a quiet time: as logged, and with 4:10 added")
# the quiet blocks as half hours on the wall clock, taken from A
import math
blocks = {s: [(math.ceil((a-1)/1800)*1800, math.floor((b+1)/1800)*1800) for a, b in quiet[s]] for s in quiet}
print("    half hours on the wall clock inside the quiet times:", {s: [(hms(a), hms(b)) for a, b in blocks[s]] for s in blocks})
for shift, name in ((0, "as logged by the lift"), (250, "with 4:10 added")):
    inn = [(str(e["t"]), e["info"], e["ev"], "tray "+e["lhm"]) for e in aft for a, b in blocks[e["info"]] if a < (tod(e["t"])+shift) < b]
    print("    %-22s inside: %d" % (name, len(inn)))
    for i in inn: print("        ", i)
print("    check, days before the stop, inside the same half hours:", sum(a < tod(e["t"]) < b for e in bef for a, b in blocks[e["info"]]), "of", len(bef))

print("\nD. Return from the break: first event at the station after the block, per day (minutes:seconds after the end of the block)")
for s in blocks:
    for a, b in blocks[s]:
        out = []
        for d in sorted({e["t"].date() for e in human}):
            L = [e for e in human if e["info"] == s and e["t"].date() == d and a+600 < tod(e["t"]) < b+3600]
            if L:
                e = L[0]; x = tod(e["t"])-b
                out.append("%s%s %s%s" % (d.strftime("%a %d"), "*" if phase(e["t"]) == "after" else "", mmss(x), (" (+4:10 = %s)" % mmss(x+250)) if phase(e["t"]) == "after" else ""))
        print("   ", s, hms(a), "-", hms(b), "|", "; ".join(out))
print("    * = after the service stop, lift clock")

print("\nE. Start of the early shift: first station event made by a person, per day")
for d in sorted({e["t"].date() for e in human}):
    L = [e for e in human if e["t"].date() == d]; e = L[0]
    print("    ", d, e["t"].time(), e["ev"], e["info"], "(+4:10 = %s)" % (e["t"]+dt.timedelta(seconds=250)).time() if phase(e["t"]) == "after" else "")
