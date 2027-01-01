"""Step 8: three last checks.
 1 Home run: in the 44 runs that started a few seconds after the rule said, was the lift really on its way home?
   Then the delay after GRUNDSTELLUNG must depend only on where the lift came from.
 2 Safety: was the lift out of automatic mode at any time on 24.11.? Runs while people worked on it.
 3 Prediction for an order that is not finished in the files: TA-49637."""
from load import *
OFFSET = timedelta(seconds=250)
log = lift_log(); L = lift_orders(log); F = fls_orders()
def real(t): return t if t <= SWAP_OFF else t + OFFSET

home = [r["t"] for r in log if r["ev"] == "GRUNDSTELLUNG"]
runs = sorted((d for d in L.values() if "fahrt" in d), key=lambda d: d["fahrt"])
by = {}; direct = []
for p, d in zip(runs, runs[1:]):
    h = [t for t in home if p.get("fertig") and p["fertig"] < t <= d["fahrt"]]
    if not h: continue
    due = d["start"]; gap = secs(d["fahrt"] - h[0])
    if h[0] < due <= h[0] + timedelta(seconds=20) or due <= h[0]:
        (by.setdefault(p["z"], []) if d["fahrt"] > due else direct).append(gap) if d["fahrt"] <= h[0] + timedelta(seconds=20) else None
print("1) start after GRUNDSTELLUNG in seconds, by the place the lift came from (only runs that had to wait for the home run)")
for z in sorted(by): print("   from %-5s %s" % (z, sorted(by[z])))
print("   due within 20 s after GRUNDSTELLUNG and started on time: %d, smallest gap %s s" % (len(direct), min(direct) if direct else "-"))

print("\n2) operating mode on 24.11. (lift clock), every line that is not an order step:")
for r in log:
    if r["t"].date() == ts("24.11.2026 00:00:00").date() and r["ev"] in ("BETRIEBSART", "PROGRAMMSTART", "PROGRAMMENDE", "STOERUNG", "QUITTIERT", "FAHRT_HAND"):
        print("   %s %s %s" % (r["t"].strftime("%H:%M:%S"), r["ev"], r["info"]))
for lo, hi in (("08:00", "09:00"), ("08:30", "08:45")):
    n = [d for d in runs if ts("24.11.2026 %s:00" % lo) <= real(d["fahrt"]) < ts("24.11.2026 %s:00" % hi)]
    print("   runs between %s and %s order system time: %d  (%s)" % (lo, hi, len(n), ", ".join(real(d["fahrt"]).strftime("%H:%M:%S") for d in n)))
iv = sorted((real(d["fahrt"]), real(d["fertig"])) for d in runs if "fertig" in d and real(d["fahrt"]).date() == ts("24.11.2026 00:00:00").date())
gaps = [(b[0] - a[1], a[1], b[0]) for a, b in zip(iv, iv[1:])]
print("   longest time without a run on 24.11.:", "; ".join("%s (%s to %s)" % (mmss(secs(g)), a.strftime("%H:%M:%S"), b.strftime("%H:%M:%S")) for g, a, b in sorted(gaps, reverse=True)[:4]))

print("\n3) shelf to laser, 'Fertig gemeldet' minus 'Start ab'")
for name, sel in (("before the swap, without the fault of 18.11.", lambda o: o["done"] <= SWAP_OFF and not o["msg"]), ("since the swap", lambda o: o["done"] > SWAP_OFF)):
    v = [secs(o["done"] - o["start"]) for o in F.values() if o["done"] and o["von"] == "PUFFER" and o["nach"] == "LASER1" and sel(o)]
    s = describe(v); print("   %-45s n=%3d  %s to %s, median %s" % (name, s["n"], mmss(s["min"]), mmss(s["max"]), mmss(s["median"])))
o = F["49637"]
v1 = sorted(secs(x["done"] - x["start"]) for x in F.values() if x["done"] and x["von"] == "PUFFER" and x["nach"] == "LASER1" and x["done"] > SWAP_OFF)
v0 = sorted(secs(x["done"] - x["start"]) for x in F.values() if x["done"] and x["von"] == "PUFFER" and x["nach"] == "LASER1" and x["done"] <= SWAP_OFF and not x["msg"])
print("   TA-49637 planned %s. As last week: done about %s. With the clock error: done about %s (range %s to %s)" % (
    o["start"].strftime("%H:%M:%S"), (o["start"] + timedelta(seconds=median(v0))).strftime("%H:%M:%S"), (o["start"] + timedelta(seconds=median(v1))).strftime("%H:%M:%S"),
    (o["start"] + timedelta(seconds=v1[0])).strftime("%H:%M:%S"), (o["start"] + timedelta(seconds=v1[-1])).strftime("%H:%M:%S")))
