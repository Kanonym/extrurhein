"""The two orders that assembly needs on 24 November: where they stood when the data
ends, what is in line before them, and what moves back if they go first.
"""
from datetime import datetime

from read_files import STATIONS, bookings, plan, sheet, stops

P = plan()
B = bookings("FLS/Rueckmeldungen_KW48.csv")
S = stops("FLS/Stillstaende_KW48.csv")
_, T = sheet("Planung/Termine_offene_Auftraege.xlsx")
due = {r["FA-Nr"]: (r["Gebraucht am"], r["Linie"]) for r in T}
CHANGE = 10   # minutes per cassette change since the lift was released, see 02_lift.txt

print("Did the stations keep to the sequence of the plan?")
for s in STATIONS:
    pl = [r["fa"] for r in sorted((r for r in P if r["station"] == s), key=lambda r: r["Folge"])]
    ac = [r["FA-Nr"] for r in sorted((r for r in B if r["Station"] == s), key=lambda r: r["bis"])]
    same = sum(1 for a, b in zip(pl, ac) if a == b)
    print("  %-10s %d of %d booked jobs in exactly the planned order; next in the plan:" % (s, same, len(ac)),
          ", ".join("%s (needed %s)" % (x, due[x][0]) for x in pl[len(ac):]))
    last = max((r for r in S if r["Station"] == s), key=lambda r: r["bis"])
    print("             last stop line %d ended %s (%s, code %s), so a cassette was there from then on; last booked job ended %s" %
          (last["_line"], last["bis"].strftime("%H:%M"), last["Zustand"], last["Grund"], max(r["bis"] for r in B if r["Station"] == s).strftime("%H:%M")))

print("\nPlan rows of the two orders:")
for r in P:
    if r["fa"] in ("FA-209864", "FA-209868"):
        print("  row %d: %s, no. %d, %s %s, %d pieces" % (r["_line"], r["Platz"], r["Folge"], r["fa"], r["zeichnung"], r["Stück"]))
print("FA-209868 at Kantbank 2 or Schweissplatz 1 in Monday's plan:", [r["_line"] for r in P if r["fa"] == "FA-209868" and r["station"] != "LASER1"])

print("\nIf both go next at every station (worst case: nothing of them was started, a job has just begun at 06:45):")
t0 = 6 * 60 + 45
f = lambda m: "%02d:%02d" % (int(m) // 60, int(m) % 60)
free_k = t0 + 19.5 + CHANGE
k64 = free_k + 19.5
w64s = max(k64 + CHANGE, t0 + 19.5 + CHANGE)
w64 = w64s + 19.5
l68 = t0 + 21.0 + CHANGE + 21.0
k68s = max(l68 + CHANGE, k64 + CHANGE)
k68 = k68s + 19.5
w68s = max(k68 + CHANGE, w64 + CHANGE)
w68 = w68s + 19.5
print("  FA-209864: Kantbank 2 %s-%s, Schweissplatz 1 %s-%s" % (f(free_k), f(k64), f(w64s), f(w64)))
print("  FA-209868: Laser 1 %s-%s, Kantbank 2 %s-%s, Schweissplatz 1 %s-%s" % (f(t0 + 21 + CHANGE), f(l68), f(k68s), f(k68), f(w68s), f(w68)))
print("  break of the early shift (30 min per station) not included")

print("\nOpen steps, orders:", len(T), len({r["FA-Nr"] for r in T}))
print("Other open orders and dates:", sorted((v[0], k) for k, v in due.items() if k not in ("FA-209864", "FA-209868")))
