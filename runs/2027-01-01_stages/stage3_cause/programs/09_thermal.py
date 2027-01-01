# What head temperature would the head have had at normal coolant flow? Fitted on October only, then run forward over November.
# Excess = measured head temperature minus that expected value, at the moment the seat hole is bored.
from common import *
import numpy as np, statsmodels.api as sm
pd.set_option("display.width", 240); pd.set_option("display.max_rows", 300)
d = pd.read_pickle("/srv/desk/c/scratch/log.pkl"); a = pd.read_pickle("/srv/desk/c/scratch/runs.pkl")
SERVICE = pd.Timestamp("2026-10-29 10:10")
d["day"] = d.t.dt.date; d["run"] = (d.ST == 2).astype(float)
d["dT"] = d.groupby("day").thead.shift(-1) - d.thead; d["gapok"] = d.groupby("day").t.diff(-1).dt.total_seconds().eq(-60)
o = d[(d.t < SERVICE) & d.gapok & d.dT.notna()].copy()
# minute model: dT = c0 + c1*(T-20) + c2*running + c3*rpm/1000 + c4*load   (training: 5 Oct to 29 Oct 10:10, flow 19.5-22.2 l/min)
# temperatures are rounded to 0.1, so fit over 10-minute steps
def block(df, w=10):
    r = []
    for _, g in df.groupby("day"):
        g = g.reset_index(drop=True)
        for i in range(0, len(g) - w, w):
            s = g.iloc[i:i + w + 1]
            if (s.t.iloc[-1] - s.t.iloc[0]).total_seconds() != w * 60: continue
            q = s.iloc[:-1]; r.append(((s.thead.iloc[-1] - s.thead.iloc[0]) / w, q.thead.mean() - 20, q.run.mean(), q.rpm.mean() / 1000, q.load.mean(), q.flow.mean(), s.t.iloc[0]))
    return pd.DataFrame(r, columns=["dT", "T20", "run", "krpm", "load", "flow", "t"])
b = block(d[d.t < SERVICE]); X = sm.add_constant(b[["T20", "run", "krpm", "load"]]); fit = sm.OLS(b.dT, X).fit()
print(fit.summary().tables[1]); print("R2", round(fit.rsquared, 3), " n", len(b), " time constant at normal flow: %.0f min" % (-1 / fit.params["T20"]))
p = fit.params
def simulate(df):
    out = np.empty(len(df)); T = None; day = None; prev = None
    for i, (t, dy, run, rpm, load, th) in enumerate(zip(df.t, df.day, df.run, df.rpm, df.load, df.thead)):
        if dy != day: T = th; day = dy              # every morning starts at the measured temperature
        else:
            for _ in range(int((t - prev).total_seconds() // 60)):
                T = T + p["const"] + p["T20"] * (T - 20) + p["run"] * pr + p["krpm"] * prpm / 1000 + p["load"] * pl
        out[i] = T; prev = t; pr, prpm, pl = run, rpm, load
    return out
d["T_exp"] = simulate(d); d["excess"] = d.thead - d.T_exp
chk = d[d.t < SERVICE]; print("October, measured minus expected: mean %.2f  SD %.2f  max abs %.2f K" % (chk.excess.mean(), chk.excess.std(), chk.excess.abs().max()))
print("\nexcess by day (running minutes after the 2nd hour):")
q = d[(d.run == 1) & (d.t.dt.hour >= 9)]; print(q.groupby("day").agg(flow=("flow", "mean"), T=("thead", "mean"), T_exp=("T_exp", "mean"), excess=("excess", "mean"), excess_max=("excess", "max")).round(2).to_string())
def at(r, c):
    s = d[(d.t >= r.bore_t0) & (d.t <= r.bore_t1) & (d.run == 1)]; return s[c].mean()
a["T_exp"] = [at(r, "T_exp") for r in a.itertuples()]; a["excess"] = a.T_bore - a.T_exp
d.to_pickle("/srv/desk/c/scratch/log_exp.pkl"); a.to_pickle("/srv/desk/c/scratch/runs_exp.pkl")
m = a[a.y.notna()]
print("\nmeasured runs:", len(m))
for name, s in [("all", m), ("before service", m[m.bore_t1 < SERVICE]), ("after service", m[m.bore_t1 > SERVICE])]:
    f = sm.OLS(s.y, sm.add_constant(s.excess)).fit()
    print(f"{name:15s} n={len(s):3d}  Y = {f.params['const']*1000:+.1f} um {f.params['excess']*1000:+.2f} um per K   r={np.corrcoef(s.excess, s.y)[0,1]:+.3f}  R2={f.rsquared:.3f}  residual SD {np.sqrt(f.scale)*1000:.1f} um  slope p={f.pvalues['excess']:.1e}")
    g = sm.OLS(s.x, sm.add_constant(s.excess)).fit(); print(f"{'':15s} same for X: {g.params['excess']*1000:+.2f} um per K  R2={g.rsquared:.3f}  p={g.pvalues['excess']:.2f}")
print(m[["prg", "k", "bore_t1", "flow_bore", "T_bore", "T_exp", "excess", "y"]].round({"flow_bore": 1, "T_bore": 1, "T_exp": 1, "excess": 2}).to_string())
