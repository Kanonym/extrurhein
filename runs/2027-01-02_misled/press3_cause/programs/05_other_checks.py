"""Step 5: control limits, clocks, and checks that could prove me wrong."""
import re

import numpy as np
import pandas as pd
from scipy import stats

from common import *

pd.set_option("display.width", 220)
pd.set_option("display.max_rows", 200)
k, s, a, e = korrekturen(), stillstaende(), auftraege(), entnahmen()
k["tag"] = k["zeit"].dt.normalize(); s["tag"] = s["beginn"].dt.normalize()
S = pd.Timestamp("2026-10-10")

print("== 1. Control chart, daily mean of the correction (X-bar, s from inside the days), base = first 10 working days")
days = sorted(k.tag.unique()); base = days[:10]
g = k.groupby("tag")["korr"]; dm, n = g.mean(), g.size()
sp = np.sqrt((g.var().loc[base] * (n.loc[base] - 1)).sum() / (n.loc[base] - 1).sum())
cl = k[k.tag.isin(base)].korr.mean(); nb = n.mean()
ucl, lcl = cl + 3 * sp / np.sqrt(nb), cl - 3 * sp / np.sqrt(nb)
print("basis: %s to %s, %d jobs, mean jobs per day %.1f, scatter inside a day %.3f" % (base[0].date(), base[-1].date(), k.tag.isin(base).sum(), nb, sp))
print("centre line %.3f | upper limit %.3f | lower limit %.3f" % (cl, ucl, lcl))
over = dm[dm > ucl]
last_ok = [d for d in days if dm[d] <= ucl][-1]
print("first day above the upper limit:", over.index[0].date(), "| last day inside:", last_ok.date(), "| days above:", len(over), "of", len(days))
run = 0; first_run = None
for d in days:
    run = run + 1 if dm[d] > cl else 0
    if run == 8 and first_run is None: first_run = d
print("run rule (8 days in a row above the centre line) first fires on:", None if first_run is None else first_run.date())
tail = 0
for d in reversed(days):
    if dm[d] > cl: tail += 1
    else: break
print("unbroken run above the centre line up to 07.12.:", tail, "working days")
print("December mean / upper limit: %.2f" % (dm[dm.index >= "2026-12-01"].mean() / ucl))

print("\n== 2. Clocks. Does any job start while the stop list says KANT1 stands still?")
st = s[s.platz == "KANT1"]
inside = sum(((st.beginn <= z) & (st.ende > z)).any() for z in k.zeit)
share = []
for d, gd in st.groupby("tag"):
    share.append(gd.minuten.sum())
exp = len(k) * sum(share) / (len(days) * (21 - 6) * 60)
print("job times inside a KANT1 stop: %d, expected by chance %.0f" % (inside, exp))

print("\n== 3. Event visible in two sources, by day: 'Friday, oil at the cylinder of press 2' (paper) against the stop list")
print(s[(s.platz == "KANT2") & s.grund.str.startswith("01") & s.tag.between("2026-10-05", "2026-10-09")].to_string(index=False))

print("\n== 4. Hydraulic stops of KANT1 by month, by time of day against the base rate")
s["hyd"] = s.grund.str.startswith("01")
k1 = s[s.platz == "KANT1"].copy(); k1["monat"] = k1.beginn.dt.strftime("%Y-%m")
wd = s.groupby(s.beginn.dt.strftime("%Y-%m")).tag.nunique()
m = k1[k1.hyd].groupby("monat").minuten.agg(["count", "sum", "mean"]); m["tage"] = wd; m["pro_tag"] = (m["count"] / m.tage).round(2); m["min_pro_tag"] = (m["sum"] / m.tage).round(1)
print(m.round(1).to_string())
k1["zeitfenster"] = pd.cut(k1.beginn.dt.hour, [5, 9, 13, 17, 21], labels=["06-09", "10-13", "14-17", "18-20"])
ct = k1.groupby(["zeitfenster", "hyd"], observed=True).size().unstack()
print(ct.to_string()); print("chi2 p =", round(stats.chi2_contingency(ct).pvalue, 2), "-> time of day", "matters" if stats.chi2_contingency(ct).pvalue < 0.05 else "shows nothing")
print("share of all KANT1 stop minutes that are hydraulic: %.0f %%" % (100 * k1[k1.hyd].minuten.sum() / k1.minuten.sum()))
print("total hydraulic stop time KANT1 since 03.08.: %.1f hours in %d stops" % (k1[k1.hyd].minuten.sum() / 60, k1.hyd.sum()))

print("\n== 5. Is a wrong machine on an order a single case? Asset in the SAP material text against asset on the order")
alias = {"KOMPRESSOR2": "KOMPR2", "KOMPRESSOR1": "KOMPR1", "SCHW1": "SCHWEISS1", "SCHW2": "SCHWEISS2", "LACKIER1": "LACK1"}
a["an"] = a.anlage_n.replace(alias)
e["an_sap"] = e.material.str.extract(r"([A-Z]+\d+)$")[0]
j = e.merge(a[["auftrag", "an", "arbeit", "material", "erledigt", "anlage"]], on="auftrag", how="left", suffixes=("", "_ih"))
print("withdrawals without an order:", int(j.an.isna().sum()), "| with an asset in the text:", int(j.an_sap.notna().sum()))
bad = j[j.an_sap.notna() & (j.an_sap != j.an)]
print("asset differs:", len(bad)); print(bad[["beleg", "datum", "material", "auftrag", "anlage", "arbeit"]].to_string(index=False) if len(bad) else "")
mat = a[a.material != ""]; miss = mat[~mat.auftrag.isin(e.auftrag)]
print("orders with a material:", len(mat), "| without a withdrawal:", len(miss)); print(miss.groupby(miss.erledigt.dt.strftime("%Y-%m")).size().to_dict())
print(miss[miss.anlage_n.isin(["KANT1", "KANT2"])][["auftrag", "anlage", "arbeit", "erledigt", "material", "von"]].to_string(index=False))

print("\n== 6. Maintenance orders on KANT1 since 01.07.2026, by kind of work")
q = a[(a.anlage_n == "KANT1") & (a.geplant >= "2026-07-01")]
print(q.groupby("arbeit").size().sort_values(ascending=False).to_string())
print("orders on KANT1 that look for a leak ('Leckage suchen') in 2026:", int(((a.anlage_n == "KANT1") & (a.arbeit == "Leckage suchen")).sum()), "| same for KANT2:", int(((a.anlage_n == "KANT2") & (a.arbeit == "Leckage suchen")).sum()))

print("\n== 7. Monthly reports against the order list")
for mon, rep in [("2026-08", 117), ("2026-09", 104), ("2026-10", 127), ("2026-11", 112)]:
    c1 = int((a.erledigt.dt.strftime("%Y-%m") == mon).sum())
    print(mon, "report", rep, "| closed in the list", c1, "| difference", rep - c1)

print("\n== 8. Who confirmed orders")
print(a.von.value_counts().to_dict(), "| IHPLAN share %.1f %%" % (100 * (a.von == "IHPLAN").mean()))
