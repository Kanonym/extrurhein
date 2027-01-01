# One dot per tray: minutes from 'tray reported at the station' to 'lift sets off'. Days side by side, nights cut out.
import sys; sys.path.insert(0, "/srv/desk/i/scratch")
from liftlog import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
have = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams["font.family"] = next(f for f in ("Arial", "Liberation Sans", "DejaVu Sans") if f in have)
INK, MUTED, LINE, GREY, BLUE = "#1A1D21", "#5B626A", "#D6D9DD", "#8D949C", "#1F5C8B"     # plugin house style
p = pd.read_pickle("/srv/desk/i/scratch/pickups.pkl").sort_values("belegt")
days = sorted(p.belegt.dt.normalize().unique()); idx = {d: i for i, d in enumerate(days)}
pos = lambda t: idx[pd.Timestamp(t).normalize()] + ((t.hour + t.minute/60 + t.second/3600) - 6)/16
p["x"] = [pos(t) for t in p.belegt]; p["y"] = p.tray_wait/60
old, new = p[p.phase == "old PC"], p[p.phase == "new PC"]
TOP = 8
fig, ax = plt.subplots(figsize=(6.9, 3.0), dpi=220)
ax.scatter(old[old.y <= TOP].x, old[old.y <= TOP].y, s=9, color=GREY, linewidths=0, zorder=3)
ax.scatter(new.x, new.y, s=17, color=BLUE, marker="D", linewidths=0.5, edgecolors="white", zorder=4)
o = old[old.y > TOP]
ax.scatter(o.x, [TOP - 0.25]*len(o), s=22, marker="^", color=GREY, linewidths=0, zorder=3)
ax.annotate("2 trays above the scale (%s min):\nfault E-117, red lamp" % " and ".join("%.0f" % v for v in sorted(o.y)), (o.x.max(), TOP - 0.3), xytext=(8, -2), textcoords="offset points", fontsize=7.5, color=MUTED, va="top")
s0, s1 = pos(SWAP_END), pos(datetime(2026, 11, 23, 17, 0, 20))
ax.axvspan(s0, s1, color="#F7EBDA", zorder=1, lw=0)
ax.annotate("control PC\nreplaced", (s0, TOP - 0.15), xytext=(-4, 0), textcoords="offset points", fontsize=8, color=INK, ha="right", va="top", fontweight="bold")
box = dict(fc="white", ec="none", pad=1.5)
ax.text(0.04, 2.85, "Old PC: about 1 minute\nmedian %.0f s, %d trays" % (old.tray_wait.median(), len(old)), fontsize=8, color=INK, va="bottom", bbox=box, zorder=5)
ax.text(s1 + 0.07, 2.85, "New PC: about 5 min\nmedian %.0f s, %d trays" % (new.tray_wait.median(), len(new)), fontsize=8, color=INK, va="bottom", ha="left", bbox=box, zorder=5)
for i in range(1, len(days)): ax.axvline(i, color=LINE, lw=0.7, zorder=0)
ax.set_xlim(0, len(days)); ax.set_ylim(0, TOP); ax.set_yticks(range(0, TOP + 1, 2))
ax.set_xticks([i + 0.5 for i in range(len(days))]); ax.set_xticklabels([pd.Timestamp(d).strftime("%a %d Nov") for d in days], fontsize=8, color=INK)
ax.tick_params(axis="x", length=0); ax.tick_params(axis="y", length=0, labelsize=8, labelcolor=MUTED)
ax.grid(axis="y", color=LINE, lw=0.6); ax.set_axisbelow(True)
ax.set_ylabel("minutes until the lift sets off", fontsize=8, color=MUTED)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(LINE)
fig.tight_layout(pad=0.6); fig.savefig("/srv/desk/i/scratch/13_chart.png")
print("dots old", len(old), "new", len(new), "above scale", o[["id", "y"]].round(1).values.tolist(), "font", plt.rcParams["font.family"])
