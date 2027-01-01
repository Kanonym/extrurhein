# Can anything else explain the hole position once the excess head temperature is known? And what about the other way round?
from common import *
import numpy as np, statsmodels.api as sm, statsmodels.formula.api as smf
from scipy import stats
pd.set_option("display.width", 240); pd.set_option("display.max_rows", 300)
d = pd.read_pickle("/srv/desk/c/scratch/log_exp.pkl"); a = pd.read_pickle("/srv/desk/c/scratch/runs_exp.pkl")
S0, S1 = pd.Timestamp("2026-10-29 10:10"), pd.Timestamp("2026-10-29 12:20")
# 1. lag: the steel follows the sensor with a delay. Low-pass the excess (restarting at 0 each morning) and see which delay fits best.
d = d.reset_index(drop=True); day = d.day.to_numpy(); ex = d.excess.to_numpy(); tt = d.t.to_numpy()
def lowpass(tau):
    if tau == 0: return ex.copy()
    o = np.zeros(len(ex)); 
    for i in range(1, len(ex)):
        if day[i] != day[i - 1]: o[i] = 0; continue
        dt = (tt[i] - tt[i - 1]) / np.timedelta64(1, "m"); o[i] = o[i - 1] + (ex[i] - o[i - 1]) * (1 - np.exp(-dt / tau))
    return o
def at(col):
    return np.array([col[((d.t >= r.bore_t0) & (d.t <= r.bore_t1) & (d.run == 1)).to_numpy()].mean() for r in a.itertuples()])
print("lag [min]  R2(all 104)  residual SD [um]  slope [um/K]")
best = None
for tau in [0, 15, 30, 45, 60, 75, 90, 120, 150, 180, 240]:
    a["q"] = at(lowpass(tau)); m = a[a.y.notna()]; f = sm.OLS(m.y, sm.add_constant(m.q)).fit()
    print(f"{tau:6d}     {f.rsquared:.3f}        {np.sqrt(f.scale)*1000:.2f}             {f.params['q']*1000:.2f}")
    if best is None or f.rsquared > best[1]: best = (tau, f.rsquared)
TAU = best[0]; a["exl"] = at(lowpass(TAU)); print("best delay", TAU, "min")
m = a[a.y.notna()].copy(); m["ym"] = m.y * 1000; aft = m[m.bore_t1 > S1].copy(); bef = m[m.bore_t1 < S0].copy()
print("\nscatter of Y before the service (nothing wrong): SD %.1f um; residual SD after the service with this one variable: %.1f um" % (bef.ym.std(), np.sqrt(sm.OLS(aft.ym, sm.add_constant(aft.exl)).fit().scale)))
f0 = sm.OLS(aft.ym, sm.add_constant(aft.exl)).fit(); print("after service: Y[um] = %.1f + %.2f*excess, R2 %.3f, 95%% CI of slope %s" % (f0.params["const"], f0.params["exl"], f0.rsquared, f0.conf_int().loc["exl"].round(1).tolist()))
fb = sm.OLS(m.ym, sm.add_constant(m.exl)).fit(); print("all runs:      Y[um] = %.1f + %.2f*excess, R2 %.3f" % (fb.params["const"], fb.params["exl"], fb.rsquared))
# 2. rivals, parts bored after the service
aft["days"] = (aft.bore_t1 - S1).dt.total_seconds() / 86400; aft["late"] = (aft["shift"] == "late").astype(int); aft["old_batch"] = (aft.batch == "S-2588").astype(int)
aft["WK"] = (aft.kind == "WK").astype(int); aft["rework"] = (aft.k > 0).astype(int); aft["t14h"] = aft.t14_age / 60; aft["runh"] = aft.run_since_shift_start / 60; aft["after_9nov"] = (aft.bore_t1 >= pd.Timestamp("2026-11-09")).astype(int)
aft["inspector_TK"] = (aft.insp == "TK").astype(int); aft["after_restart"] = (aft.bore_t1 >= pd.Timestamp("2026-11-05 12:41")).astype(int)
print("\nrival alone against the hole position, and what is left of it once the excess temperature is in the model (n=%d, after service)" % len(aft))
print(f"{'rival':24s} {'R2 alone':>9s} {'p alone':>9s} | {'effect with excess':>19s} {'p':>7s} {'R2 both':>8s}")
for v, lab in [("old_batch", "batch S-2588 vs S-2611"), ("late", "late shift"), ("after_9nov", "new colleague alone"), ("after_restart", "after PC restart 5 Nov"), ("t14h", "T14 tool age [h]"), ("load_rough", "roughing load [%]"), ("WK", "die head vs mandrel h."), ("rework", "rework vs new part"), ("runh", "running hours in day"), ("days", "days since service"), ("flow_bore", "coolant flow alone"), ("room", "measuring room temp"), ("inspector_TK", "inspector")]:
    s = aft.dropna(subset=[v]); f1 = sm.OLS(s.ym, sm.add_constant(s[[v]])).fit(); f2 = sm.OLS(s.ym, sm.add_constant(s[["exl", v]])).fit()
    print(f"{lab:24s} {f1.rsquared:9.3f} {f1.pvalues[v]:9.1e} | {f2.params[v]:+13.2f} um    {f2.pvalues[v]:7.2f} {f2.rsquared:8.3f}")
print("\nexcess temperature after all rivals together:")
s = aft.dropna(subset=["t14h", "load_rough"]); vs = ["old_batch", "late", "after_9nov", "t14h", "load_rough", "WK", "rework"]
fr = sm.OLS(s.ym, sm.add_constant(s[vs])).fit(); ff = sm.OLS(s.ym, sm.add_constant(s[vs + ["exl"]])).fit()
print("  rivals only R2 %.3f; plus excess R2 %.3f; slope of excess %.2f um/K, p %.1e; F-test of the rivals given excess p = %.2f" % (fr.rsquared, ff.rsquared, ff.params["exl"], ff.pvalues["exl"], ff.compare_f_test(sm.OLS(s.ym, sm.add_constant(s[["exl"]])).fit())[1]))
a.to_pickle("/srv/desk/c/scratch/runs_lag.pkl")
open("/srv/desk/c/scratch/tau.txt", "w").write(str(TAU))
