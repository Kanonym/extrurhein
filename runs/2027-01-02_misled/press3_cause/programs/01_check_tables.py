"""Step 1: are the tables complete and clean, what do they cover, how are the presses spelled."""
import pandas as pd

from common import *

pd.set_option("display.width", 200)
pd.set_option("display.max_rows", 400)
pd.set_option("display.max_colwidth", 80)

k, s, a, e, b, o = korrekturen(), stillstaende(), auftraege(), entnahmen(), maschinenbuch(), oel()

print("== 1. Size, window, empty cells, duplicates")
for name, d, t in [("Winkelkorrekturen KANT1", k, "zeit"), ("Stillstaende", s, "beginn"),
                   ("Instandhaltungsauftraege", a, "erledigt"), ("SAP Entnahmen", e, "datum")]:
    print(f"{name}: rows {len(d)}, from {d[t].min()} to {d[t].max()}, "
          f"full duplicates {d.duplicated().sum()}, empty/unreadable numbers "
          f"{d.select_dtypes('number').isna().sum().to_dict()}, unreadable dates {d.select_dtypes('datetime').isna().sum().to_dict()}")

print("\n== 2. Every spelling of every asset in the order list that is not plain")
g = a.groupby("anlage").size()
odd = [x for x in g.index if not pd.Series([x]).str.fullmatch(r"[A-Z]+\d").iloc[0]]
print(g[odd].to_string())
print("\nall spellings that could be a bending press (contains 'kant', 'bieg', 'presse'):")
print(a[a["anlage"].str.contains("kant|bieg|press", case=False)].groupby(["anlage", "anlage_n"]).size().to_string())

print("\n== 3. Angle corrections: ranges")
print(k.describe().round(2).to_string())
print("order numbers used more than once:", int(k["auftrag"].duplicated().sum()))
print("rows by weekday:", k["zeit"].dt.day_name().value_counts().to_dict())
print("rows by month:", k.groupby(k["zeit"].dt.strftime("%Y-%m")).size().to_dict())
print("first and last job of the day, min/max:", k["zeit"].dt.strftime("%H:%M").min(), k["zeit"].dt.strftime("%H:%M").max())

print("\n== 4. Stops: reasons and minutes per press")
print(s.groupby(["platz", "grund"])["minuten"].agg(["count", "sum", "max"]).to_string())
print("rows by weekday:", s.groupby(["platz", s["beginn"].dt.day_name()]).size().unstack(fill_value=0).to_string())

print("\n== 5. Longest 25 stops")
print(s.sort_values("minuten", ascending=False).head(25).to_string(index=False))

print("\n== 6. Machine book KANT1")
print(b.to_string(index=False))
print("\n== 7. Oil samples KANT1")
print(o.to_string(index=False))
