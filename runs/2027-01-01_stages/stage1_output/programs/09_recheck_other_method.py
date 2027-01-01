#!/usr/bin/env python3
"""Second calculation of the key figures with pandas and other rules than scripts 04 to 08, and the open points."""
import pandas as pd, numpy as np
from pathlib import Path

IT = Path("/srv/desk/d/Factory_files/IT")
b = pd.read_csv(IT / "MES (FLS)" / "FLS_Buchungen_20261005_20261120_ohne_Personal.csv", sep=";", dtype=str)
b["t"] = pd.to_datetime(b["Buchung"], format="%d.%m.%Y %H:%M")
a = pd.read_csv(IT / "MES (FLS)" / "FLS_Arbeitspakete.csv", sep=";", dtype=str)
L = pd.concat([pd.read_csv(f, sep=";", decimal=",", dtype={"PRG": str}, keep_default_na=True) for f in sorted((IT / "Machine data").glob("BAZ3_LOG_*.csv"))], ignore_index=True)
L["raw"] = pd.to_datetime(L["ZEIT"], format="%d.%m.%Y %H:%M:%S")
L["t"] = L["raw"] - pd.to_timedelta(np.where(L["raw"] < "2026-10-25 03:00", 7, 67), unit="min")
L["wk"] = L["t"].dt.isocalendar().week.astype(int)
L["cut"] = (L["t"].dt.dayofweek < 4) | (L["t"].dt.hour < 14)
L["PRG"] = L["PRG"].fillna("")
L["kind"] = np.select([L["ST"].eq(1), L["ST"].eq(9), L["PRG"].str.endswith("_NA")], ["ready", "service", "rework"], "first")

print("A. CNC 3 minutes per week up to Friday 14:00, straight count of log lines")
print(L[L["cut"]].pivot_table(index="wk", columns="kind", values="raw", aggfunc="count", fill_value=0))

print("\nB. rework from the bookings alone: a second or third log-on of the same work order at terminal T09")
on = b[(b.Terminal == "T09") & (b.Art == "AN")].copy(); on["n"] = on.groupby("FA-Nr").cumcount() + 1; on["wk"] = on.t.dt.isocalendar().week.astype(int)
print(on.pivot_table(index="wk", columns="n", values="t", aggfunc="count", fill_value=0))
print("work orders that came back:", on[on.n > 1]["FA-Nr"].nunique(), "| repeat log-ons:", int((on.n > 1).sum()), "| same question for T07 (CNC 1):", int((b[(b.Terminal == "T07") & (b.Art == "AN")].groupby("FA-Nr").size() > 1).sum()), "| T08 (CNC 2):", int((b[(b.Terminal == "T08") & (b.Art == "AN")].groupby("FA-Nr").size() > 1).sum()))

print("\nC. output from the bookings alone: work orders whose first measuring-room log-on falls in the week (up to Friday 14:00)")
m = b[(b.Platz == "MESSR") & (b.Art == "AN")].groupby("FA-Nr").t.min().to_frame("m").join(b.drop_duplicates("FA-Nr").set_index("FA-Nr")["Bezeichnung"])
m["wk"] = m.m.dt.isocalendar().week.astype(int); m["cut"] = (m.m.dt.dayofweek < 4) | (m.m.dt.hour < 14)
grp = {"Kopfflansch": "CNC 1", "Grundrahmen": "CNC 1", "Zylinder": "CNC 2", "Schnecke": "CNC 2", "Werkzeugkopf": "CNC 3", "Dornhalter": "CNC 3"}
m["mach"] = m.Bezeichnung.map(grp)
print(m[m.cut & m.mach.notna()].pivot_table(index="wk", columns="mach", values="m", aggfunc="count", fill_value=0), "\n(pull frames, Abzugsrahmen, are not measured, so CNC 1 is lower here than in script 06)")

print("\nD. first runs that ended in the early (before 14:00) or late shift, and came back, before and since 9 November")
r = L[L.ST == 2].groupby("PRG").agg(end=("t", "max"), head=("AI_018", "max"), n=("t", "count")).reset_index()
r["base"] = r.PRG.str[:6]; back = set(r[r.PRG.str.endswith("_NA")].base); f = r[r.PRG.str.endswith("_OP20") & (r.PRG != "WK4639_OP20")].copy()
f["back"] = f.base.isin(back); f["late"] = np.where(f.end.dt.hour < 14, "early", "late"); f["since9Nov"] = f.end >= "2026-11-09"
print(f.groupby(["since9Nov", "late"]).back.agg(["count", "sum"]))
print("first runs:", len(f), "| came back:", int(f.back.sum()), "| highest head temperature below 30:", int((f["head"] < 30).sum()), "came back", int(f[f["head"] < 30].back.sum()), "| 30 or more:", int((f["head"] >= 30).sum()), "came back", int(f[f["head"] >= 30].back.sum()), "(one of them still in the measuring room)")

print("\nE. cooling flow: daily mean (running or ready, no service)")
d = L[L.ST != 9].groupby(L.t.dt.date).agg(flow=("AI_022", "mean"), head=("AI_018", "max")).round(1)
print(d.T.to_string())
x = d[d.index > pd.Timestamp("2026-10-29").date()]
print("range of daily means before 29 Oct: %.1f to %.1f | 30 Oct %.1f | 20 Nov %.1f | share of the old level: %.0f %%" % (d.flow[:"2026-10-28"].min() if False else d[d.index < pd.Timestamp("2026-10-29").date()].flow.min(), d[d.index < pd.Timestamp("2026-10-29").date()].flow.max(), x.flow.iloc[0], x.flow.iloc[-1], 100 * x.flow.iloc[-1] / L[(L.t < "2026-10-29 10:00")].AI_022.mean()))

print("\nF. does the clock of the welding cell (maker's PC, as CNC 3) disturb the CNC 1 queue? minutes from ROBSW log-off to CNC 1 log-on")
w = b[(b.Platz == "ROBSW") & (b.Art == "AB")].groupby("FA-Nr").t.min().to_frame("ab").join(b[(b.Platz == "BAZ1") & (b.Art == "AN")].groupby("FA-Nr").t.min().to_frame("an"), how="inner")
w["d"] = (w.an - w.ab).dt.total_seconds() / 60
for nm, s in (("before 25 Oct", w[w.ab < "2026-10-25"]), ("after", w[w.ab >= "2026-10-25"])): print("  ", nm, "n", len(s), "min %.0f median %.0f" % (s.d.min(), s.d.median()))
q = b[b.Platz == "ROBSW"]; print("   ROBSW bookings, time of day after 25 Oct:", q[q.t >= "2026-10-25"].t.dt.time.min(), "to", q[q.t >= "2026-10-25"].t.dt.time.max())

print("\nG. work packages of the loaded orders at the three machines: finished, running, open")
done = b[b.Art == "AN"].groupby(["FA-Nr", "Platz"]).size()
rows = []
for mm, p in (("CNC 1", "BAZ1"), ("CNC 2", "DZ2"), ("CNC 3", "BAZ3")):
    for _, z in a[a.Platz == p].iterrows():
        bb = b[b["FA-Nr"] == z["FA-Nr"]]; here = bb[bb.Platz == p]
        later = a[(a["FA-Nr"] == z["FA-Nr"]) & (a.AG > z.AG)].Platz.tolist()
        st = "started or finished" if len(here) else ("finished before 5 October" if bb[bb.Platz.isin(later)].shape[0] else "no booking yet")
        rows.append((mm, z.Auftrag, st))
G = pd.DataFrame(rows, columns=["machine", "order", "state"]); print(G.pivot_table(index="order", columns=["machine", "state"], values="state", aggfunc="size", fill_value=0).to_string())

print("\nH. machine messages of CNC 1 inside the gap without a job, Fri 13.11. 20:37 to Tue 17.11. 18:06")
for line in (IT / "Machine data" / "MELDUNGEN_BAZ1_EXPORT.txt").read_text(encoding="latin-1").splitlines():
    if line[:8].isdigit():
        t = pd.to_datetime(line[:15], format="%Y%m%d %H%M%S")
        if pd.Timestamp("2026-11-13 20:37") <= t <= pd.Timestamp("2026-11-17 18:06"): print("  ", line)
print("\nI. ready blocks on CNC 3 (no reason is recorded for any of them), per week up to Friday 14:00")
L["blk"] = ((L.ST != L.ST.shift()) | (L.PRG != L.PRG.shift()) | (L.raw.diff() > pd.Timedelta(hours=7))).cumsum()
z = L[(L.ST == 1) & L.cut].groupby(["wk", "blk"]).size().reset_index(name="n"); print(z.groupby("wk").n.agg(["count", "sum", "max", "median"]))
print("   days with a log entry or a booking on a Saturday or Sunday:", int((L.t.dt.dayofweek > 4).sum()), int((b.t.dt.dayofweek > 4).sum()))
