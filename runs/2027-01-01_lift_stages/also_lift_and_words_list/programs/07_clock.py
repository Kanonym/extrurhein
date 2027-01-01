"""The clock question in numbers: how far ahead of the planned start does an order arrive,
before and after the PC swap, and do the orders after the swap fit the old pattern again
when a fixed number of seconds is taken off?"""
import collections
import datetime as dt
import statistics as st
from lift_common import read_logs, parse_order, hms

rows, _ = read_logs()
OFF = dt.datetime(2026, 11, 23, 15, 50, 25)
ON = dt.datetime(2026, 11, 23, 16, 48, 10)
T = []
for r in rows:
    if r["event"] == "AUFTRAG_EIN":
        q, z, s = parse_order(r["info"])
        T.append(dict(id=r["id"], t=r["t"], q=q, z=z, start=s, lhm=r["lhm"],
                      kind=("from " + q) if q.startswith("ST") else ("to " + z),
                      lead=(s - r["t"]).total_seconds(), night=s.date() != r["t"].date()))
old = [x for x in T if x["t"] <= OFF]
new = [x for x in T if x["t"] >= ON]
print("orders before the swap:", len(old), "| after:", len(new), "| together:", len(T))
print("over night (planned start on another day): before", sum(x["night"] for x in old), "| after", sum(x["night"] for x in new))

print("\nlead by kind (seconds)")
rng = {}
for k in sorted({x["kind"] for x in T}):
    a = sorted(x["lead"] for x in old if x["kind"] == k and not x["night"])
    b = sorted(x["lead"] for x in new if x["kind"] == k and not x["night"])
    rng[k] = a
    print("  %-10s old n=%3d  %s..%s median %s | new n=%2d %s..%s median %s | median shift %s" % (
        k, len(a), hms(a[0]), hms(a[-1]), hms(st.median(a)), len(b), hms(b[0]), hms(b[-1]), hms(st.median(b)), hms(st.median(b) - st.median(a))))

print("\nleads before the swap that are not in the main group:")
for x in old:
    if x["night"]:
        continue
    a = rng[x["kind"]]
    if abs(x["lead"] - st.median(a)) > 60:
        print("   ", x["id"], x["kind"], x["t"], "start", x["start"], hms(x["lead"]))
print("leads after the swap that are not in the main group:")
for x in new:
    if x["night"]:
        print("    night:", x["id"], x["kind"], x["t"], "start", x["start"], hms(x["lead"]))
        continue
    b = [y["lead"] for y in new if y["kind"] == x["kind"] and not y["night"]]
    if abs(x["lead"] - st.median(b)) > 60:
        print("   ", x["id"], x["kind"], x["t"], "start", x["start"], hms(x["lead"]))

print("\nfor which shift do the orders after the swap fit the old range of their kind? (not over night)")
day = [x for x in new if not x["night"]]
best = []
for sec in range(200, 301):
    ok = sum(1 for x in day if min(rng[x["kind"]]) - 0 <= x["lead"] - sec <= max(rng[x["kind"]]) + 0)
    best.append((ok, sec))
m = max(best)[0]
print("   best:", m, "of", len(day), "with a shift of", [hms(s) for o, s in best if o == m])
print("   with no shift:", sum(1 for x in day if min(rng[x["kind"]]) <= x["lead"] <= max(rng[x["kind"]])), "of", len(day))
for x in day:
    if not (min(rng[x["kind"]]) <= x["lead"] - 250 <= max(rng[x["kind"]])):
        print("   does not fit with 4:10:", x["id"], x["kind"], hms(x["lead"]), "old range", hms(min(rng[x["kind"]])), hms(max(rng[x["kind"]])))

# main group only: tight ranges
print("\nmain group only, ST01 pick-ups:")
a = [x["lead"] for x in old if x["kind"] == "from ST01" and not x["night"] and x["lead"] > 600]
b = [x["lead"] for x in new if x["kind"] == "from ST01" and not x["night"] and x["lead"] > 600]
print("   old", len(a), min(a), st.mean(a), max(a), "| new", len(b), min(b), st.mean(b), max(b), "| mean shift", round(st.mean(b) - st.mean(a), 2), "s")
for k in ("from ST02", "from ST03"):
    a = [x["lead"] for x in old if x["kind"] == k and not x["night"]]
    b = [x["lead"] for x in new if x["kind"] == k and not x["night"]]
    print("  ", k, "old", len(a), min(a), round(st.mean(a), 1), max(a), "| new", len(b), min(b), round(st.mean(b), 1), max(b), "| mean shift", round(st.mean(b) - st.mean(a), 1), "s")
a = [x["lead"] for x in old if x["kind"] in ("from ST02", "from ST03") and not x["night"]]
b = [x["lead"] for x in new if x["kind"] in ("from ST02", "from ST03") and not x["night"]]
print("   both together old", len(a), min(a), max(a), "| new", len(b), min(b), max(b), "| shift of the low end", min(b) - min(a), "high end", max(b) - max(a))

print("\nlast order before the swap:", old[-1]["id"], old[-1]["t"], hms(old[-1]["lead"]), "| first after:", new[0]["id"], new[0]["t"], hms(new[0]["lead"]))

print("\nfirst and last line of each log:")
for f in sorted({r["file"] for r in rows}):
    s = [r for r in rows if r["file"] == f]
    print("   ", f, s[0]["t"].time(), s[0]["event"], "|", s[-1]["t"].time(), s[-1]["event"], "| lines", len(s))
