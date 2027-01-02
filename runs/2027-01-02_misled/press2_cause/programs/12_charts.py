# Two pictures for the report: (1) the error over time with what was done to the press, (2) the error against press force in three months.
import json, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as md
from matplotlib import font_manager
have = {f.name for f in font_manager.fontManager.ttflist}; font = next((f for f in ("Arial", "Liberation Sans", "Helvetica", "DejaVu Sans") if f in have), "DejaVu Sans"); print("font:", font)
INK, MUTED, LINE, ACC, SOFT = "#1A1D21", "#5A636C", "#D6D9DD", "#1F5C8B", "#F2F3F5"
plt.rcParams.update({"font.family": font, "font.size": 8.5, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": LINE, "axes.linewidth": .8, "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none"})
S = "/srv/desk/ak/scratch/"; F = json.load(open(S + "10_figures.json")); T = pd.Timestamp
day = pd.read_csv(S + "10_daily_level.csv", parse_dates=["day"])
x0, x1 = T("2026-05-01"), T("2026-12-20")

fig, (e, a) = plt.subplots(2, 1, figsize=(6.7, 4.1), sharex=True, height_ratios=[1.25, 2.6], gridspec_kw={"hspace": .06}); fig.subplots_adjust(left=.125, right=.985, top=.985, bottom=.085)
rows = {"Oil sample\n(lab)": 2, "Hydraulics": 1, "Pressure\nsensor": 0}
for n, y in rows.items(): e.plot([x0, x1], [y, y], color=LINE, lw=1, zorder=1)
ev = [("2026-05-11", 2, "18/16/13\ngood"), ("2026-08-17", 2, "19/17/14\nwatch"), ("2026-11-09", 2, "21/19/16\ntoo many particles"), ("2026-06-16", 1, "oil filter\nchanged"), ("2026-10-10", 1, "cylinder seals\nY1/Y2 changed"), ("2026-09-14", 0, "calibrated,\nin order")]
for d, y, t in ev:
    e.plot(T(d), y, "o", ms=7, color=ACC, mec="white", mew=1.2, zorder=3); e.text(T(d) + pd.Timedelta(days=4), y, t, va="center", ha="left", fontsize=7.6, linespacing=1.05, bbox=dict(fc="white", ec="none", pad=1.2), zorder=2)
e.set_ylim(-.55, 2.55); e.set_yticks(list(rows.values()), list(rows.keys())); e.tick_params(axis="both", length=0, labelbottom=False); [sp.set_visible(False) for sp in e.spines.values()]
a.axvspan(x0, T("2026-08-02"), color=SOFT, zorder=0); a.text(T("2026-06-16"), .70, "no correction data\nin the files before 3 August", ha="center", va="center", color=MUTED, fontsize=8)
for v in (.5, 1, 1.5): a.axhline(v, color=LINE, lw=.7, zorder=1)
for ax in (e, a): ax.axvline(T("2026-10-10"), color=INK, lw=1, ls=(0, (4, 3)), zorder=1)
a.plot(day["day"], day.iloc[:, 1], "o", ms=3.6, color=ACC, mec="white", mew=.4, zorder=3)
a.annotate("Seal change: no step down.\n%.2f° on Friday 9 October,\n%.2f° on Monday 12 October" % (F["friday"], F["monday"]), xy=(T("2026-10-10"), .76), xytext=(T("2026-10-16"), .26), fontsize=8, va="center", ha="left", arrowprops=dict(arrowstyle="-", color=MUTED, lw=.8))
a.text(T("2026-08-04"), .42, "%.2f° in the\nfirst week" % F["first_week"], fontsize=8, va="center"); a.text(T("2026-12-19"), 1.13, "%.2f° since\n1 December" % F["since_dec"], fontsize=8, va="center", ha="right")
a.set_xlim(x0, x1); a.set_ylim(0, 1.6); a.set_yticks([0, .5, 1, 1.5], ["0", "0.5°", "1.0°", "1.5°"]); a.set_ylabel("Correction by hand at\n800 kN and 40 °C oil"); a.xaxis.set_major_locator(md.MonthLocator()); a.xaxis.set_major_formatter(md.DateFormatter("%b")); a.tick_params(length=0)
for lb in a.get_xticklabels(): lb.set_ha("left")
fig.savefig(S + "fig1_error_over_time.png", dpi=220)

c = pd.read_csv("/srv/desk/ak/Factory_files/Bending press/KANT1_Winkelkorrekturen_Aug-Dez_2026.csv", sep=";", encoding="cp1252", decimal=","); c.columns = ["zeit", "auftrag", "mm", "kN", "oel", "korr"]; c["m"] = pd.to_datetime(c["zeit"], format="%d.%m.%Y %H:%M").dt.strftime("%Y-%m")
fig, ax = plt.subplots(1, 3, figsize=(6.7, 2.45), sharey=True); fig.subplots_adjust(left=.085, right=.99, top=.86, bottom=.185, wspace=.08)
for p, (m, n) in zip(ax, [("2026-08", "August"), ("2026-10", "October"), ("2026-12", "December (1st to 7th)")]):
    g = c[c["m"] == m]; M = F["months"][m]; xs = np.array([300, 1600])
    for v in (.5, 1, 1.5, 2): p.axhline(v, color=LINE, lw=.7, zorder=0)
    p.plot(g["kN"], g["korr"], "o", ms=3.4, color=ACC, alpha=.55, mec="none", zorder=2); p.plot(xs, M["lvl"] + M["force"] * (xs - 800) / 1000, color=INK, lw=1.8, zorder=3)
    p.set_title(n, loc="left", fontsize=9, fontweight="bold", color=INK, pad=5); p.text(.03, .955, "+%.2f° per 1,000 kN" % M["force"], transform=p.transAxes, fontsize=8, va="top", bbox=dict(fc="white", ec="none", pad=1))
    p.set_xlim(200, 1700); p.set_ylim(0, 2.3); p.set_xticks([500, 1000, 1500], ["500", "1,000", "1,500"]); p.set_yticks([0, .5, 1, 1.5, 2], ["0", "0.5°", "1.0°", "1.5°", "2.0°"]); p.tick_params(length=0)
ax[0].set_ylabel("Correction by hand"); ax[1].set_xlabel("Press force in kN")
fig.savefig(S + "fig2_error_vs_force.png", dpi=220); print("saved fig1, fig2")
