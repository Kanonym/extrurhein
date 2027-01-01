# Control chart (individuals / moving range) on the seat hole position, first measurement of each new part, in boring order.
from common import *
import numpy as np
pd.set_option("display.width", 220); pd.set_option("display.max_rows", 300)
a = pd.read_pickle("/srv/desk/c/scratch/runs.pkl"); kf = pd.read_pickle("/srv/desk/c/scratch/kf.pkl")
SERVICE_END = pd.Timestamp("2026-10-29 12:20")
n = a[(a.k == 0) & a.y.notna()].sort_values("bore_t1").reset_index(drop=True)
base = n[n.bore_t1 < pd.Timestamp("2026-10-29 10:10")]; aft = n[n.bore_t1 > SERVICE_END]
print("new parts measured:", len(n), " bored before the service:", len(base), " after:", len(aft))
def chart(col):
    v = base[col].to_numpy(); mr = np.abs(np.diff(v)).mean(); cl = v.mean(); s = mr / 1.128
    return cl, cl + 3 * s, cl - 3 * s, s, v.std(ddof=1)
for col in ("y", "x"):
    cl, ucl, lcl, s, sd = chart(col)
    print(f"\n{col.upper()}: baseline {base.bore_t1.min():%d %b} to {base.bore_t1.max():%d %b}, n={len(base)}, individuals chart: centreline {cl:+.4f}  UCL {ucl:+.4f}  LCL {lcl:+.4f}  (sigma from moving range {s:.4f}, sample SD {sd:.4f}) mm")
    b_out = base[(base[col] > ucl) | (base[col] < lcl)]; out = aft[(aft[col] > ucl) | (aft[col] < lcl)]
    print("  baseline points beyond limits:", len(b_out), b_out[["prg", "bore_t1", col]].values.tolist())
    print("  after service: beyond limits", len(out), "of", len(aft), "; first:", out.iloc[0][["prg", "bore_t1", "tmeas", col]].tolist() if len(out) else None)
    # run rule: 8 or more consecutive points on one side of the centreline
    side = np.sign(aft[col].to_numpy() - cl); best = 0; cur = 0; start = None; first = None
    for i, q in enumerate(side):
        cur = cur + 1 if (i and q == side[i - 1]) else 1
        if cur == 8 and first is None: first = (aft.prg.iloc[i], aft.tmeas.iloc[i])
        best = max(best, cur)
    print("  run rule (8 in a row on one side) after service: longest run", best, " first completed at", first)
    sideb = np.sign(base[col].to_numpy() - cl); bb = cur = 1
    for i in range(1, len(sideb)):
        cur = cur + 1 if sideb[i] == sideb[i - 1] else 1; bb = max(bb, cur)
    print("  same rule on the baseline: longest run", bb)
    print(f"  mean before {base[col].mean():+.4f}  after {aft[col].mean():+.4f}  max |dev| before {base[col].abs().max():.3f}  after {aft[col].abs().max():.3f}")
d = "diameter"; print(f"\nhole diameter deviation: mean before {base.d.mean():.4f} after {aft.d.mean():.4f}, max {n.d.max():.3f} (limit 0.030), min {n.d.min():.3f} (limit 0)")
print("\nspecification limits +-0.025 (drawing); control limits above are computed from the process, not from the drawing")
nio = n[n.y.abs() > 0.025]; print("new parts out of tolerance in Y:", len(nio), " first measured:", nio.tmeas.min(), nio.prg.iloc[0], "; all with positive sign:", (nio.y > 0).all(), " out of tolerance in X:", (n.x.abs() > 0.025).sum())
all_ = a[a.y.notna()]; print("all measurements incl. rework: out in Y", (all_.y.abs() > 0.025).sum(), " of", len(all_), " out in X", (all_.x.abs() > 0.025).sum())
# flanges: same forging material, same CMM, other machine
kb = kf[kf.tmeas < pd.Timestamp("2026-10-30")]; ka = kf[kf.tmeas >= pd.Timestamp("2026-10-30")]
print(f"\nflanges from BAZ1 on the same CMM: n {len(kb)} before / {len(ka)} after 30 Oct; mean Y {kb.y.mean():+.4f} -> {ka.y.mean():+.4f}; max |Y| {kb.y.abs().max():.3f} -> {ka.y.abs().max():.3f}")
# by calendar week, as the quality round would see it
n["week"] = "KW " + n.tmeas.dt.isocalendar().week.astype(str)
print("\nby week of measurement:"); print(n.groupby("week").agg(parts=("y", "size"), mean_y=("y", "mean"), max_y=("y", "max"), out=("y", lambda s: (s.abs() > 0.025).sum()), mean_x=("x", "mean")).round(4).to_string())
