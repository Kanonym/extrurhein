"""08 - Loose ends: is anything else drifting, is the error shape what the manual describes, where could an 11 h job fit, start values for hand correction."""
from common import *
import statsmodels.formula.api as smf
from scipy.optimize import curve_fit

a, s, o = angles(), stops(), orders()
T0 = a.t.min()
a["d"] = (a.t - T0).dt.total_seconds() / 86400
a["y"] = a["corr"]; a["MN"] = a.kN / 1000; a["dT"] = (a.oil - 38) / 10
a["mth"] = a.t.dt.to_period("M").astype(str); a["h"] = a.t.dt.hour + a.t.dt.minute / 60

print("--- A. Is force, oil temperature or the job mix itself drifting?")
print(a.groupby("mth").agg(n=("y", "size"), mm=("mm", "mean"), kN=("kN", "mean"), oil=("oil", "mean")).round(1))
a["kN_per_mm"] = a.kN / a.mm
print("force per mm of sheet by month:", a.groupby("mth").kN_per_mm.mean().round(1).to_dict())
m = smf.ols("oil ~ h + d", data=a).fit(); print("oil temperature: per hour of the day", round(m.params["h"], 2), "C | drift per 30 days at the same hour", round(m.params["d"] * 30, 2), "C, p", round(m.pvalues["d"], 3))
m = smf.ols("kN ~ C(mm) + d", data=a).fit(); print("force at the same sheet: drift per 30 days", round(m.params["d"] * 30, 1), "kN, p", round(m.pvalues["d"], 3))

print("\n--- B. Shape of the force dependence, last four weeks: straight line, or through zero?")
r = a[a.day >= a.day.max() - pd.Timedelta(days=27)]
def f(X, c0, k, p, b): F, T = X; return c0 + k * F ** p * (1 + b * T)
po, pc = curve_fit(f, (r.MN.values, r.dT.values), r.y.values, p0=[0.3, 1.0, 1.0, 0.1], maxfev=20000)
print("error = c0 + k*F^p*(1+b*dT): c0 %.2f  k %.2f  p %.2f  b %.2f  (se %s)" % (*po, np.round(np.sqrt(np.diag(pc)), 2)))
for nm, fo in (("fixed part + force", "y ~ MN + dT"), ("force only, through zero", "y ~ MN + dT:MN - 1"), ("fixed part + force, temp on force", "y ~ MN + dT:MN")):
    q = smf.ols(fo, data=r).fit(); print(f"{nm:36s} resid sd {np.sqrt(q.scale):.3f}", q.params.round(3).to_dict())
print("lowest force in the log:", a.kN.min(), "kN -> the fixed part is a line drawn beyond the data")
lo, hi = r[r.kN <= 400], r[r.kN >= 1200]
print("last 4 weeks, <=400 kN: mean", round(lo.y.mean(), 2), "n", len(lo), "| >=1200 kN: mean", round(hi.y.mean(), 2), "n", len(hi), "| ratio", round(hi.y.mean() / lo.y.mean(), 1))
g = a[a.mth == "2026-08"]; lo, hi = g[g.kN <= 400], g[g.kN >= 1200]
print("August,       <=400 kN: mean", round(lo.y.mean(), 2), "n", len(lo), "| >=1200 kN: mean", round(hi.y.mean(), 2), "n", len(hi))

print("\n--- C. Cold/hot and light/heavy at the same force: last four weeks, model values")
q = smf.ols("y ~ MN + dT", data=r).fit()
g = pd.DataFrame([(F, T) for F in (0.4, 0.8, 1.2, 1.6) for T in (30, 38, 46)], columns=["MN", "T"]); g["dT"] = (g["T"] - 38) / 10
g["err"] = q.predict(g); print(g.pivot(index="MN", columns="T", values="err").round(2))
print("effect of +15 C oil (morning to evening):", round(q.params["dT"] * 1.5, 2), "| effect of 400 -> 1600 kN:", round(q.params["MN"] * 1.2, 2))

print("\n--- D. Where could an 11 h job fit? No bend AND no stop entry on KANT1, from 28.09. to 07.12.")
ev = pd.concat([a[["t"]].assign(end=a.t), s[s.asset == "KANT1"][["t"]].assign(end=s[s.asset == "KANT1"].t + pd.to_timedelta(s[s.asset == "KANT1"]["min"], unit="m"))]).sort_values("t")
ev = ev[ev.t >= "2026-09-28"]; ev["free_h"] = (ev.t.shift(-1) - ev.end).dt.total_seconds() / 3600; ev["until"] = ev.t.shift(-1)
ev["night"] = (ev["until"].dt.normalize() - ev.end.dt.normalize()).dt.days
print("nights Mon-Fri: longest free time", round(ev[ev.night == 1].free_h.max(), 2), "h | nights with 11 h or more free:", int((ev[ev.night == 1].free_h >= 11).sum()), "of", int((ev.night == 1).sum()))
print("weekends with 11 h or more free:", int((ev[ev.night > 1].free_h >= 11).sum()))
print(ev[(ev.t >= "2026-10-01 18:00") & (ev.t < "2026-10-05") & (ev.free_h > 5)][["end", "until", "free_h"]].to_string(index=False, float_format="%.1f"))

print("\n--- E. Start values for the hand correction (fit on the last 10 working days, checked on days it had not seen)")
days = sorted(a.day.unique())
err, naive = [], []
for n in range(len(days) - 15, len(days)):
    tr, te = a[a.day.isin(days[n - 10:n])], a[a.day == days[n]]
    mm = smf.ols("y ~ d + MN + dT", data=tr).fit()
    err += list(te.y - mm.predict(te)); naive += list(te.y - tr.y.mean())
err, naive = np.array(err), np.array(naive)
print("test bends:", len(err), "| mean miss", round(err.mean(), 3), "| sd", round(err.std(), 3), "| within 0.1 deg:", f"{(abs(err) <= 0.1).mean():.0%}", "| within 0.2 deg:", f"{(abs(err) <= 0.2).mean():.0%}", "| largest", round(abs(err).max(), 2))
print("same test with one average for all bends: within 0.1 deg:", f"{(abs(naive) <= 0.1).mean():.0%}", "| within 0.2 deg:", f"{(abs(naive) <= 0.2).mean():.0%}")
tr = a[a.day.isin(days[-10:])]; mm = smf.ols("y ~ d + MN + dT", data=tr).fit()
d8 = (pd.Timestamp("2026-12-08 12:00") - T0).total_seconds() / 86400
g = pd.DataFrame([(F, T) for F in (300, 500, 700, 900, 1100, 1300, 1500) for T in (30, 35, 40, 45)], columns=["kN", "oil"])
g["d"] = d8; g["MN"] = g.kN / 1000; g["dT"] = (g.oil - 38) / 10; g["val"] = mm.predict(g)
print("fitted on", pd.Timestamp(days[-10]).date(), "to", pd.Timestamp(days[-1]).date(), "n", len(tr), "| growth per day", round(mm.params["d"], 4))
print(g.pivot(index="kN", columns="oil", values="val").round(1))
print(g.pivot(index="kN", columns="oil", values="val").round(2))
print("bends per force/oil cell in the fit:"); print(pd.crosstab(pd.cut(tr.kN, [200, 400, 600, 800, 1000, 1200, 1400, 1700]), pd.cut(tr.oil, [25, 32.5, 37.5, 42.5, 55])))
print("at 800 kN, 38 C on 08.12.:", round(float(mm.predict(pd.DataFrame({'d': [d8], 'MN': [0.8], 'dT': [0.0]})).iloc[0]), 2), "| August level at the same bend:", round(float(smf.ols('y ~ MN + dT', data=a[a.mth == '2026-08']).fit().predict(pd.DataFrame({'MN': [0.8], 'dT': [0.0]})).iloc[0]), 2))
d18 = (pd.Timestamp("2026-12-18 12:00") - T0).total_seconds() / 86400
print("if nothing is done, at the same bend on 18.12.:", round(float(mm.predict(pd.DataFrame({'d': [d18], 'MN': [0.8], 'dT': [0.0]})).iloc[0]), 2))
long = smf.ols("y ~ d * (MN + dT)", data=a[a.day > SEAL_DAY]).fit()
print("growth per week since 05.10. at 800 kN, 38 C:", round(7 * (long.params["d"] + 0.8 * long.params["d:MN"]), 3))
