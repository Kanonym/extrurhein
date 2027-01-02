"""Step 2: the angle error on KANT1. How it grows, and on what it depends.

Question A: does the error carry the mark of the pressure sensor (same at every force)
            or of internal leakage (grows with force and oil temperature)?
Question B: did anything change at KANT1 on Saturday 10.10.2026 (the date of the seal
            change in the system)?
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

from common import *

pd.set_option("display.width", 200)
pd.set_option("display.max_rows", 400)

k = korrekturen()
k["tag"] = k["zeit"].dt.normalize()
k["t"] = (k["zeit"] - k["zeit"].min()).dt.total_seconds() / 86400 / 30.4375  # months since 03.08.2026
k["monat"] = k["zeit"].dt.strftime("%Y-%m")
k["kw"] = k["zeit"].dt.isocalendar().week.astype(int)
S = pd.Timestamp("2026-10-10")

print("== A1. Mean correction by month (degree)")
print(k.groupby("monat")["korr"].agg(["count", "mean", "median", "min", "max"]).round(2).to_string())
print("first week", round(k[k.kw == k.kw.min()]["korr"].mean(), 3), " last 5 working days",
      round(k[k.tag.isin(sorted(k.tag.unique())[-5:])]["korr"].mean(), 3),
      " 07.12. only", round(k[k.tag == "2026-12-07"]["korr"].mean(), 3))

print("\n== A2. Mean correction by calendar week")
w = k.groupby("kw").agg(von=("tag", "min"), n=("korr", "size"), korr=("korr", "mean"), kraft=("kraft", "mean"), oel=("oel", "mean"))
w["von"] = w["von"].dt.strftime("%d.%m.")
w["schritt"] = w["korr"].diff()
print(w.round(3).to_string())

print("\n== A3. By sheet thickness and month")
print(k.pivot_table(index="blech", columns="monat", values="korr", aggfunc="mean").round(2).to_string())
print("rows:"); print(k.pivot_table(index="blech", columns="monat", values="korr", aggfunc="size").to_string())

print("\n== A4. By press force class and month (kN)")
k["kraftklasse"] = pd.cut(k["kraft"], [0, 500, 800, 1100, 2000], labels=["bis 500", "501-800", "801-1100", "ueber 1100"])
print(k.pivot_table(index="kraftklasse", columns="monat", values="korr", aggfunc="mean", observed=True).round(2).to_string())

print("\n== A5. By oil temperature class and month")
k["oelklasse"] = pd.cut(k["oel"], [0, 34, 39, 44, 60], labels=["bis 34", "35-39", "40-44", "ab 45"])
print(k.pivot_table(index="oelklasse", columns="monat", values="korr", aggfunc="mean", observed=True).round(2).to_string())

print("\n== A6. Morning against evening")
k["stunde"] = k["zeit"].dt.hour
k["tageszeit"] = pd.cut(k["stunde"], [5, 9, 13, 17, 21], labels=["06-09", "10-13", "14-17", "18-20"])
print(k.pivot_table(index="tageszeit", columns="monat", values="korr", aggfunc="mean", observed=True).round(2).to_string())
print("oil temperature by time of day:", k.groupby("tageszeit", observed=True)["oel"].mean().round(1).to_dict())

print("\n== A7. Correlations, whole window and inside each month")
print("force~thickness", round(k["kraft"].corr(k["blech"]), 2), "| oil temp~hour", round(k["oel"].corr(k["stunde"]), 2),
      "| force~oil", round(k["kraft"].corr(k["oel"]), 2))
for m, g in k.groupby("monat"):
    r = smf.ols("korr ~ kraft + oel + t", g).fit()
    print(m, "n", len(g), "| per 1000 kN %.2f deg (p=%.1g)" % (r.params["kraft"] * 1000, r.pvalues["kraft"]),
          "| per 10 C %.2f deg (p=%.1g)" % (r.params["oel"] * 10, r.pvalues["oel"]), "| R2 %.2f" % r.rsquared)

print("\n== A8. One model over all jobs: does the force and oil effect itself grow with time?")
k["F"] = k["kraft"] / 1000 - (k["kraft"] / 1000).mean()
k["O"] = (k["oel"] - k["oel"].mean()) / 10
m0 = smf.ols("korr ~ t", k).fit()
m1 = smf.ols("korr ~ t + F + O", k).fit()
m2 = smf.ols("korr ~ t * (F + O)", k).fit()
for n, r in [("time only", m0), ("time + force + oil", m1), ("time x (force + oil)", m2)]:
    print(f"{n}: R2 {r.rsquared:.3f}, scatter {np.sqrt(r.scale):.3f} deg")
print(m2.params.round(3).to_string()); print("p:", m2.pvalues.map(lambda x: f"{x:.1g}").to_dict())
print("does sheet thickness add anything once force is known? p =",
      f"{smf.ols('korr ~ t * (F + O) + blech', k).fit().pvalues['blech']:.2g}")

print("\n== B1. Is there a drop at 10.10.2026? Five working days before and after")
days = sorted(k.tag.unique())
vor = [d for d in days if d < S][-5:]; nach = [d for d in days if d > S][:5]
a, b = k[k.tag.isin(vor)], k[k.tag.isin(nach)]
print("before", vor[0].strftime("%d.%m."), "-", vor[-1].strftime("%d.%m."), "n", len(a), "mean", round(a.korr.mean(), 3), "force", round(a.kraft.mean()), "oil", round(a.oel.mean(), 1))
print("after ", nach[0].strftime("%d.%m."), "-", nach[-1].strftime("%d.%m."), "n", len(b), "mean", round(b.korr.mean(), 3), "force", round(b.kraft.mean()), "oil", round(b.oel.mean(), 1))

print("\n== B2. Step at 10.10.2026 in the full model (force and oil held equal, trend free before and after)")
k["nach"] = (k["zeit"] > S).astype(int)
k["t10"] = k["t"] - (S - k["zeit"].min()).total_seconds() / 86400 / 30.4375
r = smf.ols("korr ~ t10 * nach + t10:F + t10:O + F + O", k).fit(cov_type="cluster", cov_kwds={"groups": k["tag"].astype("int64")})
ci = r.conf_int().loc["nach"]
print("level on 10.10. just before: %.2f deg; jump on that day: %+.3f deg (95%% range %+.3f to %+.3f)" % (r.params["Intercept"], r.params["nach"], ci[0], ci[1]))
print("slope before %.3f deg/month, after %.3f deg/month" % (r.params["t10"], r.params["t10"] + r.params["t10:nach"]))

print("\n== B3. The same jump test for every other Saturday, to see whether 10.10. stands out")
rows = []
for d in pd.date_range("2026-08-29", "2026-11-14", freq="7D"):
    k["n2"] = (k["zeit"] > d).astype(int)
    q = smf.ols("korr ~ t * n2 + t:F + t:O + F + O", k).fit()
    j = q.params["n2"] + q.params["t:n2"] * (d - k["zeit"].min()).total_seconds() / 86400 / 30.4375
    rows.append((d.strftime("%a %d.%m."), round(j, 3)))
print(pd.DataFrame(rows, columns=["saturday", "jump_deg"]).to_string(index=False))
