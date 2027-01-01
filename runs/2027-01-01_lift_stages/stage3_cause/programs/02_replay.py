"""Step 2: does the clock error explain EVERY standstill, or is something left over?

The manual gives the lift's start rule (3.2 and 3.3): an order runs when the lift's system time has
reached the start time, the source is occupied, the target is free; if several are due, the earliest
start time goes first. This script rebuilds that rule and predicts the start second of every run
from the log alone. Then it compares the prediction with the real start.

  Model 1: the rule with the lift's own clock        -> should fit, before and after the swap
  Model 2: the rule with the order system's clock    -> should fit before the swap only;
           what is left after the swap is the standstill people see
"""
from load import *

OFFSET = timedelta(seconds=250)     # from 01_clocks.py, measured at the handover places (C, D): -250 s
log = lift_log()
L = lift_orders(log)
F = fls_orders()


def true_time(t):
    """Lift log time -> order system time."""
    return t if t <= SWAP_OFF else t + OFFSET


# ---- state of the three handover places, on the lift clock
occupied = {s: [] for s in PLACE}      # (time, tray) tray lies ready for the lift
freed = {s: [] for s in PLACE}         # times the place became free
for r in log:
    if r["ev"] == "PLATZ_BELEGT":
        occupied[r["info"]].append((r["t"], r["lhm"]))
    elif r["ev"] == "PLATZ_FREI":
        freed[r["info"]].append(r["t"])

runs = sorted((d for d in L.values() if "fahrt" in d), key=lambda d: d["fahrt"])
prev_end = None
rows = []
pauses = [(r["t"], r) for r in log if r["ev"] in ("PROGRAMMSTART", "PROGRAMMENDE", "BETRIEBSART", "STOERUNG", "QUITTIERT")]
auto_on = [r["t"] for r in log if r["ev"] == "BETRIEBSART" and r["info"] == "Automatik"]
home = [r["t"] for r in log if r["ev"] == "GRUNDSTELLUNG"]   # written when the home run begins (30 s idle + 2 s)
HOME_MAX = 20   # s; an order that falls due during the home run starts when the lift has arrived
for d in runs:
    t0 = d["fahrt"]
    conds = {"order received": d["ein"], "start time on the lift clock": d["start"]}
    if d["q"] in PLACE:
        c = [t for t, lhm in occupied[d["q"]] if lhm == d["lhm"] and t <= t0]
        if c:
            conds["tray at the source"] = c[-1]
    if d["z"] in PLACE:
        c = [t for t in freed[d["z"]] if t <= t0]
        if c:
            conds["target free"] = c[-1]
    if prev_end:
        conds["lift free again"] = prev_end + timedelta(seconds=2)
    a = [t for t in auto_on if t <= t0]
    if a and a[-1] > d["start"] - timedelta(hours=2):
        conds["automatic mode on"] = a[-1]
    pred = max(conds.values())
    last = [k for k, v in conds.items() if v == pred][0]
    # same rule, but the start time is taken on the order system's clock
    h = [t for t in home if t <= t0]
    in_home = bool(h) and h[-1] < pred and 0 < secs(t0 - pred) <= HOME_MAX and secs(t0 - h[-1]) <= HOME_MAX
    c2 = dict(conds)
    c2["start time on the lift clock"] = d["start"] - (OFFSET if t0 > SWAP_OFF else timedelta(0))
    pred2 = max(c2.values())
    rows.append({"d": d, "t0": t0, "pred": pred, "last": last, "pred2": pred2,
                 "err1": secs(t0 - pred), "wait": secs(t0 - pred2), "new": t0 > SWAP_OFF, "home": in_home,
                 "home_s": secs(t0 - h[-1]) if in_home else None})
    prev_end = d.get("fertig")

for name, flag in (("old PC", False), ("new PC", True)):
    R = [r for r in rows if r["new"] is flag]
    e = [r["err1"] for r in R]
    w = [r["wait"] for r in R]
    print("\n%s: %d runs" % (name, len(R)))
    print("  Model 1 (rule with the lift's own clock): prediction right to the second in %d of %d; largest miss %ds"
          % (sum(x == 0 for x in e), len(e), max(e, key=abs)))
    ho = [r for r in R if r["home"]]
    print("  of the misses, explained by the home run that was under way (manual 3.4): %d%s; unexplained: %d"
          % (len(ho), " (start %d to %d s after the home run began)" % (min(r["home_s"] for r in ho), max(r["home_s"] for r in ho)) if ho else "",
             sum(r["err1"] != 0 and not r["home"] for r in R)))
    cnt = {}
    for r in R:
        cnt[r["last"]] = cnt.get(r["last"], 0) + 1
    print("  What the lift was waiting for last:", ", ".join("%s %d" % kv for kv in sorted(cnt.items(), key=lambda x: -x[1])))
    print("  Started in the very second its own clock reached the start time: %d" % sum(r["t0"] == r["d"]["start"] for r in R))
    print("  Started before the start time on its own clock: %d" % sum(r["t0"] < r["d"]["start"] for r in R))
    print("  Model 2 (rule with the order system's clock), standstill left over: none in %d, more than 0 in %d, 1 min or more in %d, sum %s, largest %s"
          % (sum(x == 0 for x in w), sum(x > 0 for x in w), sum(x >= 60 for x in w), mmss(sum(w)), mmss(max(w))))

print("\nRuns where model 1 misses and no home run explains it:")
k = 0
for r in rows:
    if r["err1"] != 0 and not r["home"]:
        k += 1
        if k <= 40:
            d = r["d"]
            print("  TA-%s %s->%s start %s, real start %s, predicted %s (%s), miss %ds" % (
                d["id"], d["q"], d["z"], d["start"].strftime("%d.%m. %H:%M:%S"), r["t0"].strftime("%H:%M:%S"), r["pred"].strftime("%H:%M:%S"), r["last"], r["err1"]))
print("  number:", k)

if __name__ == "__main__":
    print("\nStandstills after the swap (lift idle, tray at the source, target free, order due on the order system's clock),")
    print("home runs of a few seconds not counted:")
    S = [r for r in rows if r["new"] and r["wait"] > HOME_MAX]
    w = [r["wait"] for r in S]
    print("  number %d, sum %s h, median %s, longest %s min" % (len(w), mmss(sum(w)), mmss(median(w)), mmss(max(w))))
    for lo, hi, txt in ((0, 60, "under 1 min"), (60, 120, "1 to 2 min"), (120, 180, "2 to 3 min"), (180, 240, "3 to 4 min"), (240, 9999, "4 min and more")):
        print("    %-15s %d" % (txt, sum(lo <= x < hi for x in w)))
    print("  exactly 4:10 (250 s): %d" % sum(x == 250 for x in w))
    by = {}
    for r in S:
        k = true_time(r["t0"]).strftime("%d.%m.")
        by.setdefault(k, []).append(r["wait"])
    for k, v in sorted(by.items()):
        print("  %s  %d standstills, sum %s h" % (k, len(v), mmss(sum(v))))
    for m in ("ST01", "ST02", "ST03"):
        v = [r["wait"] for r in S if m in (r["d"]["q"], r["d"]["z"])]
        print("  runs to or from the %s: %d standstills, sum %s h" % (ENGLISH[PLACE[m]], len(v), mmss(sum(v))))
    old = [r for r in rows if not r["new"] and r["wait"] > HOME_MAX]
    print("  the same count for the whole time before the swap (16.11. to 23.11. 15:50): %d" % len(old))
    first = S[0]
    print("  first one: TA-%s, due %s, started %s (order system time)" % (first["d"]["id"], first["d"]["start"].strftime(FMT), true_time(first["t0"]).strftime(FMT)))
    late = [secs(true_time(r["t0"]) - r["d"]["start"]) for r in rows if r["new"]]
    print("\nStart against 'Start ab', order system time, all runs after the swap: n=%d, smallest %s, median %s, largest %s" % (len(late), mmss(min(late)), mmss(median(late)), mmss(max(late))))
    late0 = [secs(r["t0"] - r["d"]["start"]) for r in rows if not r["new"]]
    print("Same, all runs before the swap:                                        n=%d, smallest %s, median %s, largest %s" % (len(late0), mmss(min(late0)), mmss(median(late0)), mmss(max(late0))))
