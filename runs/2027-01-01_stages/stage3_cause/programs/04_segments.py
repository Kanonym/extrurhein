# Spindle-speed steps inside programs: which step is the last one, and is it the same in every program?
from common import *
pd.set_option("display.width", 240); pd.set_option("display.max_rows", 3000)
d = load_log()
d["blk"] = (d.PRG != d.PRG.shift()).cumsum()
# one machining step = consecutive running minutes within +-3 % spindle speed
step = []; cur = 0; prev = None
for prg, blk, st, rpm in zip(d.PRG, d.blk, d.ST, d.rpm):
    key = (blk, st)
    if prev is None or prev[0] != key or abs(rpm - prev[1]) > max(40, 0.03 * max(rpm, 1)):
        cur += 1; ref = rpm
    prev = (key, rpm if prev is None or prev[0] != key or abs(rpm - prev[1]) > max(40, 0.03 * max(rpm, 1)) else prev[1]); step.append(cur)
d["step"] = step
s = d.groupby(["blk", "step"]).agg(PRG=("PRG", "first"), ST=("ST", "first"), start=("tm", "min"), end=("tm", "max"), n=("tm", "size"), rpm=("rpm", "median"), load=("load", "median"), thead0=("thead", "first"), thead1=("thead", "last"), flow=("flow", "mean")).reset_index()
s.to_pickle("/srv/desk/c/scratch/segments.pkl")
import sys
for p in ["WK4470_OP20", "WK4569_OP20", "DH3433_OP20", "DH3435_OP20", "WK4623_OP20", "WK4623_NA", "WK4625_OP20", "WK4625_NA", "WK4628_OP20", "DH3365_OP20", "WK4638_OP20", "WK4638_NA"]:
    print("\n==", p); print(s[s.PRG == p].drop(columns=["blk", "step", "PRG"]).round(1).to_string(index=False))
