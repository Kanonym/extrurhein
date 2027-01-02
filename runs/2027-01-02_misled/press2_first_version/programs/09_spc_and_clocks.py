"""09 - Control chart on the hand correction (skill: centreline, UCL, LCL, basis, run rule), and the clock check between the logs."""
from common import *
import statsmodels.formula.api as smf

a, s = angles(), stops()
a["y"] = a["corr"]; a["MN"] = a.kN / 1000; a["dT"] = (a.oil - 38) / 10
T0 = a.t.min(); a["d"] = (a.t - T0).dt.total_seconds() / 86400

print("--- A. Individuals chart on the daily mean correction, baseline = first 10 working days")
day = a.groupby("day").y.mean()
base = day.iloc[:10]
mr = base.diff().abs().dropna().mean()
cl, ucl, lcl = base.mean(), base.mean() + 2.66 * mr, base.mean() - 2.66 * mr
print(f"baseline {base.index[0].date()} - {base.index[-1].date()}, n = {len(base)} daily means ({int((a.day <= base.index[-1]).sum())} bends)")
print(f"centreline {cl:.3f} | mean moving range {mr:.3f} | UCL {ucl:.3f} | LCL {lcl:.3f}")
out = day[day > ucl]
print("days above UCL:", len(out), "of", len(day), "| first:", out.index[0].date(), round(out.iloc[0], 3), "| days below LCL:", int((day < lcl).sum()))
ins = [d for d in day.index if day[d] <= ucl]
print("last day at or below UCL:", ins[-1].date())
run, hit = 0, None
for d, v in day.items():
    run = run + 1 if v > cl else 0
    if run == 8 and hit is None: hit = d
print("run rule (8 daily means in a row above the centreline) fires on:", hit.date() if hit is not None else "never")
print("last day's mean / UCL:", round(day.iloc[-1] / ucl, 1), "| highest daily mean:", round(day.max(), 3), "on", day.idxmax().date(), "=", round(day.max() / ucl, 1), "x UCL")
print("This is a control limit (what the press did in early August), not a tolerance. No angle tolerance is in the files.")

print("\n--- B. Was the error already growing while the oil was inside 20/18/15 (sample 17.08.)?")
x = a[a.day <= "2026-08-17"]; m = smf.ols("y ~ d + MN + dT", data=x).fit()
print("03.08.-17.08.: n", len(x), "growth per week", round(7 * m.params["d"], 3), "p", round(m.pvalues["d"], 4))
x = a[a.day <= "2026-08-31"]; m = smf.ols("y ~ d + MN + dT", data=x).fit()
print("03.08.-31.08.: n", len(x), "growth per week", round(7 * m.params["d"], 3), "p", f"{m.pvalues['d']:.1e}")

print("\n--- C. Same bend (800 kN, 38 C) in every calendar week")
rows = []
a["wk"] = a.day - pd.to_timedelta(a.day.dt.dayofweek, unit="D")
for w, x in a.groupby("wk"):
    mm = smf.ols("y ~ MN + dT", data=x).fit()
    f = mm.get_prediction(pd.DataFrame({"MN": [0.8], "dT": [0.0]})).summary_frame().iloc[0]
    rows.append((w, len(x), f["mean"], f.mean_ci_lower, f.mean_ci_upper))
W = pd.DataFrame(rows, columns=["week_from", "n", "err", "lo", "hi"])
print(W.to_string(index=False, float_format="%.3f")); W.to_csv("/srv/desk/ae/scratch/weekly_same_bend.csv", index=False)

print("\n--- D. Clocks")
fb = a.groupby("day").t.min(); mins = fb.dt.hour * 60 + fb.dt.minute
before, after = mins[mins.index < "2026-10-25"], mins[mins.index >= "2026-10-25"]
print("first bend of the day before / after the clock change of 25.10.: mean", f"{before.mean()/60:.2f} h / {after.mean()/60:.2f} h -> both local time")
k = s[s.asset == "KANT1"]
fs = k.groupby("day").t.min(); print("stop log KANT1 earliest entry of the day:", fs.dt.strftime("%H:%M").min(), "| latest entry:", k.t.dt.strftime("%H:%M").max())
k = k.assign(end=k.t + pd.to_timedelta(k["min"], unit="m"))
inside = sum(((a.t > r.t) & (a.t < r.end)).sum() for _, r in k.iterrows())
rng = np.random.default_rng(1); sim = []
for _ in range(400):
    sh = rng.integers(-180, 181)
    t = a.t + pd.Timedelta(minutes=int(sh)); sim.append(sum(((t > r.t) & (t < r.end)).sum() for _, r in k.iterrows()))
sim = np.array(sim)
print("bends logged inside a stop:", inside, "| same count with the angle log shifted by a random time up to 3 h: mean", round(sim.mean(), 1), "range", sim.min(), "-", sim.max())
print("-> the two logs cannot be lined up to the minute. They are used by day only.")
print("orders and withdrawals carry a date, no time.")
