"""04 - Did the error change after the reported seal change, or after any other job on KANT1?
Method: interrupted time series. The smooth model (time, force, oil temperature) plus one step at the date tested.
A repair that removes the cause must show as a downward step. Tested against every possible date as a base rate."""
from common import *
import statsmodels.formula.api as smf

a = angles()
T0 = a.t.min()
a["d"] = (a.t - T0).dt.total_seconds() / 86400
a["y"] = a["corr"]; a["MN"] = a.kN / 1000.0; a["dT"] = (a.oil - 38) / 10.0
BASE = "y ~ (d + I(d**2)) * (MN + dT)"


def step(date, data=a, base=BASE):
    x = data.copy()
    x["S"] = (x.t >= date).astype(float)
    m = smf.ols(base + " + S", data=x).fit()
    lo, hi = m.conf_int().loc["S"]
    return m.params["S"], lo, hi, m.pvalues["S"]


print("--- A. Raw comparison around the reported job: same weekdays, five working days before and after")
days = sorted(a.day.unique())
i0 = days.index(SEAL_DAY)
b5, a5 = days[i0 - 5:i0], days[i0 + 1:i0 + 6]
B, A = a[a.day.isin(b5)], a[a.day.isin(a5)]
print("before", [pd.Timestamp(x).strftime("%d.%m.") for x in b5], "n", len(B), "mean corr", round(B.y.mean(), 3), "mean kN", round(B.kN.mean()), "mean oil", round(B.oil.mean(), 1))
print("after ", [pd.Timestamp(x).strftime("%d.%m.") for x in a5], "n", len(A), "mean corr", round(A.y.mean(), 3), "mean kN", round(A.kN.mean()), "mean oil", round(A.oil.mean(), 1))
# same force and temperature
for nm, x in (("before", B), ("after", A)):
    m = smf.ols("y ~ MN + dT", data=x).fit()
    pr = m.get_prediction(pd.DataFrame({"MN": [0.8], "dT": [0.0]})).summary_frame()
    print(nm, "at 800 kN and 38 C:", pr[["mean", "mean_ci_lower", "mean_ci_upper"]].round(3).iloc[0].to_dict(), "| slope per 1000 kN", round(m.params["MN"], 3))

print("\n--- B. Step tests with the smooth model")
for lab, date in (("seal change reported done 02.10. (first bend after the weekend 05.10.)", "2026-10-03"),
                  ("same, tested at the start of 02.10.", "2026-10-02"),
                  ("day after the kit left the store 05.10.", "2026-10-06"),
                  ("transducer calibrated 14.09.", "2026-09-15")):
    s, lo, hi, p = step(pd.Timestamp(date))
    print(f"{lab:75s} step {s:+.3f} deg (95% {lo:+.3f}..{hi:+.3f}) p={p:.2f}")

o = orders()
k = o[(o.asset == "KANT1") & (o.done >= "2026-08-03")]
print("\nEvery KANT1 order completed in the window:")
for _, r in k.iterrows():
    s, lo, hi, p = step(r.done + pd.Timedelta(days=1))
    print(f"{r.order} {r.work:40s} done {r.done:%d.%m.} by {r['by']:6s} step {s:+.3f} (95% {lo:+.3f}..{hi:+.3f}) p={p:.2f}")

print("\n--- C. Base rate: the same step test at every working day in the window")
res = []
for dd in days[5:-5]:
    s, lo, hi, p = step(pd.Timestamp(dd))
    res.append((pd.Timestamp(dd), s, p))
R = pd.DataFrame(res, columns=["date", "step", "p"])
print("steps over all", len(R), "dates: min", R.step.min().round(3), "on", R.loc[R.step.idxmin(), "date"].date(), "| max", R.step.max().round(3), "on", R.loc[R.step.idxmax(), "date"].date(), "| sd", R.step.std().round(3))
print("dates with p<0.05:", int((R.p < 0.05).sum()), "of", len(R))
print(R.sort_values("p").head(10).to_string(index=False, float_format="%.4f"))

print("\n--- D. Local test, 20 working days each side of the weekend 03./04.10., straight-line growth")
w = a[a.day.isin(days[i0 - 19:i0 + 21])]
s, lo, hi, p = step(pd.Timestamp("2026-10-03"), w, "y ~ d * (MN + dT)")
print("rows", len(w), w.day.min().date(), "-", w.day.max().date(), f"step {s:+.3f} (95% {lo:+.3f}..{hi:+.3f}) p={p:.2f}")

print("\n--- E. What a full repair would have looked like")
lvl = smf.ols(BASE, data=a).fit()
q = pd.DataFrame({"d": [(pd.Timestamp('2026-10-02 12:00') - T0).total_seconds() / 86400], "MN": [0.8], "dT": [0.0]})
q0 = pd.DataFrame({"d": [0.5], "MN": [0.8], "dT": [0.0]})
print("model error at 800 kN, 38 C on 02.10.:", round(float(lvl.predict(q).iloc[0]), 3), "| on 03.08.:", round(float(lvl.predict(q0).iloc[0]), 3), "-> expected drop if the cause had been removed: about", round(float(lvl.predict(q).iloc[0] - lvl.predict(q0).iloc[0]), 2))

print("\n--- F. Growth rate before and after")
for nm, x in (("03.08.-02.10.", a[a.day <= SEAL_DAY]), ("05.10.-07.12.", a[a.day > SEAL_DAY])):
    m = smf.ols("y ~ d + MN + dT", data=x).fit()
    print(nm, "n", len(x), "growth per 30 days:", round(m.params["d"] * 30, 3), "deg")
