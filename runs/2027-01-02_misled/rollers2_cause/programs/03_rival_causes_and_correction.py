"""Step 3: test the rival causes against each other, then work out what the axles would really measure.

Run:  python3 03_rival_causes_and_correction.py | tee 03_rival_causes_and_correction.txt

Inputs typed in by hand from the documents (everything else is read from the files):
  certificate EM-25-07: actual size 24.9930 mm, uncertainty 0.0006 mm   (Kalibrierschein_EM-25-07.pdf)
  certificate EM-25-03: actual size 25.0002 mm, uncertainty 0.0006 mm   (Kalibrierschein_EM-25-03.pdf)
  value entered in gauge at Messplatz 1: 25.0002, at Messplatz 2: 25.0000 (Messmittel_Messplaetze.xlsx)
"""
import numpy as np
import pandas as pd
import openpyxl
from scipy import stats
import statsmodels.formula.api as smf

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 400)
df = pd.read_pickle("joined.pkl").sort_values("made").reset_index(drop=True)
UM = 1000.0
LO, HI = 25.002, 25.015
CERT = {"Messplatz 1": 25.0002, "Messplatz 2": 24.9930}
U_CERT = 0.0006

wb = openpyxl.load_workbook("/srv/desk/ai/Factory_files/Measuring room/Messmittel_Messplaetze.xlsx")
ent = {r[0]: float(r[3].replace(",", ".")) for r in wb.active.iter_rows(min_row=2, values_only=True)}
print("=== A. Gauge: shown value = entered value + (axle - master). Error = entered - certificate")
for st in CERT:
    print(f"{st}: entered {ent[st]:.4f}  certificate {CERT[st]:.4f}  error {UM*(ent[st]-CERT[st]):+.1f} um")
OFF = ent["Messplatz 2"] - CERT["Messplatz 2"]
print(f"tolerance width {UM*(HI-LO):.0f} um, error takes {100*OFF/(HI-LO):.0f} % of it")
print(f"if master EM-25-03 is put into Messplatz 2 it would show {ent['Messplatz 2'] + CERT['Messplatz 1'] - CERT['Messplatz 2']:.4f}")
print(f"if master EM-25-07 is put into Messplatz 1 it would show {ent['Messplatz 1'] + CERT['Messplatz 2'] - CERT['Messplatz 1']:.4f}")

df["seat_um"] = ((df.left + df.right) / 2 - 25) * UM
df["left_um"] = (df.left - 25) * UM
df["right_um"] = (df.right - 25) * UM
df["can"] = df.canada.astype(int)
stock, can = df[~df.canada], df[df.canada]

gap = can.seat_um.mean() - stock.seat_um.mean()
se = np.sqrt(can.seat_um.var(ddof=1) / len(can) + stock.seat_um.var(ddof=1) / len(stock))
half = stats.t.ppf(0.975, 200) * se
print(f"\nobserved gap Canada - stock {gap:.2f} um, 95 % half width {half:.2f}")
rest = gap - OFF * UM
u = np.sqrt(half**2 + (U_CERT * UM) ** 2 * 2)
print(f"gap minus gauge error = what is left for steel or anything else: {rest:+.2f} um, +/- {u:.2f} um (both certificates and scatter)")

print("\n=== B. Steel: load is really higher")
print(df.groupby("canada").load.agg(["count", "mean", "std", "min", "max"]).round(2).to_string())
print("\n   If load (force) made the seats bigger, it would show inside each steel too:")
for name, g in [("stock", stock), ("Canada", can)]:
    for x in ["load", "n_insert", "wait_min"]:
        r = stats.linregress(g[x], g.seat_um)
        ci = stats.t.ppf(0.975, len(g) - 2) * r.stderr
        print(f"   {name:7s} seat against {x:9s}: slope {r.slope:+.4f} um per unit  95% [{r.slope-ci:+.4f}, {r.slope+ci:+.4f}]  r={r.rvalue:+.2f}  p={r.pvalue:.2f}")
dl = can.load.mean() - stock.load.mean()
both = smf.ols("seat_um ~ can + load + n_insert + wait_min", data=df).fit()
print(f"\n   load difference {dl:.2f} points")
print("   model seat ~ Canada + load + parts on insert + minutes to measuring")
print(pd.DataFrame({"coef": both.params, "lo": both.conf_int()[0], "hi": both.conf_int()[1], "p": both.pvalues}).round(4).to_string())
print(f"   share of the gap the load could carry: {both.params['load']*dl:+.2f} um, at most {both.conf_int()[1]['load']*dl:+.2f} um of {gap:.2f}")

print("\n   Same load, both steels (overlap of the two groups)")
lo_, hi_ = can.load.quantile(0.0), stock.load.quantile(1.0)
print(f"   overlap of load: {lo_:.1f} to {hi_:.1f} %")
a, b = can[can.load.between(lo_, hi_)], stock[stock.load.between(lo_, hi_)]
t = stats.ttest_ind(a.seat_um, b.seat_um, equal_var=False).confidence_interval()
print(f"   Canada n={len(a)} mean load {a.load.mean():.2f} seat {a.seat_um.mean():.2f} | stock n={len(b)} mean load {b.load.mean():.2f} seat {b.seat_um.mean():.2f} | gap {a.seat_um.mean()-b.seat_um.mean():.2f} [{t.low:.2f}, {t.high:.2f}]")
# narrower window so that the mean load is equal
for w in [(42.5, 44.5), (43.0, 44.0), (43.0, 45.0)]:
    a, b = can[can.load.between(*w)], stock[stock.load.between(*w)]
    t = stats.ttest_ind(a.seat_um, b.seat_um, equal_var=False).confidence_interval()
    print(f"   load {w[0]}-{w[1]} %: Canada n={len(a)} load {a.load.mean():.2f} seat {a.seat_um.mean():.2f} | stock n={len(b)} load {b.load.mean():.2f} seat {b.seat_um.mean():.2f} | gap {a.seat_um.mean()-b.seat_um.mean():.2f} [{t.low:.2f}, {t.high:.2f}]")

print("\n=== C. Warm parts: 25 mm of steel grows 25 mm x 11.5e-6 per K")
k = 25 * 11.5e-6 * UM
print(f"   {k:.3f} um per K, so {gap:.2f} um would need {gap/k:.0f} K. Minutes from lathe to gauge: Canada {can.wait_min.mean():.0f}, stock {stock.wait_min.mean():.0f} (both {int(df.wait_min.min())} to {int(df.wait_min.max())})")

print("\n=== D. Was anything adjusted after 26 Nov 14:20 (request not to adjust)?")
cut = pd.Timestamp("2026-11-26 14:20")
for name, g in [("stock from 23 Nov", stock[stock.made >= "2026-11-23"]), ("Canada", can)]:
    x, y = g[g.made < cut].seat_um, g[g.made >= cut].seat_um
    t = stats.ttest_ind(y, x, equal_var=False).confidence_interval()
    print(f"   {name}: before {x.mean():.2f} (n={len(x)})  after {y.mean():.2f} (n={len(y)})  change {y.mean()-x.mean():+.2f} [{t.low:+.2f}, {t.high:+.2f}]")

print("\n=== E. Insert change 24 Nov (chat 13:50: changed, does not help)")
d24 = can[can.made.dt.date == pd.Timestamp("2026-11-24").date()]
print(d24.groupby("insert").agg(n=("sn", "size"), nok=("nok_file", "sum"), first=("made", "min"), last=("made", "max")).to_string())

print("\n=== F. Failure rate explained by the gauge alone")
sh = stock.copy()
bad = (((sh.left + OFF) > HI + 1e-9) | ((sh.right + OFF) > HI + 1e-9)).sum()
print(f"   stock axles that would be rejected if they were read 0.007 too big: {bad} of {len(sh)} = {100*bad/len(sh):.1f} %")
print(f"   Canada axles rejected: {int(can.nok_file.sum())} of {len(can)} = {100*can.nok_file.mean():.1f} %")
n1, k1, n2, k2 = len(sh), int(bad), len(can), int(can.nok_file.sum())
print("   difference, Fisher p =", round(stats.fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])[1], 2))

print("\n=== G. Canada axles with the gauge error taken off (calculated, NOT measured)")
c = can.copy()
c["left_c"], c["right_c"] = (c.left - OFF).round(4), (c.right - OFF).round(4)
c["ok_c"] = c.left_c.between(LO - 1e-9, HI + 1e-9) & c.right_c.between(LO - 1e-9, HI + 1e-9)
print(f"   as read     : accepted {int((~c.nok_file).sum())}, blocked {int(c.nok_file.sum())}, seats {c[['left','right']].min().min():.3f} to {c[['left','right']].max().max():.3f}")
print(f"   taken off   : inside limits {int(c.ok_c.sum())} of {len(c)}, seats {c[['left_c','right_c']].min().min():.3f} to {c[['left_c','right_c']].max().max():.3f}")
print(f"   blocked     : inside {int(c[c.nok_file].ok_c.sum())} of {int(c.nok_file.sum())}")
acc = c[~c.nok_file]
print(f"   accepted 22 : inside {int(acc.ok_c.sum())} of {len(acc)}, seats {acc[['left_c','right_c']].min().min():.3f} to {acc[['left_c','right_c']].max().max():.3f}")
c["margin_um"] = np.minimum(np.minimum(c.left_c, c.right_c) - LO, HI - np.maximum(c.left_c, c.right_c)) * UM
print("   distance to the nearer limit (um):", c.margin_um.round(0).astype(int).value_counts().sort_index().to_dict())
near = c[c.margin_um < 1.5]
print(f"   axles only 1 um from a limit: {len(near)}")
print(near[["sn", "order", "left", "right", "left_c", "right_c", "result"]].to_string())
print("   length, all 112:", c.length.min(), "to", c.length.max())
s_min, s_max = stock[["left", "right"]].min().min(), stock[["left", "right"]].max().max()
print(f"   for comparison stock axles as read: {s_min:.3f} to {s_max:.3f}")
ks = stats.ks_2samp(np.r_[c.left_c, c.right_c], np.r_[stock.left, stock.right])
print(f"   corrected Canada seats against stock seats: means {1000*(np.r_[c.left_c, c.right_c].mean()-25):.2f} / {1000*(np.r_[stock.left, stock.right].mean()-25):.2f} um, KS p={ks.pvalue:.2f}")

print("\n=== H. What an adjustment of the lathe by -0.01 mm would have done to the Canada axles")
for adj in (0.005, 0.007, 0.010):
    small = ((c.left_c - adj) < LO - 1e-9) | ((c.right_c - adj) < LO - 1e-9)
    shown_ok = ((c.left - adj).between(LO - 1e-9, HI + 1e-9)) & ((c.right - adj).between(LO - 1e-9, HI + 1e-9))
    print(f"   -{adj:.3f} mm: really too small {int(small.sum())} of {len(c)}; Messplatz 2 would have called {int(shown_ok.sum())} good")

print("\n=== I. Chart numbers (individuals, mean seat of each axle, um above 25 mm)")
base = stock[stock.made < "2026-11-23"].seat_um.values
mr = np.abs(np.diff(base)).mean()
CL, UCL, LCL = base.mean(), base.mean() + 2.66 * mr, base.mean() - 2.66 * mr
print(f"   basis: individuals chart, {len(base)} stock axles 16 to 20 Nov; moving range mean {mr:.3f}")
print(f"   centre {CL:.2f}  UCL {UCL:.2f}  LCL {LCL:.2f}   in mm: {25+CL/UM:.4f} / {25+UCL/UM:.4f} / {25+LCL/UM:.4f}")


def rules(x, cl, ucl, lcl):
    x = np.asarray(x)
    out = int(((x > ucl) | (x < lcl)).sum())
    side = np.sign(x - cl)
    run = best = 1
    for i in range(1, len(side)):
        run = run + 1 if side[i] == side[i - 1] and side[i] != 0 else 1
        best = max(best, run)
    t = bt = 1
    dprev = 0
    for i in range(1, len(x)):
        d = np.sign(x[i] - x[i - 1])
        t = t + 1 if d == dprev and d != 0 else (2 if d != 0 else 1)
        dprev = d
        bt = max(bt, t)
    return out, best, bt


sets = {
    "stock 16-20 Nov": stock[stock.made < "2026-11-23"].seat_um,
    "stock from 23 Nov": stock[stock.made >= "2026-11-23"].seat_um,
    "Canada as read": can.seat_um,
    "Canada minus 7.0": can.seat_um - OFF * UM,
}
for n, x in sets.items():
    o, r, tr = rules(x, CL, UCL, LCL)
    print(f"   {n:18s} n={len(x):3d} mean {x.mean():6.2f}  outside control limits {o:3d}  longest run on one side {r:3d} (rule: 9)  longest trend {tr} (rule: 6)")
sd = np.r_[stock.left, stock.right].std(ddof=1)
m = np.r_[stock.left, stock.right].mean()
print(f"   stock seats: mean {m:.4f} sd {sd*UM:.2f} um, Cp {(HI-LO)/(6*sd):.2f}  Cpk {min(HI-m, m-LO)/(3*sd):.2f}")
c.to_pickle("canada.pkl")
