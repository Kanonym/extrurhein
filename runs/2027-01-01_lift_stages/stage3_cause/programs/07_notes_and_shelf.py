"""Step 7: maintenance notes as queries (template check, usable notes, searches that found nothing),
and a check of the shelf positions after the swap (a second hidden fault on the new PC?)."""
import openpyxl
from collections import defaultdict
from load import *

ws = openpyxl.load_workbook(BASE + "/Maintenance/Wartungsliste_2026_Lift.xlsx")["Lift"]
hd = [c.value for c in ws[1]]
rows = [dict(zip(hd, [c.value for c in r]), row=r[0].row) for r in ws.iter_rows(min_row=2) if any(c.value for c in r)]
print("Maintenance list: %d entries, assets: %s" % (len(rows), sorted({r["Anlage"] for r in rows})))
g = defaultdict(list)
for r in rows:
    g[(r["Was gemacht"] or "").strip()].append(r["row"])
print("  template check: %d different texts in %d entries; texts used more than once: %d" % (len(g), len(rows), sum(len(v) > 1 for v in g.values())))
print("  entries with a remark:", sum(bool(r["Bemerkung"]) for r in rows), "of", len(rows))
for words in (("Uhr", "Zeit", "zeit"), ("Zeitserver",), ("PC",), ("eingeschaltet",), ("Lichtschranke",), ("E-117",), ("Kette", "Motor")):
    hit = [r["row"] for r in rows if any(w in "%s %s" % (r["Was gemacht"], r["Bemerkung"]) for w in words)]
    print("  search %-26s -> rows %s" % ("/".join(words), hit))
for r in rows:
    print("  row %d: %s | %s | %s | %s" % (r["row"], r["Datum"], r["Was gemacht"], r["Wer"], r["Bemerkung"]))

log = lift_log()
print("\nLift log, words that never occur: ", {w: sum(w in "%s %s" % (r["ev"], r["info"]) for r in log) for w in ("E-101", "E-109", "E-117", "E-124", "E-131", "Zeit", "Uhr")})

print("\nShelf check: is each tray fetched from the shelf place where the lift last put it?")
where = {}
ok = bad = unknown = 0
okn = badn = 0
double = 0
for r in log:
    if r["ev"] == "LHM_AUF" and r["info"] not in PLACE:
        new = r["t"] > SWAP_OFF
        if r["lhm"] not in where:
            unknown += 1
        elif where[r["lhm"]] == r["info"]:
            ok += 1; okn += new
        else:
            bad += 1; badn += new; print("   different:", r)
        where[r["lhm"]] = None
    elif r["ev"] == "LHM_AB" and r["info"] not in PLACE:
        if r["info"] in [v for k, v in where.items() if v and k != r["lhm"]]:
            double += 1; print("   two trays in one place:", r)
        where[r["lhm"]] = r["info"]
print("   same place %d (since the swap %d), other place %d (since the swap %d), first fetch in the log without known place %d, two trays in one place %d" % (ok, okn, bad, badn, unknown, double))

print("\nTray and route of each order: lift log against FLS")
L = lift_orders(log); F = fls_orders()
w = sum(int(L[i]["lhm"]) != int(F[i]["kass"][1:]) for i in L)
rt = sum(PLACE.get(L[i]["q"], "PUFFER") != F[i]["von"] or PLACE.get(L[i]["z"], "PUFFER") != F[i]["nach"] for i in L)
st = sum(L[i]["start"] != F[i]["start"] for i in L)
print("   orders %d, other tray %d, other route %d, other start time %d" % (len(L), w, rt, st))
not_done = [i for i in L if "fertig" not in L[i]]
print("   orders in the lift log without FERTIG:", not_done)
