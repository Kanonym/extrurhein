#!/usr/bin/env python3
"""CNC 3: spindle cooling flow and spindle head temperature per day, around the service of 29 October, and per part, against rework."""
import csv
from collections import defaultdict, OrderedDict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean, median

IT = Path("/srv/desk/d/Factory_files/IT")
num = lambda s: float(s.replace(",", "."))
CHANGE = datetime(2026, 10, 25, 3, 0)
plant = lambda t: t - timedelta(minutes=7 if t < CHANGE else 67)
P = lambda t: t.strftime("%a %d.%m. %H:%M")

rows = []
for f in sorted((IT / "Machine data").glob("BAZ3_LOG_2026_KW*.csv")):
    for r in csv.DictReader(f.open(encoding="latin-1", newline=""), delimiter=";"):
        rows.append(dict(t=plant(datetime.strptime(r["ZEIT"], "%d.%m.%Y %H:%M:%S")), prg=r["PRG"], st=r["ST"],
                         rpm=num(r["AI_016"]), load=num(r["AI_017"]), head=num(r["AI_018"]), vor=num(r["AI_021"]), flow=num(r["AI_022"])))
days = OrderedDict()
for r in rows: days.setdefault(r["t"].date(), []).append(r)
print("day         flow l/min: mean  min  max | supply temp mean | head temp: start mean max | rpm running mean | load running mean")
for d, rr in days.items():
    run = [r for r in rr if r["rpm"]]
    print(d.strftime("%a %d.%m."), "  %5.1f %5.1f %5.1f" % (mean(r["flow"] for r in rr), min(r["flow"] for r in rr), max(r["flow"] for r in rr)),
          "| %5.1f" % mean(r["vor"] for r in rr), "| %5.1f %5.1f %5.1f" % (rr[0]["head"], mean(r["head"] for r in rr), max(r["head"] for r in rr)),
          "| %6.0f" % mean(r["rpm"] for r in run), "| %5.1f" % mean(r["load"] for r in run))
print()
print("flow by half hour on 28-30 October (plant time), service mode marked")
half = OrderedDict()
for r in rows:
    if datetime(2026, 10, 28) <= r["t"] < datetime(2026, 10, 31):
        k = r["t"].replace(minute=30 * (r["t"].minute // 30)); half.setdefault(k, []).append(r)
for k, rr in half.items():
    print(P(k), "flow %5.1f (min %4.1f max %4.1f)" % (mean(r["flow"] for r in rr), min(r["flow"] for r in rr), max(r["flow"] for r in rr)), "supply %4.1f head %4.1f" % (mean(r["vor"] for r in rr), mean(r["head"] for r in rr)),
          "SERVICE %d min" % sum(r["st"] == "9" for r in rr) if any(r["st"] == "9" for r in rr) else "")
s9 = [r for r in rows if r["st"] == "9"]
print("service mode:", P(s9[0]["t"]), "to", P(s9[-1]["t"]), len(s9), "min")
before = [r for r in rows if r["t"] < s9[0]["t"]]; after = [r for r in rows if r["t"] > s9[-1]["t"]]
print("flow in the 5 h before service %.1f, in the 5 h after %.1f" % (mean(r["flow"] for r in before[-300:]), mean(r["flow"] for r in after[:300])))
print("flow, all minutes before the service: mean %.1f, min %.1f" % (mean(r["flow"] for r in before), min(r["flow"] for r in before)))
print("flow, last 5 h of the log: mean %.1f" % mean(r["flow"] for r in rows[-300:]))

print()
print("every program run: head temperature, flow, and whether the same part came back")
runs = []
for r in rows:
    if r["st"] == "2" and runs and runs[-1]["prg"] == r["prg"] and runs[-1]["open"]: runs[-1]["rr"].append(r)
    elif r["st"] == "2": runs.append(dict(prg=r["prg"], rr=[r], open=True))
    elif runs: runs[-1]["open"] = False
na = defaultdict(int)
for x in runs:
    if x["prg"].endswith("_NA"): na[x["prg"][:-3]] += 1
print("program        start             end               min   head mean  max  last60  flow   rpm median  load  rework runs later")
for x in runs:
    rr = x["rr"]; on = [r for r in rr if r["rpm"]]
    x.update(hm=mean(r["head"] for r in rr), hx=max(r["head"] for r in rr), hl=mean(r["head"] for r in rr[-60:]), fl=mean(r["flow"] for r in rr), back=na.get(x["prg"][:-5], 0) if x["prg"].endswith("_OP20") else None)
    print("%-13s" % x["prg"], P(rr[0]["t"]), P(rr[-1]["t"]), "%4d" % len(rr), "  %5.1f %5.1f %5.1f" % (x["hm"], x["hx"], x["hl"]), " %5.1f" % x["fl"], " %6.0f" % median(r["rpm"] for r in on), " %5.1f" % mean(r["load"] for r in on), "" if x["back"] is None else "  %s" % (x["back"] or "-"))
print()
op = [x for x in runs if x["back"] is not None]
def grp(name, sel):
    a = [x for x in op if sel(x)]
    if a: print("%-46s n %3d  came back %3d  | head max: mean %.1f, range %.1f-%.1f" % (name, len(a), sum(x["back"] > 0 for x in a), mean(x["hx"] for x in a), min(x["hx"] for x in a), max(x["hx"] for x in a)))
grp("first runs started before the service", lambda x: x["rr"][0]["t"] < s9[0]["t"])
grp("first runs started after it, until 6 Nov 21:00", lambda x: s9[-1]["t"] < x["rr"][0]["t"] < datetime(2026, 11, 6, 21))
grp("first runs from WK4623 on", lambda x: x["rr"][0]["t"] >= datetime(2026, 11, 6, 21))
for lo, hi in ((0, 26), (26, 28), (28, 29), (29, 30), (30, 31), (31, 32), (32, 40)):
    grp("  head max %d to %d" % (lo, hi), lambda x: lo <= x["hx"] < hi)
for k in ("WK", "DH"):
    for lo, hi in ((0, 28), (28, 29), (29, 30), (30, 31), (31, 32), (32, 40)):
        grp("  %s, head max %d to %d" % (k, lo, hi), lambda x: x["prg"].startswith(k) and lo <= x["hx"] < hi)
