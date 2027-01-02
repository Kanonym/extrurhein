# Does the error depend on press force and oil temperature (wear) or is it the same at every force (sensor)?
import sys; sys.path.insert(0, "/srv/desk/aj/scratch")
from load import *
import statsmodels.formula.api as smf
o = clean()
o["day"] = (o.t.dt.normalize() - pd.Timestamp("2026-08-03")).dt.days
o["wk"] = o.day // 7                      # week number of the list, 0..18
o["F"] = (o.kN - 800) / 100               # per 100 kN, centred at 800 kN
o["T"] = (o.oil - 38) / 10                # per 10 degrees C, centred at 38
o["H"] = (o.t.dt.hour + o.t.dt.minute/60 - 13) / 4   # per 4 hours of the day
o["win"] = pd.cut(o.day, [-1, 27, 55, 83, 111, 200], labels=["03.08.-30.08.", "31.08.-27.09.", "28.09.-25.10.", "26.10.-22.11.", "23.11.-07.12."])
def line(r, name, tag):
    b, (lo, hi), p = r.params[name], r.conf_int().loc[name], r.pvalues[name]
    return f"{tag} {b:+.3f} [{lo:+.3f}; {hi:+.3f}] p={p:.1e}"
print("A. In each 4-week window: correction = level + trend in window + force + oil temperature (robust errors)")
for w, g in o.groupby("win", observed=True):
    r = smf.ols("corr ~ day + F + T", g).fit(cov_type="HC3")
    print(f"{w} n={len(g)} mean {g['corr'].mean():.3f} |", line(r, "F", "per 100 kN"), "|", line(r, "T", "per 10 C"), f"| R2 {r.rsquared:.2f} resid sd {np.sqrt(r.scale):.3f}")
print("\nB. Is it the force or the sheet thickness? Same model plus one level per thickness (force compared inside one thickness)")
for w, g in o.groupby("win", observed=True):
    r = smf.ols("corr ~ day + F + T + C(mm)", g).fit(cov_type="HC3")
    f = r.f_test(" = ".join(["C(mm)[T.%s]" % k for k in (4.0, 5.0, 6.0, 8.0, 10.0)]) + " = 0") if False else None
    w0 = smf.ols("corr ~ day + F + T", g).fit(); w1 = smf.ols("corr ~ day + F + T + C(mm)", g).fit()
    an = w1.compare_f_test(w0)
    print(f"{w} |", line(r, "F", "per 100 kN inside one thickness"), f"| do the thickness levels add anything? F-test p={an[1]:.2f}")
print("\nC. Is it the oil temperature or the time of day? Same model plus hour of day")
for w, g in o.groupby("win", observed=True):
    r = smf.ols("corr ~ day + F + T + H", g).fit(cov_type="HC3")
    r2 = smf.ols("corr ~ day + F + H", g).fit(cov_type="HC3")
    print(f"{w} |", line(r, "T", "per 10 C"), "|", line(r, "H", "per 4 h, oil held equal"), "|| without oil:", line(r2, "H", "per 4 h"))
print("correlation oil temperature with hour of day:", round(o.oil.corr(o.H), 3))
print("\nD. One model for the whole list: correction = g(week) * (1 + b*force + c*oil); g free per week")
from scipy.optimize import least_squares
K = o.wk.max() + 1; wk = o.wk.values; F = o.F.values; T = o["T"].values; y = o["corr"].values
def f(p): return p[wk] * (1 + p[K]*F + p[K+1]*T) - y
s = least_squares(f, np.r_[np.linspace(.15, 1.3, K), .05, .05])
dof = len(y) - K - 2; sig2 = 2*s.cost/dof; cov = np.linalg.inv(s.jac.T @ s.jac) * sig2; se = np.sqrt(np.diag(cov))
print("g per week (at 800 kN, 38 C):", np.round(s.x[:K], 3).tolist())
print(f"b = {100*s.x[K]:.1f} % more error per 100 kN (se {100*se[K]:.1f}); c = {100*s.x[K+1]:.1f} % per 10 C (se {100*se[K+1]:.1f}); resid sd {np.sqrt(sig2):.3f}")
print("error at 1330 kN / error at 400 kN (same week, 38 C): %.2f" % ((1+s.x[K]*5.3)/(1-s.x[K]*4)))
print("error at 48 C / error at 30 C (same week, 800 kN): %.2f" % ((1+s.x[K+1]*1.0)/(1-s.x[K+1]*.8)))
res = -f(s.x)
print("residual sd by fitted level:", pd.Series(res).groupby(pd.cut(y-res, [0,.25,.5,.75,1,1.5,2.5])).std().round(3).to_dict())
print("\nE. If only the sensor drifted, the force term would be 0. Last 4 weeks (10.11.-07.12.):")
g = o[o.day >= o.day.max()-27]
r = smf.ols("corr ~ day + F + T", g).fit(cov_type="HC3"); print("n", len(g), line(r, "F", "per 100 kN"), line(r, "T", "per 10 C"))
lo, hi = g[g.kN <= 500], g[g.kN > 1100]
print("mean correction <=500 kN: %.2f (n=%d) | >1100 kN: %.2f (n=%d) | ratio %.2f | difference %.2f" % (lo["corr"].mean(), len(lo), hi["corr"].mean(), len(hi), hi["corr"].mean()/lo["corr"].mean(), hi["corr"].mean()-lo["corr"].mean()))
c, h = g[g.oil <= 34], g[g.oil > 42]
print("mean correction <=34 C: %.2f (n=%d, mean %d kN) | >42 C: %.2f (n=%d, mean %d kN)" % (c["corr"].mean(), len(c), c.kN.mean(), h["corr"].mean(), len(h), h.kN.mean()))
r0 = smf.ols("corr ~ day + kN + T", g).fit(cov_type="HC3")
print("straight line down to 0 kN (outside the data, lowest job %d kN), at mid-window and 38 C: %.2f" % (o.kN.min(), r0.params["Intercept"] + r0.params["day"]*g.day.mean()))
g = o[o.day < 28]; r0 = smf.ols("corr ~ day + kN + T", g).fit(cov_type="HC3")
print("same for the first 4 weeks: %.2f" % (r0.params["Intercept"] + r0.params["day"]*g.day.mean()))
