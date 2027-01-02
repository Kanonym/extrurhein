"""Step 9: the two charts of the report."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import *

INK, MUTED, LINE, ACCENT, GOOD, CRIT = "#1A1D21", "#5B636B", "#D6D9DD", "#1F5C8B", "#2E7248", "#A93226"
plt.rcParams.update({"font.family": "Carlito", "font.size": 11, "axes.edgecolor": LINE, "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})
k = korrekturen(); F = json.load(open(SCRATCH / "figures.json"))
k["tag"] = k.zeit.dt.normalize()

# ---------- chart 1: the error over time
fig, ax = plt.subplots(figsize=(6.9, 3.55), dpi=220)
ax.scatter(k.zeit, k.korr, s=5, color=ACCENT, alpha=0.20, linewidths=0, zorder=2)
w = k.groupby(k.zeit.dt.to_period("W-SUN")).agg(z=("zeit", "mean"), y=("korr", "mean"), n=("korr", "size"))
voll = w[w.n >= 30]
ax.plot(voll.z, voll.y, color=ACCENT, lw=2.4, zorder=4)
ax.set_ylim(0, 2.75); ax.set_yticks([0, 0.5, 1, 1.5, 2]); ax.grid(axis="y", color=LINE, lw=0.7, zorder=0); ax.set_axisbelow(True)
ax.set_xlim(pd.Timestamp("2026-07-30"), pd.Timestamp("2026-12-12"))
ax.xaxis.set_major_locator(mdates.MonthLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b")); ax.tick_params(length=0)
ax.set_ylabel("Hand correction (degrees)")
S = pd.Timestamp("2026-10-10")
ax.plot([S, S], [0, 2.20], color=INK, lw=1.3, ls=(0, (4, 3)), zorder=3)
ax.annotate("10 Oct: system shows new seals\non KANT1. The error does not drop.", (S, 2.20), xytext=(-6, 0), textcoords="offset points", ha="right", va="top", fontsize=10.5, fontweight="bold", zorder=6, bbox=dict(fc="white", ec="none", pad=1.5))
L = pd.Timestamp("2026-09-10")
ax.plot([L, L], [0, 1.15], color=MUTED, lw=1, ls=":", zorder=3)
ax.annotate("about 10 Sep:\nseals reach 4,000 h", (L, 1.15), xytext=(-5, 0), textcoords="offset points", ha="right", va="top", fontsize=9.5, color=MUTED)
for d, c, m, t, ha in [("2026-08-17", GOOD, "o", "17 Aug, oil sample 19/17/14:\nwithin the valve limit", "left"), ("2026-11-09", CRIT, "D", "9 Nov, oil sample 21/19/16:\nover the valve limit", "left")]:
    d = pd.Timestamp(d); ax.plot([d], [2.56], marker=m, ms=7, color=c, zorder=5, clip_on=False)
    ax.annotate(t, (d, 2.56), xytext=(8, 0), textcoords="offset points", ha=ha, va="center", fontsize=9.5, color=c)
ax.annotate("weekly mean", (voll.z.iloc[-3], voll.y.iloc[-3]), xytext=(2, -26), textcoords="offset points", ha="left", fontsize=10, color=ACCENT, fontweight="bold", zorder=6, bbox=dict(fc="white", ec="none", alpha=0.8, pad=1))
ax.annotate("each dot: one job", (pd.Timestamp("2026-11-20"), 0.50), ha="left", fontsize=9.5, color=MUTED, zorder=6, bbox=dict(fc="white", ec="none", pad=1))
fig.tight_layout(pad=0.6); fig.savefig(SCRATCH / "chart1_error_over_time.png"); plt.close(fig)

# ---------- chart 2: the error against press force
fig, ax = plt.subplots(figsize=(6.9, 2.65), dpi=220)
k["monat"] = k.zeit.dt.strftime("%Y-%m")
k["klasse"] = pd.cut(k.kraft, [0, 500, 800, 1100, 2000], labels=False)
for m, name, c, lw in [("2026-08", "August", "#A9C6DC", 2), ("2026-09", "September", "#74A3C6", 2), ("2026-10", "October", "#3F7EAE", 2.2), ("2026-11", "November", "#123F63", 2.6)]:
    g = k[k.monat == m].groupby("klasse").agg(x=("kraft", "mean"), y=("korr", "mean"))
    ax.plot(g.x, g.y, color=c, lw=lw, marker="o", ms=5, zorder=3)
    ax.annotate(name, (g.x.iloc[-1], g.y.iloc[-1]), xytext=(8, 0), textcoords="offset points", va="center", fontsize=10.5, color=c if m > "2026-09" else "#4F86AE", fontweight="bold")
    if m == "2026-11":
        ax.plot([g.x.iloc[0], g.x.iloc[-1]], [g.y.iloc[0]] * 2, color=MUTED, lw=1.2, ls=":", zorder=2)
        ax.annotate("a drifting pressure sensor would stay flat", (1010, g.y.iloc[0]), xytext=(0, -5), textcoords="offset points", ha="left", va="top", fontsize=9.5, color=MUTED)
ax.set_xlim(330, 1480); ax.set_ylim(0, 1.8); ax.set_yticks([0, 0.5, 1, 1.5]); ax.grid(axis="y", color=LINE, lw=0.7, zorder=0); ax.tick_params(length=0)
ax.set_xticks([400, 600, 800, 1000, 1200]); ax.set_xlabel("Press force (kN)"); ax.set_ylabel("Hand correction (degrees)")
fig.tight_layout(pad=0.6); fig.savefig(SCRATCH / "chart2_error_by_force.png"); plt.close(fig)
print("weeks drawn:", len(voll), "| weeks left out (fewer than 30 jobs):", w[w.n < 30].n.to_dict())
