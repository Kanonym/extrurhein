"""Step 1: are the five clocks the same? One event seen by two systems gives the difference.

 A. Order accepted:   lift log AUFTRAG_EIN      against  FLS 'Angenommen'
 B. Order finished:   lift log FERTIG           against  FLS 'Fertig gemeldet'
 C. Tray taken away:  lift log PLATZ_FREI       against  machine 'Platz frei' / 'Kassette eingezogen'
 D. Tray pushed out:  lift log PLATZ_BELEGT     against  machine 'Kassette ausgeschoben'
 E. Machine against FLS, without the lift:  'Kassette ausgeschoben' against 'Gesendet' of the
    next order from that place (does not use the lift clock at all).
Difference = lift clock minus the other clock. Minus means: the lift clock is behind.
"""
from load import *

log = lift_log()
L = lift_orders(log)
F = fls_orders()
M = {m: machine(m) for m in PLACE.values()}


def phase(t):
    return "old PC" if t <= SWAP_OFF else "new PC"


def show(title, rows):
    print("\n" + title)
    print("  %-8s %5s %9s %9s %9s" % ("", "n", "smallest", "median", "largest"))
    for p in ("old PC", "new PC"):
        v = [d for ph, d in rows if ph == p]
        if v:
            s = describe(v)
            print("  %-8s %5d %8ds %8.0fs %8ds   (median %s min)" % (p, s["n"], s["min"], s["median"], s["max"], mmss(s["median"])))


print("Orders in lift log: %d   in FLS exports: %d   in both: %d" % (len(L), len(F), len(set(L) & set(F))))
print("only in lift log:", sorted(set(L) - set(F)), "  only in FLS:", sorted(set(F) - set(L)))

A = [(phase(L[i]["ein"]), secs(L[i]["ein"] - F[i]["acc"])) for i in L if "ein" in L[i] and i in F and F[i]["acc"]]
show("A. accepted: lift AUFTRAG_EIN minus FLS 'Angenommen'", A)
B = [(phase(L[i]["fertig"]), secs(L[i]["fertig"] - F[i]["done"])) for i in L if "fertig" in L[i] and i in F and F[i]["done"]]
show("B. finished: lift FERTIG minus FLS 'Fertig gemeldet'", B)

# C and D: match each lift event to the machine event of the same tray at the same place, nearest in time
# (window 15 minutes; a tray is not at the same place twice within 15 minutes).
for letter, ev, names in (("C", "PLATZ_FREI", ("Platz frei", "Kassette eingezogen")), ("D", "PLATZ_BELEGT", ("Kassette ausgeschoben",))):
    for st, m in PLACE.items():
        rows = []
        miss = 0
        for r in log:
            if r["ev"] != ev or r["info"] != st:
                continue
            k = str(int(r["lhm"]))
            c = [e for e in M[m] if e["kass"] == k and e["msg"] in names and abs(secs(e["t"] - r["t"])) < 900]
            if not c:
                miss += 1
                continue
            e = min(c, key=lambda e: abs(secs(e["t"] - r["t"]) - (0 if r["t"] <= SWAP_OFF else 250)))
            rows.append((phase(r["t"]), secs(r["t"] - e["t"])))
        show("%s. %s at %s (%s) minus machine %s" % (letter, ev, st, ENGLISH[m], "/".join(names)), rows)
        if miss:
            print("  no partner found:", miss)

print("\nE. Machines against FLS, the lift clock is not used: FLS 'Gesendet' minus 'Kassette ausgeschoben'")
print("   (bending press and welding place: the order for the finished tray goes out when the tray is pushed out)")
for m in ("KANT2", "SCHWEISS1"):
    for p, lo, hi in (("before swap", ts("16.11.2026 00:00:00"), SWAP_OFF), ("after swap", SWAP_ON, ts("25.11.2026 00:00:00"))):
        v = []
        for e in M[m]:
            if e["msg"] != "Kassette ausgeschoben" or not lo < e["t"] <= hi:
                continue
            c = [o for o in F.values() if o["von"] == m and o["kass"] == "K" + e["kass"] and -60 < secs(o["sent"] - e["t"]) < 3600 * 2]
            if c:
                v.append(secs(min(c, key=lambda o: abs(secs(o["sent"] - e["t"])))["sent"] - e["t"]))
        s = describe(v)
        print("  %-10s %-12s n=%3d  smallest %ds  median %.0fs  largest %ds" % (m, p, s["n"], s["min"], s["median"], s["max"]))

print("\nF. Difference A by hour on the new PC (does it creep, jump, or get corrected?)")
byh = {}
for i in L:
    if "ein" in L[i] and i in F and F[i]["acc"] and L[i]["ein"] > SWAP_ON:
        byh.setdefault(F[i]["acc"].strftime("%d.%m. %H"), []).append(secs(L[i]["ein"] - F[i]["acc"]))
for h, v in sorted(byh.items()):
    print("  %sh  n=%2d  smallest %ds  median %.0fs  largest %ds" % (h, len(v), min(v), median(v), max(v)))

print("\nG. Same by day on the old PC")
byd = {}
for i in L:
    if "ein" in L[i] and i in F and F[i]["acc"] and L[i]["ein"] <= SWAP_OFF:
        byd.setdefault(F[i]["acc"].strftime("%d.%m."), []).append(secs(L[i]["ein"] - F[i]["acc"]))
for h, v in sorted(byd.items()):
    print("  %s  n=%3d  smallest %ds  median %.0fs  largest %ds" % (h, len(v), min(v), median(v), max(v)))

print("\nH. Last order with the old PC, first order with the new PC")
ids = sorted(L, key=int)
for i in ids:
    if i in ("49354", "49355", "49356", "49357", "49360"):
        print("  TA-%s  lift AUFTRAG_EIN %s   FLS Angenommen %s   difference %ds" % (i, L[i]["ein"].strftime(FMT), F[i]["acc"].strftime(FMT), secs(L[i]["ein"] - F[i]["acc"])))
