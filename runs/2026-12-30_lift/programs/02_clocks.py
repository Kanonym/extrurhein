# Compares the clocks: FLS, three stations and the lift, before and after the PC swap on 23.11.
from lib import *
import collections
O = fls(); L = lift(); S = stations()
byid = {o["id"]: o for o in O}
print("FLS orders:", len(O), "| unique ids:", len(byid), "| lift lines:", len(L), "| station lines:", len(S))
print("Orders with an entry in the FLS column 'Meldung':", [(o["id"], o["msg"], str(o["start"])) for o in O if o["msg"]])
print("Orders in FLS without AUFTRAG_EIN in the lift log:", sorted(set(byid) - {e["id"] for e in L if e["ev"] == "AUFTRAG_EIN"}))
print("AUFTRAG_EIN in the lift log without an FLS order:", sorted({e["id"] for e in L if e["ev"] == "AUFTRAG_EIN"} - set(byid)))

# does each lift line belong to the old or the new PC? order of lines in the file decides
new = False
for e in L:
    if e["file"] == "LiftControl_20261123.log" and e["line"] >= 964: new = True
    e["pc"] = "new" if new else "old"

print("\nA. Same order, two clocks: FLS 'Angenommen' minus lift AUFTRAG_EIN")
offs = collections.defaultdict(list); rows = []
for e in L:
    if e["ev"] == "AUFTRAG_EIN":
        o = byid[e["id"]]
        d = sec(o["acc"] - e["t"]); offs[e["pc"]].append(d); rows.append((o["acc"], d, e["id"], e["pc"], e["file"], e["line"]))
for k in ("old", "new"): print(" ", k, "PC:", summ(offs[k]))
print("\nB. Same order: FLS 'Fertig gemeldet' minus lift FERTIG")
offs2 = collections.defaultdict(list)
for e in L:
    if e["ev"] == "FERTIG" and byid[e["id"]]["done"]:
        offs2[e["pc"]].append(sec(byid[e["id"]]["done"] - e["t"]))
for k in ("old", "new"): print(" ", k, "PC:", summ(offs2[k]))
print("  old PC values:", collections.Counter(offs2["old"]))
print("  new PC values:", sorted(collections.Counter(offs2["new"]).items()))

print("\nC. Same cassette, two clocks: station 'Kassette ausgeschoben' minus lift PLATZ_BELEGT")
st_out = collections.defaultdict(list)
for s in S: st_out[(s["platz"], s["kas"], s["msg"])].append(s)
def nearest(platz, kas, msg, when, lo, hi):
    c = [s for s in st_out[(platz, kas, msg)] if lo <= sec(s["t"] - when) <= hi]
    return min(c, key=lambda s: abs(sec(s["t"] - when))) if c else None
for place in ("LASER1", "KANT2", "SCHWEISS1"):
    r = collections.defaultdict(list); miss = 0
    for e in L:
        if e["ev"] == "PLATZ_BELEGT" and PLACE[e["ang"]] == place:
            s = nearest(place, e["kas"], "Kassette ausgeschoben", e["t"], -60, 900)
            if s: r[e["pc"]].append(sec(s["t"] - e["t"]))
            else: miss += 1
    print(" ", place, "| old PC:", summ(r["old"]), "| new PC:", summ(r["new"]), "| without partner:", miss)

print("\nD. Control: station clocks against the FLS clock, no lift involved")
print("   FLS 'Gesendet' of the pick-up order minus station 'Kassette ausgeschoben' (KANT2, SCHWEISS1) by day")
for place in ("KANT2", "SCHWEISS1", "LASER1"):
    r = collections.defaultdict(list)
    for o in O:
        if o["von"] == place:
            s = nearest(place, o["kas"], "Kassette ausgeschoben", o["sent"], -30, 5) if place != "LASER1" else None
            if s: r[o["sent"].date()].append(sec(o["sent"] - s["t"]))
    for d in sorted(r): print("  ", place, d, summ(r[d]))
print("   LASER1: FLS 'Gesendet' minus station 'Start FA-...' (order goes out while the laser is cutting)")
r = collections.defaultdict(list)
starts = [s for s in S if s["platz"] == "LASER1" and s["msg"].startswith("Start")]
for o in O:
    if o["von"] == "LASER1":
        c = [s for s in starts if s["kas"] == o["kas"] and s["t"] <= o["sent"]]
        if c: r[o["sent"].date()].append(sec(o["sent"] - max(c, key=lambda s: s["t"])["t"]))
for d in sorted(r): print("  ", d, summ(r[d]))

print("\nE. Lift clock: FAHRT_START minus START of the order (both as the lift sees them)")
start = {e["id"]: e for e in L if e["ev"] == "AUFTRAG_EIN"}
early = 0; hist = collections.defaultdict(collections.Counter)
for e in L:
    if e["ev"] == "FAHRT_START":
        d = sec(e["t"] - byid[e["id"]]["start"])
        early += d < 0
        hist[e["pc"]]["0 s" if d == 0 else "1..60 s" if d <= 60 else "61..180 s" if d <= 180 else "181..600 s" if d <= 600 else ">600 s"] += 1
print("  trips started before their start time on the lift clock:", early)
for k in ("old", "new"): print(" ", k, "PC:", dict(hist[k]), "sum", sum(hist[k].values()))
