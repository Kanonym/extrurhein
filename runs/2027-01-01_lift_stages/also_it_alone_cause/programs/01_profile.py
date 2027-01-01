# What is in the files: counts, windows, message types, text in the message column, number formats, gaps, duplicates, order of rows.
import sys; sys.path.insert(0, "/srv/desk/q/scratch")
from common import *
from collections import Counter
for st in STATIONS:
    L = load_station(st)
    print("=" * 90); print(st, "rows", len(L))
    for f in STATIONS[st]:
        R = [r for r in L if r["file"] == f]
        print("  ", f, len(R), "rows", min(r["t"] for r in R), "->", max(r["t"] for r in R), "| time never goes back:", all(a["t"] <= b["t"] for a, b in zip(R, R[1:])))
    print("   platz:", Counter(r["platz"] for r in L))
    print("   messages:", Counter(r["msg"].split(" FA-")[0] for r in L))
    print("   kassette formats:", Counter(len(r["kas"]) for r in L), "distinct:", sorted({r["kas"] for r in L}))
    days = Counter(r["t"].date() for r in L); print("   rows per day:", {str(k): v for k, v in sorted(days.items())})
    for d in sorted(days):
        R = [r["t"].time() for r in L if r["t"].date() == d]; print("     ", d, "first", min(R), "last", max(R))
O = load_orders()
print("=" * 90); print("ORDERS rows", len(O), "distinct numbers", len({o["ta"] for o in O}))
for f in ORDERS:
    R = [o for o in O if o["file"] == f]
    print("  ", f, len(R), "sent", min(o["sent"] for o in R), "->", max(o["sent"] for o in R), "| last done", max(o["done"] for o in R if o["done"]), "| sent never goes back:", all(a["sent"] <= b["sent"] for a, b in zip(R, R[1:])))
print("   routes:", Counter((o["von"], o["nach"]) for o in O))
print("   messages (last column):", Counter(o["msg"] for o in O))
print("   kassette formats:", Counter((o["file"][-8:-4], len(o["kas"]), o["kas"][0]) for o in O), sorted({o["kas"] for o in O}))
print("   no 'Fertig gemeldet':", [(o["ta"], o["kas"], o["von"], o["nach"], str(o["ab"])) for o in O if not o["done"]])
print("   no 'Angenommen':", [(o["ta"]) for o in O if not o["acc"]])
days = Counter(o["sent"].date() for o in O); print("   orders per day (sent):", {str(k): v for k, v in sorted(days.items())})
for d in sorted(days):
    R = [o["sent"].time() for o in O if o["sent"].date() == d]; print("     ", d, "first", min(R), "last", max(R))
