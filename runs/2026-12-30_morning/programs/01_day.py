"""Monday 23 November 2026, sheet metal: freshness, matching, output against plan,
scrap, stops, OEE, money, open steps. Prints every figure with its filter.

Production day = the day on which the step was finished (Ende). Reason: the plan
for Monday lists the three steps that were started on Friday evening and finished
on Monday at 06:01, 06:08 and 06:13.
"""
from collections import Counter, defaultdict
from datetime import datetime, timedelta

from read_files import DAY, STATIONS, bookings, costs, plan, rates, sheet, stops

P = plan()
B47, B48 = bookings("FLS/Rueckmeldungen_KW47.csv"), bookings("FLS/Rueckmeldungen_KW48.csv")
S47, S48 = stops("FLS/Stillstaende_KW47.csv"), stops("FLS/Stillstaende_KW48.csv")
C, R = costs(), rates()
CUT = datetime(2026, 11, 23, 14, 0)   # shift change, from the sheet Schichtmodell

print("=== 1 Freshness")
for n, rows in (("Rueckmeldungen_KW47", B47), ("Rueckmeldungen_KW48", B48), ("Stillstaende_KW47", S47), ("Stillstaende_KW48", S48)):
    print("%-20s %4d rows, first start %s, last end %s" % (n, len(rows), min(r["von"] for r in rows), max(r["bis"] for r in rows)))
print("cells per row:", Counter(r["_cells"] for r in B47 + B48), Counter(r["_cells"] for r in S47 + S48))
print("KW48 days by Ende:", Counter(str(r["bis"].date()) for r in B48))

print("\n=== 2 Matching plan and bookings (station + order)")
pk = {(r["station"], r["fa"]): r for r in P}
bk = defaultdict(list)
for r in B48:
    bk[(r["Station"], r["FA-Nr"])].append(r)
print("plan rows", len(P), "distinct keys", len(pk), "| booking rows Monday", len(B48), "distinct keys", len(bk))
print("double bookings:", [k for k, v in bk.items() if len(v) > 1])
print("booked, not in plan:", [k for k in bk if k not in pk])
notdone = [r for r in P if (r["station"], r["fa"]) not in bk]
print("in plan, not booked:", len(notdone))
bad = [(k, pk[k]["zeichnung"], v[0]["Zeichnung"], pk[k]["Stück"], v[0]["gut"] + v[0]["aus"]) for k, v in bk.items()
       if pk[k]["zeichnung"] != v[0]["Zeichnung"] or pk[k]["Benennung"] != v[0]["Benennung"] or pk[k]["Stück"] != v[0]["gut"] + v[0]["aus"]]
print("matched steps where drawing, name or pieces (good + scrap) differ:", bad)
old = {(r["Station"], r["FA-Nr"]) for r in B47}
print("Monday's steps already booked in week 47:", [k for k in bk if k in old])

print("\n=== 3 Output against plan")
tot = Counter()
for s in STATIONS:
    pp = [r for r in P if r["station"] == s]
    bb = [r for r in B48 if r["Station"] == s]
    early = [r for r in bb if r["bis"] <= CUT]
    pe, pl = [r for r in pp if r["Schicht"] == "Früh"], [r for r in pp if r["Schicht"] == "Spät"]
    done = {r["FA-Nr"] for r in bb}
    de, dl = [r for r in pe if r["fa"] in done], [r for r in pl if r["fa"] in done]
    g, a, plpc = sum(r["gut"] for r in bb), sum(r["aus"] for r in bb), sum(r["Stück"] for r in pp)
    print("%-10s steps %d of %d | good pieces %d of %d (%d), scrap %d | early list %d/%d done, late list %d/%d done | ended by 14:00: %d" %
          (s, len(bb), len(pp), g, plpc, g - plpc, a, len(de), len(pe), len(dl), len(pl), len(early)))
    print("           first end %s %s, last end %s %s" % (bb[0]["FA-Nr"], min(r["bis"] for r in bb), bb[-1]["FA-Nr"], max(r["bis"] for r in bb)))
    for k, v in (("steps_done", len(bb)), ("steps_plan", len(pp)), ("good", g), ("scrap", a), ("pieces_plan", plpc),
                 ("early_done", len(de)), ("early_plan", len(pe)), ("late_done", len(dl)), ("late_plan", len(pl)), ("by14", len(early))):
        tot[k] += v
print("total", dict(tot), "%.1f %% of steps" % (100 * tot["steps_done"] / tot["steps_plan"]))
print("early list steps with their end time after 14:00:",
      [(r["station"], r["fa"], str(bk[(r["station"], r["fa"])][0]["bis"])) for r in P if r["Schicht"] == "Früh" and bk[(r["station"], r["fa"])][0]["bis"] > CUT])
print("late list steps ended by 14:00:",
      [(r["station"], r["fa"]) for r in P if r["Schicht"] == "Spät" and (r["station"], r["fa"]) in bk and bk[(r["station"], r["fa"])][0]["bis"] <= CUT])

print("\nPieces by product and station (good / plan):")
for n in ("Grundrahmen", "Abzugsrahmen", "Schutzverkleidung", "Kalibriertank"):
    print("  %-18s" % n, " | ".join("%s %d/%d" % (s, sum(r["gut"] for r in B48 if r["Station"] == s and r["Benennung"] == n),
                                               sum(r["Stück"] for r in P if r["station"] == s and r["Benennung"] == n)) for s in STATIONS))

print("\n=== 4 Steps of Monday's plan not finished")
_, T = sheet("Planung/Termine_offene_Auftraege.xlsx")
inv = {"LASER1": "LASER1", "KANT2": "KANT2", "SCHWEISS1": "SCHWEISS1"}
topen = {(r["Nächster Platz"], r["FA-Nr"]): r for r in T}
print("list of open orders: rows", len(T), "same set as plan minus bookings:", set(topen) == {(r["station"], r["fa"]) for r in notdone})
for r in sorted(notdone, key=lambda r: (topen[(r["station"], r["fa"])]["Gebraucht am"][:2], r["station"])):
    t = topen[(r["station"], r["fa"])]
    print("  needed %s line %s | %s %s %s, %d pieces | open at %s (plan row %d, no. %d) | %s | list row %d" %
          (t["Gebraucht am"], t["Linie"], r["fa"], t["Zeichnung"], t["Benennung"], r["Stück"], r["station"], r["_line"], r["Folge"], t["Bemerkung"], t["_line"]))
print("where the two urgent orders were booked on Monday:")
for r in B48:
    if r["FA-Nr"] in ("FA-209864", "FA-209868"):
        print("  ", r["_file"], "line", r["_line"], r["_raw"])
print("due dates:", Counter(r["Gebraucht am"] for r in T), Counter((r["Gebraucht am"], r["Linie"]) for r in T))

print("\n=== 5 Scrap")
cost = 0
for r in B48:
    if r["aus"]:
        c = C[r["Zeichnung"]]
        cost += r["aus"] * c[0]
        print("  line %d %s %s %s: %d scrap of %d, '%s', ended %s | standard cost %.2f (SAP line %d) = %.2f EUR" %
              (r["_line"], r["Station"], r["FA-Nr"], r["Zeichnung"], r["aus"], r["gut"] + r["aus"], r["Grund"], r["bis"].strftime("%H:%M"), c[0], c[1], r["aus"] * c[0]))
print("scrap pieces %d, at standard cost %.2f EUR" % (sum(r["aus"] for r in B48), cost))
bend = [r for r in B48 if r["Station"] == "KANT2" and r["aus"]]
print("at KANT2: %d pieces, %.2f EUR" % (sum(r["aus"] for r in bend), sum(r["aus"] * C[r["Zeichnung"]][0] for r in bend)))
print("the same orders at welding (good booked) against good from bending:")
for r in bend:
    w = bk.get(("SCHWEISS1", r["FA-Nr"]))
    print("  %s bending good %d scrap %d -> welding good %s (line %s)" % (r["FA-Nr"], r["gut"], r["aus"], w[0]["gut"] if w else None, w[0]["_line"] if w else None))

print("\n=== 6 Stops recorded on Monday")
print("rows", len(S48), "minutes", sum(r["min"] for r in S48), "flags", Counter(r["flag"] for r in S48))
print("stated minus (end - start):", Counter(r["min"] - r["diff"] for r in S48))
print("events whose span lies outside Monday 06:00-22:00:", [r["_line"] for r in S48 if r["von"].date() != DAY or r["bis"].date() != DAY])
by = defaultdict(lambda: [0, 0])
for r in S48:
    k = (r["Grund"], r["Text"] or "(no text)")
    by[k][0] += 1
    by[k][1] += r["min"]
print("by minutes:")
for k, v in sorted(by.items(), key=lambda x: -x[1][1]):
    print("  %-40s %2d events %4d min" % (k, v[0], v[1]))
print("by frequency:")
for k, v in sorted(by.items(), key=lambda x: -x[1][0]):
    print("  %-40s %2d events %4d min" % (k, v[0], v[1]))
un = [r for r in S48 if r["Grund"] == "99"]
print("without usable reason (99, no text): %d of %d events (%.0f %%), %d of %d min (%.0f %%), first %s last %s" %
      (len(un), len(S48), 100 * len(un) / len(S48), sum(r["min"] for r in un), sum(r["min"] for r in S48),
       100 * sum(r["min"] for r in un) / sum(r["min"] for r in S48), min(r["von"] for r in un), max(r["bis"] for r in un)))
for s in STATIONS:
    print("  %-10s" % s, {k: (sum(1 for r in S48 if r["Station"] == s and r["Grund"] == k), sum(r["min"] for r in S48 if r["Station"] == s and r["Grund"] == k)) for k in sorted({r["Grund"] for r in S48})},
          "all", sum(r["min"] for r in S48 if r["Station"] == s))
lift = [r for r in S48 if r["Grund"] in ("40", "99")]
print("40 and 99 together: %d events, %d min of %d = %.0f %%" % (len(lift), sum(r["min"] for r in lift), sum(r["min"] for r in S48), 100 * sum(r["min"] for r in lift) / sum(r["min"] for r in S48)))

print("\n=== 7 Money (machine hour rates 2026, released by Finance)")
print(R)
for g in ("40", "99", "12", "17", "18"):
    e = sum(r["min"] / 60 * R[r["Station"]][0] for r in S48 if r["Grund"] == g)
    print("  reason %s: %.2f EUR" % (g, e))
print("  all stops: %.2f EUR" % sum(r["min"] / 60 * R[r["Station"]][0] for r in S48))

print("\n=== 8 OEE per station")
PLANNED = 2 * 8 * 60 - 2 * 30
print("planned time per station = 2 shifts x 8 h - 2 breaks x 30 min =", PLANNED, "min")
for s in STATIONS:
    bb = [r for r in B48 if r["Station"] == s]
    down = sum(r["min"] for r in S48 if r["Station"] == s)
    std = {r["std"] for r in P if r["station"] == s}
    assert len(std) == 1
    std = std.pop()
    run = PLANNED - down
    a, p = run / PLANNED, len(bb) * std / run
    g, x = sum(r["gut"] for r in bb), sum(r["aus"] for r in bb)
    q = g / (g + x)
    print("  %-10s stops %d -> run time %d | A %.1f %% | P %d steps x %.1f min / %d = %.1f %% | Q %d/(%d+%d) = %.1f %% | OEE %.1f %%" %
          (s, down, run, 100 * a, len(bb), std, run, 100 * p, g, g, x, 100 * q, 100 * a * p * q))
