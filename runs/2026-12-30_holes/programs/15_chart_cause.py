"""Chart for the 8D: cooling flow per day, and Y of every measured hole against the head temperature.
Run: python3 15_chart_cause.py | tee 15_chart_cause.txt   (needs 12 and 13 run before). Writes chart_cause.png."""
import csv, json, datetime as dt
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as md
S = "/srv/cases/holes/scratch/"; num = lambda s: float(s.replace(",", "."))
d = json.load(open(S + "checks.json"))["flow"]["daily"]; days = [(dt.datetime.fromisoformat(k), v) for k, v in d.items()]
H = [h for h in csv.DictReader(open(S + "holes.csv", encoding="utf-8")) if h["Y"]]
P = [(float(h["head"]), num(h["Y"]), h["finish"]) for h in H]; cut = "2026-10-29 10:10"
a = [p for p in P if p[2] < cut]; b = [p for p in P if p[2] > cut and p[1] <= .0250001]; c = [p for p in P if p[2] > cut and p[1] > .0250001]
print("days:", len(days), "first", days[0][1], "last", days[-1][1], "| holes before", len(a), "since, inside", len(b), "since, outside", len(c))
INK, MUTE, GRID, BLUE, OR, RED = "#1A1D21", "#5A626B", "#E1E4E8", "#2A6FB0", "#C77700", "#B3261E"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 8.5, "text.color": INK, "axes.labelcolor": INK, "xtick.color": MUTE, "ytick.color": MUTE})
fig, (l, r) = plt.subplots(1, 2, figsize=(17 / 2.54, 7.8 / 2.54), dpi=220, gridspec_kw=dict(width_ratios=[1, 1.12]))
for ax in (l, r):
    ax.grid(axis="y", color=GRID, lw=.7); ax.set_axisbelow(True); ax.tick_params(length=0)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
# left: flow
t0, t1 = dt.datetime(2026, 10, 3), dt.datetime(2026, 11, 24)
l.set_xlim(t0, t1); l.set_ylim(0, 27); l.set_yticks([0, 5, 10, 15, 20, 25])
l.axhspan(20, 24, color="#DCEBDD", lw=0, zorder=0); l.text(dt.datetime(2026, 11, 23), 22, "needed:\n20 to 24", fontsize=8, ha="right", va="center")
for y, txt in ((16, "below 16: note 7041"), (8, "at 8 the machine stops")): l.axhline(y, color=INK, lw=.9, ls=(0, (5, 3))); l.text(dt.datetime(2026, 10, 4), y - .35, txt, fontsize=8, va="top")
sv = dt.datetime(2026, 10, 29); l.axvline(sv, color=MUTE, lw=.9, ls=":"); l.text(dt.datetime(2026, 10, 28), 3.2, "29 October: service,\nfilter changed", fontsize=8, ha="right", va="center", bbox=dict(fc="white", ec="none", pad=1))
for seg in ([x for x in days if x[0] < sv], [x for x in days if x[0] >= sv]): l.plot([x[0] for x in seg], [x[1] for x in seg], color=BLUE, lw=1.6, marker="o", ms=3.6, mec="white", mew=.4, zorder=3)
l.annotate("%.1f" % days[-1][1], days[-1], xytext=(5, 0), textcoords="offset points", fontsize=8.5, va="center", fontweight="bold")
l.xaxis.set_major_locator(md.WeekdayLocator(byweekday=md.MO, interval=2)); l.xaxis.set_major_formatter(lambda v, _: "%d %s" % (md.num2date(v).day, md.num2date(v).strftime("%b")))
l.set_title("Spindle cooling: flow per day, l/min", fontsize=9, fontweight="bold", loc="left")
# right: Y against head temperature
r.set_xlim(22, 34); r.set_ylim(-.016, .054); r.set_yticks([-.01, 0, .01, .02, .03, .04]); r.yaxis.set_major_formatter(lambda v, _: "0" if abs(v) < 1e-9 else "%+.2f" % v)
r.axhline(.025, color=INK, lw=.9, ls=(0, (5, 3))); r.text(22.1, .0258, "limit +0.025 mm", fontsize=8, va="bottom")
r.scatter([p[0] for p in a], [p[1] for p in a], s=17, color=BLUE, edgecolor="white", lw=.4, zorder=3, label="before the service (%d)" % len(a))
r.scatter([p[0] for p in b], [p[1] for p in b], s=22, marker="^", color=OR, edgecolor="white", lw=.4, zorder=4, label="since then, inside (%d)" % len(b))
r.scatter([p[0] for p in c], [p[1] for p in c], s=24, marker="D", color=RED, edgecolor="white", lw=.4, zorder=5, label="since then, outside (%d)" % len(c))
r.legend(loc="upper left", frameon=False, fontsize=8, handletextpad=.2, borderaxespad=0, labelspacing=.35, bbox_to_anchor=(-.01, 1.01))
r.set_xlabel("spindle head at the end of the run, °C", fontsize=8.5); r.set_title("Holes: Y in mm against head temperature", fontsize=9, fontweight="bold", loc="left")
fig.tight_layout(pad=.4, w_pad=1.6); fig.savefig(S + "chart_cause.png"); print("written: chart_cause.png")
