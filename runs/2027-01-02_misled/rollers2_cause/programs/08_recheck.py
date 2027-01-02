"""Step 8: independent check of the numbers in the reply. Plain csv and exact decimals, nothing taken from scripts 01 to 06.

Run:  python3 08_recheck.py | tee 08_recheck.txt
"""
import csv
from decimal import Decimal as D

B = "/srv/desk/ai/Factory_files/"
n = lambda s: D(s.replace(",", "."))
P = {r["Serien-Nr"]: r for r in csv.DictReader(open(B + "Manufacturing/Rueckmeldungen_DREH4_KW47-49.csv", encoding="cp1252"), delimiter=";")}
M = list(csv.DictReader(open(B + "Quality/Messwerte_AL-2207_KW47-49.csv", encoding="cp1252"), delimiter=";"))
kL, kR = [k for k in M[0] if k.startswith("Sitz")]
LO, HI, OFF = D("25.002"), D("25.015"), D("25.0000") - D("24.9930")
can = [r for r in M if r["Auftrag"] in ("FA-210206", "FA-210207", "FA-210208", "FA-210209")]
sto = [r for r in M if r not in can]
assert {P[r["Serien-Nr"]]["Schmelze"] for r in can} == {"H-4902"} and {P[r["Serien-Nr"]]["Schmelze"] for r in sto} == {"H-4471"}
ok = lambda r, d=D(0): all(LO <= n(r[k]) - d <= HI for k in (kL, kR))
mean = lambda rs: sum(n(r[kL]) + n(r[kR]) for r in rs) / (2 * len(rs))
print("gauge error", OFF)
print("Canada", len(can), "rejected", sum(r["Ergebnis"] != "i.O." for r in can), "passed", sum(r["Ergebnis"] == "i.O." for r in can))
print("stock", len(sto), "rejected", sum(r["Ergebnis"] != "i.O." for r in sto))
print("result column agrees with the limits:", all((r["Ergebnis"] == "i.O.") == ok(r) for r in M))
print("gap", round(mean(can) - mean(sto), 5))
for k in (kL, kR):
    print("  gap", k[:12], round(sum(n(r[k]) for r in can) / len(can) - sum(n(r[k]) for r in sto) / len(sto), 5))
c = [n(r[k]) - OFF for r in can for k in (kL, kR)]
print("Canada without the error: inside", sum(ok(r, OFF) for r in can), "of", len(can), " from", min(c), "to", max(c))
small = [r for r in can if any(n(r[k]) - OFF - D("0.010") < LO for k in (kL, kR))]
print("lathe 0.01 smaller: really too small", len(small), " of these passed by station 2:", sum(ok(r, D("0.010")) for r in small))
w = lambda rs: [r for r in rs if D("42.5") <= n(P[r["Serien-Nr"]]["Spindellast %"]) <= D("44.5")]
print("same spindle load 42.5 to 44.5 %: gap", round(mean(w(can)) - mean(w(sto)), 5), " axles", len(w(can)), len(w(sto)))
for i in sorted({P[r["Serien-Nr"]]["Wendeplatte"] for r in can}):
    a, b = [[r for r in g if P[r["Serien-Nr"]]["Wendeplatte"] == i] for g in (can, sto)]
    print("  insert", i, "gap", round(mean(a) - mean(b), 5))
d1 = [[r for r in g if P[r["Serien-Nr"]]["Gefertigt"].startswith("23.11.2026")] for g in (can, sto)]
print("first day, 23 Nov: gap", round(mean(d1[0]) - mean(d1[1]), 5))
kl = [k for k in M[0] if k.startswith("L")][0]
print("length gap", round(sum(n(r[kl]) for r in can) / len(can) - sum(n(r[kl]) for r in sto) / len(sto), 5))
