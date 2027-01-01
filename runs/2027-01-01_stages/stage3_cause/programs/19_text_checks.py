# The few numbers in the report text that are not in the figures block yet: compute them here and print.
from common import *
import numpy as np
a = pd.read_pickle("/srv/desk/c/scratch/runs_lag.pkl"); d = pd.read_pickle("/srv/desk/c/scratch/log_exp.pkl"); c = load_cmm(); msg = load_msgs()
S0, S1 = pd.Timestamp("2026-10-29 10:10"), pd.Timestamp("2026-10-29 12:20"); m = a[a.y.notna()]; b = m[m.bore_t1 < S0]; z = m[m.bore_t1 > S1]
for lim in (300, 360, 400): q = b[b.run_since_shift_start > lim]; print(f"October, bored after more than {lim} running minutes: {len(q)}, max |Y| {q.y.abs().max():.3f}, within 0.015: {(q.y.abs() <= 0.015).sum()}")
n = z[z.k == 0]; print("rejects by shift:", n[n.y > 0.025].groupby("shift").size().to_dict())
print("service mode minutes:", (d.ST == 9).sum())
print("new parts bored between service and remote session (log gap starts 5 Nov 09:11 wall clock):", len(n[n.bore_t1 < "2026-11-05 09:11"]), " above UCL:", (n[n.bore_t1 < "2026-11-05 09:11"].y > 0.0155083).sum())
print("reports without order number:", c.fa.isna().sum(), "of", len(c)); print("programs without the 1,040-1,050 rpm step:", (a.bore_rule != "1,040-1,050 rpm step").sum(), "of", len(a))
print("near-limit passes by order type:"); co = load_cooi(); co["FA"] = "FA-" + co["Auftrag"].str[-6:]; o = co.set_index("FA").Kundenauftrag; nl = z[z.y.between(0.0215, 0.02501)]; print(nl.assign(order=nl.FA.map(o))[["part", "k", "y", "order"]].to_string(index=False))
qm = pd.read_excel(ROOT + "/Quality/QM-Meldungen_2026.xlsx"); w = qm[qm.Fehlerbild.str.contains("Bohrungslage")]; print("quality notifications on seat hole position:", len(w), w.Meldung.tolist()); print("  before 9 Nov 2026:", (pd.to_datetime(w.Datum, format="%d.%m.%Y") < "2026-11-09").sum())
mb = load_mb51(); f = mb[mb.Material.str.startswith("FLT")]; print("filter elements in the stock movements:"); print(f[["Materialbeleg", "Buchungsdatum", "BwA", "Material", "Materialkurztext", "Menge", "Auftrag/Kostenstelle"]].to_string(index=False)); g = f[f.Material == "FLT-4711-10"].Menge.str.replace(".", "").str.replace(",", "."); print("FLT-4711-10 balance:", sum(-float(x[:-1]) if x.endswith("-") else float(x) for x in g)); print("FLT-4711-25 movements:", (mb.Material == "FLT-4711-25").sum())
fl = d[d.ST != 9]; x = fl[(fl.t > S1)]; print("working days until below 16:", x[x.flow < 16].t.iloc[0]); 
w5 = z[(z.k == 0)]; print("parts waiting: bored, not measured:", a[a.y.isna()].prg.tolist())
print("age of T14 alone: corr with Y after service", round(z[["t14_age", "y"]].corr().iloc[0, 1], 2)); print("3310 messages (guideway oil):", [str(t)[:10] for t in msg[msg.nr == "3310"].tm])
print("new parts in tolerance first time since 9 Nov:", ((c.suffix == "") & (c.kind != "Kopfflansch") & (c.tmeas >= "2026-11-09") & (c.y.abs() <= 0.025)).sum(), "of", ((c.suffix == "") & (c.kind != "Kopfflansch") & (c.tmeas >= "2026-11-09")).sum())
