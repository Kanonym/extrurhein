# The logs show a difference between two clocks. Which one is off? Look for a third clock:
# (1) daily rhythm of the workers' hand actions (breaks, start and end of shift), (2) chat times.
import sys; sys.path.insert(0, "/srv/desk/i/scratch")
from liftlog import *
ev = events()
w = ev[ev.ev.isin(["PLATZ_BELEGT", "PLATZ_FREI"])].copy()
# PLATZ_FREI one second after LHM_AUF is the lift itself, not a worker
auf = set(ev[ev.ev == "LHM_AUF"].t + timedelta(seconds=1))
w = w[~((w.ev == "PLATZ_FREI") & (w.t.isin(auf)))]
w["day"] = w.t.dt.strftime("%d.%m."); w["sec"] = w.t.dt.hour*3600 + w.t.dt.minute*60 + w.t.dt.second
print("worker events per day:", w.groupby("day").size().to_dict())
hm = lambda s: "%02d:%02d:%02d" % (s//3600, s%3600//60, s%60)
print("\nfirst and last worker events per day (lift clock)")
for d, g in w.groupby("day"): print(d, [hm(x) for x in g.sec.head(4)], "...", [hm(x) for x in g.sec.tail(3)])
print("\ngaps of 12 min and more without any worker event (lift clock)")
for d, g in w.groupby("day"):
    s = g.sec.tolist(); print(d, ["%s-%s (%d min)" % (hm(a), hm(b), (b-a)//60) for a, b in zip(s, s[1:]) if b-a >= 720])
print("\nworker events by 5-minute bin, old PC days summed (16.-20.11. and 23.11. before the swap) vs new PC")
bins = pd.Series(w.sec//300)
old = w[(w.t < SWAP_END)]; new = w[w.t > SWAP_NEW]
a = (old.sec//300).value_counts(); b = (new.sec//300).value_counts()
for k in range(72, 265):
    print(hm(k*300)[:5], str(int(a.get(k, 0))).rjust(3), str(int(b.get(k, 0))).rjust(3), end="   ")
    if (k-71) % 6 == 0: print()
print()
