#!/usr/bin/env python3
"""Stops: CNC 1 alarm archive, CNC 3 log and alarm archive. Plus checks that could overturn the findings of script 06."""
import csv, json, re
from collections import Counter, defaultdict, OrderedDict
from datetime import datetime, timedelta, date, time
from pathlib import Path
from statistics import median, mean

IT = Path("/srv/desk/d/Factory_files/IT")
NOW = datetime(2026, 11, 20, 14, 0)
CHANGE = datetime(2026, 10, 25, 3, 0)
plant3 = lambda t: t - timedelta(minutes=7 if t < CHANGE else 67)
P = lambda t: t.strftime("%a %d.%m. %H:%M") if t else "-"
MON = {k: date(2026, 10, 5) + timedelta(weeks=k - 41) for k in range(41, 48)}
week = lambda t: t.isocalendar()[1]
cut = lambda k: datetime.combine(MON[k] + timedelta(days=4), time(14, 0))

def shift_minutes(a, b):
    tot = 0; d = a.date()
    while d <= b.date():
        if d.weekday() < 5:
            s, e = datetime.combine(d, time(6, 0)), datetime.combine(d, time(22, 0))
            lo, hi = max(a, s), min(b, e)
            if hi > lo: tot += (hi - lo).total_seconds() / 60
        d += timedelta(days=1)
    return tot

def alarms(name):
    out = []
    for line in (IT / "Machine data" / name).read_text(encoding="latin-1").splitlines():
        m = re.match(r"(\d{8}) (\d{6})\s+(\d{4})\s+(STOERUNG KOMMT|STOERUNG GEHT|HINWEIS|INFO|WARNUNG)\s+(.*)$|(\d{8}) (\d{6})\s+(\d{4})\s+(STOERUNG GEHT)\s*$", line)
        if m:
            g = [x for x in m.groups() if x is not None]
            out.append(dict(t=datetime.strptime(g[0] + g[1], "%Y%m%d%H%M%S"), code=g[2], kind=g[3], text=g[4].strip() if len(g) > 4 else ""))
    return out

A1, A3 = alarms("MELDUNGEN_BAZ1_EXPORT.txt"), alarms("MELDUNGEN_BAZ3_EXPORT.txt")
print("CNC 1 alarm lines", len(A1), Counter((a["code"], a["kind"]) for a in A1))
print("CNC 3 alarm lines", len(A3), Counter((a["code"], a["kind"], a["text"]) for a in A3))
print()
print("is the CNC 1 alarm clock on plant time? earliest / latest time of day")
for name, A in (("CNC 1", A1), ("CNC 3", A3)):
    b = [a["t"].time() for a in A if a["t"] < CHANGE]; c = [a["t"].time() for a in A if a["t"] >= CHANGE]
    print(" ", name, "before 25 Oct", min(b), max(b), "| after", min(c), max(c))
print("  CNC 3 alarms with a time later than now (14:00):", [(a["t"].strftime("%d.%m. %H:%M:%S"), a["text"], "real time " + P(plant3(a["t"]))) for a in A3 if a["t"] > NOW])

bk = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Buchungen_20261005_20261120_ohne_Personal.csv").open(encoding="ascii", newline=""), delimiter=";"))
ap = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Arbeitspakete.csv").open(encoding="ascii", newline=""), delimiter=";"))
draw = {r["FA-Nr"]: r["Zeichnung"] for r in ap}
for r in bk: r["t"] = datetime.strptime(r["Buchung"], "%d.%m.%Y %H:%M")
print("  bookings, earliest / latest time of day, all stations:", min(r["t"].time() for r in bk), max(r["t"].time() for r in bk), "| weekend bookings:", sum(r["t"].weekday() > 4 for r in bk))
jobs = json.load(open("/srv/desk/d/scratch/jobs.json"))
j1 = [dict(j, start=datetime.fromisoformat(j["start"]), end=datetime.fromisoformat(j["end"]) if j["end"] else None) for j in jobs["CNC 1"]]

print()
print("CNC 1, fault 4417 'workpiece clamping not confirmed, feed locked'")
ev = []; op = None
for a in A1:
    if a["code"] != "4417": continue
    if a["kind"] == "STOERUNG KOMMT": op = a["t"]
    else: ev.append((op, a["t"])); op = None
print("  open at the end of the export:", op)
for a, b in ev:
    j = [x for x in j1 if x["start"] <= a and (x["end"] is None or a <= x["end"])]
    print("  %s to %s  clock %7.1f min  in shift time %6.1f min" % (P(a), P(b), (b - a).total_seconds() / 60, shift_minutes(a, b)), "job:", [(x["fa"], draw.get(x["fa"], "-"), x["bez"], "%.0f min after log-on" % shift_minutes(x["start"], a)) for x in j])
for k in MON:
    e = [(a, b) for a, b in ev if week(a) == k]
    print("  week", k, "events", len(e), "| shift minutes %.1f" % sum(shift_minutes(a, b) for a, b in e), "| events up to Fri 14:00:", sum(a <= cut(k) for a, b in e), "| of 1 h or more:", sum(shift_minutes(a, b) >= 60 for a, b in e))
old = [shift_minutes(a, b) for a, b in ev if a < datetime(2026, 11, 5)]; new = [shift_minutes(a, b) for a, b in ev if a >= datetime(2026, 11, 5)]
print("  before 5 Nov: n %d, median %.1f min, sorted" % (len(old), median(old)), [round(x, 1) for x in sorted(old)], "| since 5 Nov: n %d" % len(new), [round(x, 1) for x in new])
sv = [a for a in A1 if a["code"] in ("9000", "9001")]
print("  service mode CNC 1:", [(P(a["t"]), a["code"]) for a in sv], "%.0f min" % ((sv[1]["t"] - sv[0]["t"]).total_seconds() / 60))

print()
print("CNC 3, note 7041 'spindle cooling flow low' per week and per day (plant time)")
n7 = [plant3(a["t"]) for a in A3 if a["code"] == "7041"]
print("  first", P(n7[0]), "| last", P(n7[-1]), "| per week", {k: sum(week(t) == k for t in n7) for k in MON})
print("  per day", OrderedDict((d.strftime("%d.%m."), sum(t.date() == d for t in n7)) for d in sorted({t.date() for t in n7})))

print()
print("CNC 3 log per week in plant time: running, ready, service, not recorded (up to Fri 14:00)")
rows = []
for f in sorted((IT / "Machine data").glob("BAZ3_LOG_2026_KW*.csv")):
    for r in csv.DictReader(f.open(encoding="latin-1", newline=""), delimiter=";"):
        rows.append((plant3(datetime.strptime(r["ZEIT"], "%d.%m.%Y %H:%M:%S")), r["PRG"], r["ST"], float(r["AI_016"].replace(",", "."))))
def blocks(rr):
    out = []
    for t, prg, st, rpm in rr:
        if out and out[-1]["st"] == st and out[-1]["prg"] == prg and t - out[-1]["end"] <= timedelta(minutes=1) : out[-1]["end"] = t; out[-1]["n"] += 1
        else: out.append(dict(st=st, prg=prg, start=t, end=t, n=1))
    return out
for k in MON:
    full = [r for r in rows if week(r[0]) == k]; part = [r for r in full if r[0] < cut(k)]
    for name, rr, target in (("up to Fri 14:00", part, 72 * 60), ("full week", full, 80 * 60)):
        run = sum(r[2] == "2" and not r[1].endswith("_NA") for r in rr); na = sum(r[2] == "2" and r[1].endswith("_NA") for r in rr)
        rdy = sum(r[2] == "1" for r in rr); svc = sum(r[2] == "9" for r in rr)
        nb = [b for b in blocks(rr) if b["st"] == "1"]
        print("  week %d %-16s logged %5d of %d | first runs %5d (%.1f h) | rework %5d (%.1f h) | ready %5d (%.1f h) | service %4d | not recorded %4d | program running %.1f %% of logged | ready blocks of 60 min or more: %d, longest %d min" % (
            k, name, len(rr), target, run, run / 60, na, na / 60, rdy, rdy / 60, svc, target - len(rr), 100 * (run + na) / len(rr), sum(b["n"] >= 60 for b in nb), max(b["n"] for b in nb)))

print()
print("CNC 3: ready time directly before each rework run = changeover that would not have been needed")
bl = blocks(rows)
tot = defaultdict(lambda: [0, 0, 0])
for i, b in enumerate(bl):
    if b["st"] == "2" and b["prg"].endswith("_NA") and (i == 0 or bl[i - 1]["prg"] != b["prg"]):
        co = bl[i - 1]["n"] if bl[i - 1]["st"] == "1" else 0
        # a ready block that spans a shift end is split in the log; add the part before the night
        if i > 1 and bl[i - 2]["st"] == "1": co += bl[i - 2]["n"]
        k = week(b["start"]); tot[k][0] += 1; tot[k][1] += co
        print("  ", b["prg"], P(b["start"]), "changeover before", co, "min")
print("  per week: number of rework starts, changeover minutes:", {k: v[:2] for k, v in tot.items()})
op20 = defaultdict(int)
for b in bl:
    if b["st"] == "2" and b["prg"].endswith("_OP20"): op20[b["prg"]] += b["n"]
fin = [v for k, v in op20.items() if k not in ("WK4639_OP20", "WK4470_OP20", "DH3361_OP20")]
print("  median program time of a first run: %.0f min (n %d, without the one running now, the one already running on 5 Oct and the one with the recording gap)" % (median(fin), len(fin)))

print()
print("check: could a forgotten log-off hide waiting work from CNC 1? work orders for CNC 1 whose previous station has a log-on but no log-off")
byfa = defaultdict(list)
for r in bk: byfa[r["FA-Nr"]].append(r)
for fa, rr in byfa.items():
    b = rr[0]["Bezeichnung"]
    if b in ("Kopfflansch", "Grundrahmen", "Abzugsrahmen"):
        pv = "ROBSW" if b != "Kopfflansch" else "WE"
        an = [r["t"] for r in rr if r["Platz"] == pv and r["Art"] == "AN"]; ab = [r["t"] for r in rr if r["Platz"] == pv and r["Art"] == "AB"]
        s = [r["t"] for r in rr if r["Platz"] == "BAZ1" and r["Art"] == "AN"]
        if an and not ab: print("  ", fa, draw.get(fa, "-"), b, pv, "log-on", P(an[0]), "no log-off | CNC 1 log-on", P(s[0]) if s else "none")
print("check: where are the CNC 1 parts that are not ready yet? (all work orders of that kind without a CNC 1 log-on)")
for fa in sorted({r["FA-Nr"] for r in ap if r["Platz"] == "BAZ1"} | {fa for fa, rr in byfa.items() if rr[0]["Bezeichnung"] in ("Kopfflansch", "Grundrahmen", "Abzugsrahmen")}):
    rr = byfa.get(fa, [])
    if any(r["Platz"] == "BAZ1" for r in rr): continue
    l = rr[-1] if rr else None
    print("  ", fa, draw.get(fa, "-"), [r["Auftrag"] for r in ap if r["FA-Nr"] == fa][:1], "last booking:", (l["Platz"], l["Art"], P(l["t"])) if l else "none yet")

print()
print("check: log-ons without a log-off, per station")
for m in sorted({r["Platz"] for r in bk}):
    miss = []
    for fa, rr in byfa.items():
        x = [r for r in rr if r["Platz"] == m]
        a, b = sum(r["Art"] == "AN" for r in x), sum(r["Art"] == "AB" for r in x)
        if a > b: miss.append((fa, rr[0]["Bezeichnung"], P([r["t"] for r in x if r["Art"] == "AN"][-1])))
    print("  ", m, len(miss), miss)

print()
print("CNC 2: shift time per job (log-on to finish), by part")
j2 = [dict(j, start=datetime.fromisoformat(j["start"]) if j["start"] else None, end=datetime.fromisoformat(j["end"]) if j["end"] else None) for j in jobs["CNC 2"]]
for j in j2:
    if j["start"]: print("  ", P(j["start"]), P(j["end"]), j["fa"], draw.get(j["fa"], "-"), j["bez"], "%.1f h shift time" % (shift_minutes(j["start"], j["end"] or NOW) / 60), j["how"])
for b in ("Schnecke", "Zylinder"):
    v = [shift_minutes(j["start"], j["end"]) / 60 for j in j2 if j["start"] and j["end"] and j["bez"] == b]
    print("   ", b, "n", len(v), "median %.1f h, min %.1f, max %.1f" % (median(v), min(v), max(v)))
print("CNC 1: shift time per job, by part")
for b in ("Kopfflansch", "Grundrahmen", "Abzugsrahmen"):
    v = [(round(shift_minutes(j["start"], j["end"]) / 60, 1), week(j["end"])) for j in j1 if j["end"] and j["bez"] == b]
    print("   ", b, "n", len(v), "median %.1f h" % median(x[0] for x in v), v)
