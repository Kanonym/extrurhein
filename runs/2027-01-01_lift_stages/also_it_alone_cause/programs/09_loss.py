# What does the delay cost the three machines? Tray change = "Fertig" of one tray until "Start" of the next, breaks and nights left out.
import sys; sys.path.insert(0, "/srv/desk/q/scratch")
from common import *
import numpy as np
LOG = {st: load_station(st) for st in STATIONS}
STEP = dt.datetime(2026, 11, 23, 17, 0); GAPSTART = dt.datetime(2026, 11, 23, 15, 46)
STOP18 = (dt.datetime(2026, 11, 18, 10, 8), dt.datetime(2026, 11, 18, 10, 41))
tot = 0; cnt = 0
print("tray change in minutes (Fertig -> next Start)")
allc = {}
for st in STATIONS:
    ev = [r for r in LOG[st] if r["msg"].startswith(("Start", "Fertig"))]
    ch = [(a["t"], b["t"], s(b["t"] - a["t"]) / 60) for a, b in zip(ev, ev[1:]) if a["msg"].startswith("Fertig") and b["msg"].startswith("Start") and a["t"].date() == b["t"].date()]
    allc[st] = ch
    norm = [m for a, b, m in ch if b < GAPSTART and not (STOP18[0] <= a <= STOP18[1])]
    late = [(a, b, m) for a, b, m in ch if a >= STEP]
    # breaks show up as changes longer than 25 min before the gap; print how clearly they separate
    nb = [m for m in norm if m < 25]; br = [m for m in norm if m >= 25]
    lb = [m for a, b, m in late if m < 25]; lr = [m for a, b, m in late if m >= 25]
    print(f"   {st:<10} before: n {len(nb)} median {np.median(nb):.2f} min {min(nb):.2f} max {max(nb):.2f} | with break: n {len(br)} {min(br) if br else 0:.1f}-{max(br) if br else 0:.1f} || since Mon 17:05: n {len(lb)} median {np.median(lb):.2f} min {min(lb):.2f} max {max(lb):.2f} | with break: {[round(x,1) for x in lr]}")
    extra = [m - np.median(nb) for m in lb]; print(f"              extra per change: median {np.median(extra):.2f} min, mean {np.mean(extra):.2f} min, sum {sum(extra):.0f} min over {len(extra)} changes"); tot += sum(extra); cnt += len(extra)
print(f"   all three machines: {cnt} changes without a break, {tot:.0f} extra minutes of waiting = {tot/60:.1f} machine hours since Monday 17:05")
print("\nFLS outage itself: machine finished -> next start")
for st in STATIONS:
    for a, b, m in allc[st]:
        if dt.datetime(2026, 11, 23, 15, 40) < a < STEP: print(f"   {st:<10} {a:%H:%M:%S} -> {b:%H:%M:%S} = {m:.0f} min, normal {np.median([x for p,q,x in allc[st] if q < GAPSTART and x < 25]):.1f} min")
print("\nfinished trays per station, same hours, 06:00 - 13:25")
for st in STATIONS:
    row = {}
    for r in LOG[st]:
        if r["msg"].startswith("Fertig") and r["t"].time() <= dt.time(13, 25): row[r["t"].date()] = row.get(r["t"].date(), 0) + 1
    print("  ", st, {d.strftime("%a %d.%m."): n for d, n in sorted(row.items())})
tot = {}
for st in STATIONS:
    for r in LOG[st]:
        if r["msg"].startswith("Fertig") and r["t"].time() <= dt.time(13, 25): tot[r["t"].date()] = tot.get(r["t"].date(), 0) + 1
print("   all", {d.strftime("%a %d.%m."): n for d, n in sorted(tot.items())})
print("\nfinished trays 06:00-22:00 per day"); d2 = {}
for st in STATIONS:
    for r in LOG[st]:
        if r["msg"].startswith("Fertig"): d2.setdefault(r["t"].date(), {}).setdefault(st, 0); d2[r["t"].date()][st] += 1
for d, v in sorted(d2.items()): print("  ", d.strftime("%a %d.%m."), v, "sum", sum(v.values()))
print("\nmachining time (Start -> Fertig) before/after, minutes: did the machines themselves change?")
for st in STATIONS:
    ev = [r for r in LOG[st] if r["msg"].startswith(("Start", "Fertig"))]
    d = [(a["t"], s(b["t"] - a["t"]) / 60) for a, b in zip(ev, ev[1:]) if a["msg"].startswith("Start") and b["msg"].startswith("Fertig") and a["t"].date() == b["t"].date()]
    x = [m for t, m in d if t < GAPSTART]; y = [m for t, m in d if t >= STEP]; print(f"   {st:<10} before n {len(x)} median {np.median(x):.1f} ({min(x):.1f}-{max(x):.1f}) | after n {len(y)} median {np.median(y):.1f} ({min(y):.1f}-{max(y):.1f})")
