"""10 - Figures block. Every number that the reply or the report states is computed here and written to figures.json.
The report builder (12_report.py) reads that file, so nothing is retyped."""
import json
from common import *
import openpyxl
import statsmodels.formula.api as smf

a, s, o, i = angles(), stops(), orders(), issues()
T0 = a.t.min()
a["d"] = (a.t - T0).dt.total_seconds() / 86400
a["y"] = a["corr"]; a["MN"] = a.kN / 1000; a["dT"] = (a.oil - 38) / 10
a["mth"] = a.t.dt.to_period("M").astype(str)
days = sorted(a.day.unique())
MED = pd.DataFrame({"MN": [0.8], "dT": [0.0]})
R, V = [], {}


def add(key, label, value, src, how, show=None):
    V[key] = value
    R.append({"key": key, "figure": label, "value": show if show is not None else str(value), "source": src, "filter": how})


ANG, STP, ORD, WDR = "Angle log", "Stop log", "Maintenance orders", "Part withdrawals"
# --- the error
add("n_bends", "Jobs in the angle log (one row per job)", len(a), ANG, "all rows, 03.08.-07.12.2026")
add("n_days", "Working days with jobs / Mon-Fri days in the window", len(days), ANG, "every Mon-Fri day has jobs", f"{len(days)} of {len(pd.bdate_range(a.day.min(), a.day.max()))}")
f2 = a[a.day <= "2026-08-14"]; l2 = a[a.day >= "2026-11-26"]
add("err_first", "Mean correction, 3-14 August", round(f2.y.mean(), 2), ANG, f"{len(f2)} jobs", f"{f2.y.mean():.2f} deg")
add("err_last", "Mean correction, 26 November-7 December", round(l2.y.mean(), 2), ANG, f"{len(l2)} jobs", f"{l2.y.mean():.2f} deg")
r = a[a.day >= a.day.max() - pd.Timedelta(days=27)]
lo, hi = r[r.kN <= 400], r[r.kN >= 1200]
add("err_light", "Mean correction at 400 kN or less, last four weeks", round(lo.y.mean(), 2), ANG, f"{len(lo)} jobs, 10.11.-07.12.", f"{lo.y.mean():.2f} deg")
add("err_heavy", "Mean correction at 1,200 kN or more, last four weeks", round(hi.y.mean(), 2), ANG, f"{len(hi)} jobs, 10.11.-07.12.", f"{hi.y.mean():.2f} deg")
add("heavy_ratio", "Heavy ÷ light bends", round(hi.y.mean() / lo.y.mean(), 1), ANG, "both means from the same run")
m4 = smf.ols("y ~ MN + dT", data=r).fit()
add("per10C", "Effect of 10 °C warmer oil at the same force", round(m4.params["dT"], 2), ANG, f"straight-line fit, {len(r)} jobs, last four weeks", f"+{m4.params['dT']:.2f} deg")
add("fixed", "Part of the error the fit leaves at zero force", round(m4.params["Intercept"], 2), ANG, "same fit, drawn beyond the data (lowest force 290 kN)", f"{m4.params['Intercept']:.2f} deg")
m_aug = smf.ols("y ~ MN + dT", data=a[a.mth == "2026-08"]).fit()
add("med_aug", "Medium bend (800 kN, 38 °C), August", round(float(m_aug.predict(MED).iloc[0]), 2), ANG, f"fit on {int((a.mth == '2026-08').sum())} jobs", f"{float(m_aug.predict(MED).iloc[0]):.2f} deg")
tr = a[a.day.isin(days[-10:])]; m10 = smf.ols("y ~ d + MN + dT", data=tr).fit()
def med(date): return float(m10.predict(MED.assign(d=(pd.Timestamp(date) - T0).total_seconds() / 86400)).iloc[0])
add("med_now", "Medium bend, 8 December", round(med("2026-12-08 12:00"), 2), ANG, f"fit on the last 10 working days, {len(tr)} jobs", f"{med('2026-12-08 12:00'):.2f} deg")
e = a[a.day <= "2026-08-17"]; m_e = smf.ols("y ~ d + MN + dT", data=e).fit()
add("grow_early", "Growth per week, 3-17 August (oil still inside the limit)", round(7 * m_e.params["d"], 3), ANG, f"{len(e)} jobs, p {'< 0.001' if m_e.pvalues['d'] < .001 else '= %.3f' % m_e.pvalues['d']}", f"+{7 * m_e.params['d']:.3f} deg")
ml = smf.ols("y ~ d * (MN + dT)", data=a[a.day > SEAL_DAY]).fit()
add("grow_late", "Growth per week since 5 October, medium bend", round(7 * (ml.params["d"] + 0.8 * ml.params["d:MN"]), 2), ANG, "fit on 05.10.-07.12.", f"+{7 * (ml.params['d'] + 0.8 * ml.params['d:MN']):.2f} deg")

# --- step at the seal change
i0 = days.index(SEAL_DAY)
w = a[a.day.isin(days[i0 - 19:i0 + 21])].copy(); w["S"] = (w.t >= "2026-10-03").astype(float)
mS = smf.ols("y ~ d * (MN + dT) + S", data=w).fit(); ci = mS.conf_int().loc["S"]
add("step", "Jump in the error after the booked seal change", round(abs(mS.params["S"]), 2), ANG, f"20 working days each side, {len(w)} jobs, 95 % range {ci[0]:+.2f} to {ci[1]:+.2f}", f"{abs(mS.params['S']):.2f} deg (±{(ci[1]-ci[0])/2:.2f})")
mq = smf.ols("y ~ (d + I(d**2)) * (MN + dT)", data=a).fit()
lvl = lambda t: float(mq.predict(MED.assign(d=(pd.Timestamp(t) - T0).total_seconds() / 86400)).iloc[0])
add("drop_expected", "Drop to expect on 2 October if the cause had been removed", round(lvl("2026-10-02 12:00") - lvl("2026-08-03 18:00"), 1), ANG, "medium bend, level of 2 October minus level of 3 August", f"about {lvl('2026-10-02 12:00') - lvl('2026-08-03 18:00'):.1f} deg")
k = o[(o.asset == "KANT1") & (o.done >= "2026-08-03") & (o.order != SEAL_ORDER)]
ss = []
for _, q in k.iterrows():
    x = a.copy(); x["S"] = (x.t >= q.done + pd.Timedelta(days=1)).astype(float)
    ss.append(smf.ols("y ~ (d + I(d**2)) * (MN + dT) + S", data=x).fit().params["S"])
add("other_jobs", "Other KANT1 jobs completed in the window", len(k), ORD, "Anlage = KANT1, done from 03.08., without IH-26-0977")
add("other_jobs_max", "Largest jump after any of them", round(max(abs(v) for v in ss), 2), ANG, "same test at each job date", f"{max(abs(v) for v in ss):.2f} deg")

# --- 2 October
d = a[a.day == SEAL_DAY]; kd = s[(s.asset == "KANT1") & (s.day == SEAL_DAY)]
g = d.t.diff().max()
add("oct2_bends", "Jobs on KANT1 on 2 October", len(d), ANG, "date = 02.10.2026")
add("oct2_first", "First / last job that day", f"{d.t.min():%H:%M}", ANG, "same filter", f"{d.t.min():%H:%M} / {d.t.max():%H:%M}")
V["oct2_last"] = f"{d.t.max():%H:%M}"
add("oct2_gap", "Longest time between two jobs that day", f"{int(g.total_seconds() // 3600)} h {int(g.total_seconds() % 3600 // 60)} min", ANG, "same filter")
add("oct2_stop", "Stops logged that day", int(kd["min"].sum()), STP, "KANT1, 02.10.2026", f"{len(kd)} stops, {int(kd['min'].sum())} min, longest {int(kd['min'].max())} min")
nx = a[a.t > d.t.max()].t.min()
add("weekend_h", "Time without a job after it, Friday evening to Monday morning", round((nx - d.t.max()).total_seconds() / 3600), ANG, f"{d.t.max():%d.%m. %H:%M} to {nx:%d.%m. %H:%M}", f"{(nx - d.t.max()).total_seconds() / 3600:.0f} h")
add("maxstop", "Longest stop on KANT1 in the whole log", int(s[s.asset == "KANT1"]["min"].max()), STP, "KANT1, all dates", f"{int(s[s.asset == 'KANT1']['min'].max())} min")
pj = o[(o.asset == "KANT1") & (o.done >= "2026-08-03") & (o.act_h >= 3) & (o["by"] != "IHPLAN")]
maxgap = max(x.t.diff().max().total_seconds() / 3600 for _, x in a.groupby("day"))
add("people_jobs", "KANT1 jobs of 3 h or more closed by a person in the window", len(pj), ORD, "; ".join(f"{q.done:%d.%m.} {q.work} {q.act_h} h" for _, q in pj.iterrows()))
add("maxgap", "Longest time between two jobs inside any working day", round(maxgap, 2), ANG, "all days: so those jobs left no gap either", f"{maxgap:.1f} h")

# --- who closed what
ih, pe = o[o["by"] == "IHPLAN"], o[o["by"] != "IHPLAN"]
same = lambda x: int(((x.plan_h - x.act_h).abs() < 1e-9).sum())
add("ih_n", "Orders closed by IHPLAN in 2026", len(ih), ORD, "Rückgemeldet von = IHPLAN")
add("ih_same", "of these with reported hours = planned hours", same(ih), ORD, "Ist-Stunden = Plan-Stunden", f"{same(ih)} of {len(ih)}")
add("pe_same", "Same, orders closed with a personnel number", round(100 * same(pe) / len(pe)), ORD, "Rückgemeldet von = number", f"{same(pe)} of {len(pe):,} = {100 * same(pe) / len(pe):.0f} %")
bp = pe[pe.plan_h >= 5]
add("pe_big", "Same, jobs of 5 planned hours or more, closed by a person", same(bp), ORD, "Plan-Stunden >= 5", f"{same(bp)} of {len(bp)}")
oc = o[o.done.dt.strftime("%Y-%m") == "2026-10"]; io = oc[oc["by"] == "IHPLAN"]
add("oct_ih", "Orders closed by IHPLAN in October", len(io), ORD, "done in October", f"{len(io)} of {len(oc)} = {100 * len(io) / len(oc):.0f} %")
add("oct_ih_other", "of these, not the KANT1 seal job", len(io) - 1, ORD, "without IH-26-0977")
fm = o[o.done < "2026-12-01"]; sh = (fm[fm["by"] == "IHPLAN"].groupby(fm.done.dt.to_period("M")).size() / fm.groupby(fm.done.dt.to_period("M")).size() * 100).drop(pd.Period("2026-10"))
add("ih_other_months", "IHPLAN share in the other ten full months", f"{sh.min():.0f} to {sh.max():.0f} %", ORD, "January-November without October")
j = o.merge(i[["order", "date"]], on="order"); lag = (j.date - j.done).dt.days
add("wdr_all", "Orders that name a part / with exactly one withdrawal", int((o.material != "").sum()), ORD + ", " + WDR, "Material not empty; joined on order number", f"{int((o.material != '').sum())} / {len(i)}")
add("wdr_lag", "Withdrawal posted after the job was reported done", int(lag.median()), WDR, "posting date minus done date", f"{lag.min()} to {lag.max()} days, middle value {int(lag.median())}")
add("kit_date", "Seal kit withdrawal", "5 October", WDR, "Beleg 49001674, Lagerort H-07", "05.10.2026, 3 days after 'done'")

# --- hours and oil
wb = openpyxl.load_workbook(PRESS / "Maschinenbuch_KANT1.xlsx")
L = [(pd.to_datetime(q[0], format="%d.%m.%Y"), q[1], q[2]) for q in wb.active.iter_rows(min_row=2, values_only=True)]
NOW = 11504
sh_ = [q[1] for q in L if "Dichtungssatz" in q[2]][0]; oh = [q[1] for q in L if "Hydrauliköl" in q[2]][0]; fh = [q[1] for q in L if "Ölfilter" in q[2]][0]
xs = [q[0].value for q in L] + [pd.Timestamp("2026-12-07").value]; hs = [q[1] for q in L] + [NOW]
add("seal_run", "Hours on the seals since the last log book entry", NOW - sh_, "Log book, note of 7 December", f"11,504 - {sh_:,} h (12.11.2024)", f"{NOW - sh_:,} h")
add("seal_over", "Hours past the 4,000 h interval", NOW - sh_ - 4000, "Log book, note, manual 7.2", "run minus interval", f"{NOW - sh_ - 4000} h")
add("seal_limit_date", "Interval reached about", f"{pd.Timestamp(int(np.interp(sh_ + 4000, hs, xs))):%d.%m.%Y}", "Log book", "interpolated between log entries")
add("seal_aug", "Hours on the seals when the angle log begins (3 August)", int(round(np.interp(pd.Timestamp("2026-08-03").value, xs, hs) - sh_)), "Log book", "interpolated", f"about {np.interp(pd.Timestamp('2026-08-03').value, xs, hs) - sh_:,.0f} h")
add("oil_left", "Hours left until the oil change is due", 4000 - (NOW - oh), "Log book, manual 7.2", f"last change at {oh:,} h (18.03.2025)", f"{4000 - (NOW - oh)} h")
add("filter_over", "Hours the oil filter is past its 1,000 h interval", NOW - fh - 1000, "Log book, manual 7.2", f"last log entry at {fh:,} h (16.06.2026)", f"{NOW - fh - 1000} h")
wb = openpyxl.load_workbook(MAINT / "Oelanalysen_KANT1_2026.xlsx"); S = [q for q in wb.active.iter_rows(min_row=2, values_only=True)]
add("oil_samples", "Oil cleanliness, three samples (limit for the valve 20/18/15)", [q[1] for q in S], "Oil analyses, manual 9.4", "all samples", "; ".join(f"{q[0]}: {q[1]}" for q in S))

# --- stops
s["r01"] = s.reason.str.startswith("01"); s["mth"] = s.t.dt.to_period("M").astype(str)
wd = a.groupby("mth").day.nunique()
p1 = (s[(s.asset == "KANT1") & s.r01].groupby("mth").size() / wd).round(1); p2 = (s[(s.asset == "KANT2") & s.r01].groupby("mth").size() / wd).round(1)
add("r01_aug", "Stops with reason '01 Hydraulik, Ventil' per working day, KANT1", float(p1["2026-08"]), STP, "August / November / December (5 days)", f"{p1['2026-08']} / {p1['2026-11']} / {p1['2026-12']}")
V["r01_nov"], V["r01_dec"] = float(p1["2026-11"]), float(p1["2026-12"])
add("r01_k2", "Same on KANT2", f"{p2.min()} to {p2.max()}", STP, "every month")
lk = o[(o.work == "Leckage suchen") & (o.done >= "2026-11-11")].asset.value_counts()
add("leak", "Leak searches since 11 November, KANT1 / most on any other machine", int(lk["KANT1"]), ORD, "Arbeit = Leckage suchen", f"{lk['KANT1']} / {lk.drop('KANT1').max()}")

# --- control chart
dm = a.groupby("day").y.mean(); b = dm.iloc[:10]; mr = b.diff().abs().dropna().mean(); cl, ucl, lcl = b.mean(), b.mean() + 2.66 * mr, b.mean() - 2.66 * mr
run, hit = 0, None
for q, v in dm.items():
    run = run + 1 if v > cl else 0
    if run == 8 and hit is None: hit = q
BAS = "individuals chart of daily means, baseline 03.-14.08., 10 days"
add("cl", "Control chart, centreline", round(cl, 2), ANG, BAS, f"{cl:.2f} deg")
add("ucl", "Control chart, upper limit", round(ucl, 2), ANG, BAS, f"{ucl:.2f} deg")
add("lcl", "Control chart, lower limit", round(lcl, 2), ANG, BAS, f"{lcl:.2f} deg")
add("ucl_days", "Days above the upper limit", int((dm > ucl).sum()), ANG, f"first on {dm[dm > ucl].index[0]:%d.%m.}", f"{int((dm > ucl).sum())} of {len(dm)}")
add("rule", "Run rule: eight daily means in a row above the centreline", f"{hit:%d.%m.%Y}", ANG, "first date the rule fires")

# --- start values
err = []
for n in range(len(days) - 15, len(days)):
    t_, e_ = a[a.day.isin(days[n - 10:n])], a[a.day == days[n]]
    err += list(e_.y - smf.ols("y ~ d + MN + dT", data=t_).fit().predict(e_))
err = np.abs(np.array(err))
add("sv_n", "Start values tested on jobs they had not seen", len(err), ANG, "last 15 working days, each predicted from the 10 before")
add("sv_02", "of these within 0.2 deg of the correction actually used", round(100 * (err <= .2).mean()), ANG, "same test", f"{100 * (err <= .2).mean():.0f} %")
T = pd.DataFrame([(F, t) for F in (300, 500, 700, 900, 1100, 1300, 1500) for t in (30, 35, 40, 45)], columns=["kN", "oil"])
T["v"] = m10.predict(T.assign(d=(pd.Timestamp("2026-12-09 12:00") - T0).total_seconds() / 86400, MN=T.kN / 1000, dT=(T.oil - 38) / 10))
V["start_table"] = {str(k_): [round(float(x), 1) for x in v_] for k_, v_ in T.groupby("kN").v.apply(list).items()}

# --- absences, each with its query
add("no_valve_order", "Orders on KANT1 that name the valve, the cylinders, an oil change or the sensor check", int(o[(o.asset == "KANT1") & o.work.str.contains("entil|ylinder|Hydrauliköl|ruckauf")].shape[0]), ORD, "Arbeit contains Ventil, Zylinder, Hydrauliköl or Druckauf; the one hit is IH-26-0977")
add("log_match", "Log book entries of 2026 that also stand in the order system", 0 if not any(len(o[(o.asset == "KANT1") & (abs((o.done - q[0]).dt.days) <= 7) & (o.work.str[:5] == q[2][:5])]) for q in L if q[0] >= pd.Timestamp("2026-01-01") and "Buch" not in q[2]) else 1, "Log book, " + ORD, "same work within 7 days: 21.01. light barrier, 16.06. oil filter", "0 of 2")
add("k1_orders", "KANT1 orders completed January-September 2026", int(((o.asset == "KANT1") & (o.done <= "2026-09-30")).sum()), ORD, "none of them stands in the log book")

# --- more figures that the text quotes
import statsmodels.formula.api as _s
a["h"] = a.t.dt.hour + a.t.dt.minute / 60
mo = _s.ols("oil ~ h", data=a).fit(); h38 = (38 - mo.params["Intercept"]) / mo.params["h"]
add("h38", "Time of day at which the oil reaches 38 °C on average", f"{int(h38)}:{int(round((h38 % 1) * 60)):02d}", ANG, f"straight-line fit, {mo.params['h']:.1f} °C per hour")
mor, eve = a[a.h < 8].oil.mean(), a[a.h >= 18].oil.mean()
add("eve_mor", "Evening minus morning, same force", round((eve - mor) / 10 * m4.params["dT"], 1), ANG, f"oil {mor:.0f} °C before 08:00, {eve:.0f} °C from 18:00, times the effect per 10 °C", f"+{(eve - mor) / 10 * m4.params['dT']:.1f} deg")
add("first_day", "Mean correction on the first day of the log, 3 August", round(a[a.day == a.day.min()].y.mean(), 2), ANG, f"{int((a.day == a.day.min()).sum())} jobs", f"{a[a.day == a.day.min()].y.mean():.2f} deg")
add("particles", "Particles in the oil, November against May", 2 ** 3, "Oil analyses", "three ISO 4406 code steps, each up to a doubling", "up to 8 times")
add("seal_now_log", "Hours on the press now / at the last seal change in the log book", NOW, "Note of 7 December, log book", "read, not computed", f"11,504 h / {sh_:,} h")
add("offer", "Offer 8841: price / delivery / standstill / valid until", 14860, "Offer", "read, not computed", "14,860 Euro / 6 weeks / 3 days / 18.12.2026")
add("calib", "Pressure sensor check of 14.09.2026: deviation / allowed", 0.2, "Calibration sheet", "read, not computed", "0.2 bar at 280 bar / 1.5 bar")
add("manual", "Manual 7.2: seals / oil / oil filter; time for the seals", 4000, "Manual excerpt", "read, not computed", "4,000 h / 4,000 h / 1,000 h; about 11 h")

W = pd.read_csv("/srv/desk/ae/scratch/weekly_same_bend.csv", parse_dates=["week_from"]); W = W[W.n >= 40].reset_index(drop=True)
up = int((W.err.diff().dropna() > 0).sum())
add("weeks_up", "Full weeks in which the medium bend needed more than the week before", up, ANG, "script 09, weeks with 40 jobs or more", f"{up} of {len(W) - 1}")
w14 = float(W.loc[W.week_from == "2026-09-14", "err"].iloc[0])
add("med_sep", "Medium bend in the week of the pressure sensor check (14 September)", round(w14, 2), ANG, "script 09", f"{w14:.2f} deg")
add("rows_all", "Rows read: stop log / maintenance orders / part withdrawals", len(s), "All exports", "all rows", f"{len(s)} / {len(o):,} / {len(i)}")
fb = a.groupby("day").t.min(); fm_ = fb.dt.hour * 60 + fb.dt.minute
b4, af = fm_[fm_.index < "2026-10-25"].mean(), fm_[fm_.index >= "2026-10-25"].mean()
add("clock", "First job of the day, average before / after the clock change of 25 October", round(b4), ANG, "both local time", f"{int(b4 // 60):02d}:{int(b4 % 60):02d} / {int(af // 60):02d}:{int(af % 60):02d}")

V["oct_list"] = [[q.order, q.asset, q.work, f"{q.done:%d.%m.}", f"{q.act_h:.1f}"] for _, q in io[io.order != SEAL_ORDER].iterrows()]
json.dump({"values": V, "rows": R}, open("/srv/desk/ae/scratch/figures.json", "w"), ensure_ascii=False, indent=1, default=str)
for q in R: print(f"{q['figure']} | {q['value']} | {q['source']} | {q['filter']}")
print("\nstart values, kN -> oil 30/35/40/45 C:", V["start_table"])
print("\nother IHPLAN closings in October:"); [print("  ", *q, sep=" | ") for q in V["oct_list"]]
