# An order cannot be received before it was sent. How often does the lift log say so?
from lib import *
O = fls(); L = lift(); byid = {o["id"]: o for o in O}
new = False; c = {"old": [0, 0, []], "new": [0, 0, []]}
for e in L:
    if e["file"] == "LiftControl_20261123.log" and e["line"] >= 964: new = True
    if e["ev"] == "AUFTRAG_EIN":
        k = "new" if new else "old"; d = sec(byid[e["id"]]["sent"] - e["t"])
        c[k][1] += 1; c[k][0] += d > 1; c[k][2].append(d)
for k in c: print(k, "PC: lift received the order more than 1 s before the FLS sent it:", c[k][0], "of", c[k][1], "| sent minus received:", summ(c[k][2]))
o = byid[49356]; print("example TA-49356: FLS Gesendet", o["sent"], "(KW48.csv line %d)" % o["line"], "| lift AUFTRAG_EIN 23.11.2026 17:01:32 (LiftControl_20261123.log line 973)")
# clock difference in one table for the document
import collections
P = collections.OrderedDict((("old PC", []), ("new PC, before the FLS update", []), ("new PC, after the FLS update", [])))
new = False
for e in L:
    if e["file"] == "LiftControl_20261123.log" and e["line"] >= 964: new = True
    if e["ev"] == "AUFTRAG_EIN":
        o = byid[e["id"]]; d = sec(o["acc"] - e["t"])
        k = "old PC" if not new else ("new PC, before the FLS update" if o["acc"] < datetime(2026,11,23,22,15) else "new PC, after the FLS update")
        P[k].append((o["acc"], d, o["id"]))
for k, v in P.items(): print(k.ljust(32), "orders", len(v), "| from", min(v)[0], "to", max(v)[0], "| difference", min(x[1] for x in v), "to", max(x[1] for x in v), "s")
# trips by period: late starts
