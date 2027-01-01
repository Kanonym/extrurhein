"""Light barrier lines against transports: every PLATZ_BELEGT before a pick-up at a station,
every PLATZ_FREI after a pick-up or after a delivery. What is missing, what is left over, what took long?"""
import collections
import datetime as dt
import statistics as st
from lift_common import read_logs, parse_order, hms

rows, _ = read_logs()
by = collections.OrderedDict()
for r in rows:
    if r["id"] is not None:
        by.setdefault(r["id"], {})[r["event"]] = r

used = set()
seq = collections.defaultdict(list)     # station -> all lines that touch it, in time order
for n, r in enumerate(rows):
    r["n"] = n
    if r["event"] in ("PLATZ_BELEGT", "PLATZ_FREI") or (r["event"] in ("LHM_AUF", "LHM_AB") and r["info"].startswith("ST")):
        seq[r["info"]].append(r)

pairs = {}
for s, lst in seq.items():
    for k, r in enumerate(lst):
        if r["event"] == "LHM_AUF":
            # the occupied line before: same tray, nearest before, nothing else in between
            j = k - 1
            b = lst[j] if j >= 0 and lst[j]["event"] == "PLATZ_BELEGT" and lst[j]["lhm"] == r["lhm"] else None
            f = lst[k + 1] if k + 1 < len(lst) and lst[k + 1]["event"] == "PLATZ_FREI" and lst[k + 1]["lhm"] == r["lhm"] else None
            pairs[r["id"]] = {"station": s, "kind": "from", "belegt": b, "frei": f}
        elif r["event"] == "LHM_AB":
            f = lst[k + 1] if k + 1 < len(lst) and lst[k + 1]["event"] == "PLATZ_FREI" and lst[k + 1]["lhm"] == r["lhm"] else None
            pairs[r["id"]] = {"station": s, "kind": "to", "belegt": None, "frei": f}
for p in pairs.values():
    for x in ("belegt", "frei"):
        if p[x]:
            used.add(p[x]["n"])

left = [r for r in rows if r["event"] in ("PLATZ_BELEGT", "PLATZ_FREI") and r["n"] not in used]
print("light barrier lines:", sum(1 for r in rows if r["event"] in ("PLATZ_BELEGT", "PLATZ_FREI")), "| matched to a transport:", len(used), "| left over:", len(left))
for r in left:
    print("   left over:", r["file"], r["line"], r["raw"])
print("\npick-ups at a station without an occupied line just before:")
for i, p in pairs.items():
    if p["kind"] == "from" and not p["belegt"]:
        e = by[i]
        print("   ", i, p["station"], e["AUFTRAG_EIN"]["raw"], "| up", e["LHM_AUF"]["t"])
print("pick-ups without a free line just after:")
for i, p in pairs.items():
    if p["kind"] == "from" and not p["frei"]:
        print("   ", i, p["station"], by[i]["LHM_AUF"]["raw"])
print("deliveries without a free line after:")
for i, p in pairs.items():
    if p["kind"] == "to" and not p["frei"]:
        print("   ", i, p["station"], by[i]["LHM_AB"]["raw"])

print("\nhow long a delivered tray stays until the station is free again:")
for s in ("ST01", "ST02", "ST03"):
    v = [(p["frei"]["t"] - by[i]["LHM_AB"]["t"]).total_seconds() for i, p in pairs.items() if p["station"] == s and p["kind"] == "to" and p["frei"]]
    print("   ", s, len(v), "min", hms(min(v)), "median", hms(st.median(v)), "max", hms(max(v)))
    for i, p in pairs.items():
        if p["station"] == s and p["kind"] == "to" and p["frei"]:
            d = (p["frei"]["t"] - by[i]["LHM_AB"]["t"]).total_seconds()
            if d > 60:
                print("         long:", i, hms(d), by[i]["LHM_AB"]["raw"], "->", p["frei"]["raw"])

print("\norder arrives how long after the station is occupied (minus = before):")
for s in ("ST01", "ST02", "ST03"):
    for name, lo, hi in (("before swap", dt.datetime(2026, 11, 16), dt.datetime(2026, 11, 23, 15, 50, 25)), ("after swap", dt.datetime(2026, 11, 23, 17, 2), dt.datetime(2026, 11, 25))):
        v = [(by[i]["AUFTRAG_EIN"]["t"] - p["belegt"]["t"]).total_seconds() for i, p in pairs.items()
             if p["station"] == s and p["kind"] == "from" and p["belegt"] and lo <= p["belegt"]["t"] < hi]
        print("   ", s, name, len(v), "min", hms(min(v)), "median", hms(st.median(v)), "max", hms(max(v)))

print("\ntray waits at the station until the lift picks it up (occupied -> picked up):")
for s in ("ST01", "ST02", "ST03"):
    for name, lo, hi in (("before swap", dt.datetime(2026, 11, 16), dt.datetime(2026, 11, 23, 15, 45)), ("after swap", dt.datetime(2026, 11, 23, 17, 2), dt.datetime(2026, 11, 25))):
        v = [(by[i]["LHM_AUF"]["t"] - p["belegt"]["t"]).total_seconds() for i, p in pairs.items()
             if p["station"] == s and p["kind"] == "from" and p["belegt"] and lo <= p["belegt"]["t"] < hi]
        print("   ", s, name, len(v), "min", hms(min(v)), "median", hms(st.median(v)), "max", hms(max(v)))
