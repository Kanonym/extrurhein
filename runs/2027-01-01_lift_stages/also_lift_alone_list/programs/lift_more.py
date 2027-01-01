#!/usr/bin/env python3
"""Second look: is there anything besides the clock?  python3 lift_more.py | tee lift_more.txt"""
import collections
import datetime as dt
import statistics as st

from lift_read import ORDER_KINDS, load, orders

ev, _ = load()
o = orders(ev)
one = lambda d, k: d[k][0] if d[k] else None
S = lambda a, b: int((b - a).total_seconds())
STOP = dt.datetime(2026, 11, 23, 15, 50, 25)
RUN = dt.datetime(2026, 11, 23, 16, 48, 10)

print("== 1. the two clocks, per day and half day: ST01 pick-up orders, planned start minus receipt")
g = collections.OrderedDict()
for i, d in o.items():
    a = one(d, "AUFTRAG_EIN")
    if a["q"] == "ST01":
        lead = S(a["time"], a["start"])
        k = (a["time"].date().isoformat(), "am" if a["time"].hour < 12 else "pm", "after stop" if a["time"] > STOP else "")
        g.setdefault(k, []).append(lead)
for k, v in g.items():
    print("  ", k, "n", len(v), "values", dict(sorted(collections.Counter(v).items())))

print("\n== 2. same minute grid: seconds part of the planned start, and of the receipt for ST01 pick-ups")
print("   planned start, seconds:", dict(collections.Counter(one(d, 'AUFTRAG_EIN')['start'].second for d in o.values())))
for nm, sel in (("before", lambda a: a["time"] <= STOP), ("after", lambda a: a["time"] > STOP)):
    print("   receipt ST01 pick-up,", nm, dict(sorted(collections.Counter(one(d, 'AUFTRAG_EIN')['time'].second % 30 for d in o.values() if one(d, 'AUFTRAG_EIN')["q"] == "ST01" and sel(one(d, 'AUFTRAG_EIN'))).items())))

print("\n== 3. last order with the old distance, first order with the new distance")
typ = {"ST01out": 869, "ST01in": 1018}
prev = None
for e in ev:
    if e["kind"] == "AUFTRAG_EIN" and dt.datetime(2026, 11, 23, 15, 0) < e["time"] < dt.datetime(2026, 11, 23, 17, 20):
        print("   ", e["time"], e["id"], e["q"], "->", e["z"], "planned", e["start"].time(), "distance", S(e["time"], e["start"]))

print("\n== 4. trips started per day up to the same time of day (lift clock), and per hour")
days = collections.OrderedDict()
for e in ev:
    if e["kind"] == "FAHRT_START":
        days.setdefault(e["time"].date(), []).append(e["time"])
for d, v in days.items():
    lim = dt.datetime.combine(d, dt.time(13, 25, 30))
    lim2 = dt.datetime.combine(d, dt.time(13, 29, 40))
    print("  ", d, "whole day", len(v), "| until 13:25:30", sum(x <= lim for x in v), "| until 13:29:40", sum(x <= lim2 for x in v), "| first", v[0].time(), "last", v[-1].time())
for d, v in days.items():
    print("  ", d, "per hour", dict(sorted(collections.Counter(x.hour for x in v).items())))

print("\n== 5. rhythm of the stations: from one 'tray ready' to the next at the same station")
bel = collections.defaultdict(list)
for e in ev:
    if e["kind"] == "PLATZ_BELEGT":
        bel[e["info"]].append(e["time"])
for s, v in sorted(bel.items()):
    a = [S(x, y) for x, y in zip(v, v[1:]) if x.date() == y.date() and y <= STOP]
    b = [S(x, y) for x, y in zip(v, v[1:]) if x.date() == y.date() and x > RUN]
    print("  ", s, "before: n", len(a), "median min", round(st.median(a) / 60, 1), "| after: n", len(b), "median min", round(st.median(b) / 60, 1))

print("\n== 6. trip parts per day, seconds (drive to the tray, drive with the tray)")
for d in days:
    p1 = [S(one(x, "FAHRT_START")["time"], one(x, "LHM_AUF")["time"]) for x in o.values() if one(x, "LHM_AUF") and one(x, "FAHRT_START")["time"].date() == d]
    p2 = [S(one(x, "LHM_AUF")["time"], one(x, "LHM_AB")["time"]) for x in o.values() if one(x, "LHM_AB") and one(x, "FAHRT_START")["time"].date() == d]
    print("  ", d, "median", st.median(p1), st.median(p2), "max", max(p1), max(p2))

print("\n== 7. silent stretches inside a day, longer than 12 minutes")
for a, b in zip(ev, ev[1:]):
    if a["time"].date() == b["time"].date() and S(a["time"], b["time"]) > 12 * 60:
        print("   ", a["time"], a["kind"], "->", b["time"].time(), b["kind"], round(S(a["time"], b["time"]) / 60, 1), "min", a["file"], a["line"])

print("\n== 8. late starts that the first check could not explain")
tr = sorted(((one(d, "FAHRT_START"), one(d, "FERTIG"), i) for i, d in o.items() if one(d, "FAHRT_START")), key=lambda x: x[0]["seq"])
c = collections.Counter()
rest = []
for (f0, e0, i0), (f, e, i) in zip(tr, tr[1:]):
    w = S(one(o[i], "AUFTRAG_EIN")["start"], f["time"])
    if w > 0 and e0["time"] <= one(o[i], "AUFTRAG_EIN")["start"]:
        gap = S(e0["time"], f["time"])
        c[(w, gap)] += 1
        if gap > 2:
            rest.append((i, w, gap, f["time"]))
print("   (late by s, pause after the trip before in s):", dict(c))
print("   not explained by the 2 s pause between two trips:", rest)

print("\n== 9. trays that a station left standing longer than 5 minutes after the lift put them down")
for i, d in o.items():
    a, dn = one(d, "AUFTRAG_EIN"), one(d, "LHM_AB")
    if dn and a["z"].startswith("ST"):
        fr = next((e for e in ev[dn["seq"]:] if e["kind"] == "PLATZ_FREI" and e["info"] == a["z"]), None)
        if fr and fr["lhm"] == a["lhm"] and S(dn["time"], fr["time"]) > 300:
            print("   ", a["z"], "order", i, "tray", a["lhm"], "put down", dn["time"], "taken", fr["time"], round(S(dn["time"], fr["time"]) / 60, 1), "min")

print("\n== 10. orders that are spread over two log files")
n = 0
for i, d in o.items():
    fs = [e["file"] for k in ORDER_KINDS for e in d[k]]
    if len(set(fs)) > 1:
        n += 1
        a = one(d, "AUFTRAG_EIN")
        print("   ", i, a["file"], a["line"], "-> trip in", sorted(set(fs))[1], "planned", a["start"])
print("   count:", n)

print("\n== 11. first station signal of each day")
for d in days:
    v = [e for e in ev if e["time"].date() == d and e["kind"] == "PLATZ_BELEGT"][:3]
    print("  ", d, [(x["time"].time().isoformat(), x["info"]) for x in v])
