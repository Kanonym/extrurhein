#!/usr/bin/env python3
"""CNC 3: match every program run in the machine log to a booking, measure the clock offset, and find what the bookings get wrong."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

IT = Path("/srv/desk/d/Factory_files/IT")
num = lambda s: float(s.replace(",", "."))
P = lambda t: t.strftime("%a %d.%m. %H:%M")

ap = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Arbeitspakete.csv").open(encoding="ascii", newline=""), delimiter=";"))
bk = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Buchungen_20261005_20261120_ohne_Personal.csv").open(encoding="ascii", newline=""), delimiter=";"))
for r in bk: r["t"] = datetime.strptime(r["Buchung"], "%d.%m.%Y %H:%M")
draw = {r["FA-Nr"]: r["Zeichnung"].replace("-", "") for r in ap}

rows = []
for f in sorted((IT / "Machine data").glob("BAZ3_LOG_2026_KW*.csv")):
    for r in csv.DictReader(f.open(encoding="latin-1", newline=""), delimiter=";"):
        rows.append((datetime.strptime(r["ZEIT"], "%d.%m.%Y %H:%M:%S"), r["PRG"], r["ST"], num(r["AI_016"])))
runs = []
for t, prg, st, rpm in rows:
    if st != "2":
        if runs: runs[-1]["closed"] = True
        continue
    if runs and runs[-1]["prg"] == prg and not runs[-1].get("closed"):
        runs[-1]["end"] = t; runs[-1]["n"] += 1
    else:
        runs.append(dict(prg=prg, start=t, end=t, n=1))
print("program runs in the log:", len(runs), "| OP20:", sum(r["prg"].endswith("_OP20") for r in runs), "| NA:", sum(r["prg"].endswith("_NA") for r in runs))

# every log-on that was made at the CNC 3 terminal T09, whatever machine it was booked to
an = [r for r in bk if r["Terminal"] == "T09" and r["Art"] == "AN"]
print("log-ons at terminal T09:", len(an), "| booked to", Counter(r["Platz"] for r in an))

# pair in time order: the n-th program run belongs to the n-th log-on (first run in the log began before the first log-on)
runs_ = [r for r in runs if r["start"] >= datetime(2026, 10, 5, 8, 40)]
print("runs that start after the first log-on:", len(runs_), "| log-ons:", len(an))
print()
print("log start            log-on               diff  program        work order  drawing per package list")
bad = 0
for r, a in zip(runs_, an):
    d = (r["start"] - a["t"]).total_seconds() / 60
    r["fa"], r["an"], r["diff"], r["bez"], r["platz"] = a["FA-Nr"], a["t"], d, a["Bezeichnung"], a["Platz"]
    dr = draw.get(a["FA-Nr"], "")
    ok = (dr == "" or r["prg"].startswith(dr)) and ({"WK": "Werkzeugkopf", "DH": "Dornhalter"}[r["prg"][:2]] == a["Bezeichnung"])
    bad += not ok
    print(P(r["start"]), " ", P(a["t"]), "%5d" % d, " %-13s" % r["prg"], a["FA-Nr"], dr, a["Platz"] if a["Platz"] != "BAZ3" else "", "" if ok else "<<< does not fit")
print("pairs that do not fit:", bad)
print()
b = [r["diff"] for r in runs_ if r["start"] < datetime(2026, 10, 25)]
c = [r["diff"] for r in runs_ if r["start"] >= datetime(2026, 10, 25)]
print("log time minus booking time, before 25 Oct: median %.0f min, min %.0f, max %.0f, n %d" % (median(b), min(b), max(b), len(b)))
print("log time minus booking time, after  25 Oct: median %.0f min, min %.0f, max %.0f, n %d" % (median(c), min(c), max(c), len(c)))
print("step in the median: %.0f min" % (median(c) - median(b)))
print("last log line", P(rows[-1][0]), "-> minus 67 min =", P(rows[-1][0] - timedelta(minutes=67)))
print()
print("how late is the log-off? booked log-off minus program end (plant time), CNC 3")
off = timedelta(0)
late = []
ab = defaultdict(list)
for r in bk:
    if r["Terminal"] == "T09" and r["Art"] == "AB": ab[r["FA-Nr"]].append(r["t"])
for r in runs_:
    shift = timedelta(minutes=7 if r["start"] < datetime(2026, 10, 25) else 67)
    end = r["end"] - shift
    cand = [t for t in ab[r["fa"]] if t >= end - timedelta(minutes=10)]
    r["end_p"], r["start_p"] = end, r["start"] - shift
    r["ab"] = min(cand) if cand else None
    if r["ab"]: late.append(((r["ab"] - end).total_seconds() / 60, r["fa"], r["ab"]))
L = [x[0] for x in late]
print("n", len(L), "| median %.0f min" % median(L), "| over 30 min late:", sum(x > 30 for x in L), "| of those logged off 21:30-22:00:", sum(1 for x in late if x[0] > 30 and x[2].hour == 21 and x[2].minute >= 30))
print("no log-off found:", [(r["fa"], r["prg"]) for r in runs_ if not r["ab"]])
print()
print("rework in the bookings: work orders logged on more than once at T09")
c = Counter(r["FA-Nr"] for r in an)
for fa, n in c.items():
    if n > 1: print(fa, n, [(r["prg"], P(r["start_p"])) for r in runs_ if r["fa"] == fa])
