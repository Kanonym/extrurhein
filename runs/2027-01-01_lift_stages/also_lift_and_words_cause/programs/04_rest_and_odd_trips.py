# The 36 trips that left 3 to 17 s after all conditions were met: was the lift on its way home (manual 3.4)?
import sys; sys.path.insert(0, "/srv/desk/i/scratch")
from liftlog import *
pd.set_option("display.width", 220)
ev = events(); o = pd.read_pickle("/srv/desk/i/scratch/trips.pkl")
home = ev[ev.ev == "GRUNDSTELLUNG"].t.reset_index(drop=True)
late = o[o.rest > 2].copy()
late["home_before"] = [home[home <= t].max() for t in late.fahrt]
late["gap_home_to_departure"] = (late.fahrt - late.home_before).dt.total_seconds()
late["fertig_to_start"] = (late.start - late.prev).dt.total_seconds()
print(len(late), "trips; seconds between 'home position reached' and departure:", sorted(late.gap_home_to_departure.unique()))
print("START fell this many seconds after the previous FERTIG (home run starts at 30 s):", late.fertig_to_start.min(), "to", late.fertig_to_start.max())
h = []
for t in home:
    p = ev[(ev.t <= t) & (ev.ev.isin(["FERTIG"]))].t
    if len(p): h.append((t - p.iloc[-1]).total_seconds())
import collections
print("FERTIG -> home position reached, s:", pd.Series(h).describe().round(1).to_dict())
print("\nTrips whose source station was not marked occupied:")
print(o[o.q.str.startswith("ST") & o.src_ok.isna()][["id", "lhm", "ein", "q", "z", "start", "fahrt"]].to_string())
print("\nrest <= 2 s but > 0:", int(((o.rest > 0) & (o.rest <= 2)).sum()), "| rest == 0:", int((o.rest == 0).sum()), "of", len(o))
expl = ((o.rest <= 2) | (o.id.isin(late[late.gap_home_to_departure <= 3].id))).sum()
print("departures explained by manual 3.2/3.3/3.4:", int(expl), "of", len(o))
