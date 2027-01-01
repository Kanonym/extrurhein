# Clock check: BAZ3 machine PC against FLS (time-server clock), using the same program start / end seen in both.
from common import *
pd.set_option("display.width", 240); pd.set_option("display.max_rows", 500)
d = load_log(); f = load_fls(); ap = load_ap(); m = load_msgs(); co = load_cooi()
co["FA"] = "FA-" + co["Auftrag"].str[-6:]
draw = co.drop_duplicates("FA").set_index("FA")["Zeichnung"]
draw_ap = ap.drop_duplicates("FA-Nr").set_index("FA-Nr")["Zeichnung"]
both = draw_ap.index.intersection(draw.index)
print("orders in COOIS", len(draw), " in FLS work packages", len(draw_ap), " in both", len(both), " drawing differs:", (draw_ap[both] != draw[both]).sum())
b3 = f[f.Platz == "BAZ3"].copy(); b3["part"] = b3["FA-Nr"].map(draw)
print("BAZ3 bookings:", len(b3), b3.Art.value_counts().to_dict(), " without drawing number:", b3.part.isna().sum(), sorted(b3[b3.part.isna()]["FA-Nr"].unique()))
d["blk"] = (d.PRG != d.PRG.shift()).cumsum()
runs = d[d.PRG != ""].groupby("blk").agg(PRG=("PRG", "first"), start=("tm", "min"), end=("tm", "max")).reset_index(drop=True)
runs["part"] = runs.PRG.str.replace(r"^([A-Z]{2})(\d{4})_.*$", r"\1-\2", regex=True)
runs["k"] = runs.groupby("part").cumcount()
an = b3[b3.Art == "AN"].sort_values("t").copy(); an["k"] = an.groupby("part").cumcount()
ab = b3[b3.Art == "AB"].sort_values("t").copy(); ab["k"] = ab.groupby("part").cumcount()
r = runs.merge(an[["part", "k", "t", "FA-Nr"]].rename(columns={"t": "an"}), on=["part", "k"], how="left").merge(ab[["part", "k", "t"]].rename(columns={"t": "ab"}), on=["part", "k"], how="left")
r["off_start"] = (r.start - r.an).dt.total_seconds() / 60
r["off_end"] = (r.end - r.ab).dt.total_seconds() / 60
r["era"] = pd.cut(r.start, [pd.Timestamp("2026-10-01"), pd.Timestamp("2026-10-25 03:00"), pd.Timestamp("2026-11-05 12:41"), pd.Timestamp("2026-11-30")], labels=["before 25 Oct (summer time)", "25 Oct to log-PC restart 5 Nov", "after restart 5 Nov"])
print(r[["PRG", "FA-Nr", "start", "an", "off_start", "end", "ab", "off_end"]].to_string())
print("\nmachine clock minus FLS 'AN' booking at program start, minutes:")
print(r.groupby("era", observed=True)["off_start"].describe().round(1).to_string())
print("machine clock minus FLS 'AB' booking at program end, minutes:")
print(r.groupby("era", observed=True)["off_end"].describe().round(1).to_string())
svc = m[m.nr.isin(["9000", "9001"])]
print("\nservice mode messages (machine clock):"); print(svc.to_string(index=False))
print("downtime list (shift lead, wall clock): 29.10.2026 10:10 to 12:20")
print("offset service start/end:", [round((a - pd.Timestamp(b)).total_seconds() / 60, 1) for a, b in zip(svc.tm, ["2026-10-29 10:10", "2026-10-29 12:20"])])
s9 = d[d.ST == 9]; print("log state 9 (service):", s9.tm.min(), s9.tm.max())
first = d.groupby(d.tm.dt.date).tm.min(); last = d.groupby(d.tm.dt.date).tm.max()
print("first log minute of the day, distinct:", sorted(set(first.dt.strftime("%H:%M"))), " shift start 06:00")
print("last log row", d.tm.max(), " last message", m.tm.max(), " asked at 2026-11-20 14:00 wall clock")
print("orders still on BAZ3 (AN without AB):", r[r.an.notna() & r.ab.isna()][["PRG", "an"]].to_string(index=False))
r.to_pickle("/srv/desk/c/scratch/runs_fls.pkl")
