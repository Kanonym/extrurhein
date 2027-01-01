# What does it cost? Tray change time per place: "Kassette ausgeschoben" until the next "Kassette eingezogen".
from common import *
s = load_st(); d = pd.read_pickle("/srv/desk/o/scratch/orders.pkl")
s["kind"] = s.Meldung.str.split(" FA").str[0]
rows = []
for st, g in s[s.kind.isin(["Kassette ausgeschoben", "Kassette eingezogen"])].groupby("station"):
    g = g.sort_values("t"); g["nk"] = g.kind.shift(-1); g["nt"] = g.t.shift(-1)
    x = g[(g.kind == "Kassette ausgeschoben") & (g.nk == "Kassette eingezogen")].copy(); x["chg"] = (x.nt - x.t).dt.total_seconds(); rows.append(x)
c = pd.concat(rows)
c = c[c.t.dt.date == c.nt.dt.date]                                     # no changes across the night
before = c[(c.nt < SWAP_A) & ~((c.t >= "2026-11-18 09:54") & (c.t < "2026-11-18 10:40"))]
after = c[c.t >= "2026-11-23 17:20"]
print("tray change time, before the swap (without the red-lamp fault of 18.11.) and after 23.11. 17:20")
t = pd.DataFrame({"n_before": before.groupby("station").size(), "median_before": before.groupby("station").chg.median(), "n_after": after.groupby("station").size(), "median_after": after.groupby("station").chg.median()})
t["extra_s"] = t.median_after - t.median_before
# loss = sum over the changes since the swap of (change time - median before), per place
t["sum_extra_min"] = [((after[after.station == k].chg - t.median_before[k]).sum()/60) for k in t.index]
print(t.round(1).to_string()); print("all places: median before", mmss(before.chg.median()), "after", mmss(after.chg.median()), "| changes since", len(after), "| sum of extra waiting", round(t.sum_extra_min.sum()), "min =", round(t.sum_extra_min.sum()/60, 1), "h")
print("open at the end of the file (not counted):"); 
for st, g in s.groupby("station"):
    l = g.sort_values("t").iloc[-1]; print("  ", st, l.t, l.Kassette, l.Meldung)
op_h = (T("2026-11-23 22:00") - T("2026-11-23 17:20")).total_seconds()/3600 + (s.t.max() - T("2026-11-24 06:00")).total_seconds()/3600
print("production hours covered since 17:20:", round(op_h, 1))
print("\njobs finished per place in the same clock window, today 06:00-13:25 against the same hours on each day before")
f = s[s.kind == "Fertig"]
w = f[(f.t.dt.strftime("%H:%M") >= "06:00") & (f.t.dt.strftime("%H:%M") < "13:25")]
p = w.groupby([w.t.dt.date, "station"]).size().unstack(); p["sum"] = p.sum(axis=1); print(p.to_string())
w = f[(f.t.dt.strftime("%H:%M") >= "17:20") & (f.t.dt.strftime("%H:%M") < "22:00")]
p2 = w.groupby([w.t.dt.date, "station"]).size().unstack(); p2["sum"] = p2.sum(axis=1); print("\nsame for 17:20-22:00"); print(p2.to_string())
pb = p[p.index < pd.Timestamp("2026-11-24").date()]["sum"]; print("\n06:00-13:25 before: mean %.1f (min %d, max %d), today %d" % (pb.mean(), pb.min(), pb.max(), p.loc[pd.Timestamp("2026-11-24").date(), "sum"]))
pb2 = p2[p2.index < pd.Timestamp("2026-11-23").date()]["sum"]; print("17:20-22:00 before: mean %.1f (min %d, max %d), 23.11. %d" % (pb2.mean(), pb2.min(), pb2.max(), p2.loc[pd.Timestamp("2026-11-23").date(), "sum"]))
print("\n== Chat messages against the log: trays lying out at the time of the message ==")
pick = d[d.Nach == "PUFFER"]
ev = s[s.kind.isin(["Kassette ausgeschoben", "Platz frei"])].sort_values("t")
for m in ["2026-11-23 19:42", "2026-11-24 06:38", "2026-11-24 07:52", "2026-11-24 09:31"]:
    print(m)
    for st, g in s[s.kind.isin(["Kassette ausgeschoben", "Platz frei", "Kassette eingezogen"])].groupby("station"):
        g = g.sort_values("t"); g = g[(g.t >= T(m) - pd.Timedelta("12min")) & (g.t <= T(m) + pd.Timedelta("6min"))]
        print("   ", st, "; ".join(f"{r.t:%H:%M:%S} {r.Kassette} {r.kind}" for r in g.itertuples()))
after.to_pickle("/srv/desk/o/scratch/after_changes.pkl"); before.to_pickle("/srv/desk/o/scratch/before_changes.pkl")
