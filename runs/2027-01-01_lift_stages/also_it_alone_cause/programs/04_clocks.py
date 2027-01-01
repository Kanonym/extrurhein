# Do the clocks of the three station PCs still agree with the clock of srv-fls? Uses events that both sides log.
# Also: does the lift accept orders as fast as before, and does FLS still plan with the same lead?
import sys; sys.path.insert(0, "/srv/desk/q/scratch")
from common import *
from statistics import median
GAP_A, GAP_B = dt.datetime(2026, 11, 23, 15, 50), dt.datetime(2026, 11, 23, 17, 5)
O = load_orders()
def per(t): return "before gap" if t < GAP_A else ("after gap " if t >= GAP_B else "IN GAP    ")
def show(title, pairs):
    print("\n" + title)
    for st in STATIONS:
        for p in ("before gap", "after gap "):
            v = sorted(x for s_, q, x, _ in pairs if s_ == st and q == p)
            if v: print(f"   {st:<10}{p} n={len(v):<4} min {v[0]:>5.0f}  p5 {v[int(len(v)*.05)]:>5.0f}  median {median(v):>6.1f}  p95 {v[min(len(v)-1,int(len(v)*.95))]:>5.0f}  max {v[-1]:>6.0f}")
LOG = {st: load_station(st) for st in STATIONS}

# 1. station "Kassette ausgeschoben" -> server "Gesendet" (KANT2 and SCHWEISS1: FLS reacts to the finished tray; LASER1 is ordered in advance)
pairs = []
for st in ("KANT2", "SCHWEISS1"):
    for r in LOG[st]:
        if r["msg"] == "Kassette ausgeschoben":
            c = [o for o in O if o["von"] == st and o["kas"] == "K" + r["kas"] and dt.timedelta(minutes=-10) <= o["sent"] - r["t"] <= dt.timedelta(hours=3)]
            if c:
                o = min(c, key=lambda o: abs(s(o["sent"] - r["t"]))); pairs.append((st, per(o["sent"]), s(o["sent"] - r["t"]), o["ta"]))
show("1. tray pushed out (station clock) -> order sent (server clock), seconds", pairs)
print("   larger than 5 s:", [(a, b.strip(), c, d) for a, b, c, d in pairs if c > 5 or c < 0])

# 2. station "Platz frei" -> server "Fertig gemeldet" (tray taken away), 3. server "Fertig gemeldet" -> station "Kassette eingezogen" (tray brought)
p2, p3 = [], []
for o in O:
    if not o["done"]: continue
    if o["von"] in STATIONS:
        c = [r for r in LOG[o["von"]] if r["msg"] == "Platz frei" and "K" + r["kas"] == o["kas"] and abs(s(r["t"] - o["done"])) < 900]
        if c: r = min(c, key=lambda r: abs(s(r["t"] - o["done"]))); p2.append((o["von"], per(o["done"]), s(o["done"] - r["t"]), o["ta"]))
        else: print("no 'Platz frei' partner:", o["ta"])
    else:
        c = [r for r in LOG[o["nach"]] if r["msg"] == "Kassette eingezogen" and "K" + r["kas"] == o["kas"] and abs(s(r["t"] - o["done"])) < 900]
        if c: r = min(c, key=lambda r: abs(s(r["t"] - o["done"]))); p3.append((o["nach"], per(o["done"]), s(r["t"] - o["done"]), o["ta"]))
        else: print("no 'Kassette eingezogen' partner:", o["ta"])
show("2. place free (station clock) -> reported done (order list), seconds", p2)
show("3. reported done (order list) -> tray pulled in (station clock), seconds", p3)

# 4. accepted minus sent, 5. planned lead
print("\n4. accepted minus sent, seconds")
for p in ("before gap", "after gap "):
    v = [s(o["acc"] - o["sent"]) for o in O if per(o["sent"]) == p]
    print("  ", p, "n", len(v), {x: v.count(x) for x in sorted(set(v))})
print("\n5. how far ahead does FLS plan ('Start ab' minus 'Gesendet'), seconds, normal orders only (not the ones carried over night)")
for r in sorted({(o["von"], o["nach"]) for o in O}):
    for p in ("before gap", "after gap "):
        v = sorted(s(o["ab"] - o["sent"]) for o in O if (o["von"], o["nach"]) == r and per(o["sent"]) == p and s(o["ab"] - o["sent"]) < 3600)
        print(f"   {r[0]:>9}->{r[1]:<9} {p} n={len(v):<4} min {v[0]:>6.0f} median {median(v):>6.0f} max {v[-1]:>6.0f}")
# 6. was the tray already out when 'Start ab' came?
print("\n6. tray pushed out before 'Start ab'? (station -> shelf orders), seconds between 'Kassette ausgeschoben' and 'Start ab'")
for st in STATIONS:
    for p in ("before gap", "after gap "):
        v = []
        for o in O:
            if o["von"] != st or per(o["ab"]) != p: continue
            c = [r for r in LOG[st] if r["msg"] == "Kassette ausgeschoben" and "K" + r["kas"] == o["kas"] and -7200 < s(o["ab"] - r["t"]) < 7200]
            if c: r = min(c, key=lambda r: abs(s(r["t"] - o["ab"]))); v.append(s(o["ab"] - r["t"]))
        v.sort(); print(f"   {st:<10}{p} n={len(v):<4} min {v[0]:>6.0f} median {median(v):>6.0f} max {v[-1]:>6.0f}  | tray not out yet at 'Start ab': {sum(x < 0 for x in v)}")
