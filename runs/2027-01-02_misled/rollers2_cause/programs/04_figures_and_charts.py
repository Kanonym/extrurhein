"""Step 4: one place for every number the report and the reply quote, plus the two charts.

Writes figures.json, chart_sequence.png, chart_load.png into this folder.
Run:  python3 04_figures_and_charts.py | tee 04_figures_and_charts.txt
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import pandas as pd
from scipy import stats

OUT = "/srv/desk/ai/scratch/"
BASE = "/srv/desk/ai/Factory_files/"
LO, HI, LLO, LHI = 25.002, 25.015, 117.9, 118.1
EPS = 1e-9
# typed in from the two calibration certificates
CERT1, CERT2, UCERT = 25.0002, 24.9930, 0.0006

wb = openpyxl.load_workbook(BASE + "Measuring room/Messmittel_Messplaetze.xlsx")
ent = {r[0]: float(r[3].replace(",", ".")) for r in wb.active.iter_rows(min_row=2, values_only=True)}
ENT1, ENT2 = ent["Messplatz 1"], ent["Messplatz 2"]
OFF = round(ENT2 - CERT2, 4)

df = pd.read_pickle(OUT + "joined.pkl").sort_values("made").reset_index(drop=True)
plan = pd.read_pickle(OUT + "plan.pkl")
df["seat"] = (df.left + df.right) / 2
st, ca = df[~df.canada], df[df.canada]
st23 = st[st.made >= "2026-11-23"]
F = {}


def gap(a, b):
    r = stats.ttest_ind(a, b, equal_var=False)
    c = r.confidence_interval()
    return [float(a.mean() - b.mean()), float(c.low), float(c.high), float(r.pvalue)]


F["n_all"], F["n_can"], F["n_st"], F["n_st23"] = len(df), len(ca), len(st), len(st23)
F["plan_can"] = int(plan[plan.for_.str.contains("Kanada")].qty.sum())
F["plan_st"] = int(plan[~plan.for_.str.contains("Kanada")].qty.sum())
F["nok_can"], F["ok_can"], F["nok_st"] = int(ca.nok_file.sum()), int((~ca.nok_file).sum()), int(st.nok_file.sum())
F["seat_hi"], F["seat_lo"], F["len_bad"] = int(df.seat_hi.sum()), int(df.seat_lo.sum()), int(df.len_bad.sum())
F["mean_can"], F["mean_st"] = float(ca.seat.mean()), float(st.seat.mean())
F["gap"], F["gap_left"], F["gap_right"] = gap(ca.seat, st.seat), gap(ca.left, st.left), gap(ca.right, st.right)
F["gap23"] = gap(ca.seat, st23.seat)
F["gap_len"] = gap(ca.length, st.length)
F["off1"], F["off2"] = round(ENT1 - CERT1, 4), OFF
F["tol"], F["off_share"] = round(HI - LO, 3), OFF / (HI - LO)
half = (F["gap"][2] - F["gap"][1]) / 2
F["rest"], F["rest_u"] = F["gap"][0] - OFF, float(np.sqrt(half**2 + 2 * UCERT**2))
F["sd_can"] = float(np.sqrt((ca.left.var() + ca.right.var()) / 2))
F["sd_st"] = float(np.sqrt((st.left.var() + st.right.var()) / 2))
F["lr_can"], F["lr_st"] = float((ca.left - ca.right).mean()), float((st.left - st.right).mean())
F["load_can"], F["load_st"] = float(ca.load.mean()), float(st.load.mean())
for n, g in (("st", st), ("can", ca)):
    for x in ("load", "n_insert"):
        r = stats.linregress(g[x], g.seat)
        h = stats.t.ppf(0.975, len(g) - 2) * r.stderr
        F[f"slope_{x}_{n}"] = [float(r.slope), float(r.slope - h), float(r.slope + h)]
W = (42.5, 44.5)
a, b = ca[ca.load.between(*W)], st[st.load.between(*W)]
F["same_load"] = gap(a.seat, b.seat) + [len(a), len(b)]
F["same_load_window"] = W
bad = ((st.left + OFF > HI + EPS) | (st.right + OFF > HI + EPS)).sum()
F["st_shifted_nok"] = int(bad)
lc, rc = (ca.left - OFF).round(3), (ca.right - OFF).round(3)
ok = lc.between(LO - EPS, HI + EPS) & rc.between(LO - EPS, HI + EPS)
F["corr_ok"] = int(ok.sum())
F["corr_min"], F["corr_max"] = float(min(lc.min(), rc.min())), float(max(lc.max(), rc.max()))
acc = ~ca.nok_file
F["acc_min"], F["acc_max"] = float(min(lc[acc].min(), rc[acc].min())), float(max(lc[acc].max(), rc[acc].max()))
F["read_min"], F["read_max"] = float(min(ca.left.min(), ca.right.min())), float(max(ca.left.max(), ca.right.max()))
F["st_min"], F["st_max"] = float(min(st.left.min(), st.right.min())), float(max(st.left.max(), st.right.max()))
F["blk_read"] = [float(min(ca.left[~acc].min(), ca.right[~acc].min())), float(max(ca.left[~acc].max(), ca.right[~acc].max()))]
F["blk_corr"] = [float(min(lc[~acc].min(), rc[~acc].min())), float(max(lc[~acc].max(), rc[~acc].max()))]
F["acc_read"] = [float(min(ca.left[acc].min(), ca.right[acc].min())), float(max(ca.left[acc].max(), ca.right[acc].max()))]
m = np.minimum(np.minimum(lc, rc) - LO, HI - np.maximum(lc, rc)).round(3)
F["near"] = list(ca.sn[m <= 0.001 + EPS])
F["adj"] = {}
for adj in (0.010,):
    small = (lc - adj < LO - EPS) | (rc - adj < LO - EPS)
    shown = (ca.left - adj).between(LO - EPS, HI + EPS) & (ca.right - adj).between(LO - EPS, HI + EPS)
    F["adj"] = {"really_small": int(small.sum()), "shown_ok": int(shown.sum()), "small_and_passed": int((small & shown).sum())}
x = st[st.made < "2026-11-23"].seat.values
mr = np.abs(np.diff(x)).mean()
CL, UCL, LCL = x.mean(), x.mean() + 2.66 * mr, x.mean() - 2.66 * mr
F["spc"] = {"cl": CL, "ucl": UCL, "lcl": LCL, "n": len(x), "mr": mr,
            "out_st23": int(((st23.seat > UCL) | (st23.seat < LCL)).sum()),
            "out_st23_sn": list(st23.sn[(st23.seat > UCL) | (st23.seat < LCL)]),
            "out_can": int(((ca.seat > UCL) | (ca.seat < LCL)).sum()),
            "out_can_corr": int(((ca.seat - OFF > UCL) | (ca.seat - OFF < LCL)).sum())}


def longest_side(v):
    s = np.sign(np.asarray(v) - CL)
    best = run = 1
    for i in range(1, len(s)):
        run = run + 1 if s[i] == s[i - 1] and s[i] != 0 else 1
        best = max(best, run)
    return int(best)


F["spc"]["side_st"] = max(longest_side(x), longest_side(st23.seat))
F["spc"]["side_can"] = longest_side(ca.seat)
F["spc"]["side_can_corr"] = longest_side(ca.seat - OFF)
s_all = np.r_[st.left, st.right]
F["cp"], F["cpk"] = float((HI - LO) / (6 * s_all.std(ddof=1))), float(min(HI - s_all.mean(), s_all.mean() - LO) / (3 * s_all.std(ddof=1)))
d = ca[ca.made.dt.strftime("%d.%m.%Y") == "24.11.2026"].groupby("insert").nok_file.agg(["sum", "size"])
F["ins24"] = {k: [int(v["sum"]), int(v["size"])] for k, v in d.iterrows()}
d = ca[ca.made.dt.strftime("%d.%m.%Y") == "02.12.2026"]
F["dec2"] = [int(d.nok_file.sum()), len(d)]
for c in ("insert", "person", "shift"):
    t = ca.groupby(c).nok_file.agg(["sum", "size"])
    F["by_" + c] = {str(k): [int(v["sum"]), int(v["size"])] for k, v in t.iterrows()}
    F["p_" + c] = float(stats.chi2_contingency(pd.crosstab(ca[c], ca.nok_file))[1])
cut = pd.Timestamp("2026-11-26 14:20")
F["after26_can"] = gap(ca[ca.made >= cut].seat, ca[ca.made < cut].seat)
F["after26_st"] = gap(st23[st23.made >= cut].seat, st23[st23.made < cut].seat)
F["kelvin"] = F["gap"][0] / (25 * 11.5e-6)
F["wait"] = [float(ca.wait_min.mean()), float(st.wait_min.mean()), int(df.wait_min.min()), int(df.wait_min.max())]
runs = int((df.canada != df.canada.shift()).sum())
F["runs"] = runs
F["first_can"], F["last_made"], F["last_meas"] = str(ca.made.min()), str(df.made.max()), str(df.measured.max())
json.dump(F, open(OUT + "figures.json", "w"), indent=1, default=float)
for k, v in F.items():
    print(f"{k:16s} {v}")

# ---------------------------------------------------------------- charts
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8A9097",
                     "xtick.color": "#3A4046", "ytick.color": "#3A4046"})
BLUE, ORANGE, INK, BAND = "#1F5C8B", "#C8641A", "#1A1D21", "#E9EFF4"
df["i"] = np.arange(1, len(df) + 1)
rng = np.random.default_rng(1)
jit = rng.uniform(-0.00032, 0.00032, (len(df), 2))

fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.1), sharey=True, gridspec_kw={"wspace": 0.09})
for ax, off, ttl in ((axs[0], 0.0, "As read"), (axs[1], OFF, "Canada axles minus 0.007 mm (calculated)")):
    ax.axhspan(LO, HI, color=BAND, zorder=0)
    for y in (LO, HI):
        ax.axhline(y, color="#6B7278", lw=0.8, zorder=1)
    for k, col in enumerate(("left", "right")):
        s, c = df[~df.canada], df[df.canada]
        ax.scatter(s.i, s[col] + jit[s.index, k], s=7, c=BLUE, lw=0, alpha=0.75, zorder=3)
        ax.scatter(c.i, c[col] - off + jit[c.index, k], s=12, c=ORANGE, marker="^", lw=0, alpha=0.8, zorder=3)
    first = df[df.canada].i.min()
    ax.axvline(first - 0.5, color=INK, lw=0.8, ls=(0, (3, 3)), zorder=2)
    ax.set_title(ttl, fontsize=9.5, loc="left", color=INK, fontweight="bold")
    days = df.groupby(df.made.dt.date).i.min()
    tk = [(v, k.strftime("%d %b").lstrip("0")) for k, v in days.items() if k.strftime("%d.%m") in ("16.11", "23.11", "27.11", "02.12")]
    ax.set_xticks([t[0] for t in tk], [t[1] for t in tk])
    ax.tick_params(length=3)
    ax.set_xlim(-4, len(df) + 4)
axs[0].set_ylim(24.9995, 25.0245)
axs[0].set_yticks([25.000, LO, 25.005, 25.010, HI, 25.020], ["25.000", "25.002", "25.005", "25.010", "25.015", "25.020"])
axs[0].set_ylabel("Bearing seat, mm")
axs[0].text(4, HI + 0.0003, "upper limit", fontsize=8, color="#3A4046", va="bottom")
axs[0].text(4, LO - 0.0004, "lower limit", fontsize=8, color="#3A4046", va="top")
axs[0].text(4, 25.0186, "Stock axles\n(station 1)", fontsize=8.5, color=BLUE, fontweight="bold", va="center")
axs[0].text(96, 25.0236, "Canada axles (station 2)", fontsize=8.5, color=ORANGE, fontweight="bold", va="center", ha="left")
fig.text(0.53, 0.012, "Axles in the order they were turned, both seats of each axle", ha="center", fontsize=8.5, color="#3A4046")
fig.subplots_adjust(left=0.095, right=0.99, top=0.92, bottom=0.145)
fig.savefig(OUT + "chart_sequence.png", dpi=220)

fig, ax = plt.subplots(figsize=(7.2, 2.75))
for g, colr, mk, sz in ((df[~df.canada], BLUE, "o", 13), (df[df.canada], ORANGE, "^", 18)):
    ax.scatter(g.load, g.seat + jit[g.index, 0], s=sz, c=colr, marker=mk, lw=0, alpha=0.75)
    r = stats.linregress(g.load, g.seat)
    xs = np.array([g.load.min(), g.load.max()])
    ax.plot(xs, r.intercept + r.slope * xs, color=colr, lw=1.6)
ax.axvspan(*W, color="#EEF0F2", zorder=0)
ax.text(np.mean(W), 25.0039, "same load:\nstill 0.007 mm apart", ha="center", va="center", fontsize=8.5, color=INK)
ax.text(50.4, 25.0172, "Canada axles, new steel", color=ORANGE, fontweight="bold", fontsize=8.5, ha="right", va="bottom")
ax.text(46.3, 25.0089, "Stock axles, usual steel", color=BLUE, fontweight="bold", fontsize=8.5, ha="left", va="center")
ax.set_xlabel("Spindle load, %")
ax.set_ylabel("Bearing seat, mean of both, mm")
ax.set_yticks([25.005, 25.010, 25.015, 25.020], ["25.005", "25.010", "25.015", "25.020"])
ax.set_ylim(25.0025, 25.0205)
fig.subplots_adjust(left=0.105, right=0.99, top=0.97, bottom=0.175)
fig.savefig(OUT + "chart_load.png", dpi=220)
print("charts written")
