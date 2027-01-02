# Checks that could overturn the finding.
import sys; sys.path.insert(0, "/srv/desk/aj/scratch")
from load import *
from scipy.optimize import least_squares
from scipy import stats
import statsmodels.api as sm, statsmodels.formula.api as smf
o = clean(); o["date"] = o.t.dt.normalize(); o["day"] = (o.date - pd.Timestamp("2026-08-03")).dt.days
o["wk"] = o.day//7; o["F"] = (o.kN-800)/100; o["T"] = (o.oil-38)/10; o["hr"] = o.t.dt.hour+o.t.dt.minute/60; o["H"] = (o.hr-13)/4
y = o["corr"].values; K = o.wk.max()+1; wk = o.wk.values
def fit(cols):
    X = o[cols].values.astype(float)
    s = least_squares(lambda p: p[wk]*(1+X@p[K:])-y, np.r_[np.linspace(.15, 1.3, K), np.full(X.shape[1], .02)])
    dof = len(y)-K-X.shape[1]; v = 2*s.cost/dof; se = np.sqrt(np.diag(np.linalg.inv(s.jac.T@s.jac)*v))
    return s, se, 2*s.cost, dof
def show(cols):
    s, se, ssr, dof = fit(cols)
    print("   ", "; ".join(f"{c} {100*s.x[K+i]:+.1f} % [{100*(s.x[K+i]-1.96*se[K+i]):+.1f}; {100*(s.x[K+i]+1.96*se[K+i]):+.1f}]" for i, c in enumerate(cols)), f"| ssr {ssr:.3f}")
    return ssr, dof
def ftest(a, b):
    (s0, d0), (s1, d1) = a, b; f = ((s0-s1)/(d0-d1))/(s1/d1); return f, stats.f.sf(f, d0-d1, d1)
print("1. Whole list, one level per week, percent change of the error. F per 100 kN, T per 10 C, H per 4 hours of the day")
a0 = show(["F", "T"]); a1 = show(["F", "T", "H"]); print("    hour of day on top of oil temperature: F=%.2f p=%.2f" % ftest(a0, a1))
a2 = show(["F", "H"]);  print("    oil temperature on top of hour of day: F=%.1f p=%.1e" % ftest(a2, a1))
for k in (3, 4, 5, 6, 8): o["mm%d" % k] = (o.mm == k).astype(float)
D = ["mm%d" % k for k in (3, 4, 5, 6, 8)]
a3 = show(["F", "T"]+D); print("    sheet thickness on top of press force: F=%.2f p=%.2f" % ftest(a0, a3))
a4 = show(["T"]+D); print("    press force on top of thickness: F=%.0f p=%.1e" % ftest(a4, a3))
print("    wear alone by thickness 3 mm jobs only, last 8 weeks, slope per 100 kN:", end=" ")
g = o[(o.mm == 3) & (o.day >= o.day.max()-55)]; r = smf.ols("corr ~ day + F + T", g).fit(cov_type="HC3"); print("%.3f [%.3f; %.3f], n=%d, %d-%d kN" % (r.params["F"], *r.conf_int().loc["F"], len(g), g.kN.min(), g.kN.max()))
print("\n2. Could a repair have gone unseen? Step at each weekend, straight line 3 weeks before and 3 weeks after")
s, se, _, _ = fit(["F", "T"]); o["adj"] = y/(1+s.x[K]*o.F+s.x[K+1]*o["T"]); rows = []
for m in pd.date_range("2026-08-10", "2026-11-30", freq="7D"):
    dd = (m-pd.Timestamp("2026-08-03")).days; g = o[(o.day >= dd-21) & (o.day < dd+21)]
    X = np.c_[np.ones(len(g)), (g.day-dd)/7, (g.day >= dd).astype(float)]
    r = sm.OLS(g.adj, X).fit(cov_type="HC3"); rows.append((m.date(), r.params.iloc[2], r.bse.iloc[2]))
q = pd.DataFrame(rows, columns=["monday", "step", "se"]); q["lo"] = q.step-1.96*q.se; q["hi"] = q.step+1.96*q.se; print(q.round(3).to_string())
oc = q[q.monday >= pd.Timestamp("2026-10-05").date()]
print("from October: deepest step %.3f, lower 95%% bound of any step %.3f -> a drop of more than %.2f deg would have been seen" % (oc.step.min(), oc.lo.min(), -oc.lo.min()))
lv = o[o.day.between(112, 125)].adj.mean(); print("level in the last two weeks %.2f deg, so that is %.0f %% of the error" % (lv, 100*-oc.lo.min()/lv))
pre = o[(o.day >= 105) & (o.day < 126)]; r = np.polyfit(pre.day, pre.adj, 1); last = o[o.date == "2026-12-07"]
print("07.12.2026 (after the last weekend): mean adjusted %.3f, expected from the 3 weeks before %.3f, standard error %.3f, %d jobs at %d kN on average" % (last.adj.mean(), np.polyval(r, 126), last.adj.std()/np.sqrt(len(last)), len(last), last.kN.mean()))
print("\n3. Did the press force readings drift for the same thickness? (a drifting sensor would show here)")
o["lk"] = np.log(o.kN); r = smf.ols("lk ~ day + C(mm)", o).fit(cov_type="HC3"); lo, hi = r.conf_int().loc["day"]
print("change of kN over the %d days at equal thickness: %+.1f %% [%+.1f; %+.1f]" % (o.day.max(), 100*(np.exp(r.params["day"]*o.day.max())-1), 100*(np.exp(lo*o.day.max())-1), 100*(np.exp(hi*o.day.max())-1)))
print("\n4. Does the oil run hotter than in summer at the same hour?")
r = smf.ols("oil ~ day + hr", o).fit(cov_type="HC3"); lo, hi = r.conf_int().loc["day"]
print("change over the list %+.1f C [%+.1f; %+.1f]; warm-up %.1f C per hour; mean first job of the day %.1f C, last job %.1f C" % (r.params["day"]*o.day.max(), lo*o.day.max(), hi*o.day.max(), r.params["hr"], o.groupby("date").oil.first().mean(), o.groupby("date").oil.last().mean()))
print("\n5. Clock of the list: clocks went back on 25.10.2026. First job of the day before / after:")
f = o.groupby("date").t.min(); m = (f-f.index).dt.total_seconds()/3600
fm = lambda h: "%02d:%02d" % (int(h), round((h % 1)*60)); print("mean %s before, %s after -> local wall clock, no jump of one hour" % (fm(m[m.index < "2026-10-25"].mean()), fm(m[m.index > "2026-10-25"].mean())))
l = o.groupby("date").t.max(); ml = (l-l.index).dt.total_seconds()/3600; print("mean last job %s before, %s after" % (fm(ml[ml.index < "2026-10-25"].mean()), fm(ml[ml.index > "2026-10-25"].mean())))
print("\n6. The shift leader's sentence 'August 0.2 degrees, now over one degree':")
print(o.groupby(o.t.dt.to_period("M"))["corr"].agg(["size", "mean"]).round(3).to_string())
w = o[(o.date >= "2026-11-30") & (o.date <= "2026-12-04")]; print("last full week 30.11.-04.12.: mean %.2f, n=%d, highest %.2f" % (w["corr"].mean(), len(w), w["corr"].max()))
