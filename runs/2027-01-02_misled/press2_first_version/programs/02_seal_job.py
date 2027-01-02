"""02 - Was the seal change of 02.10.2026 (IH-26-0977) really done? Every trace that the files hold."""
from common import *

o, i, a, s = orders(), issues(), angles(), stops()
job = o[o.order == SEAL_ORDER].iloc[0]
print("ORDER", dict(job))
iss = i[i.order == SEAL_ORDER]
print("WITHDRAWAL", iss.to_dict("records"))
print("days from 'done' to withdrawal posting:", int((iss.date.iloc[0] - job.done).days))

print("\n--- A. What the press did on the day of the job")
d = a[a.day == SEAL_DAY]
print(d[["t", "job", "mm", "kN", "oil", "corr"]].to_string(index=False))
print("bends:", len(d), "| first:", d.t.min(), "| last:", d.t.max(), "| largest gap between two bends:", d.t.diff().max())
k = s[(s.asset == "KANT1") & (s.day == SEAL_DAY)]
print("stops logged on KANT1:", len(k), "| minutes in total:", int(k["min"].sum()), "| longest:", int(k["min"].max()))
print(k[["t", "min", "reason"]].to_string(index=False))

print("\n--- B. Is there any window of 11 h or more in which the press made no bend (02.10. to 07.12.)?")
g = a[["t"]].copy()
g["next"] = g.t.shift(-1)
g["gap_h"] = (g["next"] - g.t).dt.total_seconds() / 3600
g = g[g.t >= pd.Timestamp("2026-10-01")]
inday = g[g.t.dt.normalize() == g["next"].dt.normalize()]
print("largest gap inside one working day since 01.10.:", round(inday.gap_h.max(), 2), "h at", inday.loc[inday.gap_h.idxmax(), "t"])
night = g[(g["next"].dt.normalize() - g.t.dt.normalize()).dt.days == 1]
print("night gaps since 01.10.: n =", len(night), "| min/median/max h:", round(night.gap_h.min(), 2), round(night.gap_h.median(), 2), round(night.gap_h.max(), 2), "| nights of 11 h or more:", int((night.gap_h >= 11).sum()))
wkd = g[(g["next"].dt.normalize() - g.t.dt.normalize()).dt.days > 1]
print("weekend gaps since 01.10.:", len(wkd), "| min/max h:", round(wkd.gap_h.min(), 1), round(wkd.gap_h.max(), 1))
print("night before the job and weekend after it:")
print(g[(g.t >= "2026-10-01 18:00") & (g.t <= "2026-10-02 23:00") & (g.gap_h > 5)].to_string(index=False))

print("\n--- C. Who closes orders, and how? (planned hours == reported hours)")
o["same"] = (o.plan_h - o.act_h).abs() < 1e-9
t = o.groupby("by").same.agg(["count", "sum"])
t["share"] = (t["sum"] / t["count"]).round(3)
print(t)
p = o[o.by != "IHPLAN"]
print("closed by a personnel number: n =", len(p), "| planned == reported hours:", int(p.same.sum()), "=", round(p.same.mean() * 100, 1), "%")
q = o[o.by == "IHPLAN"]
print("closed by IHPLAN: n =", len(q), "| planned == reported hours:", int(q.same.sum()), "=", round(q.same.mean() * 100, 1), "%")
print("IHPLAN closings per month of completion:", q.groupby(q.done.dt.to_period("M")).size().to_dict())
print("all closings per month:", o.groupby(o.done.dt.to_period("M")).size().to_dict())
print("share closed by IHPLAN per month %:", (q.groupby(q.done.dt.to_period("M")).size() / o.groupby(o.done.dt.to_period("M")).size() * 100).round(1).to_dict())
print("IHPLAN closed on the planned day:", int((q.done == q.planned).sum()), "of", len(q), "| people:", int((p.done == p.planned).sum()), "of", len(p), "=", round((p.done == p.planned).mean() * 100, 1), "%")
big = o[(o.plan_h >= 5)]
print("orders of 5 planned hours or more, planned == reported, by person:", int(big[(big.by != 'IHPLAN')].same.sum()), "of", int((big.by != 'IHPLAN').sum()), "| by IHPLAN:", int(big[(big.by == 'IHPLAN')].same.sum()), "of", int((big.by == 'IHPLAN').sum()))

print("\n--- D. Jobs that appear only once in the whole year")
c = o.work.value_counts()
one = o[o.work.isin(c[c == 1].index) | o.material.isin(["Keilriemen DZ2"])]
m = one.merge(i[["order", "date", "store"]], on="order", how="left")
m["lag_d"] = (m.date - m.done).dt.days
print(m[["order", "asset", "work", "done", "plan_h", "act_h", "by", "date", "lag_d"]].to_string(index=False))

print("\n--- E. Does a withdrawal posted after the job mean anything here?")
j = o.merge(i[["order", "date"]], on="order", how="inner")
j["lag_d"] = (j.date - j.done).dt.days
print("withdrawal minus done date, all orders, days:", j.lag_d.describe().round(1).to_dict())
print("posted BEFORE the job was reported done:", int((j.lag_d < 0).sum()), "| same day:", int((j.lag_d == 0).sum()), "| 1-3 days after:", int(j.lag_d.between(1, 3).sum()), "| more than 3 days after:", int((j.lag_d > 3).sum()), "| of", len(j))
print("by closer:", j.groupby(j.by == "IHPLAN").lag_d.describe().round(1).to_string())
mat = o[o.material != ""]
print("orders that name a material:", len(mat), "| with a withdrawal:", int(mat.order.isin(i.order).sum()), "| without:", int((~mat.order.isin(i.order)).sum()))
no = mat[~mat.order.isin(i.order)]
print(no[["order", "asset", "work", "done", "by", "material"]].to_string(index=False))
