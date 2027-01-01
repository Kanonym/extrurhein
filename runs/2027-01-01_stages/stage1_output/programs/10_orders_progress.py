#!/usr/bin/env python3
"""How far each loaded order is at CNC 1, 2 and 3, and whether CNC 3 falls behind the others. No due dates exist in the files."""
import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path
IT = Path("/srv/desk/d/Factory_files/IT")
P = lambda t: t.strftime("%a %d.%m. %H:%M") if t else "-"
bk = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Buchungen_20261005_20261120_ohne_Personal.csv").open(encoding="ascii", newline=""), delimiter=";"))
ap = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Arbeitspakete.csv").open(encoding="ascii", newline=""), delimiter=";"))
for r in bk: r["t"] = datetime.strptime(r["Buchung"], "%d.%m.%Y %H:%M")
byfa = defaultdict(list)
for r in bk: byfa[r["FA-Nr"]].append(r)
NAME = {"BAZ1": "CNC 1", "DZ2": "CNC 2", "BAZ3": "CNC 3"}
print("order   machine  first log-on        last log-on         started of packages")
for o in sorted({r["Auftrag"] for r in ap}):
    for p in NAME:
        fas = [r["FA-Nr"] for r in ap if r["Auftrag"] == o and r["Platz"] == p]
        t = [min(x["t"] for x in byfa[f] if x["Platz"] == p and x["Art"] == "AN") for f in fas if any(x["Platz"] == p and x["Art"] == "AN" for x in byfa[f])]
        print(o, " ", NAME[p], " %-18s %-18s %d of %d" % (P(min(t)) if t else "-", P(max(t)) if t else "-", len(t), len(fas)))
print()
print("CNC 3 parts of the orders 26-112 to 26-116: every booking")
for r in ap:
    if r["Platz"] == "BAZ3" and r["Auftrag"] >= "26-112":
        print(r["Auftrag"], r["FA-Nr"], r["Zeichnung"], [(x["Platz"], x["Art"], P(x["t"])) for x in byfa[r["FA-Nr"]]] or "no booking at all")
print()
print("CNC 2 parts of the same orders")
for r in ap:
    if r["Platz"] == "DZ2" and r["Auftrag"] >= "26-112":
        print(r["Auftrag"], r["FA-Nr"], r["Zeichnung"], [(x["Platz"], x["Art"], P(x["t"])) for x in byfa[r["FA-Nr"]]] or "no booking at all")
print()
print("goods-in log-on of CNC 3 parts per order, first and last")
for o in sorted({r["Auftrag"] for r in ap}):
    t = [min(x["t"] for x in byfa[r["FA-Nr"]] if x["Platz"] == "WE") for r in ap if r["Auftrag"] == o and r["Platz"] == "BAZ3" and any(x["Platz"] == "WE" for x in byfa[r["FA-Nr"]])]
    print(o, P(min(t)) if t else "-", P(max(t)) if t else "-")
