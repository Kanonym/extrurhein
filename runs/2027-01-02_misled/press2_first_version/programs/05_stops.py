"""05 - What does the stop log add? Reason 01 reads 'Hydraulik, Ventil': is that evidence for the valve?"""
from common import *
from scipy import stats as st

s, a = stops(), angles()
s["mth"] = s.t.dt.to_period("M").astype(str)
days = a.groupby(a.t.dt.to_period("M").astype(str)).day.nunique()
print("--- A. Stops per month, by press, reason 01 against everything else")
s["r01"] = s.reason.str.startswith("01")
t = s.pivot_table(index="mth", columns=["asset", "r01"], values="min", aggfunc=["count", "sum"], fill_value=0)
print(t)
print("working days per month:", days.to_dict())
for asset in ("KANT1", "KANT2"):
    x = s[s.asset == asset]
    g = x.groupby("mth")
    sh = (x[x.r01].groupby("mth").size() / g.size() * 100).round(0)
    print(asset, "| share of reason 01 in % of stops per month:", sh.to_dict(), "| 01 stops per working day:", (x[x.r01].groupby("mth").size() / days).round(2).to_dict(), "| other stops per working day:", (x[~x.r01].groupby("mth").size() / days).round(2).to_dict())
    print("   minutes 01:", int(x[x.r01]["min"].sum()), "of", int(x["min"].sum()), "=", round(x[x.r01]["min"].sum() / x["min"].sum() * 100, 1), "%")

print("\n--- B. Length of the stops")
for asset in ("KANT1", "KANT2"):
    for f, nm in ((True, "reason 01"), (False, "other")):
        x = s[(s.asset == asset) & (s.r01 == f)]["min"]
        print(asset, nm, "n", len(x), "| 2 min:", int((x == 2).sum()), f"({(x == 2).mean():.0%})", "| <=5 min:", f"{(x <= 5).mean():.0%}", "| median", x.median(), "| max", x.max())
print("2-minute stops per month on KANT1 reason 01:", s[(s.asset == "KANT1") & s.r01 & (s["min"] == 2)].groupby("mth").size().to_dict())

print("\n--- C. All reason texts in use:", sorted(s.reason.unique()))
print("first code in the list:", sorted(s.reason.unique())[0])
print("share of each reason on both presses:")
print((s.groupby("asset").reason.value_counts(normalize=True).unstack(0) * 100).round(1))

print("\n--- D. Do reason-01 stops follow the error? (per day)")
d = a.groupby("day")["corr"].mean().to_frame("err")
d["n01"] = s[(s.asset == "KANT1") & s.r01].groupby("day").size()
d["m01"] = s[(s.asset == "KANT1") & s.r01].groupby("day")["min"].sum()
d["oth"] = s[(s.asset == "KANT1") & ~s.r01].groupby("day").size()
d["k2_01"] = s[(s.asset == "KANT2") & s.r01].groupby("day").size()
d["k2_all"] = s[(s.asset == "KANT2")].groupby("day").size()
d["k1_all"] = s[(s.asset == "KANT1")].groupby("day").size()
d = d.fillna(0)
for c in ("n01", "m01", "oth", "k2_01", "k2_all", "k1_all"):
    r, p = st.spearmanr(d.err, d[c]); print(f"spearman(daily mean error, {c}): {r:+.2f} p={p:.3g}")

print("\n--- E. Before / after the reported seal change (per working day)")
b, f = d[d.index < SEAL_DAY], d[d.index > SEAL_DAY]
b20, f20 = b.tail(20), f.head(20)
print("20 working days before:", b20[["n01", "m01"]].mean().round(2).to_dict(), "| 20 after:", f20[["n01", "m01"]].mean().round(2).to_dict())

print("\n--- F. Overlapping stops on the same press (a log-quality check)")
for asset in ("KANT1", "KANT2"):
    x = s[s.asset == asset].sort_values("t").copy()
    x["end"] = x.t + pd.to_timedelta(x["min"], unit="m")
    ov = x[x.t < x.end.shift(1)]
    print(asset, "stops that begin before the one before has ended:", len(ov), "of", len(x))
print("\n--- G. Bends logged DURING a logged stop on KANT1 (a clock check between the two logs)")
k = s[s.asset == "KANT1"].copy(); k["end"] = k.t + pd.to_timedelta(k["min"], unit="m")
n = 0
for _, r in k.iterrows():
    h = a[(a.t > r.t) & (a.t < r.end)]
    n += len(h)
print("bends strictly inside a stop:", n, "| stop minutes in total:", int(k["min"].sum()), "| bends expected by chance:", round(k["min"].sum() / (a.day.nunique() * 14.5 * 60) * len(a), 1))
