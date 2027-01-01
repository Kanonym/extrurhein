"""Which station is which machine? No file says it. What does the flow of the trays show?
And: what does the log show at the moments the chat and the maintenance list talk about?"""
import collections
import datetime as dt
from lift_common import read_logs, parse_order, hms

rows, _ = read_logs()
orders = []
for r in rows:
    if r["event"] == "AUFTRAG_EIN":
        q, z, s = parse_order(r["info"])
        orders.append((r["t"], r["id"], r["lhm"], q, z, s))

# next station visited by each tray
seq = collections.defaultdict(list)
for r in rows:
    if r["event"] == "LHM_AB" and r["info"].startswith("ST"):
        seq[r["lhm"]].append((r["t"], r["info"]))
tr = collections.Counter()
for k, v in seq.items():
    for a, b in zip(v, v[1:]):
        tr[(a[1], b[1])] += 1
print("tray delivered to station A, and next to station B:")
for a in ("ST01", "ST02", "ST03"):
    print("   ", a, {b: tr[(a, b)] for b in ("ST01", "ST02", "ST03")})

# which order follows which: pick-up at a station comes with a delivery to the same station
pairs = collections.Counter()
for a, b in zip(orders, orders[1:]):
    if abs((b[0] - a[0]).total_seconds()) <= 4:
        pairs[(a[3] if a[3].startswith("ST") else "to " + a[4], b[3] if b[3].startswith("ST") else "to " + b[4])] += 1
print("\norders that arrive within 4 s of each other:", pairs.most_common())

print("\ntransports per day and station (pick-ups / deliveries):")
d = collections.defaultdict(collections.Counter)
for t, i, l, q, z, s in orders:
    d[t.date()][("from " + q) if q.startswith("ST") else ("to " + z)] += 1
for k in sorted(d):
    print("   ", k, dict(sorted(d[k].items())))


def around(a, b, label):
    print("\n--- " + label)
    for r in rows:
        if a <= r["t"] <= b:
            print("   ", r["file"][12:20], r["line"], r["raw"])


D = dt.datetime
around(D(2026, 11, 19, 12, 55), D(2026, 11, 19, 14, 5), "19 Nov, light barrier at the laser cleaned (chat 13:44)")
around(D(2026, 11, 23, 19, 30), D(2026, 11, 23, 19, 50), "23 Nov, 19:42 lift is slow, bending press waits")
