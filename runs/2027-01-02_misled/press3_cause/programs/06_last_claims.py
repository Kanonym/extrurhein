"""Step 6: the remaining claims for the answer, each with its query, and start values for the hand correction."""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from common import *

pd.set_option("display.width", 220)
k, s, a, e, b = korrekturen(), stillstaende(), auftraege(), entnahmen(), maschinenbuch()
k["tag"] = k["zeit"].dt.normalize()

print("== 1. Absences, each with the query that returned nothing")
hyd = "dicht|ventil|y5|zylinder|hydrauliköl|spülen|druckaufn"
q = a[a.anlage_n.isin(["KANT1", "KANT2"]) & a.arbeit.str.contains(hyd, case=False)]
print("orders on KANT1/KANT2, work contains '%s': %d ->" % (hyd, len(q)), q.auftrag.tolist())
q = a[a.anlage_n.isin(["KANT1", "KANT2"]) & (a.geplant > "2026-10-10") & a.arbeit.str.contains(hyd, case=False)]
print("same, planned after 10.10.2026:", len(q))
q = e[e.material.str.contains("dichtungssatz", case=False)]
print("withdrawals, material contains 'Dichtungssatz': %d ->" % len(q), q[["beleg", "datum", "auftrag", "menge"]].to_dict("records"))
q = e[e.material.str.contains("ventil|y5", case=False)]
print("withdrawals, material contains 'Ventil' or 'Y5':", len(q))
print("machine book, entry contains 'Ventil' or 'Y5':", int(b.eintrag.str.contains("ventil|y5", case=False).sum()))
q = a[a.anlage_n.isin(["KANT1", "KANT2"]) & a.arbeit.str.contains("Jahreswartung")]
print("yearly service orders on KANT1/KANT2:", len(q), "| in the whole list:", int((a.arbeit == "Jahreswartung").sum()), "on", a[a.arbeit == "Jahreswartung"].anlage_n.nunique(), "assets")
print("movement types in the SAP list:", e.bewegung.unique().tolist(), "-> receipts, stock and purchase orders are not in it")
print("columns of the order list:", list(pd.read_csv(F_IH, sep=";", encoding=ENC, nrows=0).columns), "-> no remark column")

print("\n== 2. Events of KANT1 that stand in the machine book and in the system (day level check of the two sources)")
for d, txt in [("2026-01-21", "Lichtschranke ersetzen"), ("2026-06-16", "Ölfilter wechseln")]:
    r = a[(a.anlage_n == "KANT1") & (a.erledigt == d) & (a.arbeit == txt)]
    print(d, "book:", b[b.datum == d].eintrag.tolist(), "| system:", r[["auftrag", "arbeit"]].values.tolist())

print("\n== 3. Evening against morning at the same force, today")
k["t"] = (k["zeit"] - pd.Timestamp("2026-12-08")).dt.total_seconds() / 86400 / 7
k["F"] = k["kraft"] / 1000
k["O"] = (k["oel"] - 40) / 10
neu = k[k.zeit >= "2026-11-02"]
m = smf.ols("korr ~ t + F * O + t:F", neu).fit()
oil_m, oil_a = k[k.zeit.dt.hour.between(6, 9)].oel.mean(), k[k.zeit.dt.hour.between(18, 20)].oel.mean()
p = lambda kraft, oel, t=0.3: float(m.predict(pd.DataFrame({"t": [t], "F": [kraft / 1000], "O": [(oel - 40) / 10]})).iloc[0])
print("oil 06-09 h %.0f C, 18-20 h %.0f C" % (oil_m, oil_a))
for kr in [400, 800, 1200, 1500]:
    print(kr, "kN: morning %.2f, evening %.2f, difference %.2f deg" % (p(kr, oil_m), p(kr, oil_a), p(kr, oil_a) - p(kr, oil_m)))

print("\n== 4. Start values for the hand correction, week of 08.12.2026 (model on all jobs since 02.11.)")
print("jobs used", len(neu), "| R2 %.3f | scatter %.3f deg" % (m.rsquared, np.sqrt(m.scale)))
tr, te = k[(k.zeit >= "2026-10-26") & (k.zeit < "2026-11-30")], k[k.zeit >= "2026-11-30"]
mt = smf.ols("korr ~ t + F * O + t:F", tr).fit(); err = te.korr - mt.predict(te)
print("test: fitted on 26.10.-29.11., then checked on %d new jobs from 30.11. to 07.12.: mean miss %+.3f, mean size of miss %.3f, 95%% within %.2f deg"
      % (len(te), err.mean(), err.abs().mean(), err.abs().quantile(0.95)))
tab = pd.DataFrame({f"{o} C": [round(p(f, o), 2) for f in [400, 600, 800, 1000, 1200, 1500]] for o in [32, 40, 48]}, index=[400, 600, 800, 1000, 1200, 1500])
tab.index.name = "kN"; print(tab.to_string())
print("force range used:", neu.kraft.min(), "-", neu.kraft.max(), "kN | oil range:", neu.oel.min(), "-", neu.oel.max(), "C")
print("jobs above 1400 kN:", int((neu.kraft > 1400).sum()))

print("\n== 5. Growth per month today, and where it stands on 19.01.2027 if nothing changes (straight line of the last five weeks)")
g = k[k.zeit >= "2026-11-02"].copy()
f2 = smf.ols("korr ~ t + F + O", g).fit()
print("growth %.3f deg per week at the average job" % f2.params["t"])
ave = {"F": g.F.mean(), "O": 0.0}
print("average job on 08.12.: %.2f, on 19.01.2027: %.2f deg" % (f2.params["Intercept"] + f2.params["F"] * ave["F"], f2.params["Intercept"] + f2.params["F"] * ave["F"] + f2.params["t"] * 6))

print("\n== 6. KANT2, last hydraulic stops (before thick sheet is moved there)")
h2 = s[(s.platz == "KANT2") & s.grund.str.startswith("01")]
print(h2.tail(3)[["beginn", "minuten"]].to_string(index=False))
print("longer than 30 min since 03.08.:", h2[h2.minuten >= 30][["beginn", "minuten"]].values.tolist())
