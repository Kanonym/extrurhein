# One row per machining run on BAZ3 (new part = OP20, rework = NA), joined to batch, log data at the boring step, and the measurement.
from common import *
import numpy as np
pd.set_option("display.width", 260); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
OFF_SUMMER, OFF_WINTER = 7, 67          # minutes the BAZ3 clock is ahead of wall clock, from 05_clock.py
CHANGE = pd.Timestamp("2026-10-25 03:00")
wall = lambda t: t - pd.to_timedelta(np.where(t < CHANGE, OFF_SUMMER, OFF_WINTER), unit="min")

d = load_log(); d["t"] = wall(d.tm); m = load_msgs(); m["t"] = wall(m.tm)
co = load_cooi(); co["FA"] = "FA-" + co["Auftrag"].str[-6:]; fa_of = co.drop_duplicates("Zeichnung").set_index("Zeichnung")["FA"]
mb = load_mb51(); mm = mb[(mb.BwA == "261") & mb.Material.eq("SMR-1180")].copy(); mm["FA"] = "FA-" + mm["Auftrag/Kostenstelle"].str[-6:]
print("forging withdrawals per order, max:", mm.groupby("FA").size().max()); batch = mm.set_index("FA")["Charge"]
c = load_cmm(); c["zn"] = c.part.replace({"WK-4682": "WK-4628", "DH-3364": "DH-3346"})   # two typing errors, see 06
c["k"] = c.suffix.map({"": 0, "NA": 1, "NA2": 2})

d["blk"] = (d.PRG != d.PRG.shift()).cumsum()
t14 = m[m.nr == "6002"].t.tolist()
run_cum = (d.ST == 2).cumsum()
rows = []
cnt = {}
for blk, g in d[d.PRG != ""].groupby("blk"):
    prg = g.PRG.iloc[0]; part = prg[:2] + "-" + prg[2:6]; kind = prg.split("_")[1]
    k = 0 if kind == "OP20" else cnt.get(part, 0) + 1
    if kind == "NA": cnt[part] = k
    r = g[g.ST == 2]
    # boring step = last stretch of the program at 1,000 to 1,100 rpm with light load (fine boring); fall back to last 15 running minutes
    fin = r[(r.rpm.between(1000, 1100)) & (r.load < 25)]
    end_blk = r.tail(45)
    fin = fin[fin.index.isin(end_blk.index)]
    used = "1,040-1,050 rpm step" if len(fin) else "last 10 min of program"
    if not len(fin): fin = r.tail(10)
    day0 = d[d.t.dt.date == fin.t.iloc[-1].date()].t.iloc[0]
    dayrun = ((d.t >= day0) & (d.t <= fin.t.iloc[-1]) & (d.ST == 2)).sum()
    last14 = max([t for t in t14 if t <= fin.t.iloc[-1]], default=None)
    age14 = ((d.t > last14) & (d.t <= fin.t.iloc[-1]) & (d.ST == 2)).sum() if last14 is not None else np.nan
    rough = r[(r.rpm < 1800) & (r.rpm > 800) & (r.load > 25)]
    rows.append(dict(prg=prg, part=part, kind=part[:2], k=k, start=g.t.iloc[0], end=g.t.iloc[-1], bore_t0=fin.t.iloc[0], bore_t1=fin.t.iloc[-1], bore_n=len(fin), bore_rule=used,
                     T_bore=fin.thead.mean(), flow_bore=fin.flow.mean(), sup_bore=fin.tsupply.mean(), run_since_shift_start=dayrun, t14_age=age14, load_rough=rough.load.mean(), run_min=len(r)))
a = pd.DataFrame(rows); a["FA"] = a.part.map(fa_of); a["batch"] = a.FA.map(batch)
a["shift"] = np.where(a.bore_t1.dt.hour < 14, "early", "late")
a = a.merge(c[["zn", "k", "pdf", "tmeas", "insp", "room", "x", "y", "d"]].rename(columns={"zn": "part"}), on=["part", "k"], how="left")
print("runs:", len(a), " with measurement:", a.y.notna().sum(), " without:", a[a.y.isna()].prg.tolist())
print("boring step rule:", a.bore_rule.value_counts().to_dict(), " length of step, min:", a.bore_n.describe()[["min", "50%", "max"]].tolist())
print("measured at least 4 h after the program end:", ((a.tmeas - a.end).dt.total_seconds() / 3600).describe().round(2)[["min", "50%"]].to_dict())
a.to_pickle("/srv/desk/c/scratch/runs.pkl"); d.to_pickle("/srv/desk/c/scratch/log.pkl"); a.to_csv("/srv/desk/c/scratch/runs.csv", index=False)
show = a[["prg", "k", "batch", "shift", "bore_t1", "T_bore", "flow_bore", "sup_bore", "run_since_shift_start", "t14_age", "load_rough", "tmeas", "x", "y", "d"]].copy()
print(show.round({"T_bore": 1, "flow_bore": 1, "sup_bore": 1, "load_rough": 1}).to_string())
# control group: flanges, same forging material, machined on BAZ1, measured on the same CMM
kf = c[c.kind == "Kopfflansch"].copy(); kf["FA2"] = kf.part.map(fa_of); kf["batch"] = kf.FA2.map(batch)
kf.to_pickle("/srv/desk/c/scratch/kf.pkl"); print("\nflanges (BAZ1):"); print(kf[["pdf", "batch", "tmeas", "x", "y", "d"]].to_string(index=False))
