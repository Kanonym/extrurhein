#!/usr/bin/env python3
"""Profile of the minute log of CNC 3 (BAZ3): coverage, gaps, clock, states, programs."""
import csv
from collections import Counter, defaultdict, OrderedDict
from datetime import datetime, timedelta
from pathlib import Path

MD = Path("/srv/desk/d/Factory_files/IT/Machine data")
num = lambda s: float(s.replace(",", ".")) if s.strip() else None
rows = []
for f in sorted(MD.glob("BAZ3_LOG_2026_KW*.csv")):
    with f.open(encoding="latin-1", newline="") as fh:
        for i, r in enumerate(csv.DictReader(fh, delimiter=";"), 2):
            rows.append(dict(f=f.name, line=i, t=datetime.strptime(r["ZEIT"], "%d.%m.%Y %H:%M:%S"), prg=r["PRG"], st=r["ST"],
                             rpm=num(r["AI_016"]), load=num(r["AI_017"]), head=num(r["AI_018"]), vor=num(r["AI_021"]), flow=num(r["AI_022"])))
print("rows", len(rows), "| first", rows[0]["t"], "| last", rows[-1]["t"])
print("ST codes", Counter(r["st"] for r in rows))
print("empty numbers", {k: sum(1 for r in rows if r[k] is None) for k in ("rpm", "load", "head", "vor", "flow")})
print("duplicate timestamps", sum(c - 1 for c in Counter(r["t"] for r in rows).values() if c > 1))
print()
print("per day: first stamp, last stamp, minutes, gaps > 1 min")
byday = OrderedDict()
for r in rows: byday.setdefault(r["t"].date(), []).append(r)
for d, rr in byday.items():
    gaps = [(a["t"], b["t"], int((b["t"] - a["t"]).total_seconds() // 60) - 1) for a, b in zip(rr, rr[1:]) if b["t"] - a["t"] != timedelta(minutes=1)]
    st = Counter(r["st"] for r in rr)
    print(d, d.strftime("%a"), rr[0]["t"].strftime("%H:%M"), rr[-1]["t"].strftime("%H:%M"), len(rr), dict(st), "GAPS " + str([(a.strftime("%H:%M"), b.strftime("%H:%M"), g) for a, b, g in gaps]) if gaps else "")
print()
print("program runs in order (start, end, minutes, spindle turning, spindle standing)")
runs = []
for r in rows:
    key = (r["prg"], r["st"])
    if runs and runs[-1]["key"] == key:
        runs[-1]["rows"].append(r)
    else:
        runs.append(dict(key=key, rows=[r]))
for x in runs:
    rr = x["rows"]
    print(rr[0]["t"].strftime("%a %d.%m. %H:%M"), rr[-1]["t"].strftime("%a %d.%m. %H:%M"), "%-14s ST=%s" % x["key"], "%5d min" % len(rr), "turning %5d" % sum(1 for r in rr if r["rpm"]), "standing %4d" % sum(1 for r in rr if not r["rpm"]))
