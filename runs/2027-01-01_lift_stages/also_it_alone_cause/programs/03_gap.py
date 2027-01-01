# All sources side by side around the gap on Monday 23.11. and around the stop of Wednesday 18.11.
import sys; sys.path.insert(0, "/srv/desk/q/scratch")
from common import *
def timeline(a, b):
    ev = []
    for st in STATIONS:
        for r in load_station(st):
            if a <= r["t"] <= b: ev.append((r["t"], st, f"{r['kas']} {r['msg']}  [{r['file'].split('/')[-1]}:{r['line']}]"))
    for o in load_orders():
        route = f"{o['ta']} {o['kas']} {o['von']}->{o['nach']}"
        if a <= o["sent"] <= b: ev.append((o["sent"], "FLS", f"   sent      {route}  (start ab {o['ab']:%H:%M:%S})  [{o['file'].split('/')[-1]}:{o['line']}]"))
        if o["done"] and a <= o["done"] <= b: ev.append((o["done"], "FLS", f"   reported done {route}  (start ab {o['ab']:%H:%M:%S}, +{int(s(o['done']-o['ab']))} s) {o['msg']}"))
    for t, src, txt in sorted(ev, key=lambda e: e[0]): print(t.strftime("%d.%m. %H:%M:%S"), f"{src:<10}", txt)
print("MONDAY 23.11. 15:15 - 17:50"); timeline(dt.datetime(2026, 11, 23, 15, 15), dt.datetime(2026, 11, 23, 17, 50))
print("\n\nWEDNESDAY 18.11. 09:50 - 11:05"); timeline(dt.datetime(2026, 11, 18, 9, 50), dt.datetime(2026, 11, 18, 11, 5))
