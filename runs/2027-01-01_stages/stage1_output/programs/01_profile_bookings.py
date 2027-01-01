#!/usr/bin/env python3
"""Profile of the MES (FLS) exports: what columns, codes and dates are in them."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

IT = Path("/srv/desk/d/Factory_files/IT")
BK = IT / "MES (FLS)" / "FLS_Buchungen_20261005_20261120_ohne_Personal.csv"
AP = IT / "MES (FLS)" / "FLS_Arbeitspakete.csv"

bk = list(csv.DictReader(BK.open(encoding="ascii", newline=""), delimiter=";"))
ap = list(csv.DictReader(AP.open(encoding="ascii", newline=""), delimiter=";"))
for r in bk:
    r["t"] = datetime.strptime(r["Buchung"], "%d.%m.%Y %H:%M")

print("bookings:", len(bk), "columns:", list(bk[0])[:6])
print("first / last booking:", min(r["t"] for r in bk), "/", max(r["t"] for r in bk))
print("sorted by time:", all(a["t"] <= b["t"] for a, b in zip(bk, bk[1:])))
print("exact duplicate rows:", sum(c - 1 for c in Counter(tuple(r[k] for k in ("Buchung", "FA-Nr", "Bezeichnung", "Platz", "Art", "Terminal")) for r in bk).values() if c > 1))
print("Art:", Counter(r["Art"] for r in bk))
print("Platz x Art:")
c = Counter((r["Platz"], r["Art"]) for r in bk)
for k in sorted(c): print("  ", k, c[k])
print("Platz x Terminal:", sorted(Counter((r["Platz"], r["Terminal"]) for r in bk).items()))
print("Bezeichnung:", Counter(r["Bezeichnung"] for r in bk))
print("empty cells per column:", {k: sum(1 for r in bk if not (r[k] or "").strip()) for k in list(bk[0]) if k != "t"})

print()
print("work packages:", len(ap), "columns:", list(ap[0]))
print("orders:", Counter(r["Auftrag"] for r in ap))
print("Platz:", Counter(r["Platz"] for r in ap))
print("AG:", Counter(r["AG"] for r in ap))
dup = Counter((r["FA-Nr"], r["AG"]) for r in ap)
print("duplicate FA+AG:", [k for k, v in dup.items() if v > 1])
fa_ap = {r["FA-Nr"] for r in ap}
fa_bk = {r["FA-Nr"] for r in bk}
print("work orders in packages:", len(fa_ap), "| booked:", len(fa_bk), "| booked but no package:", sorted(fa_bk - fa_ap), "| package but never booked:", len(fa_ap - fa_bk))
z = Counter(len({r["Zeichnung"] for r in ap if r["FA-Nr"] == fa}) for fa in fa_ap)
print("drawings per work order:", z)
print()
print("the routes (Platz sequence) per drawing prefix:")
routes = defaultdict(Counter)
byfa = defaultdict(list)
for r in ap: byfa[r["FA-Nr"]].append(r)
for fa, rows in byfa.items():
    rows.sort(key=lambda r: r["AG"])
    routes[rows[0]["Zeichnung"].split("-")[0]][" > ".join(x["Platz"] for x in rows)] += 1
for k in sorted(routes): print("  ", k, dict(routes[k]))
