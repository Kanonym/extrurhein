"""Step 7: grouping checks (shift, weekday), gaps in the order list, counts behind figure 2."""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from common import *

k, s, a, e = korrekturen(), stillstaende(), auftraege(), entnahmen()
k["t"] = (k["zeit"] - k["zeit"].min()).dt.total_seconds() / 86400 / 30.4375
k["F"], k["O"] = k["kraft"] / 1000, (k["oel"] - 40) / 10
k["spaet"] = (k["zeit"].dt.hour >= 14).astype(int)
k["wtag"] = k["zeit"].dt.day_name()
k["tag"] = k["zeit"].dt.normalize()

print("== 1. Is the evening worse because of the late shift or because of the warm oil? (from October on, where the error is large)")
g = k[k.zeit >= "2026-10-01"]
roh = g.groupby("spaet")["korr"].agg(["count", "mean"]); print("raw: before 14:00 %.3f (n=%d), from 14:00 %.3f (n=%d)" % (roh["mean"][0], roh["count"][0], roh["mean"][1], roh["count"][1]))
m = smf.ols("korr ~ t * (F + O) + spaet", g).fit()
print("same force, same date, same oil temperature: late shift %+.3f deg (p = %.2f)" % (m.params["spaet"], m.pvalues["spaet"]))

print("\n== 2. Weekday, once force, oil and date are equal")
base = smf.ols("korr ~ t * (F + O)", k).fit()
full = smf.ols("korr ~ t * (F + O) + C(wtag)", k).fit()
print("p for weekday: %.2f" % full.compare_f_test(base)[1])

print("\n== 3. Columns that are not in the file, so grouping by them cannot run: sheet lot, operator, tool, part number, left/right side")
print("columns:", list(pd.read_csv(F_KORR, sep=";", encoding=ENC, nrows=0).columns))

print("\n== 4. Order numbers: gaps?")
nr = a.auftrag.str.extract(r"IH-26-(\d+)")[0].astype(int)
print("rows", len(a), "| lowest", nr.min(), "| highest", nr.max(), "| missing numbers", len(set(range(nr.min(), nr.max() + 1)) - set(nr)), "| double numbers", int(nr.duplicated().sum()))
print("status values:", a.status.value_counts().to_dict(), "| latest planned date", a.geplant.max().date())
print("open orders for KANT1:", int(((a.anlage_n == "KANT1") & (a.status != "erledigt")).sum()))
bn = e.beleg.astype(int); print("withdrawal documents: missing numbers", len(set(range(bn.min(), bn.max() + 1)) - set(bn)), "of", len(bn))

print("\n== 5. Jobs behind figure 2 (force class x month) and means")
k["monat"] = k["zeit"].dt.strftime("%Y-%m")
k["klasse"] = pd.cut(k["kraft"], [0, 500, 800, 1100, 2000], labels=["up to 500", "501-800", "801-1100", "over 1100"])
print(k.pivot_table(index="klasse", columns="monat", values="korr", aggfunc="size", observed=True).to_string())
print(k.pivot_table(index="klasse", columns="monat", values="korr", aggfunc="mean", observed=True).round(2).to_string())

print("\n== 6. 07.12. looks better (1.08 deg) only because thin sheet was bent that day")
d = k[k.tag == "2026-12-07"]; r = smf.ols("korr ~ t * (F + O)", k[k.tag < "2026-12-07"]).fit()
print("mean force that day %.0f kN against %.0f kN in the week before | expected %.2f, measured %.2f" % (d.kraft.mean(), k[(k.tag >= "2026-11-30") & (k.tag < "2026-12-07")].kraft.mean(), r.predict(d).mean(), d.korr.mean()))
