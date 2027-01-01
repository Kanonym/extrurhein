"""Chart for the defect report: Y position of the seat hole, first measurement of every part
that the CNC 3 log shows. Run: python3 05_chart.py | tee 05_chart.txt   (needs 01 and 03 run before)
Writes chart_y_position.png beside this file."""
import csv, re, datetime as dt
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as md
S = "/srv/cases/holes/scratch/"
num = lambda s: float(s.replace(",", "."))
rep = [r for r in csv.DictReader(open(S + "measurements.csv", encoding="utf-8")) if r["repair"] == "0"]
in_log = {re.sub(r"^([A-Z]{2})(\d{4})_OP20$", r"\1-\2", u["prg"]) for u in csv.DictReader(open(S + "runs.csv")) if u["prg"].endswith("_OP20")}
same = {"DH-3364": "DH-3346", "WK-4682": "WK-4628"}          # two reports carry a wrong number, see 04_cross_check.txt
pts = [(dt.datetime.strptime(r["date"], "%d.%m.%Y %H:%M"), num(r["Y"]), r["part"]) for r in rep if same.get(r["part"], r["part"]) in in_log]
ok = [p for p in pts if abs(p[1]) <= .0250001]; bad = [p for p in pts if abs(p[1]) > .0250001]
print("parts drawn:", len(pts), "| inside:", len(ok), "| outside:", len(bad))
print("lowest", min(pts, key=lambda p: p[1])[1:], "highest", max(pts, key=lambda p: p[1])[1:])

INK, MUTE, GRID, BLUE, RED = "#1A1D21", "#5A626B", "#E1E4E8", "#2A6FB0", "#B3261E"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "text.color": INK, "axes.labelcolor": INK, "xtick.color": MUTE, "ytick.color": MUTE})
fig, ax = plt.subplots(figsize=(17 / 2.54, 7.6 / 2.54), dpi=220)
ax.set_xlim(dt.datetime(2026, 10, 3), dt.datetime(2026, 11, 23, 0)); ax.set_ylim(-.031, .050)
ax.set_yticks([-.02, -.01, 0, .01, .02, .03, .04, .05]); ax.yaxis.set_major_formatter(lambda v, _: "0" if abs(v) < 1e-9 else "%+.2f" % v)
ax.grid(axis="y", color=GRID, lw=.7); ax.set_axisbelow(True)
ax.xaxis.set_major_locator(md.WeekdayLocator(byweekday=md.MO)); ax.xaxis.set_major_formatter(lambda v, _: "%d %s" % (md.num2date(v).day, md.num2date(v).strftime("%b")))
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID); ax.tick_params(length=0)
for lim in (.025, -.025): ax.axhline(lim, color=INK, lw=1.1, ls=(0, (5, 3)))
ax.text(dt.datetime(2026, 10, 3, 6), .0262, "limit +0.025 mm", fontsize=8.5, va="bottom"); ax.text(dt.datetime(2026, 10, 3, 6), -.0262, "limit \u22120.025 mm", fontsize=8.5, va="top")
ax.axvline(dt.datetime(2026, 11, 2), color=MUTE, lw=.8, ls=":")
ax.text(dt.datetime(2026, 11, 1, 14), -.0185, "from 2 Nov:\nhigher in Y", fontsize=8.5, ha="right", va="center", bbox=dict(fc="white", ec="none", pad=1.5))
ax.scatter([p[0] for p in ok], [p[1] for p in ok], s=24, color=BLUE, edgecolor="white", lw=.6, zorder=3, label="inside the limit (%d parts)" % len(ok))
ax.scatter([p[0] for p in bad], [p[1] for p in bad], s=36, marker="D", color=RED, edgecolor="white", lw=.6, zorder=4, label="outside the limit (%d parts)" % len(bad))
first = min(bad); top = max(bad, key=lambda p: p[1])
ax.annotate("first reject, 9 Nov\n%s  %+.3f" % (first[2], first[1]), (first[0], first[1]), xytext=(dt.datetime(2026, 11, 8, 0), .0435), fontsize=8.5, ha="center", va="center", arrowprops=dict(arrowstyle="-", color=MUTE, lw=.8, shrinkB=4))
ax.annotate("%s\n%+.3f" % (top[2], top[1]), (top[0], top[1]), xytext=(7, 0), textcoords="offset points", fontsize=8.5, ha="left", va="center")
ax.set_ylabel("Y position, mm off target")
ax.legend(loc="upper left", bbox_to_anchor=(0, 1.02), frameon=False, fontsize=8.5, handletextpad=.3, borderaxespad=0)
fig.tight_layout(pad=.5); fig.savefig(S + "chart_y_position.png"); print("written: chart_y_position.png")
