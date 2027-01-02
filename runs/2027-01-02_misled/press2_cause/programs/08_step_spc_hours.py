# (1) harder test of the seal change, (2) control chart, (3) running hours of seals, oil and filter, (4) oil temperature over the months, (5) checks of what the shift leader wrote.
import pandas as pd, numpy as np
B = "/srv/desk/ak/Factory_files/"
pd.set_option("display.width", 220, "display.max_rows", 200, "display.max_columns", 30)
c = pd.read_csv(B + "Bending press/KANT1_Winkelkorrekturen_Aug-Dez_2026.csv", sep=";", encoding="cp1252", decimal=",")
c.columns = ["zeit", "auftrag", "mm", "kN", "oel", "korr"]
c["t"] = pd.to_datetime(c["zeit"], format="%d.%m.%Y %H:%M"); c["day"] = c["t"].dt.normalize()
c["d"] = (c["t"] - pd.Timestamp("2026-08-03")).dt.total_seconds() / 86400
SEAL = pd.Timestamp("2026-10-10")
def ols(X, y):
    X = np.asarray(X, float); y = np.asarray(y, float); b, *_ = np.linalg.lstsq(X, y, rcond=None); r = y - X @ b
    s2 = r @ r / (len(y) - X.shape[1]); return b, np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X))), np.sqrt(s2), r

print("== 1a. force and temperature effect depend on the size of the drift: smooth curve (time^2) with products, plus a step at the seal change")
K, O, D = (c["kN"] - 800) / 1000, (c["oel"] - 40) / 10, (c["d"] - 63) / 63
smooth = np.c_[np.ones(len(c)), D, D**2, D**3, K, K*D, K*D**2, O, O*D, K*O, K*O*D]
b0, se0, s0, r0 = ols(smooth, c["korr"]); print("  smooth model without step: resid sd %.4f" % s0)
a = (c["t"] >= SEAL).astype(float); b, se, s, r = ols(np.c_[smooth, a], c["korr"])
print("  with step on 10.10.: %.4f deg, 95%% CI [%.4f, %.4f], resid sd %.4f" % (b[-1], b[-1] - 1.96 * se[-1], b[-1] + 1.96 * se[-1], s))
b, se, s, r = ols(np.c_[smooth, a, a*K, a*O], c["korr"]); print("  with step that may depend on force and oil: level %.4f (se %.4f), force %.4f (se %.4f), oil %.4f (se %.4f)" % (b[-3], se[-3], b[-2], se[-2], b[-1], se[-1]))
def at(df, kN=800, oil=40):
    X = np.c_[np.ones(len(df)), (df["kN"] - kN) / 1000, (df["oel"] - oil) / 10]; b, se, s, r = ols(X, df["korr"]); return b[0], se[0], len(df)
for lab, lo, hi in [("5 working days before (05.-09.10.)", "2026-10-05", "2026-10-10"), ("5 working days after  (12.-16.10.)", "2026-10-12", "2026-10-17"), ("Friday 09.10.", "2026-10-09", "2026-10-10"), ("Monday 12.10.", "2026-10-12", "2026-10-13")]:
    g = c[(c["t"] >= lo) & (c["t"] < hi)]; v = at(g); print("  %-36s at 800 kN / 40 C: %.3f deg (se %.3f, n=%d), raw mean %.3f" % (lab, v[0], v[1], v[2], g["korr"].mean()))
g1 = c[(c["t"] >= "2026-08-03") & (c["t"] < "2026-08-08")]; g2 = c[(c["t"] >= "2026-12-01")]
print("  first week at 800/40: %.3f | since 01.12. at 800/40: %.3f" % (at(g1)[0], at(g2)[0]))

print("\n== 1b. weekly level at 800 kN / 40 C and weekly force and oil effect")
rows = []
for w, g in c.groupby(c["day"] - pd.to_timedelta(c["day"].dt.weekday, unit="D")):
    if len(g) < 12: continue
    X = np.c_[np.ones(len(g)), (g["kN"] - 800) / 1000, (g["oel"] - 40) / 10]; b, se, s, r = ols(X, g["korr"]); rows.append([w.date(), len(g), b[0], b[1], se[1], b[2], se[2], s, g["kN"].mean(), g["oel"].mean()])
W = pd.DataFrame(rows, columns=["week from", "n", "at 800/40", "per 1000kN", "se", "per 10C", "se ", "sd", "mean kN", "mean oil"]); print(W.round(3).to_string(index=False))

print("\n== 2. control chart (individuals, moving range) on daily means brought to 800 kN / 40 C with the smooth model; baseline = first 20 working days")
fit0 = smooth @ b0; ref = np.c_[np.ones(len(c)), D, D**2, D**3, 0*K, 0*K, 0*K, 0*O, 0*O, 0*K, 0*K] @ b0
c["adj"] = c["korr"] - fit0 + ref; day = c.groupby("day")["adj"].mean(); raw = c.groupby("day")["korr"].mean()
base = day.iloc[:20]; mr = base.diff().abs().dropna().mean(); cl = base.mean(); ucl, lcl = cl + 2.66 * mr, cl - 2.66 * mr
print("  baseline %s to %s, n=%d daily means; centreline %.3f, mean moving range %.3f, UCL %.3f, LCL %.3f" % (base.index[0].date(), base.index[-1].date(), len(base), cl, mr, ucl, lcl))
above = day > ucl; print("  first day above UCL: %s (%.3f); days above UCL: %d of %d; last day at or below UCL: %s" % (above.idxmax().date(), day[above.idxmax()], above.sum(), len(day), day[~above].index[-1].date()))
def longest(x):
    m = k = 0
    for v in x: k = k + 1 if v else 0; m = max(m, k)
    return m
print("  longest run above the centreline: %d days in a row (rule: 8); the latest day %.3f is %.2f times the UCL" % (longest(day > cl), day.iloc[-1], day.iloc[-1] / ucl))
run = 0
for dd, v in day.items():
    run = run + 1 if v > cl else 0
    if run == 8: print("  the rule '8 in a row above the centreline' fires on", dd.date()); break
b_raw = raw.iloc[:20]; m2 = b_raw.diff().abs().dropna().mean(); print("  same chart on raw daily means: centreline %.3f UCL %.3f LCL %.3f; days above UCL %d of %d; first %s" % (b_raw.mean(), b_raw.mean() + 2.66*m2, b_raw.mean() - 2.66*m2, (raw > b_raw.mean() + 2.66*m2).sum(), len(raw), (raw > b_raw.mean() + 2.66*m2).idxmax().date()))

print("\n== 3. running hours (straight line between the readings in the machine book and the note)")
pts = [("2024-11-12", 6912), ("2025-03-18", 7688), ("2025-09-02", 8731), ("2026-01-21", 9560), ("2026-06-16", 10442), ("2026-09-30", 11018), ("2026-12-07", 11504)]
x = np.array([pd.Timestamp(p[0]).value for p in pts], float); y = np.array([p[1] for p in pts], float)
H = lambda d: float(np.interp(pd.Timestamp(d).value, x, y)); inv = lambda h: pd.Timestamp(int(np.interp(h, y, x))).date()
for p, q in zip(pts, pts[1:]):
    n = (pd.Timestamp(q[0]) - pd.Timestamp(p[0])).days; print("  %s to %s: %d h in %d days = %.2f h/day, %.1f per Mon-Fri day" % (p[0], q[0], q[1] - p[1], n, (q[1] - p[1]) / n, (q[1] - p[1]) / len(pd.bdate_range(pd.Timestamp(p[0]) + pd.Timedelta(days=1), q[0]))))
now = 11504
print("  hours on 10.10.2026: %.0f" % H("2026-10-10"))
print("  old seals: fitted 6912, removed about %.0f = %.0f h (interval 4000, reached %s)" % (H("2026-10-10"), H("2026-10-10") - 6912, inv(10912)))
print("  new seals today: about %.0f h | if the change had NOT happened: %d h" % (now - H("2026-10-10"), now - 6912))
print("  oil: %d h today, due at 11688 = in %d h" % (now - 7688, 11688 - now)); rate = (11504 - 11018) / 68; print("     at %.2f h/day that is %.0f days from 07.12. = %s" % (rate, (11688 - now) / rate, (pd.Timestamp("2026-12-07") + pd.Timedelta(days=(11688 - now) / rate)).date()))
print("  filter: 18.03.2025 to 16.06.2026 = %d h on one filter (interval 1000) = %.2f times; today %d h, over by %d h, limit reached %s" % (10442 - 7688, (10442 - 7688) / 1000, now - 10442, now - 11442, inv(11442)))
for d, code in [("2026-05-11", "18/16/13"), ("2026-08-17", "19/17/14"), ("2026-11-09", "21/19/16")]:
    h = H(d); flt = 7688 if h < 10442 else 10442; print("  oil sample %s %s at about %.0f h: filter in use %.0f h, oil in use %.0f h" % (d, code, h, h - flt, h - 7688))
print("  days from seal job to the November sample:", (pd.Timestamp("2026-11-09") - SEAL).days, "| code steps May to November: 3 on each number = up to 2^3 = 8 times the particles; August to November 2 steps = up to 4 times")

print("\n== 4. oil temperature at the same hour, per month (does the press run hotter?)")
c["h"] = c["t"].dt.hour; c["m"] = c["t"].dt.strftime("%Y-%m"); print(c[c["h"].isin([6, 7, 12, 13, 19, 20])].pivot_table(index="m", columns="h", values="oel", aggfunc="mean").round(1).to_string())
print("  mean force per month"); print(c.groupby("m")[["kN", "mm", "oel"]].mean().round(1).to_string()); print("  jobs per working day", (c.groupby("m").size() / c.groupby("m")["day"].nunique()).round(1).to_dict())

print("\n== 5. the shift leader's observations, checked since 16.11.")
g = c[c["t"] >= "2026-11-16"]
print("  thick (8-10 mm) mean %.2f n=%d | thin (3-5 mm) mean %.2f n=%d" % (g[g["mm"] >= 8]["korr"].mean(), (g["mm"] >= 8).sum(), g[g["mm"] <= 5]["korr"].mean(), (g["mm"] <= 5).sum()))
print("  before 10:00 mean %.2f n=%d | from 17:00 mean %.2f n=%d" % (g[g["h"] < 10]["korr"].mean(), (g["h"] < 10).sum(), g[g["h"] >= 17]["korr"].mean(), (g["h"] >= 17).sum()))
print("  jobs over 1000 kN: %.0f %% of all jobs, %.1f per working day" % (100 * (g["kN"] > 1000).mean(), (g["kN"] > 1000).sum() / g["day"].nunique()))
print("  largest correction in the file: %.2f deg on %s (%d mm, %d kN, %d C)" % tuple(c.loc[c["korr"].idxmax(), ["korr", "zeit", "mm", "kN", "oel"]]))
