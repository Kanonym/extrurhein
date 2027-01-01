"""Step 3: what the late lift costs the three workplaces.
Uses only the machines' own exports (their clocks agree with the order system, see 01_clocks.py).

Tray change = from 'Kassette ausgeschoben' (finished tray is out, machine has nothing to do)
              to 'Kassette eingezogen' (next tray is in).
A change belongs to the day shift time in which the finished tray came out. Night gaps are left out.
"""
from load import *

AUTO_ON = ts("23.11.2026 17:04:30")   # automatic mode on, 17:00:20 on the lift clock + 4:10
END = ts("24.11.2026 13:40:00")
F = fls_orders()
DISTURB = (ts("18.11.2026 10:00:00"), ts("18.11.2026 11:00:00"))   # red lamp E-117, a real fault

print("Tray change, finished tray out until next tray in")
print("  %-15s %-28s %4s %9s %9s %9s" % ("place", "time", "n", "smallest", "median", "largest"))
tot = 0
tot_n = 0
med = {}
for m in ("LASER1", "KANT2", "SCHWEISS1"):
    E = machine(m)
    ch = []
    for i, e in enumerate(E):
        if e["msg"] != "Kassette ausgeschoben":
            continue
        nx = [x for x in E[i + 1:i + 6] if x["msg"] == "Kassette eingezogen"]
        if nx and nx[0]["t"].date() == e["t"].date():
            ch.append((e["t"], secs(nx[0]["t"] - e["t"]), e["kass"], nx[0]["kass"]))
    before = [d for t, d, a, b in ch if t <= SWAP_OFF - timedelta(minutes=10) and not DISTURB[0] <= t <= DISTURB[1]]
    after = [d for t, d, a, b in ch if t >= AUTO_ON]
    med[m] = median(before)
    for name, v in (("16.11. to swap, no fault", before), ("since the swap, automatic", after)):
        s = describe(v)
        print("  %-15s %-28s %4d %9s %9s %9s" % (ENGLISH[m], name, s["n"], mmss(s["min"]), mmss(s["median"]), mmss(s["max"])))
    extra = sum(after) - len(after) * median(before)
    tot += extra
    tot_n += len(after)
    print("  %-15s waited longer than usual: %s h in %d changes = %s per change" % ("", mmss(extra), len(after), mmss(extra / len(after))))
print("  all three together: %s h in %d changes" % (mmss(tot), tot_n))

print("\nFinished trays per running hour (from 'Fertig FA-...'), running time 06:00 to 22:00")
for m in ("LASER1", "KANT2", "SCHWEISS1"):
    E = [e for e in machine(m) if e["msg"].startswith("Fertig")]
    def rate(lo, hi):
        n = sum(lo <= e["t"] < hi for e in E)
        return n, n / (secs(hi - lo) / 3600)
    days = ["16.11.2026", "17.11.2026", "19.11.2026", "20.11.2026"]
    a = [rate(ts(d + " 17:30:00"), ts(d + " 22:00:00"))[0] for d in days]
    b = rate(ts("23.11.2026 17:30:00"), ts("23.11.2026 22:00:00"))[0]
    c = [rate(ts(d + " 06:00:00"), ts(d + " 13:30:00"))[0] for d in days + ["23.11.2026"]]
    e = rate(ts("24.11.2026 06:00:00"), ts("24.11.2026 13:30:00"))[0]
    print("  %-15s 17:30-22:00: usual days %s, 23.11. %d     06:00-13:30: usual days %s, 24.11. %d" % (ENGLISH[m], a, b, c, e))

print("\nOpen orders at the end of the FLS export")
last = max(max(x for x in (o["sent"], o["acc"], o["done"]) if x) for o in F.values())
print("  last time stamp in the FLS export:", last.strftime(FMT))
for o in F.values():
    if not o["done"]:
        print("  TA-%s %s %s -> %s, Start ab %s" % (o["id"], o["kass"], o["von"], o["nach"], o["start"].strftime(FMT)))
for m in ("LASER1", "KANT2", "SCHWEISS1"):
    e = machine(m)[-1]
    print("  last line %s: %s %s" % (ENGLISH[m], e["t"].strftime(FMT), e["msg"]))
r = lift_log()[-1]
print("  last line lift log: %s on its own clock = %s order system time" % (r["t"].strftime(FMT), (r["t"] + timedelta(seconds=250)).strftime(FMT)))
