# Edges of the FLS outage on Monday, and what the order list still recorded in it. When should the next laser order have been sent?
import sys; sys.path.insert(0, "/srv/desk/q/scratch")
from common import *
import numpy as np
O = load_orders(); L = load_station("LASER1")
# rule for laser orders: 'Gesendet' relative to the laser's own 'Start FA' and to 'Fertig'
d_start, d_fin, d_ab = [], [], []
for i, r in enumerate(L):
    if not r["msg"].startswith("Start"): continue
    nxt = next((q for q in L[i+1:] if q["msg"].startswith("Fertig")), None)
    c = [o for o in O if o["von"] == "LASER1" and o["kas"] == "K" + r["kas"] and nxt and 0 < s(o["ab"] - nxt["t"]) < 120]
    if c:
        o = c[0]; d_start.append(s(o["sent"] - r["t"])); d_fin.append(s(nxt["t"] - o["sent"])); d_ab.append(s(o["ab"] - nxt["t"]))
print("laser: 'Gesendet' after 'Start FA' s: median", np.median(d_start), "range", min(d_start), max(d_start)); print("laser: 'Fertig' after 'Gesendet' s: median", np.median(d_fin), "range", min(d_fin), max(d_fin), "n", len(d_fin)); print("laser: 'Start ab' after 'Fertig' s:", min(d_ab), np.median(d_ab), max(d_ab))
fin = dt.datetime(2026, 11, 23, 16, 10, 22)
print("laser tray 124 finished", fin, "-> its order was due to be sent between", fin - dt.timedelta(seconds=max(d_fin)), "and", fin - dt.timedelta(seconds=min(d_fin)), "| was sent 17:05:47")
print("press tray 105 pushed out 15:46:25 -> order due 15:46:27, was sent 17:05:42")
print("welding tray 117 pushed out 16:03:33 -> order due 16:03:35, was sent 17:05:49")
print("\norder list entries with any time stamp between 15:30 and 17:12 on Monday")
A, B = dt.datetime(2026, 11, 23, 15, 30), dt.datetime(2026, 11, 23, 17, 12)
ev = sorted([(o[k], n, o["ta"], o["kas"], o["von"], o["nach"]) for o in O for k, n in (("sent", "Gesendet"), ("acc", "Angenommen"), ("done", "Fertig gemeldet")) if o[k] and A <= o[k] <= B])
for e in ev: print("  ", e[0].strftime("%H:%M:%S"), *e[1:])
print("\n'Gesendet' stamps: seconds part. Laser orders are sent on a fixed beat (:00/:30), the others 2 s after the tray is out")
from collections import Counter
print("   laser->shelf:", Counter(o["sent"].second for o in O if o["von"] == "LASER1").most_common(6))
print("   'Start ab' seconds part:", Counter(o["ab"].second for o in O))
print("\norder numbers: smallest and largest step between two rows", Counter(int(b["ta"][3:]) - int(a["ta"][3:]) for a, b in zip(O, O[1:])).most_common(8))
print("across the gap:", [o["ta"] for o in O if A <= o["sent"] <= B])
