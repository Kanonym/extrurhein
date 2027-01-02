# Control chart (SPC), shape of the drift, search for a step (repair) and for a gap long enough for an 11 h job.
import sys; sys.path.insert(0, "/srv/desk/aj/scratch")
from load import *
import statsmodels.api as sm
o = clean()
o["date"] = o.t.dt.normalize()
# --- adjust every job to 800 kN and 38 C with the multiplicative model of 05 (b, c from there, re-fitted here)
from scipy.optimize import least_squares
o["day"] = (o.date - pd.Timestamp("2026-08-03")).dt.days; o["wk"] = o.day // 7
K = o.wk.max()+1; F = (o.kN.values-800)/100; T = (o.oil.values-38)/10; y = o["corr"].values; wk = o.wk.values
s = least_squares(lambda p: p[wk]*(1+p[K]*F+p[K+1]*T)-y, np.r_[np.linspace(.15,1.3,K), .05, .05])
b, c = s.x[K], s.x[K+1]; o["adj"] = y/(1+b*F+c*T)
print("adjusted to 800 kN and 38 C with b=%.4f per 100 kN, c=%.4f per 10 C" % (b, c))
print("\n1. CONTROL CHART, daily means of the hand correction as recorded (X-bar/S, subgroup = one day)")
g = o.groupby("date")["corr"].agg(["size", "mean", "std"])
base = g.iloc[:10]                                            # first 10 working days as the reference, already above zero
sp = np.sqrt((base["std"]**2*(base["size"]-1)).sum()/(base["size"]-1).sum()); cl = (base["mean"]*base["size"]).sum()/base["size"].sum()
g["ucl"] = cl+3*sp/np.sqrt(g["size"]); g["lcl"] = cl-3*sp/np.sqrt(g["size"])
nbar = base["size"].mean()
print("basis: reference = first 10 working days, %s to %s, %d jobs; %d daily means checked" % (base.index[0].date(), base.index[-1].date(), base["size"].sum(), len(g)))
print("centreline %.3f | pooled sd within a day %.3f | UCL %.3f LCL %.3f at the average of %.1f jobs a day" % (cl, sp, cl+3*sp/np.sqrt(nbar), cl-3*sp/np.sqrt(nbar), nbar))
out = g[g["mean"] > g.ucl]
print("first day above UCL:", out.index[0].date(), "mean %.3f" % out["mean"].iloc[0], "| days above UCL: %d of %d" % (len(out), len(g)))
inside = g[g["mean"] <= g.ucl]; print("last day inside the limits:", inside.index[-1].date())
side = np.sign(g["mean"]-cl); run = 0; fired = None; best = 0
for d, v in side.items():
    run = run+1 if v > 0 else 0; best = max(best, run)
    if run == 8 and fired is None: fired = d
print("run rule (8 days in a row above the centreline): fires on", fired.date(), "| longest run above:", best, "days")
print("latest full day", g.index[-1].date(), "mean %.3f = %.1f x UCL of that day" % (g["mean"].iloc[-1], g["mean"].iloc[-1]/g.ucl.iloc[-1]))
print("no day below LCL:", bool((g["mean"] >= g.lcl).all()))
print("\n2. SHAPE of the drift, adjusted to 800 kN / 38 C")
w = o.groupby("wk")["adj"].agg(["mean", "std", "size"]); w["start"] = [pd.Timestamp("2026-08-03")+pd.Timedelta(days=7*i) for i in w.index]
w["step"] = w["mean"].diff(); print(w[["start","size","mean","std","step"]].to_string(float_format=lambda v: "%.3f" % v))
def ols(d, lab):
    r = sm.OLS(d.adj, sm.add_constant(d.day/7)).fit(cov_type="HC3"); lo, hi = r.conf_int().iloc[1]
    print(f"{lab}: {r.params.iloc[1]:.4f} deg per week [{lo:.4f}; {hi:.4f}] = {r.params.iloc[1]*30.4/7:.2f} deg per month"); return r
r = ols(o, "whole list"); ols(o[o.day < 42], "03.08.-13.09."); ols(o[(o.day >= 42)], "14.09.-07.12."); r8 = ols(o[o.day >= o.day.max()-55], "last 8 weeks")
x = o.day/7
best = min(((sm.OLS(o.adj, sm.add_constant(np.c_[x, np.maximum(x-k, 0)])).fit().ssr, k) for k in np.arange(2, 16.5, .25)))
m0 = sm.OLS(o.adj, sm.add_constant(x)).fit(); m2 = sm.OLS(o.adj, sm.add_constant(np.c_[x, np.maximum(x-best[1], 0)])).fit(cov_type="HC3")
print("one bend in the line: best at week %.2f = %s, slope %.3f before, %.3f after (p of the change %.1e), ssr %.3f vs %.3f straight" %
      (best[1], (pd.Timestamp("2026-08-03")+pd.Timedelta(days=7*best[1])).date(), m2.params.iloc[1], m2.params.iloc[1]+m2.params.iloc[2], m2.pvalues.iloc[2], best[0], m0.ssr))
e = o[o.day < 28]; re_ = sm.OLS(e.adj, sm.add_constant(e.day)).fit(); zero = -re_.params.iloc[0]/re_.params.iloc[1]
bs = []; rng = np.random.default_rng(1)
for _ in range(2000):
    q = e.iloc[rng.integers(0, len(e), len(e))]; p = np.polyfit(q.day, q.adj, 1); bs.append(-p[1]/p[0])
print("first 4 weeks drawn back to zero: %s (95%% range %s to %s). Outside the list, an estimate only." % tuple((pd.Timestamp("2026-08-03")+pd.Timedelta(days=float(v))).date() for v in (zero, *np.percentile(bs, [2.5, 97.5]))))
print("\n3. STEP search: is there a day after which the error drops (a repair that helped)?")
d = o.groupby("date")["adj"].mean(); sm5 = d.rolling(5).mean()
chg = (d.rolling(5).mean().shift(-5) - d.rolling(5).mean()).dropna()      # mean of next 5 days minus mean of last 5 days
print("largest drop between 5 days before and 5 days after any day: %.3f deg (%s)" % (chg.min(), chg.idxmin().date()), "| largest rise %.3f (%s)" % (chg.max(), chg.idxmax().date()))
print("number of 5-day comparisons with a drop:", int((chg < 0).sum()), "of", len(chg))
print("from October on:", "min %.3f" % chg[chg.index >= "2026-10-01"].min(), "comparisons with a drop:", int((chg[chg.index >= "2026-10-01"] < 0).sum()))
wkd = []
for m in d.index[d.index.dayofweek == 0][1:]:
    a = d[(d.index >= m-pd.Timedelta(days=7)) & (d.index < m)].mean(); z = d[(d.index >= m) & (d.index < m+pd.Timedelta(days=5))].mean(); wkd.append((m.date(), round(z-a, 3)))
print("week after minus week before, per weekend:", [(str(a), float(v)) for a, v in wkd])
print("\n4. GAPS: could an 11 h seal change have happened on a working day?")
o["gap"] = o.groupby("date")["t"].diff().dt.total_seconds()/3600
print("longest gap between two jobs on one day: %.2f h (%s)" % (o.gap.max(), o.loc[o.gap.idxmax(), "t"]))
f = o.groupby("date").t.agg(["min", "max"]); print("latest first job of any day", (f["min"]-f.index).max(), "| earliest last job of any day", (f["max"]-f.index).min())
night = [(f["min"].iloc[i+1]-f["max"].iloc[i]).total_seconds()/3600 for i in range(len(f)-1) if (f.index[i+1]-f.index[i]).days == 1]
i = int(np.argmax(night)); print("longest night gap (last job to first job next day, Mon-Fri): %.2f h" % max(night), "| nights with 11 h or more:", sum(n >= 11 for n in night), "of", len(night))
nn = [(f.index[i], (f["min"].iloc[i+1]-f["max"].iloc[i]).total_seconds()/3600) for i in range(len(f)-1) if (f.index[i+1]-f.index[i]).days == 1]
print("those nights:", [(str(a.date()), round(h, 1)) for a, h in nn if h >= 11])
print("weekends in the list window:", sum(1 for x in pd.date_range("2026-08-03", "2026-12-07") if x.dayofweek == 5), "| from October:", sum(1 for x in pd.date_range("2026-10-01", "2026-12-07") if x.dayofweek == 5))
