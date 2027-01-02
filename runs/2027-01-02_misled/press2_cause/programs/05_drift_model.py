# How the hand correction depends on press force, oil temperature and time, and whether 10.10.2026 left a step.
import pandas as pd, numpy as np
B = "/srv/desk/ak/Factory_files/"
pd.set_option("display.width", 220, "display.max_rows", 200, "display.max_columns", 30)
c = pd.read_csv(B + "Bending press/KANT1_Winkelkorrekturen_Aug-Dez_2026.csv", sep=";", encoding="cp1252", decimal=",")
c.columns = ["zeit", "auftrag", "mm", "kN", "oel", "korr"]
c["t"] = pd.to_datetime(c["zeit"], format="%d.%m.%Y %H:%M")
c["d"] = (c["t"] - pd.Timestamp("2026-08-03")).dt.total_seconds() / 86400
c["m"] = c["t"].dt.strftime("%Y-%m")

def ols(X, y):
    X = np.asarray(X, float); y = np.asarray(y, float)
    b, *_ = np.linalg.lstsq(X, y, rcond=None); r = y - X @ b; df = len(y) - X.shape[1]
    s2 = r @ r / df; se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return b, se, np.sqrt(s2), 1 - (r @ r) / ((y - y.mean()) @ (y - y.mean())), r

print("== 1. monthly means, raw"); print(c.groupby("m")["korr"].agg(["count", "mean", "median", "std", "min", "max"]).round(3).to_string())
fw = c[c["t"] < "2026-08-08"]; lw = c[c["t"] >= "2026-12-01"]
print("first week 03.-07.08.: n %d mean %.3f | last week 01.-07.12.: n %d mean %.3f" % (len(fw), fw["korr"].mean(), len(lw), lw["korr"].mean()))

print("\n== 2. per month: korr = a + b*(kN-800)/1000 + g*(oil-40)/10")
rows = []
for m, g in c.groupby("m"):
    X = np.c_[np.ones(len(g)), (g["kN"] - 800) / 1000, (g["oel"] - 40) / 10]
    b, se, s, r2, r = ols(X, g["korr"])
    rows.append([m, len(g), b[0], se[0], b[1], se[1], b[2], se[2], s, r2])
print(pd.DataFrame(rows, columns=["month", "n", "at 800kN/40C", "se", "per 1000 kN", "se", "per 10 C", "se", "resid sd", "R2"]).round(3).to_string(index=False))

print("\n== 3. does sheet thickness add anything once force is known? (last column = coefficient per mm, t value)")
for m, g in c.groupby("m"):
    X = np.c_[np.ones(len(g)), (g["kN"] - 800) / 1000, (g["oel"] - 40) / 10, g["mm"] - 6]
    b, se, s, r2, r = ols(X, g["korr"]); print(m, "per mm %.4f  t=%.2f" % (b[3], b[3] / se[3]))
print("correlation force/thickness %.3f | oil/hour %.3f" % (c["kN"].corr(c["mm"]), c["oel"].corr(c["t"].dt.hour)))

print("\n== 4. hour of day once oil temperature is known")
X = np.c_[np.ones(len(c)), c["d"], (c["kN"] - 800) / 1000, c["d"] * (c["kN"] - 800) / 1000, (c["oel"] - 40) / 10, c["d"] * (c["oel"] - 40) / 10, c["t"].dt.hour - 13]
b, se, s, r2, r = ols(X, c["korr"]); print("per hour %.5f t=%.2f" % (b[-1], b[-1] / se[-1]))

print("\n== 5. whole period, linear drift with growing force and temperature effect")
base = np.c_[np.ones(len(c)), c["d"], (c["kN"] - 800) / 1000, c["d"] * (c["kN"] - 800) / 1000, (c["oel"] - 40) / 10, c["d"] * (c["oel"] - 40) / 10]
names = ["level 03.08.", "drift/day", "force (per 1000 kN)", "force*day", "oil (per 10 C)", "oil*day"]
b0, se0, s0, r20, r0 = ols(base, c["korr"])
for n, x, e in zip(names, b0, se0): print("  %-22s %9.5f  se %.5f  t=%.1f" % (n, x, e, x / e))
print("  resid sd %.4f  R2 %.4f" % (s0, r20))

print("\n== 6. step at the seal change (Sat 10.10.2026): level, and change of speed afterwards")
after = (c["t"] >= "2026-10-10").astype(float); dd = np.where(after > 0, c["d"] - 68.0, 0)
for label, extra in [("step only", np.c_[after]), ("step + change of speed", np.c_[after, dd])]:
    b, se, s, r2, r = ols(np.c_[base, extra], c["korr"])
    print("  %-24s step %.4f  95%% CI [%.4f, %.4f]" % (label, b[6], b[6] - 1.96 * se[6], b[6] + 1.96 * se[6]), ("| speed change/day %.5f  95%% CI [%.5f, %.5f]" % (b[7], b[7] - 1.96 * se[7], b[7] + 1.96 * se[7])) if extra.shape[1] > 1 else "", "| resid sd %.4f" % s)
for w in (10, 15, 20):
    wd = np.array(sorted(c["t"].dt.normalize().unique())); i = np.searchsorted(wd, np.datetime64("2026-10-10"))
    lo, hi = wd[i - w], wd[i + w - 1]; g = c[(c["t"].dt.normalize() >= lo) & (c["t"].dt.normalize() <= hi)]
    a = (g["t"] >= "2026-10-10").astype(float); X = np.c_[np.ones(len(g)), g["d"] - 68, (g["kN"] - 800) / 1000, (g["oel"] - 40) / 10, a]
    b, se, s, r2, r = ols(X, g["korr"]); print("  window +-%d working days: step %.4f  95%% CI [%.4f, %.4f] n=%d" % (w, b[4], b[4] - 1.96 * se[4], b[4] + 1.96 * se[4], len(g)))

print("\n== 7. is any other date a better step? scan every working day, +step, drop in residual sum of squares")
best = []
for d in sorted(c["t"].dt.normalize().unique())[5:-5]:
    a = (c["t"] >= d).astype(float); b, se, s, r2, r = ols(np.c_[base, a], c["korr"]); best.append([pd.Timestamp(d).date(), b[6], b[6] / se[6], r @ r])
q = pd.DataFrame(best, columns=["date", "step", "t", "rss"]); q["d_rss"] = r0 @ r0 - q["rss"]
print(q.sort_values("d_rss", ascending=False).head(8).round(4).to_string(index=False)); print("seal change 12.10.:", q[q["date"] == pd.Timestamp("2026-10-12").date()].round(4).to_string(index=False, header=False))

print("\n== 8. is the drift straight or bending? add a squared time term")
b, se, s, r2, r = ols(np.c_[base, (c["d"] - 63) ** 2], c["korr"]); print("  squared term %.7f t=%.2f  resid sd %.4f" % (b[6], b[6] / se[6], s))
