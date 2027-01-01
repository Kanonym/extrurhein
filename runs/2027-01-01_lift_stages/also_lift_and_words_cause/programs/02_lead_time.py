# Lead = START (written by the order computer, its clock) minus AUFTRAG_EIN (arrival, lift clock).
# If both clocks agree, the lead per kind of order must stay the same from day to day.
import sys; sys.path.insert(0, "/srv/desk/i/scratch")
from liftlog import *
pd.set_option("display.width", 200)
o = orders()
o["lead"] = (o.start - o.ein).dt.total_seconds()
o["kind"] = o.apply(lambda r: ("pick up at " + r.q) if r.q.startswith("ST") else ("bring to " + r.z), axis=1)
o["day"] = o.ein.dt.strftime("%d.%m.")
o["phase"] = "old PC"
o.loc[o.ein > SWAP_NEW, "phase"] = "new PC"
o["slot"] = o.day + " " + o.phase
print("START seconds used by the order computer:", sorted(o.start.dt.second.unique()))
for k, g in o.groupby("kind"):
    print("\n==", k)
    print(g.groupby("slot").lead.describe()[["count", "min", "25%", "50%", "75%", "max"]].round(0).to_string())
print("\n== all kinds, old vs new PC, medians of lead in s")
p = o.pivot_table(index="kind", columns="phase", values="lead", aggfunc=["count", "median", "min", "max"])
print(p.to_string())
p["shift_median"] = p[("median", "new PC")] - p[("median", "old PC")]
p["shift_min"] = p[("min", "new PC")] - p[("min", "old PC")]
p["shift_max"] = p[("max", "new PC")] - p[("max", "old PC")]
print(p[["shift_median", "shift_min", "shift_max"]].to_string())
