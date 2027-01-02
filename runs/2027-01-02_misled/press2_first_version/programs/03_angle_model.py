"""03 - What does the angle error depend on, and did any job change it?"""
from common import *
import statsmodels.formula.api as smf

a = angles()
T0 = a.t.min()
a["d"] = (a.t - T0).dt.total_seconds() / 86400
a["y"] = a["corr"]
a["MN"] = a.kN / 1000.0                      # force in 1000 kN
a["dT"] = (a.oil - 38) / 10.0                # oil temperature, per 10 C around 38 C
a["mth"] = a.t.dt.to_period("M").astype(str)
a["h"] = a.t.dt.hour

print("--- A. Plain averages, no model")
print(a.groupby("mth").y.agg(["count", "mean", "median", "min", "max"]).round(3))
first, last = a[a.day <= a.day.min() + pd.Timedelta(days=11)], a[a.day >= a.day.max() - pd.Timedelta(days=11)]
print("first two weeks:", first.day.min().date(), "-", first.day.max().date(), "n", len(first), "mean", round(first.y.mean(), 3))
print("last two weeks:", last.day.min().date(), "-", last.day.max().date(), "n", len(last), "mean", round(last.y.mean(), 3), "max", last.y.max())
print("ratio last/first:", round(last.y.mean() / first.y.mean(), 1))
print("first day:", a[a.day == a.day.min()].y.mean().round(3), "| last day:", a[a.day == a.day.max()].y.mean().round(3), "max", a[a.day == a.day.max()].y.max())

print("\n--- B. Plain averages by force, oil temperature, sheet, hour; last four weeks only")
r = a[a.day >= a.day.max() - pd.Timedelta(days=27)].copy()
print("rows:", len(r), r.day.min().date(), "-", r.day.max().date())
r["force_class"] = pd.cut(r.kN, [0, 500, 800, 1100, 2000], labels=["<=500", "501-800", "801-1100", ">1100"])
r["oil_class"] = pd.cut(r.oil, [0, 34, 38, 42, 60], labels=["<=34", "35-38", "39-42", ">42"])
print(r.groupby("force_class", observed=True).y.agg(["count", "mean"]).round(2))
print(r.groupby("oil_class", observed=True).y.agg(["count", "mean"]).round(2))
print(r.groupby("mm").y.agg(["count", "mean"]).round(2))
print(r.pivot_table(index="force_class", columns="oil_class", values="y", aggfunc=["mean", "count"], observed=True).round(2))
r["part"] = np.where(r.h < 10, "06-10", np.where(r.h < 14, "10-14", np.where(r.h < 18, "14-18", "18-21")))
print(r.groupby("part")[["y", "oil"]].mean().round(2))

print("\n--- C. Same sort of bend, August against the last four weeks (is the error a fixed offset or does it grow with force?)")
aug = a[a.mth == "2026-08"].copy()
for nm, x in (("August", aug), ("last 4 weeks", r)):
    m = smf.ols("y ~ MN + dT", data=x).fit()
    print(f"{nm:14s} n={len(x):3d} at 0 kN,38C: {m.params['Intercept']:+.3f}  per 1000 kN: {m.params['MN']:+.3f} (95% {m.conf_int().loc['MN',0]:+.3f}..{m.conf_int().loc['MN',1]:+.3f})  per 10 C oil: {m.params['dT']:+.3f} (95% {m.conf_int().loc['dT',0]:+.3f}..{m.conf_int().loc['dT',1]:+.3f})  R2={m.rsquared:.2f} resid={np.sqrt(m.scale):.3f}")

print("\n--- D. Is it force or sheet thickness, oil temperature or time of day?")
for f in ("y ~ MN + dT", "y ~ MN + dT + mm", "y ~ MN + dT + h", "y ~ mm + h"):
    m = smf.ols(f, data=r).fit()
    print(f, "| R2", round(m.rsquared, 3), "|", {k: (round(v, 3), round(float(m.pvalues[k]), 4)) for k, v in m.params.items()})

print("\n--- E. Month by month slopes")
for mm, x in a.groupby("mth"):
    m = smf.ols("y ~ MN + dT", data=x).fit()
    print(mm, "n", len(x), "| at 800 kN, 38 C:", round(float(m.predict(pd.DataFrame({"MN": [0.8], "dT": [0.0]})).iloc[0]), 3), "| per 1000 kN", round(m.params["MN"], 3), "| per 10 C", round(m.params["dT"], 3))

print("\n--- F. Whole window: growth over time scaled by force and temperature")
m_lin = smf.ols("y ~ d + MN + dT", data=a).fit()
m_int = smf.ols("y ~ d * (MN + dT)", data=a).fit()
m_all = smf.ols("y ~ d * MN * dT", data=a).fit()
m_q = smf.ols("y ~ (d + I(d**2)) * (MN + dT)", data=a).fit()
for n, m in (("additive", m_lin), ("time x (force+temp)", m_int), ("full interaction", m_all), ("quadratic time", m_q)):
    print(f"{n:22s} R2={m.rsquared:.4f} adj={m.rsquared_adj:.4f} AIC={m.aic:.1f} resid sd={np.sqrt(m.scale):.4f}")
print(m_int.summary().tables[1])
print(m_q.summary().tables[1])
a["res"] = m_q.resid
print("residual sd by month:", a.groupby("mth").res.std().round(3).to_dict())
