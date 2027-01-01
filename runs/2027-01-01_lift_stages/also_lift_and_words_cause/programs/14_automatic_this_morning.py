# 24 Nov: was the lift taken out of automatic while the light barrier was cleaned and motor, chain, switches were looked at?
import sys; sys.path.insert(0, "/srv/desk/i/scratch")
from liftlog import *
ev = events(); d = ev[ev.t >= datetime(2026, 11, 24)]
print("mode, program and fault lines on 24.11.:", d[d.ev.isin(["BETRIEBSART", "PROGRAMMENDE", "PROGRAMMSTART", "STOERUNG", "QUITTIERT", "FAHRT_HAND"])][["t", "ev", "info"]].astype(str).values.tolist())
OFF = timedelta(seconds=250)
o = orders(ev); o = o[o.fahrt.notna()].sort_values("fahrt")
a = datetime(2026, 11, 24, 7, 13, 3); z = datetime(2026, 11, 24, 9, 20)     # restart (lift clock) .. maintenance list saved 09:20
m = o[(o.fahrt >= a) & (o.fahrt + OFF <= z)]
print("automatic trips between the restart and 09:20 real time:", len(m))
t = [a] + [x for r in m.itertuples() for x in (r.fahrt, r.fertig)]
gaps = [(t[i+1] - t[i], t[i], t[i+1]) for i in range(0, len(t) - 1, 2)]
g = max(gaps); print("longest time without a trip: %.1f min, from %s to %s lift clock = %s to %s real" % (g[0].total_seconds()/60, g[1].time(), g[2].time(), (g[1]+OFF).time(), (g[2]+OFF).time()))
print("the maintenance list notes 0.5 h for the inspection, so the lift drove at least once during it, or it was done in parts")
