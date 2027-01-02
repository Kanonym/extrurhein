import sys; sys.path.insert(0, "/srv/desk/aj/scratch")
from load import *
d, enc = load(); o = clean()
print("encoding", enc, "| columns", list(d.columns))
print("rows", len(d), "| empty cells per column", {c: int((d[c].str.strip() == "").sum()) for c in d.columns})
print("unparsed per field", o.isna().sum().to_dict())
bad = o[o.isna().any(axis=1)]
if len(bad): print(d.loc[bad.index].to_string())
print("first", o.t.min(), "last", o.t.max(), "| sorted by time:", o.t.is_monotonic_increasing)
print("duplicate timestamps", int(o.t.duplicated().sum()), "| duplicate jobs", int(o.job.duplicated().sum()),
      "| whole duplicate rows", int(d.duplicated().sum()))
print("jobs sorted:", o.job.str[3:].astype(int).is_monotonic_increasing)
print(o[["mm", "kN", "oil", "corr"]].describe(percentiles=[.01, .05, .5, .95, .99]).round(3).to_string())
print("\nthickness counts"); print(o.mm.value_counts().sort_index().to_string())
o["date"] = o.t.dt.date
per = o.groupby("date").size()
print("\ndays with data", len(per), "| rows per day min/median/max", per.min(), per.median(), per.max())
alld = pd.bdate_range(o.t.min().date(), o.t.max().date())
print("working days (Mon-Fri) without any row:", [x.strftime("%a %d.%m.") for x in alld if x.date() not in set(per.index)])
print("weekend rows:", int((o.t.dt.dayofweek >= 5).sum()))
print("hours of day:", o.t.dt.hour.value_counts().sort_index().to_dict())
print("\nrows per day, low days:"); print(per[per <= 6].to_string())
print("\nkN per thickness"); print(o.groupby("mm").kN.describe().round(0).to_string())
print("\nmonth x thickness"); print(pd.crosstab(o.t.dt.to_period("M"), o.mm).to_string())
