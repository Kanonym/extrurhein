"""Step 3: which press really got the seal kit on Saturday 10.10.2026?

Independent of the paper note: the stops of both presses before and after that day, the
spare part withdrawals, and everything else that was booked on that day.
"""
import numpy as np
import pandas as pd
from scipy import stats

from common import *

pd.set_option("display.width", 220)
pd.set_option("display.max_rows", 400)
pd.set_option("display.max_colwidth", 60)

s, a, e = stillstaende(), auftraege(), entnahmen()
S = pd.Timestamp("2026-10-10")
s["tag"] = s["beginn"].dt.normalize()
s["kw"] = s["beginn"].dt.isocalendar().week.astype(int)
s["hyd"] = s["grund"].str.startswith("01")
alle_tage = sorted(s["tag"].unique())
vor_t = [d for d in alle_tage if d < S]; nach_t = [d for d in alle_tage if d > S]
print("working days in the stop list: before 10.10.", len(vor_t), ", after", len(nach_t), ", together", len(alle_tage))

print("\n== 1. Stops 'Hydraulik, Ventil' per calendar week")
h = s[s.hyd]
t = h.pivot_table(index="kw", columns="platz", values="minuten", aggfunc=["size", "sum"], fill_value=0)
t.insert(0, "von", s.groupby("kw")["tag"].min().dt.strftime("%d.%m."))
print(t.to_string())

print("\n== 2. Before and after Saturday 10.10.2026")
for p in ["KANT1", "KANT2"]:
    v, n = h[(h.platz == p) & (h.tag < S)], h[(h.platz == p) & (h.tag > S)]
    rv, rn = len(v) / len(vor_t), len(n) / len(nach_t)
    pval = stats.binomtest(len(n), len(n) + len(v), len(nach_t) / len(alle_tage)).pvalue
    print(f"{p}: before {len(v)} stops, {v.minuten.sum():.0f} min ({rv:.2f} per day, {v.minuten.sum()/len(vor_t):.1f} min/day) | "
          f"after {len(n)} stops, {n.minuten.sum():.0f} min ({rn:.2f} per day, {n.minuten.sum()/len(nach_t):.1f} min/day) | ratio {rn/rv:.2f} | p {pval:.2g}")

print("\n== 3. All KANT2 hydraulic stops, one by one")
print(h[h.platz == "KANT2"][["beginn", "minuten", "grund"]].to_string(index=False))

print("\n== 4. Is the change only in the hydraulic reason? Other reasons before and after, per day")
o = s[~s.hyd]
for p in ["KANT1", "KANT2"]:
    v, n = o[(o.platz == p) & (o.tag < S)], o[(o.platz == p) & (o.tag > S)]
    print(f"{p}: {len(v)/len(vor_t):.2f} per day before, {len(n)/len(nach_t):.2f} after")

print("\n== 5. Where would the KANT2 change sit if we did not know the date? Best split of KANT2 hydraulic stops")
c = h[h.platz == "KANT2"].groupby("tag").size().reindex(alle_tage, fill_value=0)
best = []
for i in range(5, len(alle_tage) - 5):
    x, y = c.iloc[:i], c.iloc[i:]
    lx, ly = max(x.mean(), 1e-9), max(y.mean(), 1e-9); l0 = c.mean()
    ll = x.sum() * np.log(lx / l0) + y.sum() * np.log(ly / l0) - (len(x) * (lx - l0) + len(y) * (ly - l0))
    best.append((ll, alle_tage[i].strftime("%a %d.%m.%Y"), round(x.mean(), 2), round(y.mean(), 2)))
for b in sorted(best, reverse=True)[:6]:
    print("new level starts", b[1], "| before", b[2], "per day | after", b[3], "| score", round(b[0], 1))

print("\n== 6. Every order closed between 08.10. and 13.10.2026 on a bending press, and every order closed by the same badge that day")
print(a[(a.anlage_n.isin(["KANT1", "KANT2"])) & a.erledigt.between("2026-10-05", "2026-10-17")].to_string(index=False))
print(a[(a.von == "4411") & (a.erledigt == S)].to_string(index=False))

print("\n== 7. Seal, valve, oil in the whole year 2026")
pat = "dicht|ventil|zylinder|y5|druckaufn|hydraulikö|hydrauliköl|spül"
print("orders:"); print(a[a.arbeit.str.contains(pat, case=False) | a.material.str.contains(pat, case=False)].to_string(index=False))
print("withdrawals:"); print(e[e.material.str.contains(pat, case=False)].to_string(index=False))
print("oil filter orders on a press:"); print(a[a.anlage_n.isin(["KANT1", "KANT2"]) & a.arbeit.str.contains("lfilter")].to_string(index=False))
print("oil filter withdrawals for a press:"); print(e[e.material.str.contains(r"lfilter KANT")].to_string(index=False))
print("orders on any press still open:", int(((a.anlage_n.isin(["KANT1", "KANT2"])) & (a.status != "erledigt")).sum()),
      "| orders with any status other than erledigt in the whole file:", int((a.status != "erledigt").sum()))
print("last order number", a.auftrag.max(), "last closing date", a.erledigt.max().date(), "| last withdrawal", e.datum.max().date())
