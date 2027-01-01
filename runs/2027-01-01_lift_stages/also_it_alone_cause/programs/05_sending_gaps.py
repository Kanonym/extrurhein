# When did FLS stop and resume sending orders? Any other such gap in the two weeks? Every finished tray without an order.
import sys; sys.path.insert(0, "/srv/desk/q/scratch")
from common import *
O = load_orders(); LOG = {st: load_station(st) for st in STATIONS}
print("largest pauses between two sent orders inside a shift day")
S = sorted(o["sent"] for o in O)
g = sorted(((s(b - a) / 60, a, b) for a, b in zip(S, S[1:]) if a.date() == b.date()), reverse=True)
for m, a, b in g[:8]: print(f"   {m:6.1f} min  {a:%a %d.%m. %H:%M:%S} -> {b:%H:%M:%S}")
print("\nlargest pauses between two 'Fertig gemeldet' inside a shift day")
D = sorted(o["done"] for o in O if o["done"])
g = sorted(((s(b - a) / 60, a, b) for a, b in zip(D, D[1:]) if a.date() == b.date()), reverse=True)
for m, a, b in g[:8]: print(f"   {m:6.1f} min  {a:%a %d.%m. %H:%M:%S} -> {b:%H:%M:%S}")
print("\nlargest pauses in the station logs inside a shift day (all three together)")
E = sorted(r["t"] for st in LOG for r in LOG[st])
g = sorted(((s(b - a) / 60, a, b) for a, b in zip(E, E[1:]) if a.date() == b.date()), reverse=True)
for m, a, b in g[:5]: print(f"   {m:6.1f} min  {a:%a %d.%m. %H:%M:%S} -> {b:%H:%M:%S}")
print("\nfinished trays at KANT2 / SCHWEISS1 whose order came later than 10 s after 'Kassette ausgeschoben'")
n = 0
for st in ("KANT2", "SCHWEISS1"):
    for r in LOG[st]:
        if r["msg"] != "Kassette ausgeschoben": continue
        n += 1
        c = [o for o in O if o["von"] == st and o["kas"] == "K" + r["kas"] and 0 <= s(o["sent"] - r["t"]) < 4 * 3600]
        if not c: print("   no order at all:", st, r["kas"], r["t"]); continue
        o = min(c, key=lambda o: o["sent"])
        if s(o["sent"] - r["t"]) > 10: print(f"   {st} tray {r['kas']} out {r['t']:%d.%m. %H:%M:%S}, order {o['ta']} sent {o['sent']:%H:%M:%S} = {s(o['sent']-r['t'])/60:.1f} min later")
print("   trays checked:", n)
print("\nLASER1: FLS orders in advance. Seconds from laser 'Start FA' to 'Gesendet', and orders sent only after the tray was out")
for r in LOG["LASER1"]:
    if r["msg"] != "Kassette ausgeschoben": continue
    c = [o for o in O if o["von"] == "LASER1" and o["kas"] == "K" + r["kas"] and abs(s(o["ab"] - r["t"])) < 4 * 3600]
    o = min(c, key=lambda o: abs(s(o["ab"] - r["t"]))) if c else None
    if o is None: print("   no order:", r["kas"], r["t"])
    elif o["sent"] > r["t"]: print(f"   tray {r['kas']} out {r['t']:%d.%m. %H:%M:%S}, order {o['ta']} sent {o['sent']:%H:%M:%S} = {s(o['sent']-r['t'])/60:.1f} min later")
print("\noverdue flag: smallest delay with flag / largest without")
f = [s(o["done"] - o["ab"]) for o in O if o["done"] and o["msg"]]; nf = [s(o["done"] - o["ab"]) for o in O if o["done"] and not o["msg"]]
print("   with 'ueberfaellig':", sorted(f), "| without, largest:", sorted(nf)[-3:])
