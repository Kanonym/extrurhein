"""Step 8: every number that the report or the reply states, computed once and written to figures.json.
The report builder reads the values from there, so no number is typed by hand.
"""
import json

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

from common import *

k, s, a, e, b, o = korrekturen(), stillstaende(), auftraege(), entnahmen(), maschinenbuch(), oel()
S = pd.Timestamp("2026-10-10")
k["tag"] = k.zeit.dt.normalize(); s["tag"] = s.beginn.dt.normalize()
k["monat"] = k.zeit.dt.strftime("%Y-%m"); s["monat"] = s.beginn.dt.strftime("%Y-%m")
s["hyd"] = s.grund.str.startswith("01")
days = sorted(s.tag.unique())
F = {}; ROWS = []
KORR, STILL, IH, SAP, BUCH, OEL = ("Angle corrections KANT1", "Stops KANT1/KANT2", "Maintenance orders 2026",
                                   "SAP withdrawals 2026", "Machine book KANT1", "Oil samples KANT1")


def put(key, value, label, shown, source, query):
    F[key] = value
    ROWS.append([label, shown, source, query])


# --- angle error
put("jobs", len(k), "Jobs in the file", f"{len(k)}", KORR, "all rows, one order number each")
put("days", len(days), "Working days covered", f"{len(days)}", KORR, "3 Aug to 7 Dec 2026, Monday to Friday")
mon = k.groupby("monat").korr.agg(["mean", "size"])
for m, n in zip(mon.index, ["aug", "sep", "oct", "nov", "dec"]):
    F["err_" + n], F["n_" + n] = float(mon["mean"][m]), int(mon["size"][m])
ROWS.append(["Mean correction Aug / Sep / Oct / Nov / 1-7 Dec", " / ".join(f"{v:.2f}" for v in mon["mean"]) + " degrees", KORR, "mean per month, n = " + " / ".join(map(str, mon["size"]))])
fw = k[k.zeit < "2026-08-10"]; put("err_first", float(fw.korr.mean()), "Mean correction, first week", f"{fw.korr.mean():.2f} degrees", KORR, f"3 to 7 Aug, n = {len(fw)}")
oa = k[k.tag.between("2026-08-17", "2026-08-21")]; put("err_oilaug", float(oa.korr.mean()), "Mean correction in the week of the 17 Aug oil sample", f"{oa.korr.mean():.2f} degrees", KORR, f"17 to 21 Aug, n = {len(oa)}")
v, n = k[k.tag.between("2026-10-05", "2026-10-09")], k[k.tag.between("2026-10-12", "2026-10-16")]
F["wk_before"], F["wk_after"] = float(v.korr.mean()), float(n.korr.mean())
ROWS.append(["Mean correction in the week before / after 10 Oct", f"{v.korr.mean():.2f} / {n.korr.mean():.2f} degrees", KORR,
             f"5-9 Oct n = {len(v)}, 12-16 Oct n = {len(n)}; force {v.kraft.mean():.0f} / {n.kraft.mean():.0f} kN, oil {v.oel.mean():.0f} / {n.oel.mean():.0f} °C"])
k["t"] = (k.zeit - k.zeit.min()).dt.total_seconds() / 86400 / 30.4375
k["f"] = k.kraft / 1000 - (k.kraft / 1000).mean(); k["w"] = (k.oel - k.oel.mean()) / 10
k["nach"] = (k.zeit > S).astype(int); k["t10"] = k.t - (S - k.zeit.min()).total_seconds() / 86400 / 30.4375
r = smf.ols("korr ~ t10 * nach + t10:f + t10:w + f + w", k).fit(cov_type="cluster", cov_kwds={"groups": k.tag.astype("int64")})
ci = r.conf_int().loc["nach"]; F["jump"], F["jump_lo"], F["jump_hi"] = float(r.params["nach"]), float(ci[0]), float(ci[1])
ROWS.append(["Jump on 10 Oct at equal force and oil temperature", f"{F['jump']:+.2f} degrees (95 % range {F['jump_lo']:+.2f} to {F['jump_hi']:+.2f})", KORR, "straight line before and after 10 Oct, all jobs"])
eff = {}
for m, g in k.groupby("monat"):
    q = smf.ols("korr ~ kraft + oel + t", g).fit(); eff[m] = (q.params["kraft"] * 1000, q.params["oel"] * 10)
F["eff_force"] = [round(x[0], 2) for x in eff.values()]; F["eff_oil"] = [round(x[1], 2) for x in eff.values()]
ROWS.append(["Extra error per 1,000 kN, Aug to Dec", " / ".join(f"{x:.2f}" for x in F["eff_force"]) + " degrees", KORR, "one model per month: force, oil temperature, date"])
ROWS.append(["Extra error per 10 °C oil, Aug to Dec", " / ".join(f"{abs(x):.2f}" for x in F["eff_oil"]) + " degrees", KORR, "same models"])
q = smf.ols("korr ~ t * (f + w)", k).fit(); put("r2", float(q.rsquared), "Share of the variation explained by date, force and oil temperature", f"{100 * q.rsquared:.0f} %", KORR, "one model over all jobs")
nov = k[k.monat == "2026-11"]; lo, hi = nov[nov.kraft <= 500], nov[nov.kraft > 1100]
F["nov_lo"], F["nov_hi"] = float(lo.korr.mean()), float(hi.korr.mean())
ROWS.append(["November: mean correction up to 500 kN / over 1,100 kN", f"{lo.korr.mean():.2f} / {hi.korr.mean():.2f} degrees", KORR, f"n = {len(lo)} / {len(hi)}"])
g = k[k.zeit >= "2026-10-01"].copy(); g["spaet"] = (g.zeit.dt.hour >= 14).astype(int)
q = smf.ols("korr ~ t * (f + w) + spaet", g).fit(); put("late", float(q.params["spaet"]), "Late shift at equal force, date and oil temperature", f"{q.params['spaet']:+.2f} degrees", KORR, "jobs from 1 Oct, from 14:00 against before")

# --- control chart
kd = sorted(k.tag.unique()); base = kd[:10]; gg = k.groupby("tag").korr; dm, nn = gg.mean(), gg.size()
sp = float(np.sqrt((gg.var().loc[base] * (nn.loc[base] - 1)).sum() / (nn.loc[base] - 1).sum())); cl = float(k[k.tag.isin(base)].korr.mean())
ucl, lcl = cl + 3 * sp / np.sqrt(nn.mean()), cl - 3 * sp / np.sqrt(nn.mean()); F.update(cl=cl, ucl=float(ucl), lcl=float(lcl))
above = dm[dm > ucl]; last_in = [d for d in kd if dm[d] <= ucl][-1]
run, fire = 0, None
for d in kd:
    run = run + 1 if dm[d] > cl else 0
    if run == 8 and fire is None: fire = d
F["spc_first"], F["spc_last_in"] = above.index[0].strftime("%-d %b"), last_in.strftime("%-d %b")
ROWS += [["Control chart: centre line", f"{cl:.3f} degrees", KORR, "daily mean, base 3-14 Aug"],
         ["Control chart: upper control limit", f"{ucl:.3f} degrees", KORR, "centre + 3 x scatter inside a day / root of jobs per day"],
         ["Control chart: lower control limit", f"{lcl:.3f} degrees", KORR, "same, minus"],
         ["Control chart: basis", f"X-bar per day, {int(k.tag.isin(base).sum())} jobs on 10 days", KORR, f"{nn.mean():.1f} jobs per day, scatter inside a day {sp:.3f}"],
         ["Control chart: rules", f"first day above the limit {F['spc_first']}; every day since {(last_in + pd.Timedelta(days=1)).strftime('%-d %b')}; 8 days above centre first on {fire.strftime('%-d %b')}", KORR, f"{len(above)} of {len(kd)} days above the upper limit"]]

# --- hours and intervals
H, D = 11504, pd.Timestamp("2026-12-07"); T0 = pd.Timestamp("2024-01-01")
x = np.array([(d - T0).days for d in list(b.datum) + [D]], float); y = np.array(list(b.stunden) + [H], float)
hrs = lambda d: float(np.interp((pd.Timestamp(d) - T0).days, x, y)); dat = lambda h: T0 + pd.Timedelta(days=float(np.interp(h, y, x)))
rate = (H - 11018) / 68
F.update(h_now=H, seal_age=H - 6912, seal_over=H - 6912 - 4000, seal_limit=dat(10912).strftime("%-d %b"), seal_aug=hrs("2026-08-03") - 6912,
         seal_sys=H - hrs(S), oil_age=H - 7688, oil_left=7688 + 4000 - H, filt_age=H - 10442, filt_over=H - 10442 - 1000,
         filt_nov=hrs("2026-11-09") - 10442, filt_limit=dat(11442).strftime("%-d %b"))
ROWS += [["Age of the piston seals on KANT1", f"{F['seal_age']:,} h, {F['seal_over']} h over the interval of 4,000 h", BUCH + " + note of 7 Dec", "11,504 h minus 6,912 h (12 Nov 2024)"],
         ["Seals reached 4,000 h", f"about {F['seal_limit']} 2026", BUCH, "straight line between two readings"],
         ["Seal age on 3 Aug 2026", f"about {F['seal_aug']:,.0f} h", BUCH, "straight line between two readings"],
         ["Seal age if the system were right", f"about {F['seal_sys']:,.0f} h", BUCH, "change on 10 Oct 2026"],
         ["Age of the hydraulic oil", f"{F['oil_age']:,} h, {F['oil_left']} h left of 4,000 h", BUCH, "11,504 h minus 7,688 h (18 Mar 2025)"],
         ["Age of the oil filter", f"{F['filt_age']:,} h, {F['filt_over']} h over the interval of 1,000 h", BUCH, "11,504 h minus 10,442 h (16 Jun 2026)"],
         ["Filter age at the bad oil sample of 9 Nov", f"about {F['filt_nov']:,.0f} h", BUCH, "straight line between two readings"]]
ROWS.append(["Oil samples 11 May / 17 Aug / 9 Nov", " / ".join(o.iso), OEL, "manual 9.4, sign of a worn valve: worse than 20/18/15"])

# --- which press
kit = e[e.material.str.contains("dichtungssatz", case=False)]
so = a[a.anlage_n.isin(["KANT1", "KANT2"]) & a.arbeit.str.contains("dicht|ventil|y5|zylinder|hydrauliköl|druckaufn", case=False)]
nr = a.auftrag.str.extract(r"(\d+)$")[0].astype(int)
put("kits", len(kit), "Seal kits withdrawn in 2026", f"{len(kit)} (document {kit.beleg.iloc[0]}, {kit.datum.iloc[0].strftime('%-d %b')})", SAP, "material contains 'Dichtungssatz'")
put("seal_orders", len(so), "Orders on KANT1 or KANT2 for seals, valve, cylinder, hydraulic oil or sensor", f"{len(so)} ({', '.join(so.auftrag)})", IH, "work contains dicht, ventil, y5, zylinder, hydrauliköl, druckaufn")
put("orders_after", int((so.geplant > S).sum()), "Same, planned after 10 Oct", f"{int((so.geplant > S).sum())}", IH, "same words")
put("open_orders", int((a.status != 'erledigt').sum()), "Open orders / missing order numbers", f"{int((a.status != 'erledigt').sum())} / {nr.max() - nr.min() + 1 - nr.nunique()}", IH, f"{len(a)} rows, IH-26-0001 to {a.auftrag.max()}")
hy = s[s.hyd]; wd = s.groupby("monat").tag.nunique()
hm = (hy[hy.platz == "KANT1"].groupby("monat").size() / wd); F["hyd_month"] = [round(float(z), 1) for z in hm]
ROWS.append(["KANT1 hydraulic stops per working day, Aug to Dec", " / ".join(f"{z:.1f}" for z in hm), STILL, "reason 01; December has 5 days"])
h1 = hy[hy.platz == "KANT1"]; F["hyd_h"], F["hyd_n"] = float(h1.minuten.sum() / 60), len(h1)
ROWS.append(["KANT1 stop time for hydraulics since 3 Aug", f"{F['hyd_h']:.1f} h in {F['hyd_n']} stops", STILL, "reason 01"])
nv, nn2 = sum(d < S for d in days), sum(d > S for d in days)
for p in ["KANT1", "KANT2"]:
    u = hy[hy.platz == p]; x1, x2 = int((u.tag < S).sum()), int((u.tag > S).sum())
    F[p + "_b"], F[p + "_a"] = x1 / nv, x2 / nn2; pv = stats.binomtest(x2, x1 + x2, nn2 / (nv + nn2)).pvalue
    ROWS.append([f"{p} hydraulic stops per working day before / after 10 Oct", f"{x1 / nv:.2f} / {x2 / nn2:.2f}", STILL, f"{x1} in {nv} days, {x2} in {nn2} days; " + ("p below 0.001" if pv < 0.001 else f"p = {pv:.2f}")])
wk = hy[(hy.platz == "KANT2") & hy.tag.between("2026-10-05", "2026-10-09")]
ROWS.append(["KANT2 hydraulic stops in the week of 5 Oct", f"{len(wk)} ({wk.beginn.iloc[0].strftime('%a %-d %b, %H:%M')}, {wk.minuten.iloc[0]:.0f} min)", STILL, "reason 01, 5-9 Oct"])
l2 = hy[(hy.platz == "KANT2")].iloc[-1]; F["k2_last"] = [l2.beginn.strftime("%H:%M"), int(l2.minuten)]
ROWS.append(["Last hydraulic stop of KANT2", f"{l2.beginn.strftime('%-d %b, %H:%M')}, {l2.minuten:.0f} min", STILL, "longest since the 40 min of 5 Aug"])
al = {"KOMPRESSOR2": "KOMPR2", "KOMPRESSOR1": "KOMPR1", "SCHW1": "SCHWEISS1", "SCHW2": "SCHWEISS2", "LACKIER1": "LACK1"}
j = e.merge(a.assign(an=a.anlage_n.replace(al))[["auftrag", "an"]], on="auftrag", how="left"); j["sap"] = j.material.str.extract(r"([A-Z]+\d+)$")[0]
mit = j[j.sap.notna()]; ohne = j[j.sap.isna()]; assert "Dichtungssatz KANT 170" in ohne.material.tolist()
ROWS.append(["Withdrawals whose machine differs from the order", f"{int((mit.sap != mit.an).sum())} of {len(mit)}", SAP + " + orders", f"{len(ohne)} of {len(j)} name no machine, one of them is the seal kit"])
ROWS.append(["Yearly service orders (Jahreswartung) on KANT1 / KANT2", f"{int(((a.arbeit == 'Jahreswartung') & a.anlage_n.isin(['KANT1', 'KANT2'])).sum())}", IH, f"{int((a.arbeit == 'Jahreswartung').sum())} in the list on {a[a.arbeit == 'Jahreswartung'].anlage_n.nunique()} other machines"])

# --- start values for the hand correction
neu = k[k.zeit >= "2026-11-02"].copy(); z = pd.Timestamp("2026-12-08")
for d in (neu,):
    d["T"], d["FF"], d["OO"] = (d.zeit - z).dt.total_seconds() / 604800, d.kraft / 1000, (d.oel - 40) / 10
mm = smf.ols("korr ~ T + FF * OO + T:FF", neu).fit()
pr = lambda f, w: float(mm.predict(pd.DataFrame({"T": [0.3], "FF": [f / 1000], "OO": [(w - 40) / 10]})).iloc[0])
h_ = k.zeit.dt.hour; typ = [round(float(k[h_.between(a_, b_)].oel.mean())) for a_, b_ in ((6, 9), (12, 14), (18, 20))]; F["start_oil"] = typ
ROWS.append(["Usual oil temperature 06-09 h / 12-14 h / 18-20 h", " / ".join(map(str, typ)) + " °C", KORR, "mean over all jobs"])
F["start"] = {str(f): [f"{pr(f, w):.1f}" for w in typ] for f in (400, 600, 800, 1000, 1200, 1500)}
tr = k[(k.zeit >= "2026-10-26") & (k.zeit < "2026-11-30")].copy(); te = k[k.zeit >= "2026-11-30"].copy()
for d in (tr, te):
    d["T"], d["FF"], d["OO"] = (d.zeit - z).dt.total_seconds() / 604800, d.kraft / 1000, (d.oel - 40) / 10
er = te.korr - smf.ols("korr ~ T + FF * OO + T:FF", tr).fit().predict(te); F["miss"], F["miss95"], F["n_test"] = float(er.abs().mean()), float(er.abs().quantile(.95)), len(te)
ROWS.append(["Start values: average miss on new jobs", f"{F['miss']:.2f} degrees, 95 % within {F['miss95']:.2f}", KORR, f"fitted on 26 Oct-29 Nov, checked on {len(te)} jobs of 30 Nov-7 Dec"])
gw = smf.ols("korr ~ T + FF + OO", neu).fit(); F["growth"] = float(gw.params["T"])
ROWS.append(["Growth now, average job", f"{F['growth']:.2f} degrees per week", KORR, "jobs since 2 Nov, force and oil held equal"])
ROWS.append(["Offer 8841", f"{11240 + 3620:,} euros", "Offer 8841", "11,240 valve block + 3,620 fitting, flushing, oil"])
F["valve_date"] = (z + pd.Timedelta(weeks=6)).strftime("%-d %B %Y")
F["n_start"] = len(neu); F["start_force"] = [int(neu.kraft.min()), int(neu.kraft.max())]
ROWS.append(["Jobs behind the start values", f"{len(neu)}, {neu.kraft.min():,.0f} to {neu.kraft.max():,.0f} kN", KORR, "2 Nov to 7 Dec 2026"])
F["rows"] = ROWS
json.dump(F, open(SCRATCH / "figures.json", "w"), indent=1, default=str, ensure_ascii=False)
for r_ in ROWS:
    print(" | ".join(r_))
print("\nstart values (degrees) at", F["start_oil"], "C oil:", F["start"])
print("valve ordered on 8 Dec would arrive about", F["valve_date"])
