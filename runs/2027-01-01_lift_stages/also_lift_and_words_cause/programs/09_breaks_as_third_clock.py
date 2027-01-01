# The workers' breaks do not depend on the lift clock or on the order computer.
# Find the daily break window per station on old-PC days, then see where it lies on the new PC's clock.
import sys; sys.path.insert(0, "/srv/desk/i/scratch")
from liftlog import *
ev = events()
auf = set(ev[ev.ev == "LHM_AUF"].t + timedelta(seconds=1))
w = ev[ev.ev.isin(["PLATZ_BELEGT", "PLATZ_FREI"])].copy()
w = w[~((w.ev == "PLATZ_FREI") & (w.t.isin(auf)))]              # keep only what a worker did by hand
w["sec"] = w.t.dt.hour*3600 + w.t.dt.minute*60 + w.t.dt.second
w["new"] = w.t > SWAP_NEW
hm = lambda s: "%02d:%02d:%02d" % (s//3600, s%3600//60, s%60)
old = w[~w.new]; days = old.t.dt.date.nunique()
wins = {}
for st in ("ST01", "ST02", "ST03"):
    s = sorted(old[old["info"] == st].sec)
    g = [(a, b, b-a) for a, b in zip(s, s[1:]) if b-a >= 900 and 7*3600 < a < 21*3600]
    print(st, "no worker event on ANY of the old-PC days (%d days; Mon 23.11. only to 15:49):" % days, [(hm(a), hm(b), "%.0f min" % (d/60)) for a, b, d in g])
    wins[st] = g
print("\nplausible break windows: ST01 11:00-11:30 and 18:00-18:30, ST02 11:30-12:00 and 18:30-19:00, ST03 12:00-12:30 and 19:00-19:30")
plan = {"ST01": [(11*3600, 11*3600+1800), (18*3600, 18*3600+1800)], "ST02": [(11*3600+1800, 12*3600), (18*3600+1800, 19*3600)], "ST03": [(12*3600, 12*3600+1800), (19*3600, 19*3600+1800)]}
print("\nworker events inside these windows, old PC:")
for st, l in plan.items():
    for a, b in l:
        x = old[(old["info"] == st) & (old.sec >= a) & (old.sec < b)]; print(" ", st, hm(a), hm(b), len(x), [str(t) for t in x.t][:6])
print("\nnew PC, same windows: events if its clock is taken as right, and if 250 s are added")
for st, l in plan.items():
    for a, b in l:
        n = w[w.new & (w["info"] == st)]
        x0 = n[(n.sec >= a) & (n.sec < b)]; x1 = n[(n.sec+250 >= a) & (n.sec+250 < b)]
        print(" ", st, hm(a), hm(b), "| as logged:", [str(t) for t in x0.t], "| plus 250 s:", [str(t) for t in x1.t])
print("\nnew PC, last worker event before and first after each window (lift clock, and plus 250 s)")
for st, l in plan.items():
    for a, b in l:
        for d, n in w[w.new & (w["info"] == st)].groupby(w.t.dt.date):
            s = sorted(n.sec); mid = (a+b)/2 - 250
            p = [x for x in s if x < mid]; q = [x for x in s if x >= mid]
            if p and q: print(" ", d, st, "window", hm(a), hm(b), "| last before", hm(p[-1]), "->", hm(p[-1]+250), "| first after", hm(q[0]), "->", hm(q[0]+250))
print("\nold PC: first worker event after each window end, seconds after the half hour")
for st, l in plan.items():
    for a, b in l:
        r = []
        for d, n in old[old["info"] == st].groupby(old.t.dt.date):
            s = [x for x in sorted(n.sec) if x >= b - 300]
            if s: r.append(s[0]-b)
        print(" ", st, hm(b), sorted(r))
