#!/usr/bin/env python3
"""All bookings of the three machines in order, paired AN -> AB per work order, plus what each work order did elsewhere."""
import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path

IT = Path("/srv/desk/d/Factory_files/IT")
bk = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Buchungen_20261005_20261120_ohne_Personal.csv").open(encoding="ascii", newline=""), delimiter=";"))
ap = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Arbeitspakete.csv").open(encoding="ascii", newline=""), delimiter=";"))
draw = {r["FA-Nr"]: (r["Auftrag"], r["Zeichnung"]) for r in ap}
for r in bk: r["t"] = datetime.strptime(r["Buchung"], "%d.%m.%Y %H:%M")

for m in ("BAZ1", "DZ2", "BAZ3"):
    print("=" * 20, m)
    open_ = {}
    out = []
    for r in bk:
        if r["Platz"] != m: continue
        k = r["FA-Nr"]
        if r["Art"] == "AN":
            if k in open_: out.append((open_[k]["t"], None, k, r["Bezeichnung"], open_[k]["Terminal"], "AN without AB, then AN again"))
            open_[k] = r
        else:
            a = open_.pop(k, None)
            out.append((a["t"] if a else None, r["t"], k, r["Bezeichnung"], (a or r)["Terminal"] + ("/" + r["Terminal"] if a and a["Terminal"] != r["Terminal"] else ""), "" if a else "AB without AN"))
    for k, a in open_.items(): out.append((a["t"], None, k, a["Bezeichnung"], a["Terminal"], "still open"))
    out.sort(key=lambda x: x[0] or x[1])
    for a, b, k, bez, term, note in out:
        others = [(x["t"], x["Platz"], x["Art"]) for x in bk if x["FA-Nr"] == k and x["Platz"] == "MESSR"]
        o = " ".join("%s%s" % (x[2], x[0].strftime("%d.%m.%H:%M")) for x in others)
        print((a.strftime("%a %d.%m. %H:%M") if a else " " * 17), (b.strftime("%a %d.%m. %H:%M") if b else "-" * 17),
              "%6s min" % (int((b - a).total_seconds() // 60) if a and b else "?"), k, "%-8s %-8s" % draw.get(k, ("-", "-")), "%-17s" % bez, term, note, "| MESSR", o)
