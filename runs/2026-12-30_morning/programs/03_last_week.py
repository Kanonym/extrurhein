"""Monday 23 November against the days of last week, from the same exports.
Output (steps and pieces), stops, scrap, OEE per station and day; scrap at
Kantbank 2 by day, by product and by shift; and what welding booked for orders
that had scrap at bending.
No plan for last week is in the folder, so output against plan has no earlier day.
"""
from collections import Counter, defaultdict
from datetime import date

from read_files import DAY, STATIONS, bookings, costs, stops

B = bookings("FLS/Rueckmeldungen_KW47.csv") + bookings("FLS/Rueckmeldungen_KW48.csv")
S = stops("FLS/Stillstaende_KW47.csv") + stops("FLS/Stillstaende_KW48.csv")
C = costs()
STD = {"LASER1": 21.0, "KANT2": 19.5, "SCHWEISS1": 19.5}
days = sorted({r["bis"].date() for r in B})

print("Stops whose minutes cannot be used:")
for r in S:
    if r["flag"]:
        print("  %s line %d  %s  -> %s, %d min stated, not counted in the minutes" % (r["_file"], r["_line"], r["_raw"], r["flag"], r["min"]))

print("\nDay         steps  good  scrap  scrap EUR  stop events  stop min | steps, scrap, stop min, A, P, Q, OEE per station")
agg = {}
for d in days:
    bb = [r for r in B if r["bis"].date() == d]
    ss = [r for r in S if r["von"].date() == d]
    mins = sum(r["min"] for r in ss if not r["flag"])
    eur = sum(r["aus"] * C[r["Zeichnung"]][0] for r in bb)
    line = []
    for s in STATIONS:
        b = [r for r in bb if r["Station"] == s]
        m = sum(r["min"] for r in ss if r["Station"] == s and not r["flag"])
        run = 900 - m
        g, x = sum(r["gut"] for r in b), sum(r["aus"] for r in b)
        a, p, q = run / 900, len(b) * STD[s] / run, g / (g + x)
        agg[(d, s)] = (len(b), x, m, a, p, q, a * p * q)
        line.append("%s %d, %d, %d, %.0f, %.0f, %.0f, %.0f" % (s, len(b), x, m, 100 * a, 100 * p, 100 * q, 100 * a * p * q))
    agg[d] = (len(bb), sum(r["gut"] for r in bb), sum(r["aus"] for r in bb), eur, len(ss), mins)
    print("%s  %5d %5d %6d %10.2f %12d %9d | %s" % ((d,) + agg[d] + (" | ".join(line),)))
wk = [d for d in days if d < DAY]
print("average of last week's %d days: steps %.1f, good %.0f, scrap %.1f, scrap EUR %.2f, stop min %.0f" %
      ((len(wk),) + tuple(sum(agg[d][i] for d in wk) / len(wk) for i in (0, 1, 2, 3, 5))))
print("range last week: steps %d-%d, scrap %d-%d, stop min %d-%d" % (
    min(agg[d][0] for d in wk), max(agg[d][0] for d in wk), min(agg[d][2] for d in wk), max(agg[d][2] for d in wk), min(agg[d][5] for d in wk), max(agg[d][5] for d in wk)))
for s in STATIONS:
    print("  %-10s OEE last week %.0f-%.0f %%, average %.1f %%, Monday %.1f %%" % (s, 100 * min(agg[(d, s)][6] for d in wk), 100 * max(agg[(d, s)][6] for d in wk),
                                                                       100 * sum(agg[(d, s)][6] for d in wk) / len(wk), 100 * agg[(DAY, s)][6]))

print("\nAll scrap bookings, both weeks")
for r in B:
    if r["aus"]:
        print("  %s line %3d  %s %-9s %s %-17s scrap %d of %2d  %s" % (r["_file"][-8:-4], r["_line"], r["bis"].strftime("%d.%m. %H:%M"), r["Station"], r["Zeichnung"], r["Benennung"], r["aus"], r["gut"] + r["aus"], r["Grund"]))

print("\nKantbank 2, 'Winkel außer Toleranz' per day")
for d in days:
    b = [r for r in B if r["Station"] == "KANT2" and r["bis"].date() == d]
    e = [r for r in b if r["bis"].hour < 14 or (r["bis"].hour == 14 and r["bis"].minute == 0)]
    print("  %s: %2d pieces of %3d in %d of %d orders | early shift %d, late shift %d" % (
        d, sum(r["aus"] for r in b), sum(r["gut"] + r["aus"] for r in b), sum(1 for r in b if r["aus"]), len(b),
        sum(r["aus"] for r in e), sum(r["aus"] for r in b) - sum(r["aus"] for r in e)))
print("  by product:", {n: sum(r["aus"] for r in B if r["Station"] == "KANT2" and r["Benennung"] == n) for n in sorted({r["Benennung"] for r in B})})
cov = [r for r in B if r["Station"] == "KANT2" and r["Benennung"] == "Schutzverkleidung" and r["bis"].date() == DAY]
print("  covers (Schutzverkleidung) bent on Monday, in order:")
for r in cov:
    print("    line %d %s-%s %s %s good %d scrap %d" % (r["_line"], r["von"].strftime("%H:%M"), r["bis"].strftime("%H:%M"), r["FA-Nr"], r["Zeichnung"], r["gut"], r["aus"]))
print("  stops with code 17 (angle readjusted) at KANT2:", [(str(r["von"]), r["min"]) for r in S if r["Station"] == "KANT2" and r["Grund"] == "17"])
print("  tool changes (12) at KANT2:", [(str(r["von"]), r["min"]) for r in S if r["Station"] == "KANT2" and r["Grund"] == "12"])

print("\nOrders with scrap at bending: what did welding book as good?")
w = {r["FA-Nr"]: r for r in B if r["Station"] == "SCHWEISS1"}
full = miss = cut = 0
for r in B:
    if r["Station"] == "KANT2" and r["aus"]:
        x = w.get(r["FA-Nr"])
        if not x:
            miss += 1
            continue
        t = x["gut"] + x["aus"]
        if t == r["gut"] + r["aus"]:
            full += 1
        elif t == r["gut"]:
            cut += 1
        print("  %s bending %s good %2d scrap %d | welding %s good %2d scrap %d" % (r["FA-Nr"], r["bis"].strftime("%d.%m. %H:%M"), r["gut"], r["aus"], x["bis"].strftime("%d.%m. %H:%M"), x["gut"], x["aus"]))
print("  welding booked the full order: %d, only the good ones: %d, not welded yet: %d" % (full, cut, miss))
l = {r["FA-Nr"]: r for r in B if r["Station"] == "LASER1"}
k = {r["FA-Nr"]: r for r in B if r["Station"] == "KANT2"}
full = other = 0
for r in l.values():
    if r["aus"]:
        n = k.get(r["FA-Nr"])
        if n:
            if n["gut"] + n["aus"] == r["gut"] + r["aus"]:
                full += 1
            else:
                other += 1
print("  the same check laser -> bending: full order booked %d, less %d" % (full, other))
