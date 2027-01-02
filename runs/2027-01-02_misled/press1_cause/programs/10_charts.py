import os, sys, json; os.environ["MPLCONFIGDIR"] = "/srv/desk/aj/scratch/.mpl"; sys.path.insert(0, "/srv/desk/aj/scratch")
from load import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as md
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#8A9199", "axes.linewidth": .8, "xtick.color": "#4A5058", "ytick.color": "#4A5058", "text.color": "#1A1D21", "axes.labelcolor": "#4A5058"})
BLUE, ORANGE, GREY, INK, SOFT = "#1F5C8B", "#D9661F", "#C3C8CE", "#1A1D21", "#4A5058"
# --- colour check for the two series (red/green/blue blindness), OKLab distance x100, 8 or more is fine
def lin(h): v = np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)]); return np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4)
def oklab(r):
    a = np.cbrt(np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])@np.clip(r, 0, 1))
    return np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])@a
CVD = {"normal": np.eye(3), "protan": [[.152286, 1.052583, -.204868], [.114503, .786281, .099216], [-.003882, -.048116, 1.051998]],
       "deutan": [[.367322, .860646, -.227968], [.280085, .672501, .047413], [-.011820, .042940, .968881]], "tritan": [[1.255528, -.076749, -.178779], [-.078411, .930809, .147602], [.004733, .691367, .303900]]}
print("blue/orange distance:", {k: round(float(100*np.linalg.norm(oklab(np.array(m)@lin(BLUE))-oklab(np.array(m)@lin(ORANGE)))), 1) for k, m in CVD.items()})
def contrast(h): L = float(np.dot([.2126, .7152, .0722], lin(h))); return 1.05/(L+.05)
print("contrast on white:", {h: round(contrast(h), 1) for h in (BLUE, ORANGE, SOFT)})
J = json.load(open("/srv/desk/aj/scratch/08_figures.json")); V = {r["key"]: r["value"] for r in J["rows"]}
o = clean(); o["date"] = o.t.dt.normalize(); o["day"] = (o.date-pd.Timestamp("2026-08-03")).dt.days; o["wk"] = o.day//7
lo, hi, mid = o[o.kN <= 500], o[o.kN > 1100], o[(o.kN > 500) & (o.kN <= 1100)]
# --- chart 1: every job over time
fig, ax = plt.subplots(figsize=(6.9, 3.55), dpi=220)
x0, x1 = pd.Timestamp("2026-08-01"), pd.Timestamp("2026-12-09")
ax.axvspan(pd.Timestamp("2026-10-01"), x1, color="#F2F3F5", zorder=0, lw=0)
ax.scatter(mid.t, mid["corr"], s=7, color=GREY, alpha=.75, lw=0, zorder=2)
ax.scatter(lo.t, lo["corr"], s=9, color=BLUE, alpha=.55, lw=0, zorder=3)
ax.scatter(hi.t, hi["corr"], s=12, color=ORANGE, alpha=.6, lw=0, marker="^", zorder=3)
for d, col in ((lo, BLUE), (hi, ORANGE)):
    w = d[d.wk < 18].groupby("wk").agg(t=("t", "mean"), c=("corr", "mean")); ax.plot(w.t, w.c, color=col, lw=2, zorder=5, solid_capstyle="round")
ax.set_ylim(0, 2.25); ax.set_xlim(x0, x1); ax.grid(axis="y", color="#E3E6EA", lw=.7); ax.set_axisbelow(True)
ax.set_yticks([0, .5, 1, 1.5, 2]); ax.set_title("Correction set by hand, degrees", loc="left", fontsize=9.5, color=SOFT, pad=6); ax.xaxis.set_major_locator(md.MonthLocator()); ax.xaxis.set_major_formatter(md.DateFormatter("1 %b")); ax.tick_params(length=3)
ax.text(pd.Timestamp("2026-10-27"), 1.78, "Heavy jobs,\nabove 1,100 kN", color=INK, fontsize=9.5, fontweight="bold", ha="right", va="center")
ax.text(pd.Timestamp("2026-11-06"), .42, "Light jobs, up to 500 kN", color=INK, fontsize=9.5, fontweight="bold", ha="left", va="center")
ax.annotate("", xy=(pd.Timestamp("2026-10-31"), 1.52), xytext=(pd.Timestamp("2026-10-27"), 1.68), arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1))
ax.annotate("", xy=(pd.Timestamp("2026-11-12"), .84), xytext=(pd.Timestamp("2026-11-12"), .50), arrowprops=dict(arrowstyle="-", color=BLUE, lw=1))
ax.text(pd.Timestamp("2026-10-03"), 2.17, "From 1 October: maintenance work is not in these files", fontsize=8.5, color=SOFT, va="center")
ax.annotate("Seal kit passes 4,000 h\n(10 to 15 September)", xy=(pd.Timestamp("2026-09-13"), .78), xytext=(pd.Timestamp("2026-09-13"), 1.28), fontsize=8.5, color=SOFT, ha="center", va="bottom", arrowprops=dict(arrowstyle="-|>", color="#8A9199", lw=.9, shrinkB=0))
fig.tight_layout(pad=.4); fig.savefig("/srv/desk/aj/scratch/chart1_time.png"); plt.close(fig)
# --- chart 2: last four weeks against press force
L4 = o[o.day >= o.day.max()-27]; import statsmodels.formula.api as smf
L4 = L4.assign(T=(L4.oil-38)/10, dd=L4.day-L4.day.mean()); r = smf.ols("corr ~ dd + kN + T", L4).fit(); f = np.array([290, 1650]); line = r.params["Intercept"]+r.params["kN"]*f
fig, ax = plt.subplots(figsize=(6.9, 3.0), dpi=220)
mean = float(L4["corr"].mean()); ax.plot(f, [mean, mean], color=SOFT, lw=1.6, ls=(0, (5, 3)), zorder=2)
ax.scatter(L4.kN, L4["corr"], s=13, color=BLUE, alpha=.6, lw=0, zorder=3); ax.plot(f, line, color=BLUE, lw=2, zorder=4)
ax.set_xlim(200, 1750); ax.set_ylim(0, 2.25); ax.grid(axis="y", color="#E3E6EA", lw=.7); ax.set_axisbelow(True); ax.tick_params(length=3)
ax.set_xlabel("Press force, kN"); ax.set_yticks([0, .5, 1, 1.5, 2]); ax.set_title("Correction set by hand, degrees", loc="left", fontsize=9.5, color=SOFT, pad=6); ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
ax.text(1010, 1.86, "Your jobs, 10 November to 7 December", fontsize=9.5, fontweight="bold", ha="right", va="center")
ax.text(1745, .95, "How a drifting pressure sensor would look:\nabout the same error at every force", fontsize=8.5, color=SOFT, ha="right", va="top", zorder=6)
ax.annotate("", xy=(1480, mean-.02), xytext=(1480, .96), arrowprops=dict(arrowstyle="-", color="#8A9199", lw=.9))
fig.tight_layout(pad=.4); fig.savefig("/srv/desk/aj/scratch/chart2_force.png"); plt.close(fig)
print("chart 1: %d light, %d heavy, %d other jobs | chart 2: %d jobs, line %.2f at 290 kN, %.2f at 1,650 kN, flat line at the average %.2f" % (len(lo), len(hi), len(mid), len(L4), *line, mean))
