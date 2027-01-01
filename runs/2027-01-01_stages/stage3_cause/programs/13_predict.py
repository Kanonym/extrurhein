# Honest test of the model: leave-one-out over November, then predictions for the parts not measured yet.
from common import *
import numpy as np, statsmodels.api as sm
from scipy import stats
pd.set_option("display.width", 240); pd.set_option("display.max_rows", 300)
a = pd.read_pickle("/srv/desk/c/scratch/runs_lag.pkl"); d = pd.read_pickle("/srv/desk/c/scratch/log_exp.pkl")
S1 = pd.Timestamp("2026-10-29 12:20"); z = a[(a.bore_t1 > S1) & a.y.notna()].copy(); z["ym"] = z.y * 1000
# leave-one-out
pr = []
for i in z.index:
    t = z.drop(i); f = sm.OLS(t.ym, sm.add_constant(t.exl)).fit(); pr.append(f.params["const"] + f.params["exl"] * z.exl[i])
z["loo"] = pr; err = z.ym - z.loo; print("leave-one-out over %d borings after the service: RMSE %.1f um, mean abs error %.1f um, worst %.1f um" % (len(z), np.sqrt((err ** 2).mean()), err.abs().mean(), err.abs().max()))
print("good/bad called right (limit 25 um):", ((z.loo > 25) == (z.ym > 25)).sum(), "of", len(z), "; wrong:", z[(z.loo > 25) != (z.ym > 25)][["prg", "k", "ym", "loo"]].round(1).values.tolist())
# trained only on what was known when the quality round met (17 Nov 10:00), tested on everything bored after it
tr = z[z.tmeas < pd.Timestamp("2026-11-17 10:00")]; te = z[z.bore_t1 > pd.Timestamp("2026-11-17 10:00")]; f = sm.OLS(tr.ym, sm.add_constant(tr.exl)).fit()
te = te.assign(p=f.params["const"] + f.params["exl"] * te.exl); print("trained on %d borings known on 17 Nov 10:00, tested on the next %d: RMSE %.1f um, mean error %+.1f" % (len(tr), len(te), np.sqrt(((te.ym - te.p) ** 2).mean()), (te.ym - te.p).mean()))
print(te[["prg", "k", "ym", "p"]].round(0).to_string(index=False))
F = sm.OLS(z.ym, sm.add_constant(z.exl)).fit(); n = len(z); s = np.sqrt(F.scale); xb = z.exl.mean(); sxx = ((z.exl - xb) ** 2).sum()
def predict(x, lab):
    mu = F.params["const"] + F.params["exl"] * x; se = s * np.sqrt(1 + 1 / n + (x - xb) ** 2 / sxx); q = stats.t.ppf(0.975, n - 2)
    print(f"{lab:46s} excess (delayed) {x:.2f} K -> Y = {mu/1000:+.3f} mm, 95 % range {(mu-q*se)/1000:+.3f} to {(mu+q*se)/1000:+.3f}, chance out of tolerance {100*(1-stats.t.cdf((25-mu)/se, n-2)):.0f} %")
print("\npredictions for parts not measured yet")
for p, lab in [("DH3370_OP20", "DH-3370, new, bored today"), ("WK4488_NA", "WK-4488, rework, bored today")]:
    r = a[a.prg == p].iloc[0]; print("  ", p, "bored", r.bore_t0.strftime("%H:%M"), "-", r.bore_t1.strftime("%H:%M"), "head %.1f C" % r.T_bore, "flow %.1f" % r.flow_bore, " running min since 06:00:", r.run_since_shift_start); predict(r.exl, "   " + lab)
# WK-4639: on the machine at 14:00. Where is it in its program, how long until the seat hole in comparable programs?
g = d[d.PRG == "WK4639_OP20"]; print("\nWK4639_OP20 so far, wall clock", g.t.iloc[0], "to", g.t.iloc[-1], " minutes", len(g))
g = g.assign(stepno=((g.rpm > 0) & (g.rpm.shift(fill_value=0) == 0)).cumsum()); print(g[g.rpm > 0].groupby("stepno").agg(t0=("t", "min"), t1=("t", "max"), rpm=("rpm", "median"), load=("load", "median"), head=("thead", "last")).round(1).to_string())
rem = []
for r in a[(a.k == 0) & (a.kind == "WK")].itertuples():
    q = d[(d.PRG == r.prg) & (d.run == 1)]; semi = q[(q.rpm > 2400) & (q.load > 17)]; bore = r.bore_t0
    if len(semi) == 0 or r.bore_rule != "1,040-1,050 rpm step": continue
    # running minutes between the start of pre-finishing and the start of the seat hole step
    rem.append(len(q[(q.t >= semi.t.iloc[0]) & (q.t < bore)]))
rem = np.array(rem); print("die heads: running minutes from the first pre-finishing step to the seat hole step: n=%d, median %d, range %d to %d" % (len(rem), np.median(rem), rem.min(), rem.max()))
semi = g[(g.rpm > 2400) & (g.load > 17)]; done = len(g[g.t >= semi.t.iloc[0]]) if len(semi) else 0
print("WK-4639: pre-finishing began", semi.t.iloc[0] if len(semi) else None, "; minutes in it by 13:59:", done, "-> seat hole expected in about", int(np.median(rem[rem > done]) - done) if (rem > done).any() else "?", "min (from comparable programs, quartiles", np.percentile(rem[rem > done] - done, [25, 75]).round().tolist(), "; shortest", int((rem[rem > done] - done).min()), ")")
last = d.iloc[-1]; print("head now %.1f C, flow %.1f l/min, expected head %.1f C, excess %.1f K" % (d.thead.tail(15).mean(), d.flow.tail(15).mean(), d.T_exp.tail(15).mean(), d.excess.tail(15).mean()))
predict(d.excess.tail(60).mean(), "   WK-4639 if bored in the state of the last hour")
