#!/usr/bin/env python3
"""First round of checks on the lift logs. Prints only, changes nothing.
    python3 lift_checks.py | tee lift_checks.txt
"""
import collections
import datetime as dt
import statistics as st

from lift_read import ORDER_KINDS, load, orders

ev, _ = load()
o = orders(ev)
one = lambda d, k: d[k][0] if d[k] else None
sec = lambda a, b: int((b - a).total_seconds())

print("== 1. places and trays inside one order")
bad = []
for i, d in o.items():
    a, f, up, dn, fe = (one(d, k) for k in ORDER_KINDS)
    lh = {x["lhm"] for x in (a, f, up, dn, fe) if x}
    if len(lh) != 1:
        bad.append((i, "tray differs", lh))
    if up and up["info"] != a["q"]:
        bad.append((i, "picked up elsewhere", a["q"], up["info"]))
    if dn and dn["info"] != a["z"]:
        bad.append((i, "put down elsewhere", a["z"], dn["info"]))
    ts = [x["time"] for x in (a, f, up, dn, fe) if x]
    if ts != sorted(ts):
        bad.append((i, "times not in order", ts))
    if f and f["time"] < a["start"]:
        bad.append((i, "left before start time", a["start"], f["time"]))
print("   findings:", len(bad))
for b in bad:
    print("   ", b)

print("\n== 2. kinds of place, and the trips between them")
pl = lambda s: "station" if s.startswith("ST") else "shelf"
c = collections.Counter((pl(one(d, "AUFTRAG_EIN")["q"]), pl(one(d, "AUFTRAG_EIN")["z"])) for d in o.values())
print("  ", dict(c))
st_c = collections.Counter()
for d in o.values():
    a = one(d, "AUFTRAG_EIN")
    st_c[(a["q"] if pl(a["q"]) == "station" else "shelf", a["z"] if pl(a["z"]) == "station" else "shelf")] += 1
print("  ", dict(st_c))
slots = sorted({x for d in o.values() for x in (one(d, "AUFTRAG_EIN")["q"], one(d, "AUFTRAG_EIN")["z"])})
print("   places used:", len(slots), slots)
print("   trays used:", len({one(d, 'AUFTRAG_EIN')['lhm'] for d in o.values()}), sorted({one(d, 'AUFTRAG_EIN')['lhm'] for d in o.values()}))

print("\n== 3. order numbers: gaps and the order they arrive in")
ids = sorted(int(i) for i in o)
gaps = collections.Counter(b - a for a, b in zip(ids, ids[1:]))
print("   first", ids[0], "last", ids[-1], "span", ids[-1] - ids[0] + 1, "seen", len(ids), "not seen", ids[-1] - ids[0] + 1 - len(ids))
print("   step from one number to the next:", dict(sorted(gaps.items())))
arr = [int(e["id"]) for e in ev if e["kind"] == "AUFTRAG_EIN"]
print("   arrival not in number order:", sum(1 for a, b in zip(arr, arr[1:]) if b < a))
byday = collections.defaultdict(list)
for d in o.values():
    a = one(d, "AUFTRAG_EIN")
    byday[a["time"].date()].append(int(a["id"]))
for k, v in byday.items():
    v.sort()
    g = collections.Counter(b - a for a, b in zip(v, v[1:]))
    print("  ", k, "orders", len(v), "numbers", v[0], "-", v[-1], "steps", dict(sorted(g.items())))

print("\n== 4. tray chain: does each tray start where it was put down last?")
chain = collections.defaultdict(list)
for d in o.values():
    a = one(d, "AUFTRAG_EIN")
    up = one(d, "LHM_AUF")
    chain[a["lhm"]].append(((up or one(d, "FAHRT_START") or a)["time"], a["id"], a["q"], a["z"]))
breaks = 0
for lhm, v in sorted(chain.items()):
    v.sort()
    for x, y in zip(v, v[1:]):
        if x[3] != y[2]:
            breaks += 1
            print("    tray", lhm, "put down at", x[3], "by", x[1], x[0], "| next picked up at", y[2], "by", y[1], y[0])
print("   breaks:", breaks)

print("\n== 5. slots: is a tray ever put onto a place that holds another tray?")
where, occ, clash = {}, {}, 0
for lhm, v in chain.items():            # where each tray stood before its first trip
    occ[v[0][2]] = lhm
init = dict(occ)
print("   places the trays stood on at the start:", len(init))
moves = []
for d in o.values():
    up, dn = one(d, "LHM_AUF"), one(d, "LHM_AB")
    if up:
        moves.append((up["time"], up["seq"], "up", up["lhm"], up["info"], up["id"]))
    if dn:
        moves.append((dn["time"], dn["seq"], "dn", dn["lhm"], dn["info"], dn["id"]))
moves.sort(key=lambda m: m[1])
for tm, _, k, lhm, p, i in moves:
    if k == "up":
        if occ.get(p) != lhm:
            clash += 1
            print("    pick up", i, tm, "tray", lhm, "at", p, "but the place holds", occ.get(p))
        occ.pop(p, None)
    else:
        if p in occ:
            clash += 1
            print("    put down", i, tm, "tray", lhm, "at", p, "but the place holds", occ[p])
        occ[p] = lhm
print("   clashes:", clash)
print("   where the trays stand at the end of the last log:", dict(sorted(occ.items())))
