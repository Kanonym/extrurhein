"""01 - What is in each export, and is it clean enough to reason from?"""
from common import *

for name, d in (("ANGLE LOG", angles()), ("STOP LOG", stops()), ("MAINTENANCE ORDERS", orders()), ("PART WITHDRAWALS", issues())):
    print("=" * 90)
    print(name, "| rows:", len(d), "| exact duplicate rows:", int(d.duplicated().sum()))
    print("empty or unreadable per column:", {c: int(d[c].isna().sum() + ((d[c] == "").sum() if d[c].dtype == object or str(d[c].dtype).startswith("str") else 0)) for c in d.columns})

a = angles()
print("=" * 90)
print("ANGLE LOG window:", a.t.min(), "->", a.t.max(), "| time order kept:", bool(a.t.is_monotonic_increasing), "| duplicate job numbers:", int(a.job.duplicated().sum()))
print(a[["mm", "kN", "oil", "corr"]].describe().round(3))
print("correction <= 0:", int((a["corr"] <= 0).sum()))
print("bends per weekday (0=Mon):", a.t.dt.dayofweek.value_counts().sort_index().to_dict())
bd = a.groupby("day").size()
alld = pd.date_range(a.day.min(), a.day.max(), freq="D")
wk = [d for d in alld if d.dayofweek < 5]
miss = [d for d in wk if d not in bd.index]
print("days with bends:", len(bd), "| Mon-Fri days in window:", len(wk), "| Mon-Fri days WITHOUT any bend:", [d.strftime("%a %d.%m.%Y") for d in miss])
print("bends per day min/median/max:", bd.min(), bd.median(), bd.max())
print("days with fewest bends:", {k.strftime("%d.%m."): int(v) for k, v in bd.nsmallest(12).items()})
fl = a.groupby("day").t.agg(["min", "max"])
print("first bend of the day, earliest/latest:", fl["min"].dt.strftime("%H:%M").min(), fl["min"].dt.strftime("%H:%M").max())
print("last bend of the day, earliest/latest:", fl["max"].dt.strftime("%H:%M").min(), fl["max"].dt.strftime("%H:%M").max())

s = stops()
print("=" * 90)
print("STOP LOG window:", s.t.min(), "->", s.t.max())
print("weekday (0=Mon):", s.t.dt.dayofweek.value_counts().sort_index().to_dict())
print(s.groupby(["asset", "reason"])["min"].agg(["count", "sum", "median", "max"]))
print("reason codes that mean planned maintenance or repair:", [r for r in sorted(s.reason.unique()) if "art" in r.lower() or "repar" in r.lower()])
print("20 longest stops on KANT1:")
print(s[s.asset == "KANT1"].nlargest(20, "min")[["t", "min", "reason"]].to_string(index=False))
print("10 longest stops on KANT2:")
print(s[s.asset == "KANT2"].nlargest(10, "min")[["t", "min", "reason"]].to_string(index=False))

o = orders()
print("=" * 90)
print("ORDERS window planned:", o.planned.min().date(), "->", o.planned.max().date(), "| done:", o.done.min().date(), "->", o.done.max().date())
print("status:", o.status.value_counts().to_dict(), "| duplicate order numbers:", int(o.order.duplicated().sum()))
print("done before planned:", int((o.done < o.planned).sum()))
print("done weekday (0=Mon):", o.done.dt.dayofweek.value_counts().sort_index().to_dict())
i = issues()
print("=" * 90)
print("WITHDRAWALS window:", i.date.min().date(), "->", i.date.max().date(), "| movement types:", i.move.value_counts().to_dict())
print("weekday (0=Mon):", i.date.dt.dayofweek.value_counts().sort_index().to_dict())
print("withdrawals without a matching order:", int((~i.order.isin(o.order)).sum()), "| orders with more than one withdrawal:", int((i.order.value_counts() > 1).sum()))
