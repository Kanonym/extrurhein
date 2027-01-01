# Two static charts for the report. Colours from the plugin's house style: blue = in tolerance, red = out; shape carries it too.
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as mdates
from matplotlib.lines import Line2D
INK, GREY, LINE, BLUE, RED, AMBER, MID = "#1A1D21", "#5F666E", "#D6D9DD", "#1F5C8B", "#A93226", "#D08A2E", "#9AA1A8"
plt.rcParams.update({"font.family": ["Carlito", "Liberation Sans", "DejaVu Sans"], "font.size": 10, "axes.edgecolor": LINE, "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": GREY, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False})
a = pd.read_pickle("/srv/desk/c/scratch/runs_lag.pkl"); d = pd.read_pickle("/srv/desk/c/scratch/log_exp.pkl")
S0, S1 = pd.Timestamp("2026-10-29 10:10"), pd.Timestamp("2026-10-29 12:20"); m = a[a.y.notna()].copy(); m["out"] = m.y.abs() > 0.025
# ---- figure 1
fig, (p, q) = plt.subplots(2, 1, figsize=(7.1, 5.5), sharex=True, gridspec_kw={"height_ratios": [1, 1.35], "hspace": 0.16}, dpi=220)
on = d[d.ST != 9]; seg = on.assign(part=np.where(on.t < S0, 0, 1)).groupby(["part", "day"]).agg(t=("t", "mean"), flow=("flow", "mean")).reset_index()
for k in (0, 1):
    s = seg[seg.part == k]; p.plot(s.t, s.flow, color=BLUE, lw=2, solid_capstyle="round", zorder=3)
p.axhspan(20, 24, color="#E4EDF4", zorder=0, lw=0); p.text(pd.Timestamp("2026-10-04 06:00"), 22.75, "20 to 24 l/min: needed for full accuracy (manual 7.1)", fontsize=9, color=GREY, va="center")
p.axhline(16, color=MID, lw=1, ls=(0, (4, 3)), zorder=1); p.text(pd.Timestamp("2026-10-04 06:00"), 15.2, "below 16: message 7041, flow too low to compensate", fontsize=9, color=GREY, va="center")
p.set_ylim(8, 24.5); p.set_yticks([8, 12, 16, 20, 24]); p.set_title("Spindle cooling flow, daily mean, l/min", loc="left", fontsize=10.5, fontweight="bold", color=INK, pad=6)
last = seg.iloc[-1]; p.annotate(f"{last.flow:.1f} today", (last.t, last.flow), xytext=(-2, 8), textcoords="offset points", ha="right", fontsize=9.5, color=INK)
for ax in (p, q):
    ax.axvline(S0, ymax=1 if ax is p else 0.885, color=INK, lw=1.2, zorder=2); ax.grid(axis="y", color="#ECEEF0", lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
p.text(S0 + pd.Timedelta("10h"), 22.1, "29 Oct: annual service,\nfilter element changed", fontsize=9.5, color=INK, va="center")
q.axhspan(-0.025, 0.025, color="#F5F7F9", zorder=0, lw=0)
for lim in (0.025, -0.025): q.axhline(lim, color=MID, lw=1, zorder=1)
q.text(pd.Timestamp("2026-10-04 06:00"), 0.0268, "tolerance +0.025", fontsize=9, color=GREY); q.text(pd.Timestamp("2026-10-04 06:00"), -0.0235, "tolerance \u22120.025", fontsize=9, color=GREY)
for o, c, mk, sz in ((False, BLUE, "o", 24), (True, RED, "D", 24)):
    for rw in (False, True):
        s = m[(m.out == o) & ((m.k > 0) == rw)]; q.scatter(s.bore_t1, s.y, s=sz, marker=mk, facecolor="white" if rw else c, edgecolor=c, linewidth=1.2, zorder=4)
q.set_ylim(-0.03, 0.053); q.set_yticks([-0.02, 0, 0.02, 0.04]); q.set_yticklabels(["\u22120.02", "0", "+0.02", "+0.04"])
q.set_title("Seat hole position in Y, mm, each part at the time it was bored", loc="left", fontsize=10.5, fontweight="bold", color=INK, pad=6)
h = [Line2D([], [], marker="o", ls="", ms=5.5, color=BLUE, label="in tolerance"), Line2D([], [], marker="D", ls="", ms=5, color=RED, label="out of tolerance"), Line2D([], [], marker="o", ls="", ms=5.5, mfc="white", mec=GREY, label="hollow = rework")]
q.legend(handles=h, loc="upper left", bbox_to_anchor=(-0.012, 1.0), frameon=False, fontsize=9, ncol=3, handletextpad=0.2, columnspacing=1.1, borderaxespad=0.3)
q.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO)); q.xaxis.set_major_formatter(mdates.DateFormatter("%-d %b")); q.set_xlim(pd.Timestamp("2026-10-04"), pd.Timestamp("2026-11-21 06:00"))
fig.savefig("/srv/desk/c/scratch/fig1_flow_and_position.png", bbox_inches="tight", facecolor="white"); plt.close(fig)
# ---- figure 2
fig, r = plt.subplots(figsize=(7.1, 3.9), dpi=220); b = m[m.bore_t1 < S0]; z = m[m.bore_t1 > S1]
r.scatter(b.T_bore, b.y, s=22, color="#B9BEC4", zorder=2, lw=0)
for bt, c, mk, sz in (("S-2611", BLUE, "o", 28), ("S-2588", AMBER, "^", 34)):
    s = z[z.batch == bt]; r.scatter(s.T_bore, s.y, s=sz, color=c, marker=mk, zorder=4, edgecolor="white", linewidth=0.6)
f = np.polyfit(z.T_bore, z.y, 1); xx = np.array([26.3, 33.2]); r.plot(xx, np.polyval(f, xx), color=INK, lw=1.2, zorder=3)
r.axhline(0.025, color=RED, lw=1, zorder=1); r.text(22.75, 0.0262, "tolerance +0.025", fontsize=9, color=GREY)
r.axvline(30, color=MID, lw=1, ls=(0, (4, 3)), zorder=1)
cool, hot = z[z.T_bore <= 30], z[z.T_bore > 30]
r.text(29.85, 0.0475, f"since the service, up to 30 °C:\n{int((~cool.out).sum())} of {len(cool)} good", ha="right", va="top", fontsize=9.5, color=INK); r.text(30.15, 0.0475, f"above 30 °C:\n{int(hot.out.sum())} of {len(hot)} out", ha="left", va="top", fontsize=9.5, color=INK)
r.set_xlim(22.6, 33.6); r.set_ylim(-0.014, 0.049); r.set_yticks([-0.01, 0, 0.01, 0.02, 0.03, 0.04]); r.set_yticklabels(["\u22120.01", "0", "+0.01", "+0.02", "+0.03", "+0.04"]); r.set_xticks(range(23, 34))
r.set_xlabel("Spindle head temperature while the seat hole was bored, °C"); r.set_ylabel("Position in Y, mm"); r.grid(axis="y", color="#ECEEF0", lw=0.8); r.set_axisbelow(True); r.tick_params(length=0)
h = [Line2D([], [], marker="o", ls="", ms=5, color="#B9BEC4", label="before the service (5 to 28 Oct)"), Line2D([], [], marker="o", ls="", ms=5.5, color=BLUE, label="after it, new batch S-2611"), Line2D([], [], marker="^", ls="", ms=6, color=AMBER, label="after it, old batch S-2588")]
r.legend(handles=h, loc="upper left", bbox_to_anchor=(0.0, 0.50 + 0.47), frameon=False, fontsize=9, handletextpad=0.3, labelspacing=0.35)
fig.savefig("/srv/desk/c/scratch/fig2_position_vs_head_temperature.png", bbox_inches="tight", facecolor="white"); plt.close(fig); print("ok", len(b), len(z))
