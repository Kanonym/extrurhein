# Machine log: coverage, gaps, program runs, daily flow and head temperature. Machine clock as written.
from common import *
pd.set_option("display.width", 240); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 40)
d = load_log()
print("rows", len(d), " duplicates:", d.tm.duplicated().sum(), " sorted:", d.tm.is_monotonic_increasing)
print("states:", d.ST.value_counts().to_dict())
g = d.groupby(d.tm.dt.date)
day = g.agg(first=("tm", "min"), last=("tm", "max"), n=("tm", "size"),
            running=("ST", lambda s: (s == 2).sum()), ready=("ST", lambda s: (s == 1).sum()), service=("ST", lambda s: (s == 9).sum()),
            flow_mean=("flow", "mean"), flow_min=("flow", "min"), flow_max=("flow", "max"),
            head_first=("thead", "first"), head_max=("thead", "max"), sup_mean=("tsupply", "mean"), sup_max=("tsupply", "max"))
day["first"] = day["first"].dt.strftime("%H:%M"); day["last"] = day["last"].dt.strftime("%H:%M")
print(day.round(2).to_string())
print("\ngaps > 1 min inside a day:")
d["gap"] = d.tm.diff().dt.total_seconds() / 60
q = d[(d.gap > 1) & (d.tm.dt.date == d.tm.shift().dt.date)]
print(q[["tm", "gap", "PRG", "ST", "thead", "flow"]].to_string())
print("\nweird values: rpm<0", (d.rpm < 0).sum(), " flow<=0", (d.flow <= 0).sum(), " NaN", d[["rpm", "load", "thead", "tsupply", "flow"]].isna().sum().to_dict())
