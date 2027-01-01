#!/usr/bin/env python3
"""Times on the lift: order received -> planned start -> real start -> finished, per station and per stretch.
    python3 lift_times.py | tee lift_times.txt
"""
import collections
import datetime as dt
import statistics as st

from lift_read import ORDER_KINDS, load, orders

ev, _ = load()
o = orders(ev)
one = lambda d, k: d[k][0] if d[k] else None
S = lambda a, b: int((b - a).total_seconds())
STOP = dt.datetime(2026, 11, 23, 15, 50, 25)      # PROGRAMMENDE Monday
START = dt.datetime(2026, 11, 23, 16, 48, 10)     # PROGRAMMSTART Monday
RE2 = dt.datetime(2026, 11, 24, 7, 12, 55)        # PROGRAMMSTART Tuesday


def part(x):
    return "1 before Mon 15:50" if x <= STOP else ("2 Mon 16:48 to Tue 07:10" if x < RE2 else "3 after Tue 07:12")


def q(v):
    v = sorted(v)
    n = len(v)
    return f"n={n:4d} min={v[0]:5d} p10={v[int(.1*(n-1))]:5d} median={st.median(v):7.1f} p90={v[int(.9*(n-1))]:5d} max={v[-1]:5d}"


# last PLATZ_BELEGT of the same tray at the same station before the order came in
bel = collections.defaultdict(list)
fre = collections.defaultdict(list)
for e in ev:
    if e["kind"] == "PLATZ_BELEGT":
        bel[(e["info"], e["lhm"])].append(e)
    if e["kind"] == "PLATZ_FREI":
        fre[(e["info"], e["lhm"])].append(e)

print("== A. planned start minus time of receipt (seconds), by direction and station")
g = collections.defaultdict(list)
for i, d in o.items():
    a = one(d, "AUFTRAG_EIN")
    stn = a["q"] if a["q"].startswith("ST") else a["z"]
    way = "from station" if a["q"].startswith("ST") else "to station"
    g[(stn, way, part(a["time"]))].append(S(a["time"], a["start"]))
for k in sorted(g):
    print("  ", k, q(g[k]))

print("\n== B. per day: planned start minus receipt, ST02 and ST03 from station (the 'pick it up now' orders)")
g = collections.defaultdict(list)
for i, d in o.items():
    a = one(d, "AUFTRAG_EIN")
    if a["q"] in ("ST02", "ST03"):
        g[(a["time"].date().isoformat(), part(a["time"]))].append(S(a["time"], a["start"]))
for k in sorted(g):
    print("  ", k, q(g[k]))

print("\n== C. histogram of the same, in 10 s steps")
for p in ("1 before Mon 15:50", "2 Mon 16:48 to Tue 07:10", "3 after Tue 07:12"):
    h = collections.Counter()
    for (day, pp), v in g.items():
        if pp == p:
            for x in v:
                h[x // 10 * 10] += 1
    print("  ", p, dict(sorted(h.items())))

print("\n== D. real start minus planned start (waiting because busy, blocked or fault)")
g = collections.defaultdict(list)
for i, d in o.items():
    a, f = one(d, "AUFTRAG_EIN"), one(d, "FAHRT_START")
    if f:
        g[part(f["time"])].append(S(a["start"], f["time"]))
for k in sorted(g):
    print("  ", k, q(g[k]), "on the second:", sum(1 for x in g[k] if x == 0))

print("\n== E. trip length: start to finished")
g = collections.defaultdict(list)
for i, d in o.items():
    f, e = one(d, "FAHRT_START"), one(d, "FERTIG")
    if f and e:
        g[part(f["time"])].append(S(f["time"], e["time"]))
for k in sorted(g):
    print("  ", k, q(g[k]))
