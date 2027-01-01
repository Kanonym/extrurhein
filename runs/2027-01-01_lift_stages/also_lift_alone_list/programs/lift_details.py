#!/usr/bin/env python3
"""Details for single statements in the report.  python3 lift_details.py | tee lift_details.txt"""
import collections
import datetime as dt
import statistics as st

from lift_read import ORDER_KINDS, load, orders

ev, _ = load()
o = orders(ev)
S = lambda a, b: int((b - a).total_seconds())
STOP = dt.datetime(2026, 11, 23, 15, 50, 25)

print("== 1. ST02/ST03: tray ready -> order received (how fast does the order computer answer?)")
v = collections.defaultdict(list)
for i, d in o.items():
    a = d["AUFTRAG_EIN"][0]
    if a["q"] in ("ST02", "ST03"):
        b = [e for e in ev[:a["seq"]] if e["kind"] == "PLATZ_BELEGT" and e["info"] == a["q"] and e["lhm"] == a["lhm"]]
        v["before" if a["time"] <= STOP else "after"].append((S(b[-1]["time"], a["time"]) if b else None, i))
for k, x in v.items():
    c = collections.Counter(y[0] if y[0] is not None and y[0] < 60 else ("longer", y) for y in x)
    print("  ", k, dict(c))

print("\n== 2. late starts and a return to the base position in between")
tr = sorted(((d["FAHRT_START"][0], d["FERTIG"][0] if d["FERTIG"] else None, i) for i, d in o.items() if d["FAHRT_START"]), key=lambda x: x[0]["seq"])
c = collections.Counter()
for (f0, e0, i0), (f, e, i) in zip(tr, tr[1:]):
    w = S(o[i]["AUFTRAG_EIN"][0]["start"], f["time"])
    if w <= 0:
        c["on the second"] += 1
        continue
    between = [x for x in ev[e0["seq"]:f["seq"]] if x["kind"] == "GRUNDSTELLUNG"]
    gap = S(e0["time"], f["time"])
    fault = dt.datetime(2026, 11, 18, 10, 12, 7) <= o[i]["AUFTRAG_EIN"][0]["start"] <= dt.datetime(2026, 11, 18, 10, 35, 23) or i == "47956"
    if fault:
        c["fault"] += 1; print("   fault:", i, w, gap)
    elif gap == 2:
        c["right after the trip before (2 s pause)"] += 1
    elif between:
        c["lift was on its way to the base position"] += 1
    else:
        c["other"] += 1; print("   other:", i, w, gap, f["time"])
print("  ", dict(c), "+ first trip of all:", tr[0][2], S(o[tr[0][2]]["AUFTRAG_EIN"][0]["start"], tr[0][0]["time"]))

print("\n== 3. numbers around the stop:", sorted(int(i) for i in o if 49350 <= int(i) <= 49362))
print("\n== 4. hand trips: which trays stood on the places the lift was sent to?")
pos = {}
for e in ev:
    if e["kind"] == "LHM_AB":
        pos[e["lhm"]] = e["info"]
    if e["kind"] == "LHM_AUF":
        pos[e["lhm"]] = "fork"
    if e["kind"] == "FAHRT_HAND":
        print("  ", e["time"], e["info"], "holds", [k for k, p in pos.items() if p == e["info"].split()[-1]])
print("\n== 5. planned start minus receipt by kind of order, before and after the stop, without the first 6 after the stop and without overnight orders")
g = collections.defaultdict(list)
first6 = {"49356", "49357", "49360", "49363", "49366", "49367"}
for i, d in o.items():
    a = d["AUFTRAG_EIN"][0]
    x = S(a["time"], a["start"])
    if a["start"].date() != a["time"].date() or i in first6:
        continue
    k = a["q"] + " -> shelf" if a["q"].startswith("ST") else "shelf -> " + a["z"]
    g[(k, "before" if a["time"] <= STOP else "after")].append(x)
for k in sorted({x[0] for x in g}):
    b, a = g[(k, "before")], g[(k, "after")]
    print("  ", k, "| before n", len(b), "mean", round(st.mean(b), 1), "median", st.median(b), "min", min(b), "max", max(b), "| after n", len(a), "mean", round(st.mean(a), 1), "median", st.median(a), "min", min(a), "max", max(a), "| difference of means", round(st.mean(a) - st.mean(b), 1))
print("\n== 6. short distances before the stop (below the usual) - what are they?")
for i, d in o.items():
    a = d["AUFTRAG_EIN"][0]
    x = S(a["time"], a["start"])
    k = a["q"] + " -> shelf" if a["q"].startswith("ST") else "shelf -> " + a["z"]
    lim = {"ST01 -> shelf": 868, "shelf -> ST01": 1017, "shelf -> ST02": 192, "shelf -> ST03": 192}.get(k, 0)
    if a["time"] <= STOP and x < lim:
        print("  ", i, k, a["time"], x)
