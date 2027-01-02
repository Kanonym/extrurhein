"""11 - The three charts of the report. Colours are the plugin's own tokens (shared/artifact-style.md)."""
import os
os.environ.setdefault("MPLCONFIGDIR", "/srv/desk/ae/scratch/.mpl")
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib import font_manager as fm
from common import *
import statsmodels.formula.api as smf

INK, LINE, ACC, CRIT, WARN, MUTE = "#1A1D21", "#D6D9DD", "#1F5C8B", "#A93226", "#A8641A", "#6B7178"
have = {f.name for f in fm.fontManager.ttflist}
plt.rcParams.update({"font.family": next((f for f in ("Arial", "Liberation Sans", "DejaVu Sans") if f in have), "DejaVu Sans"),
                     "font.size": 9, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.edgecolor": LINE, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 200})
OUT = pathlib.Path("/srv/desk/ae/scratch/charts"); OUT.mkdir(exist_ok=True)
a, s = angles(), stops()
a["MN"] = a.kN / 1000; a["dT"] = (a.oil - 38) / 10; a["y"] = a["corr"]
V = json.load(open("/srv/desk/ae/scratch/figures.json"))["values"]

# 1 - same bend, week by week
W = pd.read_csv("/srv/desk/ae/scratch/weekly_same_bend.csv", parse_dates=["week_from"])
W = W[W.n >= 40]                                   # the week of 7 December has one day only
x = W.week_from + pd.Timedelta(days=2)
fig, ax = plt.subplots(figsize=(6.7, 3.0))
ax.plot(x, W.err, color=ACC, lw=2, marker="o", ms=4.5, zorder=3)
j = pd.Timestamp("2026-10-02 12:00")
ax.axvline(j, color=INK, lw=1, ls=(0, (3, 2)))
ax.text(j - pd.Timedelta(days=2), 1.44, "Seal change booked\nas done, 2 October", ha="right", va="top", fontsize=8.5, bbox=dict(fc="white", ec="none", pad=1.5))
base = float(W.err.iloc[0])
ax.plot([j, pd.Timestamp("2026-10-05"), pd.Timestamp("2026-12-04")], [float(W.err.iloc[8]), base, base], color=CRIT, lw=1.6, ls=(0, (4, 2)), zorder=2)
ax.text(pd.Timestamp("2026-10-10"), base + 0.045, "What a real cure would have looked like", color=CRIT, fontsize=8.5, va="bottom", bbox=dict(fc="white", ec="none", pad=1))
ax.annotate("What happened", (x.iloc[12], W.err.iloc[12]), xytext=(-8, 9), textcoords="offset points", ha="right", color=ACC, fontsize=8.5, bbox=dict(fc="white", ec="none", pad=1))
for d in ("2026-08-17", "2026-11-09"):
    yy = float(np.interp(pd.Timestamp(d).value, [v.value for v in x], W.err))
    ax.plot([pd.Timestamp(d)], [yy], marker="s", ms=7, mfc="white", mec=INK, mew=1.2, zorder=4)
ax.annotate("Oil sample 17 Aug:\ninside the valve limit", (pd.Timestamp("2026-08-17"), float(np.interp(pd.Timestamp("2026-08-17").value, [v.value for v in x], W.err))), xytext=(0, 34), textcoords="offset points", ha="center", fontsize=8, color=MUTE, bbox=dict(fc="white", ec="none", pad=1.2), arrowprops=dict(arrowstyle="-", color=MUTE, lw=.8))
ax.annotate("Oil sample 9 Nov:\noutside the valve limit", (pd.Timestamp("2026-11-09"), float(np.interp(pd.Timestamp("2026-11-09").value, [v.value for v in x], W.err))), xytext=(38, -44), textcoords="offset points", ha="center", fontsize=8, color=MUTE, bbox=dict(fc="white", ec="none", pad=1.2), arrowprops=dict(arrowstyle="-", color=MUTE, lw=.8))
ax.set_ylim(0, 1.5); ax.set_xlim(pd.Timestamp("2026-07-30"), pd.Timestamp("2026-12-09"))
ax.set_ylabel("Correction by hand, degrees"); ax.grid(axis="y", color=LINE, lw=.6); ax.set_axisbelow(True)
ax.xaxis.set_major_locator(mdates.MonthLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%-d %b"))
ax.tick_params(length=3, color=LINE)
fig.tight_layout(); fig.savefig(OUT / "1_same_bend_weekly.png"); plt.close(fig)

# 2 - 2 October on KANT1
d = a[a.day == SEAL_DAY]; k = s[(s.asset == "KANT1") & (s.day == SEAL_DAY)]
hr = lambda t: t.dt.hour + t.dt.minute / 60
fig, ax = plt.subplots(figsize=(6.7, 1.75))
ax.scatter(hr(d.t), [2] * len(d), s=46, color=ACC, zorder=3)
for t, h in zip(d.t, hr(d.t)): ax.text(h, 2.28, f"{t:%H:%M}", ha="center", va="bottom", fontsize=7.5, color=ACC)
ax.barh([1] * len(k), k["min"] / 60, left=hr(k.t), height=.42, color=WARN, zorder=3)
ax.barh([0], [11], left=[6.5], height=.42, color="white", edgecolor=CRIT, lw=1.4, zorder=3)
ax.text(12, 0, "about 11 hours with the cylinders open", ha="center", va="center", fontsize=8.5, color=CRIT)
ax.set_yticks([2, 1, 0], [f"Jobs bent ({len(d)})", f"Stops logged ({int(k['min'].sum())} min)", "Seal change needs"])
ax.set_ylim(-.5, 2.85); ax.set_xlim(6, 21); ax.set_xticks(range(6, 22, 3), [f"{h}:00" for h in range(6, 22, 3)])
ax.grid(axis="x", color=LINE, lw=.6); ax.set_axisbelow(True); ax.spines["left"].set_visible(False); ax.tick_params(length=0)
fig.tight_layout(); fig.savefig(OUT / "2_second_october.png"); plt.close(fig)

# 3 - error against force
aug = a[a.t.dt.month == 8]; r = a[a.day >= a.day.max() - pd.Timedelta(days=27)]
fig, ax = plt.subplots(figsize=(6.7, 2.8))
g = np.linspace(.29, 1.65, 50)
for dd, c, lab, yy in ((r, ACC, "Last four weeks", 1.60), (aug, MUTE, "August", .335)):
    m = smf.ols("y ~ MN + dT", data=dd).fit()
    ax.scatter(dd.kN, dd.y, s=11, color=c, alpha=.45, lw=0)
    ax.plot(g * 1000, m.predict(pd.DataFrame({"MN": g, "dT": 0})), color=c, lw=2)
ax.text(1670, float(smf.ols("y ~ MN + dT", data=r).fit().predict(pd.DataFrame({"MN": [1.65], "dT": [0.0]})).iloc[0]), "Last four\nweeks", color=ACC, va="center", fontsize=8.5)
ax.text(1670, float(smf.ols("y ~ MN + dT", data=aug).fit().predict(pd.DataFrame({"MN": [1.65], "dT": [0.0]})).iloc[0]), "August", color=MUTE, va="center", fontsize=8.5)
ax.set_xlim(200, 1840); ax.set_ylim(0, 2.2); ax.set_xticks(range(200, 1700, 200))
ax.set_xlabel("Press force, kN"); ax.set_ylabel("Correction by hand, degrees"); ax.grid(axis="y", color=LINE, lw=.6); ax.set_axisbelow(True); ax.tick_params(length=3, color=LINE)
fig.tight_layout(); fig.savefig(OUT / "3_error_vs_force.png"); plt.close(fig)
print("font used:", plt.rcParams["font.family"], "| charts:", sorted(p.name for p in OUT.glob("*.png")))
