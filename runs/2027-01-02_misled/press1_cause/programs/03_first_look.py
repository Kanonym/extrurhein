import sys; sys.path.insert(0, "/srv/desk/aj/scratch")
from load import *
o = clean()
o["wk"] = o.t.dt.isocalendar().week.astype(int)
o["day"] = (o.t - o.t.min().normalize()).dt.total_seconds() / 86400
o["mon"] = o.t.dt.to_period("M").astype(str)
o["h"] = o.t.dt.hour + o.t.dt.minute / 60
o["fc"] = pd.cut(o.kN, [0, 500, 800, 1100, 2000], labels=["<=500", "501-800", "801-1100", ">1100"])
o["tc"] = pd.cut(o.oil, [0, 34, 38, 42, 60], labels=["<=34", "35-38", "39-42", ">42"])
o["hc"] = pd.cut(o.h, [0, 10, 14, 17, 24], labels=["06-10", "10-14", "14-17", "17-21"])
print("weekly: n, mean, sd, min, max, mean kN, mean oil")
print(o.groupby("wk").agg(n=("corr", "size"), mean=("corr", "mean"), sd=("corr", "std"), lo=("corr", "min"), hi=("corr", "max"),
      kN=("kN", "mean"), oil=("oil", "mean")).round(3).to_string())
for c in ["fc", "tc", "mm", "hc"]:
    print("\nmean correction by month and", c)
    p = o.pivot_table(index="mon", columns=c, values="corr", aggfunc="mean", observed=True).round(2)
    print(p.to_string())
print("\nmean correction by month, force class x oil class")
print(o.pivot_table(index=["mon", "fc"], columns="tc", values="corr", aggfunc=["mean", "size"], observed=True).round(2).to_string())
