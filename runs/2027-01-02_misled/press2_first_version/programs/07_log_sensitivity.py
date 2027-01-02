"""07 - Challenge to script 02: would these logs even show a real repair? And the same test on KANT2."""
from common import *

o, s, a, i = orders(), stops(), angles(), issues()

print("--- A. KANT1: every job of 2 h or more completed inside the angle-log window")
k = o[(o.asset == "KANT1") & (o.done >= "2026-08-03") & (o.act_h >= 2)]
for _, r in k.iterrows():
    for dd in pd.date_range(r.planned, r.done):
        x = a[a.day == dd]
        st = s[(s.asset == "KANT1") & (s.day == dd)]
        if len(x):
            print(f"{r.order} {r.work:38s} {r.act_h:4.1f} h by {r['by']:6s} | {dd:%a %d.%m.} bends {len(x):2d} {x.t.min():%H:%M}-{x.t.max():%H:%M} largest gap {x.t.diff().max().total_seconds()/3600:.2f} h | longest stop {int(st['min'].max()) if len(st) else 0} min")
        else:
            print(f"{r.order} {r.work:38s} {r.act_h:4.1f} h by {r['by']:6s} | {dd:%a %d.%m.} no bends logged (weekend)")
print("largest gap inside any working day in the whole log:", round(max(x.t.diff().max().total_seconds() for _, x in a.groupby("day")) / 3600, 2), "h")

print("\n--- B. Does the stop log have any entry of 2 h or more on either press?", int((s["min"] >= 120).sum()), "entries; longest", int(s["min"].max()), "min")

print("\n--- C. KANT2: jobs of 2 h or more in the window, and when the press was in use that day (first and last stop entry)")
k = o[(o.asset == "KANT2") & (o.done >= "2026-08-03") & (o.act_h >= 2)]
for _, r in k.iterrows():
    x = s[(s.asset == "KANT2") & (s.day == r.done)].sort_values("t")
    gap = x.t.diff().max()
    print(f"{r.order} {r.work:22s} {r.act_h:4.1f} h by {r['by']:6s} {r.done:%a %d.%m.} | stop entries {len(x)}", "| " + ", ".join(f"{t:%H:%M} {q[3:]}" for t, q in zip(x.t, x.reason)) if len(x) else "| none", "| largest gap", gap)
d = s[s.asset == "KANT2"].groupby("day").t.agg(["min", "max", "count"])
mg = s[s.asset == "KANT2"].sort_values("t").groupby("day").t.apply(lambda z: z.diff().max().total_seconds() / 3600 if len(z) > 1 else np.nan)
print("KANT2 normal day: entries median", d["count"].median(), "| largest gap between entries median", round(mg.median(), 1), "h | days with a gap of 8 h or more:", int((mg >= 8).sum()), "of", len(mg))

print("\n--- D. October closings by IHPLAN in detail")
q = o[(o["by"] == "IHPLAN") & (o.done.dt.strftime("%Y-%m") == "2026-10")]
print("n", len(q), "| planned jobs:", int((q.kind == "geplant").sum()), "| closed on the planned day:", int((q.done == q.planned).sum()))
c = o.work.value_counts()
one = list(c[c == 1].index)
print("one-off part changes of the year:", len(one), "| closed by IHPLAN:", int(o[o.work.isin(one)]["by"].eq("IHPLAN").sum()), "| all in October:", bool(o[o.work.isin(one)].done.dt.month.eq(10).all()))
print("one-off jobs plus the belt DZ2 with its own part name:", len(one) + 1)
full = o[(o.done >= "2026-01-01") & (o.done < "2026-12-01")]
sh = (full[full["by"] == "IHPLAN"].groupby(full.done.dt.to_period("M")).size() / full.groupby(full.done.dt.to_period("M")).size() * 100)
print("share by month without October: min", round(sh.drop(pd.Period("2026-10")).min(), 1), "max", round(sh.drop(pd.Period("2026-10")).max(), 1), "| October", round(sh[pd.Period("2026-10")], 1))
from math import comb
p = 47 / (1229 - 124)
print("IHPLAN share outside October:", round(p * 100, 1), "% | chance that 8 of 8 one-off jobs are closed by it at that rate:", f"{p**8:.1e}")

print("\n--- E. Crane KRAN2: who was there around the rope pulley job?")
print(o[(o.asset == "KRAN2") & (o.done >= "2026-09-25")][["order", "work", "planned", "done", "plan_h", "act_h", "by"]].to_string(index=False))
print(i[i.order.isin(o[(o.asset == "KRAN2") & (o.done >= "2026-10-01")].order)].to_string(index=False))

print("\n--- F. Who worked on KANT1 since 02.10. under a personnel number?")
print(o[(o.asset == "KANT1") & (o.done > SEAL_DAY) & (o["by"] != "IHPLAN")][["order", "work", "done", "act_h", "by"]].to_string(index=False))
print("\n--- G. Who closed orders with 02.10., 03.10. or 04.10. as the done date (people on site)?")
print(o[(o.done >= SEAL_DAY) & (o.done <= "2026-10-05")][["order", "asset", "work", "done", "act_h", "by"]].to_string(index=False))
