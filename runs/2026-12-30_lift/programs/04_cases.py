# Single cases that people saw, the lift's operating mode while people were at it, and the wait at the stations.
from lib import *
import collections
O = fls(); L = lift(); S = stations(); byid = {o["id"]: o for o in O}
new = False
for e in L:
    if e["file"] == "LiftControl_20261123.log" and e["line"] >= 964: new = True
    e["pc"] = "new" if new else "old"; e["real"] = e["t"] + timedelta(seconds=250 if new else 0)

print("1. Cassette 117 at the laser, 24.11. about 9:20 (Jens, note 09:40)")
a, b = datetime(2026,11,24,9,0), datetime(2026,11,24,9,35)
for s in S:
    if s["platz"] == "LASER1" and a <= s["t"] <= b: print("  station ", s["file"], "line", s["line"], "|", s["t"], s["kas"], s["msg"])
for o in O:
    if "LASER1" in (o["von"], o["nach"]) and a <= o["start"] <= b:
        print("  FLS     ", o["file"], "line", o["line"], "| TA-%d K%d %s>%s Start ab %s sent %s accepted %s done %s" % (o["id"], o["kas"], o["von"], o["nach"], o["start"].time(), o["sent"].time(), o["acc"].time(), o["done"].time() if o["done"] else None))
        for e in L:
            if e["id"] == o["id"]: print("      lift", e["file"], "line", e["line"], "|", e["raw"], "| = FLS time", e["real"].time())
for e in L:
    if e["ev"] in ("PLATZ_BELEGT", "PLATZ_FREI") and e["ang"] == "ST01" and a <= e["real"] <= b: print("      lift", e["line"], e["raw"], "| = FLS time", e["real"].time())

print("\n2. All log lines 08:20-08:50 and 10:00-10:40 on 24.11. (FLS time): was the lift in automatic, did it move?")
for lo, hi in ((datetime(2026,11,24,8,20), datetime(2026,11,24,8,50)), (datetime(2026,11,24,9,40), datetime(2026,11,24,10,50))):
    print("  window", lo.time(), hi.time())
    for e in L:
        if lo <= e["real"] <= hi and e["ev"] in ("FAHRT_START", "FERTIG", "BETRIEBSART", "PROGRAMMENDE", "PROGRAMMSTART"):
            print("   ", e["line"], e["ev"].ljust(12), "lift", e["t"].time(), "= FLS", e["real"].time(), e["ang"], e["id"] or "")
print("  BETRIEBSART lines on 24.11.:", [(e["line"], e["raw"]) for e in L if e["ev"] == "BETRIEBSART" and e["file"].endswith("1124.log")])

print("\n3. Wait at the stations: 'Kassette ausgeschoben' until 'Platz frei' (full cassette stands and waits), and 'Fertig' until next 'Start' (machine without work)")
SW = datetime(2026,11,23,17,5); OLD = datetime(2026,11,23,15,49)
for place in ("LASER1", "KANT2", "SCHWEISS1"):
    seq = sorted((s for s in S if s["platz"] == place), key=lambda s: (s["t"], s["line"]))
    w = collections.defaultdict(list); g = collections.defaultdict(list); out = None; fin = None
    for s in seq:
        per = "old" if s["t"] < OLD else ("new" if s["t"] > SW else "swap")
        if s["msg"] == "Kassette ausgeschoben": out = s["t"]
        if s["msg"] == "Platz frei" and out:
            if out.date() == s["t"].date(): w["old" if s["t"] < OLD else ("new" if out > SW else "swap")].append((sec(s["t"] - out), out))
            out = None
        if s["msg"].startswith("Fertig"): fin = s["t"]
        if s["msg"].startswith("Start") and fin:
            if fin.date() == s["t"].date(): g["old" if s["t"] < OLD else ("new" if fin > SW else "swap")].append((sec(s["t"] - fin), fin))
            fin = None
    for k in ("old", "new"):
        print("  ", place.ljust(10), k, "| cassette waits:", summ([x for x, _ in w[k]]), "median", ms(st.median([x for x, _ in w[k]])), "| machine idle between two jobs:", summ([x for x, _ in g[k]]), "median", ms(st.median([x for x, _ in g[k]])))
    extra = sum(x for x, _ in g["new"]) - len(g["new"]) * st.median([x for x, _ in g["old"]])
    print("      extra idle time since the swap against the median before it: %.0f min over %d changes" % (extra / 60, len(g["new"])))

print("\n4. An alarm at 4:00 instead of 10:00 ('Fertig gemeldet' minus 'Start ab'): how often would it have come?")
for lim in (180, 240, 300, 600):
    b4 = [o for o in O if o["done"] and o["done"] < SW and sec(o["done"] - o["start"]) > lim]
    af = [o for o in O if o["done"] and o["done"] > SW and o["start"] > SW and sec(o["done"] - o["start"]) > lim]
    n4 = len([o for o in O if o["done"] and o["done"] < SW]); na = len([o for o in O if o["done"] and o["start"] > SW])
    print("  limit", ms(lim), "| before the swap:", len(b4), "of", n4, "on", sorted({str(o["start"].date()) for o in b4}), "| after:", len(af), "of", na, "first", min((o["start"] + timedelta(seconds=lim) for o in af), default=None))
print("  longest 'late' order before the swap apart from 18.11.:", max((sec(o["done"] - o["start"]), o["id"], str(o["start"])) for o in O if o["done"] and o["done"] < SW and o["start"].date().day != 18))
v18 = [(sec(o["done"] - o["start"]), o["id"], str(o["start"])) for o in O if o["done"] and o["start"].date().day == 18]
print("  18.11. all over 2:00:", [(ms(x), i, s) for x, i, s in sorted(v18, reverse=True) if x > 120])
