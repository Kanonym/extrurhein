# Natural experiments in the data: batch, people, shift, tool, rework, cold head. Each with its base rate.
from common import *
import numpy as np
from scipy import stats
pd.set_option("display.width", 240); pd.set_option("display.max_rows", 300)
a = pd.read_pickle("/srv/desk/c/scratch/runs_lag.pkl"); kf = pd.read_pickle("/srv/desk/c/scratch/kf.pkl"); d = pd.read_pickle("/srv/desk/c/scratch/log_exp.pkl")
S0, S1 = pd.Timestamp("2026-10-29 10:10"), pd.Timestamp("2026-10-29 12:20"); UCL = 0.0155
a["out"] = a.y.abs() > 0.025; a["after"] = a.bore_t1 > S1
n = a[(a.k == 0) & a.y.notna()]; aft = n[n.after]
agg = dict(parts=("y", "size"), mean_Y=("y", "mean"), max_Y=("y", "max"), out=("out", "sum"))
print("1. BATCH x before/after the service (new parts)"); print(n.assign(batch=n.batch.fillna("not in the export")).groupby(["after", "batch"]).agg(**agg).round(4).to_string())
t = aft.groupby("batch").out.agg(["sum", "size"]); print("   after service, out of tolerance: ", t.to_dict("index")); 
q = n[(n.tmeas >= "2026-11-02") & (n.tmeas < "2026-11-17 10:00")]; print("   as in the quality round of 17 Nov (first measurements 2 Nov to 17 Nov 10:00):", len(q), "parts,", q.out.sum(), "out;", q.groupby(["batch", "out"]).size().to_dict(), " out by shift", q[q.out].groupby("shift").size().to_dict(), " base by shift", q.groupby("shift").size().to_dict())
print("   blocked 10 Nov 08:30 to 16 Nov 12:00; parts from the OLD batch bored after the service:", len(aft[aft.batch == "S-2588"]), "of which out", aft[aft.batch == "S-2588"].out.sum())
print("   flanges (BAZ1) from S-2611:", len(kf[kf.batch == "S-2611"]), "max |Y|", kf[kf.batch == "S-2611"].y.abs().max())
print("\n2. PEOPLE: parts bored after the service but before the new colleague's first day (Mon 2 Nov 06:00)")
print(aft[aft.bore_t1 < "2026-11-02 06:00"][["prg", "bore_t1", "flow_bore", "T_bore", "excess", "y"]].round(3).to_string(index=False), f"\n   upper control limit {UCL}")
print("\n3. SHIFT (new parts since 9 Nov, and since the service)")
for lab, s in [("since service", aft), ("bored since 9 Nov", aft[aft.bore_t1 >= "2026-11-09"])]:
    g = s.groupby("shift").agg(parts=("y", "size"), out=("out", "sum"), mean_Y=("y", "mean"), mean_T=("T_bore", "mean"), mean_excess=("excess", "mean"), run_h=("run_since_shift_start", lambda v: v.mean() / 60)); print("  ", lab); print(g.round(3).to_string())
    tb = [[g.out["late"], g.parts["late"] - g.out["late"]], [g.out["early"], g.parts["early"] - g.out["early"]]]; print("   Fisher exact p = %.3f" % stats.fisher_exact(tb)[1])
e = aft[(aft["shift"] == "early") & aft.out]; print("   early-shift parts out:", e[["prg", "bore_t1", "run_since_shift_start", "T_bore", "y"]].round(3).values.tolist())
print("\n4. COLD HEAD after the service: all borings (new + rework) by running minutes since the start of the day")
z = a[a.after & a.y.notna()].copy(); z["band"] = pd.cut(z.run_since_shift_start, [0, 135, 240, 400, 1000], labels=["up to 2:15 h", "2:15-4 h", "4-6:40 h", "over 6:40 h"])
print(z.groupby("band", observed=True).agg(**agg, T=("T_bore", "mean"), T_max=("T_bore", "max")).round(3).to_string())
z9 = z[z.bore_t1 >= "2026-11-09"]; print("   same, bored since 9 Nov only"); print(z9.groupby("band", observed=True).agg(**agg, T=("T_bore", "mean"), T_max=("T_bore", "max")).round(3).to_string())
cold = z[z.run_since_shift_start <= 135].sort_values("bore_t1"); print(cold[["prg", "batch", "bore_t1", "run_since_shift_start", "flow_bore", "T_bore", "y"]].round(3).to_string(index=False))
print("   by head temperature while boring, since the service:"); z["Tband"] = pd.cut(z.T_bore, [0, 27.7, 29, 30, 31, 40]); print(z.groupby("Tband", observed=True).agg(**agg).round(3).to_string())
print("\n5. REWORK on the same machine"); r = z[z.k > 0].sort_values("bore_t1"); print(r[["prg", "k", "bore_t1", "run_since_shift_start", "T_bore", "excess", "y", "out"]].round(3).to_string(index=False))
print("   reworks measured", len(r), " out again", r.out.sum(), "; mean head temp of failed %.1f, of passed %.1f" % (r[r.out].T_bore.mean(), r[~r.out].T_bore.mean()))
print("\n6. TOOL: T14 life between changes, running minutes (spindle program running)")
m = load_msgs(); m["t"] = m.tm - pd.to_timedelta(np.where(m.tm < pd.Timestamp("2026-10-25 03:00"), 7, 67), unit="min"); tt = m[m.nr == "6002"].t.tolist()
print("  ", [(str(u)[5:16], int(((d.t > s) & (d.t <= u) & (d.ST == 2)).sum())) for s, u in zip(tt[:-1], tt[1:])])
print("   roughing load %%, mean: before service %.1f, after %.1f; S-2588 %.1f, S-2611 %.1f" % (a[~a.after].load_rough.mean(), a[a.after].load_rough.mean(), a[a.batch == "S-2588"].load_rough.mean(), a[a.batch == "S-2611"].load_rough.mean()))
first_after = a[a.after & a.y.notna() & (a.t14_age < 400)]; print("   borings with a fresh T14 (under 400 min):", first_after[["prg", "t14_age", "T_bore", "y"]].round(3).values.tolist())
print("\n7. TWO PARTS, SAME BATCH, SAME EVENING: "); print(a[a.prg.isin(["WK4627_OP20", "WK4628_OP20"])][["prg", "batch", "bore_t1", "flow_bore", "t14_age", "run_since_shift_start", "T_bore", "y"]].round(3).to_string(index=False))
print("\n8. 2024 against now: direction. Now out in X", (a.x.abs() > 0.025).sum(), "; SD of X after the service %.4f, before %.4f; out in Y all positive: %s" % (a[a.after].x.std(), a[~a.after].x.std(), (a[a.out].y > 0).all()))
print("\n9. borderline passes (Y 0.022 to 0.025) since the service:", a[a.after & a.y.between(0.0215, 0.02501)][["prg", "k", "tmeas", "y"]].values.tolist())
