# Stop reasons on KANT1 against KANT2: is code 01 "Hydraulik, Ventil" evidence, or just the first line in the list?
import pandas as pd, numpy as np
B = "/srv/desk/ak/Factory_files/"
pd.set_option("display.width", 220, "display.max_rows", 300, "display.max_columns", 30)
s = pd.read_csv(B + "Bending press/Stillstaende_KANT1_KANT2_Aug-Dez_2026.csv", sep=";", encoding="cp1252")
s.columns = ["platz", "beginn", "min", "grund"]; s["t"] = pd.to_datetime(s["beginn"], format="%d.%m.%Y %H:%M"); s["m"] = s["t"].dt.strftime("%Y-%m")
print("== reasons, events and minutes"); print(s.pivot_table(index="grund", columns="platz", values="min", aggfunc=["count", "sum"], fill_value=0, margins=True).to_string())
print("\n== share of events per press"); print((s.groupby(["platz", "grund"]).size() / s.groupby("platz").size()).unstack(0).round(3).to_string())
print("\n== share of minutes per press"); print((s.groupby(["platz", "grund"])["min"].sum() / s.groupby("platz")["min"].sum()).unstack(0).round(3).to_string())
print("\n== median minutes per event"); print(s.groupby(["grund", "platz"])["min"].median().unstack().to_string())
o = s[s["grund"].str.startswith("01")]
print("\n== code 01 per month, events"); print(o.groupby(["m", "platz"]).size().unstack().to_string())
print("\n== code 01 per month, minutes"); print(o.groupby(["m", "platz"])["min"].sum().unstack().to_string())
print("\n== all stops per month, events and minutes"); print(s.groupby(["m", "platz"])["min"].agg(["count", "sum"]).unstack().to_string())
wd = {m: len(pd.bdate_range(max(pd.Timestamp(m + "-01"), pd.Timestamp("2026-08-03")), min(pd.Timestamp(m + "-01") + pd.offsets.MonthEnd(0), pd.Timestamp("2026-12-07")))) for m in sorted(s["m"].unique())}
print("\nworking days per month", wd)
print("code 01 per working day"); print(o.groupby(["m", "platz"]).size().unstack().div(pd.Series(wd), axis=0).round(2).to_string())
print("share of code 01 in all events, per month"); print((o.groupby(["m", "platz"]).size() / s.groupby(["m", "platz"]).size()).unstack().round(2).to_string())
print("\n== durations of code 01"); print(o.groupby("platz")["min"].describe().round(1).to_string())
print("\n== by hour, code 01"); print(o.groupby([o["t"].dt.hour, "platz"]).size().unstack(fill_value=0).T.to_string())
print("== by hour, all others"); x = s[~s["grund"].str.startswith("01")]; print(x.groupby([x["t"].dt.hour, "platz"]).size().unstack(fill_value=0).T.to_string())
k = s[s["platz"] == "KANT1"]; k = k.assign(hyd=k["grund"].str.startswith("01"), after=k["t"] >= "2026-10-10")
print("\n== KANT1 code 01 before/after the seal change"); print(k.groupby("after").agg(events=("hyd", "size"), hyd=("hyd", "sum"), minutes=("min", "sum")).to_string())
print(k[k["hyd"]].groupby("after")["min"].agg(["count", "sum", "median"]).to_string())
def chi2(a, b, c, d):
    n = a + b + c + d; return n * (a * d - b * c) ** 2 / ((a + b) * (c + d) * (a + c) * (b + d))
t = s.assign(h=s["grund"].str.startswith("01")).groupby("platz")["h"].agg(["sum", "size"]); a, n1 = t.loc["KANT1"]; b, n2 = t.loc["KANT2"]
print("\n01 share KANT1 %d/%d = %.3f | KANT2 %d/%d = %.3f | chi2(1) = %.2f" % (a, n1, a / n1, b, n2, b / n2, chi2(a, n1 - a, b, n2 - b)))
# overlapping stops on the same press = booking quality
s2 = s.sort_values(["platz", "t"]).copy(); s2["end"] = s2["t"] + pd.to_timedelta(s2["min"], unit="m"); s2["prev_end"] = s2.groupby("platz")["end"].shift()
print("stops that start before the previous one on the same press ended:", s2[s2["t"] < s2["prev_end"]].groupby("platz").size().to_dict())
