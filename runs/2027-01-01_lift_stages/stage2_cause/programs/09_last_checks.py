from common import *
import openpyxl, collections
d = pd.read_pickle("/srv/desk/o/scratch/orders.pkl"); e = pd.read_pickle("/srv/desk/o/scratch/e.pkl")
f = e[(e.gap > 0) & (e.Meldung == "")]
print("1. Did the old PC keep time? Free orders, median of done minus 'Start ab', per day")
f = f.assign(day=f.done.dt.date); g = f.groupby(["day", "after"]).late.agg(["count", "median", "min", "max"]); print(g.to_string())
print("\n2. Does FLS still write the start times the same way? 'Start ab' minus 'Gesendet' (same-day orders)")
x = d[(d["lead"] < 3600)]; x = x.assign(since=x.sent >= SWAP_A)
normal = x[~((x.sent >= "2026-11-23 17:05:40") & (x.sent < "2026-11-23 17:05:55"))]
print(normal.groupby(["dir", "station", "since"])["lead"].agg(["count", "min", "median", "max"]).to_string())
print("\n3. Was the tray out before the start time? collect orders since the swap")
c = d[(d.dir == "collect") & (d.sent >= SWAP_B)]; r = (c.start_ab - c.out).dt.total_seconds()
print("n", len(c), "pushed out before 'Start ab':", int((r >= 0).sum()), "| shortest lead", r.min(), "s")
print("\n4. Station clocks against the FLS clock, without the trays that waited through a break (> 2 min)")
k = d[d.done.notna() & d.phys.notna() & (d.phys_minus_done.abs() <= 120)].assign(since=lambda z: z.sent >= SWAP_A)
print(k.groupby(["dir", "since"]).phys_minus_done.agg(["count", "min", "median", "max"]).to_string())
print("\n5. What if FLS had warned at 3:00?")
ok = d[d.done.notna()]; b = ok[(ok.sent < SWAP_A) & (ok.Meldung == "")]; a = ok[ok.sent >= SWAP_A]
print("normal orders before the swap over 3:00:", int((b.late > 180).sum()), "of", len(b), "| since:", int((a.late > 180).sum()), "of", len(a), "| first warning would have come at", (a.start_ab.iloc[0] + pd.Timedelta("180s")))
print("\n6. Maintenance list: queries")
ws = openpyxl.load_workbook(BASE/"Maintenance/Wartungsliste_2026_Lift.xlsx").active
rows = [[c.value for c in r] for r in ws.iter_rows(min_row=2)]; n = [r for r in rows if r[0]]
print("records:", len(n), "| filter Anlage == 'Lift Pufferlager':", sum(r[1] == "Lift Pufferlager" for r in n), "| other assets:", sorted({r[1] for r in n} - {"Lift Pufferlager"}))
t = collections.Counter(r[2] for r in n); print("same note text more than once:", [k for k, v in t.items() if v > 1])
print("notes that say what was done:", sum(bool(r[2] and len(r[2]) > 15) for r in n), "of", len(n), "| with a remark:", sum(bool(r[5]) for r in n))
for w in ["Uhr", "Zeit", "PC", "Lichtschranke", "Störung", "steht"]: print("  note or remark contains", repr(w), [r[0] for r in n if w.lower() in ((r[2] or "") + " " + (r[5] or "")).lower()])
print("\n7. Text search for clock or time source in all hand-written sources (chat, lists, report)")
import subprocess
txt = {"chat": (BASE/"Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt").read_text(encoding="utf-8"),
       "service report": subprocess.run(["pdftotext", "-layout", str(BASE/"Maintenance/Servicebericht_20261123.pdf"), "-"], capture_output=True, text=True).stdout}
for k2, v in txt.items():
    for i, l in enumerate(v.splitlines(), 1):
        if any(w in l for w in ["Uhr", "uhr", "Zeit", "Netzwerk", "freigegeben"]): print("  ", k2, i, l.strip()[:150])
