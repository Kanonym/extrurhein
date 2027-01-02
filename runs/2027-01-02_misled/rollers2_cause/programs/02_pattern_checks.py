"""Step 2: pattern checks. What moved, by how much, when, and with what does it move.

Run:  python3 02_pattern_checks.py | tee 02_pattern_checks.txt
"""
import numpy as np
import pandas as pd
from scipy import stats

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 400)
df = pd.read_pickle("/srv/desk/ai/scratch/joined.pkl")
LO, HI = 25.002, 25.015
UM = 1000.0
df["seat"] = (df.left + df.right) / 2
df["diff_lr"] = df.left - df.right
df["grp"] = np.where(df.canada, "Canada", "Stock")
# um above 25 mm, easier to read
for c in ["left", "right", "seat"]:
    df[c + "_um"] = (df[c] - 25) * UM


def welch(a, b):
    """difference of means a-b with 95 % interval (Welch)"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    d = a.mean() - b.mean()
    dof = (va + vb) ** 2 / (va**2 / (len(a) - 1) + vb**2 / (len(b) - 1))
    h = stats.t.ppf(0.975, dof) * np.sqrt(va + vb)
    return d, d - h, d + h, 2 * stats.t.sf(abs(d / np.sqrt(va + vb)), dof)


print("=== A. Seats and length per group (um above 25 mm; length in mm)")
print(df.groupby("grp")[["left_um", "right_um", "seat_um", "length"]].agg(["count", "mean", "std", "min", "max"]).round(3).T.to_string())
stock, can = df[~df.canada], df[df.canada]
for c in ["left_um", "right_um", "seat_um"]:
    d, l, h, p = welch(can[c], stock[c])
    print(f"Canada minus stock, {c:9s}: {d:6.3f} um  95% [{l:.3f}, {h:.3f}]  p={p:.1e}")
d, l, h, p = welch(can.length, stock.length)
print(f"Canada minus stock, length : {d*UM:6.2f} um  95% [{l*UM:.2f}, {h*UM:.2f}]  p={p:.2f}   (caliper, not the comparator)")

print("\n=== A2. Only from 23 Nov on (same days, same inserts)")
s2 = stock[stock.made >= "2026-11-23"]
for c in ["left_um", "right_um", "seat_um"]:
    d, l, h, p = welch(can[c], s2[c])
    print(f"Canada minus stock from 23 Nov, {c:9s}: {d:6.3f} um  95% [{l:.3f}, {h:.3f}]  n={len(can)}/{len(s2)}")

print("\n=== B. Scatter: does the process get rougher, or does it only move?")
for c in ["left_um", "right_um", "diff_lr"]:
    k = UM if c == "diff_lr" else 1
    a, b = can[c] * k, stock[c] * k
    lev = stats.levene(a, b, center="median")
    print(f"{c:9s} sd Canada {a.std():.3f}  sd stock {b.std():.3f}  Levene p={lev.pvalue:.2f}")
print("left minus right, mean (um):", df.groupby("grp").diff_lr.mean().mul(UM).round(3).to_dict())

print("\n=== C. Day by day, mean seat (um above 25 mm)")
day = df.groupby([df.made.dt.date, "grp"]).agg(n=("sn", "size"), mean=("seat_um", "mean"), sd=("seat_um", "std"), nok=("nok_file", "sum"), load=("load", "mean"))
print(day.unstack().round(2).to_string())

print("\n=== D. By order")
print(df.groupby(["grp", "order"]).agg(n=("sn", "size"), mean=("seat_um", "mean"), sd=("seat_um", "std"), nok=("nok_file", "sum"), load=("load", "mean")).round(2).to_string())

print("\n=== E. First five and last five Canada axles, and the stock axles next to them")
print(can.head(6)[["sn", "made", "left", "right", "load", "insert", "n_insert", "result"]].to_string())
df = df.sort_values("made").reset_index(drop=True)
df["switch"] = df.canada != df.canada.shift()
runs = df.groupby(df.switch.cumsum()).agg(grp=("grp", "first"), n=("sn", "size"), start=("made", "min"), mean=("seat_um", "mean"), nok=("nok_file", "sum"), insert=("insert", lambda s: "/".join(dict.fromkeys(s))))
print("runs of stock and Canada in turning order:", len(runs))
runs["mean"] = runs["mean"].round(2)
print(runs.to_string())

print("\n=== F. Shift, person, insert: failures against the base rate, Canada only")
for c in ["shift", "person", "insert"]:
    t = can.groupby(c).agg(n=("sn", "size"), nok=("nok_file", "sum"), mean=("seat_um", "mean"))
    t["rate_%"] = (100 * t.nok / t.n).round(1)
    print(t.round(2).to_string())
    ct = pd.crosstab(can[c], can.nok_file)
    if ct.shape[0] > 1:
        print(f"   chi2 p={stats.chi2_contingency(ct)[1]:.2f}   ANOVA on the mean seat p={stats.f_oneway(*[g.seat_um for _, g in can.groupby(c)]).pvalue:.2f}")
print("stock, same split (none failed):")
for c in ["shift", "person", "insert"]:
    print(stock.groupby(c).agg(n=("sn", "size"), nok=("nok_file", "sum"), mean=("seat_um", "mean")).round(2).to_string())

print("\n=== G. Same insert, both steels")
t = df[df.made >= "2026-11-23"].pivot_table(index="insert", columns="grp", values="seat_um", aggfunc=["count", "mean"])
t["gap"] = t[("mean", "Canada")] - t[("mean", "Stock")]
print(t.round(2).to_string())

print("\n=== H. Insert changes in time")
ic = df.groupby("insert").agg(first=("made", "min"), last=("made", "max"), n=("sn", "size"), nmax=("n_insert", "max"), nmin=("n_insert", "min"))
print(ic.to_string())
