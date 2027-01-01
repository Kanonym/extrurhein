#!/usr/bin/env python3
"""Output per week for CNC 1, 2, 3; time without a job; work waiting in front of each machine.

Counting unit: one work order finished at the machine. The files hold no piece counts.
Finish time
  CNC 3: end of the program in the machine log (plant time).
  CNC 1, CNC 2: no machine log, so the earliest of own log-off, log-on of the next job on the same machine,
                first booking of the same work order at a later station (log-offs are often made at shift end).
"""
import csv, json
from collections import Counter, defaultdict, OrderedDict
from datetime import datetime, timedelta, date, time
from pathlib import Path

IT = Path("/srv/desk/d/Factory_files/IT")
NOW = datetime(2026, 11, 20, 14, 0)
CHANGE = datetime(2026, 10, 25, 3, 0)
plant = lambda t: t - timedelta(minutes=7 if t < CHANGE else 67)
P = lambda t: t.strftime("%a %d.%m. %H:%M") if t else "-"
MON = {k: date(2026, 10, 5) + timedelta(weeks=k - 41) for k in range(41, 48)}
week = lambda t: t.isocalendar()[1]
cut = lambda k: datetime.combine(MON[k] + timedelta(days=4), time(14, 0))

ap = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Arbeitspakete.csv").open(encoding="ascii", newline=""), delimiter=";"))
bk = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Buchungen_20261005_20261120_ohne_Personal.csv").open(encoding="ascii", newline=""), delimiter=";"))
for i, r in enumerate(bk): r["t"] = datetime.strptime(r["Buchung"], "%d.%m.%Y %H:%M"); r["i"] = i + 2
# one job of CNC 3 was booked to BAZ1, although it was logged on at the CNC 3 terminal and the CNC 3 log shows it running
fixed = [r for r in bk if r["Platz"] == "BAZ1" and r["Terminal"] == "T09"]
for r in fixed: r["Platz"] = "BAZ3"
print("bookings moved from BAZ1 to BAZ3:", [(r["i"], r["Buchung"], r["FA-Nr"], r["Bezeichnung"], r["Art"], r["Terminal"]) for r in fixed])
draw = {r["FA-Nr"]: r["Zeichnung"] for r in ap}
order = {r["FA-Nr"]: r["Auftrag"] for r in ap}
byfa = defaultdict(list)
for r in bk: byfa[r["FA-Nr"]].append(r)

# --- CNC 1 and CNC 2 from the bookings
def jobs(m):
    an = [r for r in bk if r["Platz"] == m and r["Art"] == "AN"]
    out = []
    for i, a in enumerate(an):
        ab = [r["t"] for r in byfa[a["FA-Nr"]] if r["Platz"] == m and r["Art"] == "AB" and r["t"] >= a["t"]]
        later = [r["t"] for r in byfa[a["FA-Nr"]] if r["Platz"] != m and r["t"] >= a["t"] and r["i"] > a["i"]]
        nxt = an[i + 1]["t"] if i + 1 < len(an) else None
        c = [x for x in ((min(ab), "own log-off") if ab else None, (nxt, "next job") if nxt else None, (min(later), "next station") if later else None) if x]
        # the next job only ends this one if there is any other sign that this one is finished
        if not ab and not later: c = []
        end, how = min(c) if c else (None, "running")
        out.append(dict(fa=a["FA-Nr"], bez=a["Bezeichnung"], start=a["t"], end=end, how=how, ab=min(ab) if ab else None))
    return out
J = {"CNC 1": jobs("BAZ1"), "CNC 2": jobs("DZ2")}
# jobs that were already on a machine when the export starts
for m, k in (("DZ2", "CNC 2"),):
    for r in bk:
        if r["Platz"] == m and r["Art"] == "AB" and not any(x["Platz"] == m and x["Art"] == "AN" for x in byfa[r["FA-Nr"]]):
            first = J[k][0]["start"]
            later = [x["t"] for x in byfa[r["FA-Nr"]] if x["Platz"] != m]
            J[k].insert(0, dict(fa=r["FA-Nr"], bez=r["Bezeichnung"], start=None, end=min([r["t"], first] + later), how="before export start", ab=r["t"]))
# CNC 1: was anything running before the first log-on?
print("CNC 1 log-offs without a log-on:", [(r["FA-Nr"], r["Buchung"]) for r in bk if r["Platz"] == "BAZ1" and r["Art"] == "AB" and not any(x["Platz"] == "BAZ1" and x["Art"] == "AN" for x in byfa[r["FA-Nr"]])])

# --- CNC 3 from the log
rows = []
for f in sorted((IT / "Machine data").glob("BAZ3_LOG_2026_KW*.csv")):
    for r in csv.DictReader(f.open(encoding="latin-1", newline=""), delimiter=";"):
        rows.append((plant(datetime.strptime(r["ZEIT"], "%d.%m.%Y %H:%M:%S")), r["PRG"], r["ST"], float(r["AI_016"].replace(",", "."))))
runs = []
for t, prg, st, rpm in rows:
    if st == "2" and runs and runs[-1]["prg"] == prg and runs[-1]["open"]: runs[-1]["end"] = t; runs[-1]["n"] += 1
    elif st == "2": runs.append(dict(prg=prg, start=t, end=t, n=1, open=True))
    elif runs: runs[-1]["open"] = False
an3 = [r for r in bk if r["Terminal"] == "T09" and r["Art"] == "AN"]
runs[0]["fa"], runs[0]["bez"] = "FA-204494", "Werkzeugkopf"
for x, a in zip(runs[1:], an3): x["fa"], x["bez"] = a["FA-Nr"], a["Bezeichnung"]
last = runs[-1]
J["CNC 3"] = [dict(fa=x["fa"], bez=x["bez"], start=x["start"], end=None if x is last else x["end"] + timedelta(minutes=1), how="machine log" if x is not last else "running", prg=x["prg"], n=x["n"]) for x in runs]

print()
print("work orders finished per week (CNC 3: first runs only), full week and up to Friday 14:00")
tab = {}
for m in ("CNC 1", "CNC 2", "CNC 3"):
    js = [j for j in J[m] if j["end"] and not j.get("prg", "").endswith("_NA")]
    full = Counter(week(j["end"]) for j in js)
    part = Counter(week(j["end"]) for j in js if j["end"] <= cut(week(j["end"])))
    tab[m] = (full, part)
    print(m, "full week", [full[k] for k in MON], "| up to Fri 14:00", [part[k] for k in MON], "| average of weeks 41-46 up to Fri 14:00: %.1f" % (sum(part[k] for k in range(41, 47)) / 6), "| full: %.1f" % (sum(full[k] for k in range(41, 47)) / 6))
    for b in sorted({j["bez"] for j in js}):
        print("      %-14s" % b, [sum(1 for j in js if j["bez"] == b and week(j["end"]) == k and j["end"] <= cut(k)) for k in MON], "full", [sum(1 for j in js if j["bez"] == b and week(j["end"]) == k) for k in MON])
print("how the finish was found, CNC 1:", Counter(j["how"] for j in J["CNC 1"]), "CNC 2:", Counter(j["how"] for j in J["CNC 2"]))

print()
print("returns to the machine after the measuring room: CNC 1", sum(c > 1 for c in Counter(j["fa"] for j in J["CNC 1"]).values()), "| CNC 2", sum(c > 1 for c in Counter(j["fa"] for j in J["CNC 2"]).values()), "| CNC 3", sum(c > 1 for c in Counter(j["fa"] for j in J["CNC 3"]).values()))
print("measured more than once, by part:", Counter(byfa[fa][0]["Bezeichnung"] for fa in byfa if sum(1 for r in byfa[fa] if r["Platz"] == "MESSR" and r["Art"] == "AN") > 1))

print()
print("shift time 06:00-22:00 Mon-Fri without a booked job (finish as above)")
def shift_minutes(a, b):
    tot = 0; d = a.date()
    while d <= b.date():
        if d.weekday() < 5:
            s, e = datetime.combine(d, time(6, 0)), datetime.combine(d, time(22, 0))
            lo, hi = max(a, s), min(b, e)
            if hi > lo: tot += (hi - lo).total_seconds() / 60
        d += timedelta(days=1)
    return tot
gaps = {}
for m in ("CNC 1", "CNC 2"):
    g = []
    js = J[m]
    cur = datetime(2026, 10, 5, 6, 0) if js[0]["start"] else js[0]["end"]
    for j in js:
        if j["start"] is None: cur = j["end"]; continue
        if j["start"] > cur and shift_minutes(cur, j["start"]) > 0: g.append((cur, j["start"]))
        cur = max(cur, j["end"] or NOW)
    if cur < NOW: g.append((cur, NOW))
    gaps[m] = g
    for k in MON:
        a, b = datetime.combine(MON[k], time(6, 0)), cut(k)
        mins = sum(shift_minutes(max(x, a), min(y, b)) for x, y in g if min(y, b) > max(x, a))
        big = [(P(x), P(y), "%.1f h" % (shift_minutes(x, y) / 60)) for x, y in g if a <= y and x <= b and shift_minutes(x, y) >= 60]
        print(m, "week", k, "without a job %.1f h of 72.0 h up to Fri 14:00" % (mins / 60), "| gaps of 1 h or more:", big)

print()
print("work waiting in front of each machine: previous station finished, machine not started")
prev = {"CNC 1": ("ROBSW", "WE"), "CNC 2": ("WE",), "CNC 3": ("WE",)}
plz = {"CNC 1": "BAZ1", "CNC 2": "DZ2", "CNC 3": "BAZ3"}
bezs = {"CNC 1": {"Kopfflansch", "Grundrahmen", "Abzugsrahmen"}, "CNC 2": {"Zylinder", "Schnecke"}, "CNC 3": {"Werkzeugkopf", "Dornhalter"}}
ready = defaultdict(list)
for m in plz:
    for fa, rr in byfa.items():
        if rr[0]["Bezeichnung"] not in bezs[m]: continue
        pv = "ROBSW" if rr[0]["Bezeichnung"] in ("Grundrahmen", "Abzugsrahmen") else "WE"
        ab = [r["t"] for r in rr if r["Platz"] == pv and r["Art"] == "AB"]
        an = [r["t"] for r in rr if r["Platz"] == plz[m] and r["Art"] == "AN"]
        ready[m].append(dict(fa=fa, bez=rr[0]["Bezeichnung"], ready=min(ab) if ab else None, start=min(an) if an else None, prev=pv))
def waiting(m, t): return [x for x in ready[m] if x["ready"] and x["ready"] <= t and (x["start"] is None or x["start"] > t)]
for m in plz:
    w = waiting(m, NOW)
    print(m, "waiting now:", len(w), [(x["fa"], draw.get(x["fa"], "-"), x["bez"], order.get(x["fa"], "-"), "ready " + P(x["ready"])) for x in sorted(w, key=lambda x: x["ready"])])
    print("    queue on Mondays 06:00:", [len(waiting(m, datetime.combine(MON[k], time(6, 0)))) for k in MON], "| on Fridays 14:00:", [len(waiting(m, cut(k))) for k in MON])
print()
print("what was waiting for CNC 1 while it had no job (gaps of 3 h or more)")
for x, y in gaps["CNC 1"]:
    if shift_minutes(x, y) >= 180:
        w = waiting("CNC 1", x)
        nextready = sorted([r["ready"] for r in ready["CNC 1"] if r["ready"] and x < r["ready"] <= y])
        print(P(x), "to", P(y), "%.1f h" % (shift_minutes(x, y) / 60), "| waiting at the start:", [(r["fa"], r["bez"], P(r["ready"]), "started " + P(r["start"])) for r in w], "| became ready in the gap:", [P(t) for t in nextready])
json.dump({m: [{k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in j.items()} for j in J[m]] for m in J}, open("/srv/desk/d/scratch/jobs.json", "w"), indent=0)
