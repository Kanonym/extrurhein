# Are the logs complete and consistent? Order of lines, duplicate IDs, trips without an order in the file, open orders
import sys; sys.path.insert(0, "/srv/desk/i/scratch")
from liftlog import *
ev = events()
print("events", len(ev), "| files", ev.file.nunique())
for f, g in ev.groupby("file"):
    d = g.t.diff().dropna()
    print(f, "first", g.t.iloc[0].time(), "last", g.t.iloc[-1].time(), "| lines out of time order:", (d < timedelta(0)).sum())
a = ev[ev.ev == "AUFTRAG_EIN"]
print("orders received", len(a), "unique", a.id.nunique())
s = ev[ev.ev == "FAHRT_START"]
print("automatic trips started", len(s), "unique", s.id.nunique())
miss = sorted(set(s.id) - set(a.id)); print("trips whose AUFTRAG_EIN is not in these files:", miss)
o = orders(ev)
print("orders without a trip in these files:"); print(o[o.fahrt.isna()][["id", "ein", "q", "z", "start"]].to_string())
print("faults:"); print(ev[ev.ev.isin(["STOERUNG", "QUITTIERT"])][["t", "ev", "info"]].to_string())
print("mode changes:"); print(ev[ev.ev.isin(["BETRIEBSART", "PROGRAMMENDE", "PROGRAMMSTART"])][["t", "ev", "info"]].to_string())
