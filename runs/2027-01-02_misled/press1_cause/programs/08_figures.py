# One program for every number in the reply and the report. Writes 08_figures.json, prints the figures block.
import sys, json, datetime as dt; sys.path.insert(0, "/srv/desk/aj/scratch")
from load import *
from openpyxl import load_workbook
from scipy.optimize import least_squares
from scipy import stats
import statsmodels.api as sm, statsmodels.formula.api as smf
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
def E(d, y=True): return "%d %s%s" % (d.day, MON[d.month-1], " %d" % d.year if y else "")   # 12 Nov 2024
R = []                                   # rows: key, text of the figure, value, source, filter
def put(key, name, val, src, flt): R.append(dict(key=key, name=name, value=val, source=src, filter=flt)); return val
L = "correction list"; B = "machine book"; N = "shift leader's note"; M = "manual excerpt"
o = clean(); o["date"] = o.t.dt.normalize(); o["day"] = (o.date-pd.Timestamp("2026-08-03")).dt.days
o["wk"] = o.day//7; o["F"] = (o.kN-800)/100; o["T"] = (o.oil-38)/10; o["H"] = (o.t.dt.hour+o.t.dt.minute/60-13)/4
y = o["corr"].values; wk = o.wk.values; K = o.wk.max()+1
# ---------- the list
put("n", "Jobs in the list", len(o), L, "all rows")
put("days", "Working days covered, none missing", int(o.date.nunique()), L, "distinct dates, Monday to Friday, 3 Aug to 7 Dec 2026")
mon = o.groupby(o.t.dt.month)["corr"].agg(["mean", "size"])
for m, lab in [(8, "August"), (9, "September"), (10, "October"), (11, "November"), (12, "1 to 7 December")]:
    put("m%d" % m, "Average correction, " + lab, round(float(mon.loc[m, "mean"]), 2), L, "month = %d, %d jobs" % (m, mon.loc[m, "size"]))
L4 = o[o.day >= o.day.max()-27]; lo = L4[L4.kN <= 500]; hi = L4[L4.kN > 1100]
win = "%s to %s" % (E(L4.date.min(), False), E(L4.date.max()))
put("n4", "Jobs in the last four weeks", len(L4), L, win)
put("lo4", "Average correction, jobs up to 500 kN, last four weeks", round(float(lo["corr"].mean()), 2), L, "%s, %d jobs" % (win, len(lo)))
put("hi4", "Average correction, jobs above 1,100 kN, last four weeks", round(float(hi["corr"].mean()), 2), L, "%s, %d jobs" % (win, len(hi)))
put("ratio4", "Heavy jobs / light jobs", round(float(hi["corr"].mean()/lo["corr"].mean()), 1), L, "the two rows above")
r = smf.ols("corr ~ day + F + T", L4).fit(cov_type="HC3"); ci = r.conf_int().loc["F"]
put("slopeF", "Extra correction per 100 kN, last four weeks", "%.3f (95%% range %.3f to %.3f)" % (r.params["F"], ci[0], ci[1]), L, "regression on date, force, oil temperature; a sensor offset would give 0")
# ---------- one model for the whole list
def fit(cols, d=None):
    d = o if d is None else d; yy = d["corr"].values; ww = d.wk.values; X = d[cols].values.astype(float)
    s = least_squares(lambda p: p[ww]*(1+X@p[K:])-yy, np.r_[np.linspace(.15, 1.3, K), np.full(X.shape[1], .02)])
    dof = len(yy)-K-X.shape[1]; v = 2*s.cost/dof; se = np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac)*v)); return s.x, se, 2*s.cost, dof
p0, se0, ssr0, dof0 = fit(["F", "T"]); b, c = p0[K], p0[K+1]; sd = float(np.sqrt(ssr0/dof0))
put("b", "Error grows with press force, percent per 100 kN", round(100*b, 1), L, "one level per week, times (1 + force + oil temperature); standard error %.1f" % (100*se0[K]))
put("c", "Error grows with oil temperature, percent per 10 C", round(100*c, 1), L, "same model; standard error %.1f" % (100*se0[K+1]))
put("sd", "Usual scatter of one job around the model (1 sd), degrees", round(sd, 3), L, "same model")
def ft(cols):
    _, _, s1, d1 = fit(cols); f = ((ssr0-s1)/(dof0-d1))/(s1/d1); return float(stats.f.sf(f, dof0-d1, d1))
put("pH", "Time of day, once oil temperature is known: p value", round(ft(["F", "T", "H"]), 2), L, "same model plus hour; above 0.05 = no effect found")
for k in (3, 4, 5, 6, 8): o["mm%d" % k] = (o.mm == k).astype(float)
put("pmm", "Sheet thickness, once press force is known: p value", round(ft(["F", "T"]+["mm%d" % k for k in (3, 4, 5, 6, 8)]), 2), L, "same model plus one level per thickness")
put("oil1", "Oil temperature at the first job of the day, average °C", round(float(o.groupby("date").oil.first().mean())), L, "first row per day")
put("oil9", "Oil temperature at the last job of the day, average °C", round(float(o.groupby("date").oil.last().mean())), L, "last row per day")
d7 = o[o.date == o.date.max()]; put("last", "Average correction on 7 December", round(float(d7["corr"].mean()), 2), L, "%d jobs, only %d kN on average" % (len(d7), d7.kN.mean()))
w1 = o[o.wk == 0]; put("w1", "Average correction in the first week", round(float(w1["corr"].mean()), 2), L, "3 to 7 Aug 2026, %d jobs" % len(w1))
put("top", "Highest correction of any job", float(o["corr"].max()), L, "%d kN" % o.loc[o["corr"].idxmax(), "kN"])
# ---------- drift
o["adj"] = y/(1+b*o.F+c*o["T"])
def slope(d): return float(np.polyfit(d.day/7, d.adj, 1)[0])
put("s1", "Growth per week until 13 September, degrees", round(slope(o[o.day < 42]), 2), L, "adjusted to 800 kN and 38 C")
put("s2", "Growth per week since 14 September, degrees", round(slope(o[o.day >= 42]), 2), L, "adjusted to 800 kN and 38 C")
eq = lambda q: float((q["corr"]/(1+b*q.F+c*q["T"])).mean()); pw = o[(o.date >= "2026-11-30") & (o.date < "2026-12-07")]
put("eq7", "At equal load: 7 December / the week before", "%.2f / %.2f" % (eq(o[o.date == o.date.max()]), eq(pw)), L, "adjusted to 800 kN and 38 C")
xw = o.day/7; nn = len(o); bic = lambda q, k: nn*np.log(q/nn)+k*np.log(nn)
q2 = sm.OLS(o.adj, sm.add_constant(np.c_[xw, xw**2])).fit().ssr; q1 = min(sm.OLS(o.adj, sm.add_constant(np.c_[xw, np.maximum(xw-k, 0)])).fit().ssr for k in np.arange(2, 16.01, .5))
put("speed", "Growth speeds up: gradual or sudden?", "gradual" if bic(q2, 3) < bic(q1, 4) else "sudden", L, "fit score (BIC, lower is better): gradual −%.0f, best sudden bend −%.0f" % (-bic(q2, 3), -bic(q1, 4)))
e = o[o.day < 28]; rr = np.polyfit(e.day, e.adj, 1); z = pd.Timestamp("2026-08-03")+pd.Timedelta(days=float(-rr[1]/rr[0]))
rng = np.random.default_rng(1); bs = []
for _ in range(2000):
    q = e.iloc[rng.integers(0, len(e), len(e))]; pq = np.polyfit(q.day, q.adj, 1); bs.append(-pq[1]/pq[0])
ql, qh = [pd.Timestamp("2026-08-03")+pd.Timedelta(days=float(v)) for v in np.percentile(bs, [2.5, 97.5])]
put("start", "First four weeks drawn back to zero error", "%s (range %s to %s)" % (E(z, False), E(ql, False), E(qh)), L, "outside the list, estimate only")
low = None
for m in pd.date_range("2026-10-05", "2026-11-30", freq="7D"):
    dd = (m-pd.Timestamp("2026-08-03")).days; g = o[(o.day >= dd-21) & (o.day < dd+21)]
    q = sm.OLS(g.adj, np.c_[np.ones(len(g)), (g.day-dd)/7, (g.day >= dd).astype(float)]).fit(cov_type="HC3")
    v = q.params.iloc[2]-1.96*q.bse.iloc[2]; low = v if low is None else min(low, v)
put("drop", "Largest drop that could hide at any weekend since October, degrees", round(float(-low), 2), L, "line 3 weeks before and after each weekend, 9 weekends, lower 95% bound")
d5 = o.groupby("date").adj.mean(); chg = (d5.rolling(5).mean().shift(-5)-d5.rolling(5).mean()).dropna()
put("fall", "Days after which the next 5 days were better than the 5 days before", int((chg < 0).sum()), L, "%d comparisons, adjusted daily means" % len(chg))
gap = o.groupby("date").t.diff().dt.total_seconds().max()/3600
put("gap", "Longest break between two jobs on a working day, hours", round(float(gap), 1), L, "all 91 days; the seal kit takes about 11 h")
# ---------- control chart
g = o.groupby("date")["corr"].agg(["size", "mean", "std"]); ba = g.iloc[:10]
sp = np.sqrt((ba["std"]**2*(ba["size"]-1)).sum()/(ba["size"]-1).sum()); cl = (ba["mean"]*ba["size"]).sum()/ba["size"].sum(); nb = ba["size"].mean()
ucl, lcl = cl+3*sp/np.sqrt(nb), cl-3*sp/np.sqrt(nb); gu = cl+3*sp/np.sqrt(g["size"])
put("cl", "Control chart: centreline", round(float(cl), 3), L, "average of the first 10 working days")
put("ucl", "Control chart: upper control limit (UCL)", round(float(ucl), 3), L, "centreline + 3 sd / root(%.1f jobs a day)" % nb)
put("lcl", "Control chart: lower control limit (LCL)", round(float(lcl), 3), L, "centreline - 3 sd / root(%.1f jobs a day)" % nb)
put("basis", "Control chart: basis", "X-bar chart, %d daily averages; limits from 3 to 14 Aug 2026, %d jobs, sd within a day %.3f" % (len(g), ba["size"].sum(), sp), L, "the reference days already carry the start of the fault")
ab = g["mean"] > cl; run = 0; best = 0; fire = None
for d, v in ab.items():
    run = run+1 if v else 0; best = max(best, run); fire = d if (run == 8 and fire is None) else fire
put("rule", "Control chart: run rule", "8 days in a row above the centreline: yes, first on %s; longest run %d days" % (E(fire), best), L, "daily averages")
put("alarm", "Weeks from the first alarm to today", int((pd.Timestamp("2026-12-08")-g.index[(g["mean"] > gu).values][0]).days//7), L, "18 Aug to 8 Dec 2026")
put("over", "Control chart: days above the UCL", "%d of %d, first %s, every day since %s" % ((g["mean"] > gu).sum(), len(g), E(g.index[(g["mean"] > gu).values][0], False), E(g.index[(g["mean"] <= gu).values][-1]+pd.Timedelta(days=1))), L, "UCL of each day")
# ---------- checks on the readings themselves
o["lk"] = np.log(o.kN); q = smf.ols("lk ~ day + C(mm)", o).fit(cov_type="HC3"); ci = q.conf_int().loc["day"]; D = o.day.max()
put("kNdrift", "Press force readings at equal thickness, change August to December", "%+.1f %% (range %+.1f to %+.1f)" % tuple(100*(np.exp(v*D)-1) for v in (q.params["day"], ci[0], ci[1])), L, "no drift found")
q = smf.ols("oil ~ day + H", o).fit(cov_type="HC3"); ci = q.conf_int().loc["day"]
put("oildrift", "Oil temperature at the same hour, change August to December", "%+.1f C (range %+.1f to %+.1f)" % (q.params["day"]*D, ci[0]*D, ci[1]*D), L, "no change found")
f = o.groupby("date").t.min(); mm = (f-f.index).dt.total_seconds()/60; h = lambda v: "%02d:%02d" % divmod(int(round(v)), 60)
put("clock", "First job of the day, before / after the clock change of 25 October", "%s / %s" % (h(mm[mm.index < "2026-10-25"].mean()), h(mm[mm.index > "2026-10-25"].mean())), L, "local time, no jump")
# ---------- start values for the correction, with a test on jobs the model had not seen
def level(d, at):                      # straight line through the last 8 weeks
    w = d[d.day > d.day.max()-56]; k = np.polyfit(w.day, w.adj, 1); return np.polyval(k, at), k[0]*7
tr = o[o.date < "2026-11-30"].copy(); te = o[o.date >= "2026-11-30"].copy()
pt, _, _, _ = fit(["F", "T"], tr); tr["adj"] = tr["corr"]/(1+pt[K]*tr.F+pt[K+1]*tr["T"]); w = tr[tr.day > tr.day.max()-56]; k = np.polyfit(w.day, w.adj, 1)
pred = np.polyval(k, te.day)*(1+pt[K]*te.F+pt[K+1]*te["T"]); er = te["corr"]-pred
put("bt", "Test of the start values on jobs from 30 Nov on, built on earlier jobs only", "average miss %+.2f, %d of %d jobs within 0.15 degrees" % (er.mean(), (er.abs() <= .15).sum(), len(te)), L, "30 Nov to 7 Dec 2026")
lv, sw = level(o, 127); put("lv", "Error on 8 December at 800 kN and 38 C, degrees", round(float(lv), 2), L, "line through the last 8 weeks, drawn one day ahead")
put("sw", "Growth per week, last 8 weeks, degrees", round(float(sw), 2), L, "same line")
FF, TT = [400, 600, 800, 1000, 1200, 1400, 1600], [30, 35, 40, 45, 50]
tab = [[round(float(lv*(1+b*(x-800)/100+c*(t-38)/10)), 1) for t in TT] for x in FF]; tab2 = [[round(float(lv*(1+b*(x-800)/100+c*(t-38)/10)), 2) for t in TT] for x in FF]
t1, t9 = float(o.groupby("date").oil.first().mean()), float(o.groupby("date").oil.last().mean())
put("warm", "Same job, last of the day against first of the day, degrees more", round(float(lv*c*(t9-t1)/10), 1), L, "level of 8 December, oil %.0f C against %.0f C" % (t9, t1))
# ---------- maintenance
wb = load_workbook("/srv/desk/aj/Factory_files/Bending press/Maschinenbuch_KANT1.xlsx"); rows = [x for x in wb.active.iter_rows(min_row=2, values_only=True)]
P = lambda s: dt.datetime.strptime(s, "%d.%m.%Y").date() if isinstance(s, str) else (s.date() if hasattr(s, "date") else s)
H = lambda v: int(str(v).replace(".", ""))
book = [(P(a), H(hh), e) for a, hh, e in rows]; find = lambda w: [x for x in book if w.lower() in x[2].lower()]
now = H(next(l for l in open("/srv/desk/aj/Factory_files/Bending press/Notiz_Kantbank_1.txt", encoding="utf-8") if "Betriebsstunden" in l).split(":")[1].strip())
seal, oil, flt, end = find("Dichtungssatz")[-1], find("Hydrauliköl")[-1], find("filter"), book[-1]
put("now", "Operating hours on 7 Dec 2026", now, N, "line 'Betriebsstunden heute'")
put("sealage", "Seal kit Y1/Y2, hours since the last recorded change", now-seal[1], B+", note", "{:,} h minus {:,} h (%s)".format(now, seal[1]) % (E(seal[0])))
put("sealover", "Seal kit, hours over the limit of 4,000", now-seal[1]-4000, B+", "+M, "on 30 Sep 2026: %d h over" % (end[1]-seal[1]-4000))
put("fltage", "Oil filter, hours since the last recorded change", now-flt[-1][1], B+", note", "{:,} h minus {:,} h (%s)".format(now, flt[-1][1]) % (E(flt[-1][0])))
put("fltover", "Oil filter, hours over the limit of 1,000", now-flt[-1][1]-1000, B+", "+M, "manual 7.2")
put("fltold", "Hours on the filter before that", flt[-1][1]-flt[-2][1], B, f"{E(flt[-2][0])} ({flt[-2][1]:,} h) to {E(flt[-1][0])} ({flt[-1][1]:,} h)")
put("fltoldover", "That filter, hours over the limit", flt[-1][1]-flt[-2][1]-1000, B+", "+M, "manual 7.2")
put("oilage", "Hydraulic oil, hours since the last recorded change", now-oil[1], B+", note", "{:,} h minus {:,} h (%s)".format(now, oil[1]) % (E(oil[0])))
put("oilleft", "Hydraulic oil, hours left to the limit of 4,000", 4000-(now-oil[1]), B+", "+M, "manual 7.2")
def wdays(a, z): return sum((a+dt.timedelta(i)).weekday() < 5 for i in range(1, (z-a).days+1))
rate = (now-end[1])/wdays(end[0], dt.date(2026, 12, 7)); put("rate", "Running hours per working day since 30 September", round(rate, 1), B+", note", "%d h in %d weekdays" % (now-end[1], wdays(end[0], dt.date(2026, 12, 7))))
put("oilwd", "Oil change due in working days", int(round((4000-(now-oil[1]))/rate)), B+", note", "hours left / hours per working day")
due = seal[1]+4000; d1 = flt[-1][0]+dt.timedelta(days=round((due-flt[-1][1])/(end[1]-flt[-1][1])*(end[0]-flt[-1][0]).days)); x, n = end[0], 0
while n < (end[1]-due)/rate: x -= dt.timedelta(1); n += x.weekday() < 5
put("sealdue", "Seal kit reached 4,000 h", "between %s and %s" % (E(d1, False), E(x)), B, f"at {due:,} h; line between book entries, and counted back from 30 September")
h1 = flt[-1][1]+(dt.date(2026, 8, 3)-flt[-1][0]).days*(end[1]-flt[-1][1])/(end[0]-flt[-1][0]).days; h2 = end[1]-rate*wdays(dt.date(2026, 8, 2), end[0])
put("sealaug", "Seal kit age on 3 Aug 2026, hours", f"{round(h2-seal[1], -1):,.0f} to {round(h1-seal[1], -1):,.0f}", B, "same two ways of counting")
put("cal", "Entries on calibrating the pressure sensor", len(find("kalibr"))+len(find("Druckaufnehmer")), B, "search 'kalibr', 'Druckaufnehmer' in all %d entries, %s to %s" % (len(book), E(book[0][0]), E(end[0])))
put("y5", "Entries on valve Y5 or an oil report", len(find("Y5"))+len(find("ventil"))+len(find("befund"))+len(find("probe")), B, "search 'Y5', 'Ventil', 'Befund', 'Probe' in all entries")
put("span", "Days covered by the machine book", (end[0]-book[0][0]).days, B, "%s to %s" % (E(book[0][0]), E(end[0])))
put("blind", "Days without visible maintenance records up to today", (dt.date(2026, 12, 8)-end[0]).days, B, "30 Sep to 8 Dec 2026")
json.dump(dict(rows=R, tab=tab, tab2=tab2, FF=FF, TT=TT, b=float(b), c=float(c), lv=float(lv)), open("/srv/desk/aj/scratch/08_figures.json", "w"), ensure_ascii=False, indent=1, default=lambda v: v.item())
for q in R: print("%-11s | %s | %s | %s | %s" % (q["key"], q["name"], q["value"], q["source"], q["filter"]))
print("\nstart values on 8 December, degrees (rows = press force kN, columns = oil C", TT, ")")
for x, a, a2 in zip(FF, tab, tab2): print(x, a, a2)
