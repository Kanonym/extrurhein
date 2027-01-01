# For every order: how long after "Start ab" was it reported done? Per day, then every single order of KW48.
import sys; sys.path.insert(0, "/srv/desk/q/scratch")
from common import *
from statistics import mean, median, stdev
O = [o for o in load_orders() if o["done"]]
for o in O: o["lag"] = s(o["done"] - o["ab"])
print("done minus 'Start ab' in seconds, per day of the trip")
for d in sorted({o["done"].date() for o in O}):
    v = sorted(o["lag"] for o in O if o["done"].date() == d)
    print(d, "n", len(v), "min", v[0], "p5", v[len(v)//20], "median", median(v), "p95", v[int(len(v)*.95)], "max", v[-1])
print("\nper route, KW47 only")
for r in sorted({(o["von"], o["nach"]) for o in O}):
    v = sorted(o["lag"] for o in O if (o["von"], o["nach"]) == r and o["done"] < dt.datetime(2026, 11, 21))
    print(r, "n", len(v), "min", v[0], "median", median(v), "max", v[-1])
print("\nall overdue messages:")
for o in load_orders():
    if o["msg"]: print("  ", o["ta"], o["kas"], o["von"], "->", o["nach"], "| start ab", o["ab"], "| sent", o["sent"], "| acc", o["acc"], "| done", o["done"], "|", o["msg"])
print("\nevery order of KW48 (and the two carried over from Friday)")
for o in sorted([o for o in load_orders() if (o["done"] or o["ab"]) > dt.datetime(2026, 11, 23)], key=lambda o: o["ab"]):
    print(o["ta"], o["kas"], f"{o['von']:>9}->{o['nach']:<9}", "ab", o["ab"].strftime("%d. %H:%M:%S"), "sent", o["sent"].strftime("%d. %H:%M:%S"), "acc+", int(s(o["acc"] - o["sent"])),
          "done", o["done"].strftime("%H:%M:%S") if o["done"] else "--------", "| done-ab", int(s(o["done"] - o["ab"])) if o["done"] else "open", "| lead", int(s(o["ab"] - o["acc"])), o["msg"])
