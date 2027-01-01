# Remaining doubts: long running time alone, hall temperature, work load, remote session on 5 Nov, cooling at standstill, measuring machine.
from common import *
import numpy as np, statsmodels.api as sm
pd.set_option("display.width", 240); pd.set_option("display.max_rows", 300)
a = pd.read_pickle("/srv/desk/c/scratch/runs_lag.pkl"); d = pd.read_pickle("/srv/desk/c/scratch/log_exp.pkl"); c = load_cmm()
S0, S1 = pd.Timestamp("2026-10-29 10:10"), pd.Timestamp("2026-10-29 12:20"); m = a[a.y.notna()]; b = m[m.bore_t1 < S0]; z = m[m.bore_t1 > S1]
for lim in (400, 600):
    q, r = b[b.run_since_shift_start > lim], z[z.run_since_shift_start > lim]
    print(f"bored after more than {lim} running minutes: before service n={len(q)}, mean Y {q.y.mean():+.4f}, max |Y| {q.y.abs().max():.3f}, out {(q.y.abs()>0.025).sum()};  after service n={len(r)}, mean Y {r.y.mean():+.4f}, max {r.y.max():.3f}, out {(r.y.abs()>0.025).sum()}")
print("expected head temperature at boring (same running, normal flow): before %.1f, after %.1f; measured: before %.1f, after %.1f" % (b.T_exp.mean(), z.T_exp.mean(), b.T_bore.mean(), z.T_bore.mean()))
f = d.groupby("day").thead.first(); print("head temperature at the first minute of the day: before service %.1f (%.1f-%.1f), after %.1f (%.1f-%.1f)" % (f[f.index < S0.date()].mean(), f[f.index < S0.date()].min(), f[f.index < S0.date()].max(), f[f.index > S0.date()].mean(), f[f.index > S0.date()].min(), f[f.index > S0.date()].max()))
run = d[d.run == 1].groupby("day").size() / 60; print("program hours per day: before %.1f, after %.1f" % (run[run.index < S0.date()].mean(), run[(run.index > S0.date()) & (run.index < pd.Timestamp('2026-11-20').date())].mean()))
# remote session 5 Nov
g = d[(d.t > "2026-11-05 07:00") & (d.t < "2026-11-05 15:00")]; k = g[g.t.diff().dt.total_seconds() > 90]; print("log gap 5 Nov, wall clock: last row before", g.t[g.t < k.t.iloc[0]].iloc[-1], " next row", k.t.iloc[0]); w0 = g[g.t < k.t.iloc[0]].tail(30); w1 = g[g.t >= k.t.iloc[0]].head(30); print("  flow 30 min before/after the gap %.1f / %.1f; head %.1f / %.1f" % (w0.flow.mean(), w1.flow.mean(), w0.thead.mean(), w1.thead.mean()))
pre5 = z[(z.bore_t1 < k.t.iloc[0]) & (z.k == 0)]; print("  new parts bored between service and the remote session:", len(pre5), " above upper control limit 0.0155:", pre5[pre5.y > 0.0155][["prg", "y"]].values.tolist(), " mean Y %+.4f" % pre5.y.mean())
# is the machine-wide step possibly something else than the filter: does flow depend on running / spindle speed?
o = d[(d.ST != 9)]; print("flow while running minus flow while ready, same day, mean difference: %.2f l/min" % (o.groupby(["day", "run"]).flow.mean().unstack()[1.0] - o.groupby(["day", "run"]).flow.mean().unstack()[0.0]).mean())
# cooling at standstill after the service: how long until the head is at 25 C?
d["idle"] = (d.ST == 1); d["ib"] = ((d.idle != d.idle.shift()) | (d.day != d.day.shift())).cumsum(); rows = []
for _, s in d[d.idle & (d.t > S1)].groupby("ib"):
    if len(s) >= 60: rows.append((s.t.iloc[0], len(s), s.thead.iloc[0], s.thead.iloc[59], s.thead.iloc[119] if len(s) > 119 else np.nan, s.thead.iloc[-1], s.flow.mean()))
r = pd.DataFrame(rows, columns=["from", "minutes", "T_start", "T_after_1h", "T_after_2h", "T_end", "flow"]); print("\nstandstills of an hour or more since the service:"); print(r.round(1).to_string(index=False))
# time constant at standstill with reduced flow
X = []; 
for _, s in d[d.idle & (d.t > pd.Timestamp("2026-11-02"))].groupby("ib"):
    if len(s) >= 40:
        y = np.log(np.clip(s.thead.to_numpy() - 20.6, 0.2, None)); X.append(-1 / np.polyfit(np.arange(len(s)), y, 1)[0])
print("cooling time constant at standstill since 2 Nov [min]:", np.round(X).tolist())
# parts bored after a standstill later in the day
print("\nborings later in the day that came soon after a standstill of 1 h or more (since 2 Nov):")
for x in r.itertuples():
    if x._1 < pd.Timestamp("2026-11-02"): continue
    e = x._1 + pd.Timedelta(minutes=x.minutes); q = a[(a.start >= e - pd.Timedelta("5min")) & (a.start < e + pd.Timedelta("20min"))]
    if len(q): print("  standstill until", e, "->", q[["prg", "bore_t1", "T_bore", "y"]].round(3).values.tolist())
# measuring machine: same-day repeat or drift? flanges + X + diameter show none; inspectors
z2 = c.copy(); print("\nroom temperature in the reports: %.1f to %.1f C; inspectors" % (z2.room.min(), z2.room.max()), z2.insp.value_counts().to_dict())
print("difference between inspectors on flanges, mean Y:", c[c.kind == "Kopfflansch"].groupby("insp").y.mean().round(4).to_dict())
# simple size check: what length of steel grows 7.3 um per K?
print("steel length that grows 7.3 um/K at 11.5 um per m and K: %.2f m" % (7.3 / 11.5))
