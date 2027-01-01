# Every figure quoted in the reply or the report comes from here (computed-figures rule). Writes figures.json and prints the block.
from common import *
import json, numpy as np, statsmodels.api as sm
from scipy import stats
a = pd.read_pickle("/srv/desk/c/scratch/runs_lag.pkl"); d = pd.read_pickle("/srv/desk/c/scratch/log_exp.pkl"); kf = pd.read_pickle("/srv/desk/c/scratch/kf.pkl"); msg = load_msgs()
msg["t"] = msg.tm - pd.to_timedelta(np.where(msg.tm < pd.Timestamp("2026-10-25 03:00"), 7, 67), unit="min")
S0, S1 = pd.Timestamp("2026-10-29 10:10"), pd.Timestamp("2026-10-29 12:20"); N9 = pd.Timestamp("2026-11-09")
B = []
def put(k, v, src, how): B.append(dict(key=k, value=v, source=src, how=how)); return v
m = a[a.y.notna()].copy(); m["out"] = m.y.abs() > 0.025; new = m[m.k == 0]; rw = m[m.k > 0]; b = new[new.bore_t1 < S0]; z = m[m.bore_t1 > S1]; zn = z[z.k == 0]
L, C, F, P = "BAZ3 log", "measuring reports", "FLS bookings", "SAP stock movements"
put("Programs on BAZ3 5 Oct to 20 Nov", f"{len(a)} ({(a.k==0).sum()} new parts, {(a.k>0).sum()} reworks)", L, "one block per program name")
put("of these measured", f"{len(m)} ({len(new)} new, {len(rw)} reworks)", L + " + " + C, "joined on drawing number and rework number")
put("New parts bored before / after the service of 29 Oct", f"{len(b)} / {len(zn)}", L, "end of the seat hole step, wall clock")
put("New parts out of tolerance in Y", f"{int(new.out.sum())} (before the service {int(b.out.sum())}, after {int(zn.out.sum())})", C, "|Y| > 0.025 mm")
put("Parts out of tolerance in X", f"{int((m.x.abs()>0.025).sum())} of {len(m)}", C, "|X| > 0.025 mm")
put("Mean Y of new parts, before / after", f"{b.y.mean():+.4f} / {zn.y.mean():+.4f} mm", C, "mean")
put("Largest Y, before / after", f"{b.y.max():+.3f} / {zn.y.max():+.3f} mm", C, "maximum")
put("Mean X of new parts, before / after", f"{b.x.mean():+.4f} / {zn.x.mean():+.4f} mm", C, "mean")
mr = np.abs(np.diff(b.sort_values('bore_t1').y)).mean(); cl = b.y.mean(); ucl = cl + 2.66 * mr; lcl = cl - 2.66 * mr
put("SPC centreline", f"{cl:+.4f} mm", C, "mean of the baseline"); put("SPC upper control limit", f"{ucl:+.4f} mm", C, "centreline + 2.66 x mean moving range"); put("SPC lower control limit", f"{lcl:+.4f} mm", C, "centreline - 2.66 x mean moving range")
put("SPC basis", f"individuals and moving range chart, n = {len(b)} new parts bored 5 to 28 Oct", C, "in boring order")
zs = zn.sort_values("bore_t1"); beyond = zs[zs.y > ucl]; side = (zs.y > cl).to_numpy(); run = best = 0; done = None
for i, s in enumerate(side):
    run = run + 1 if s else 0
    if run == 8 and done is None: done = zs.tmeas.iloc[i]
    best = max(best, run)
put("SPC rule 1, point beyond a limit", f"{len(beyond)} of {len(zn)} after the service, 0 of {len(b)} before; first {beyond.prg.iloc[0][:6]} ({beyond.y.iloc[0]:+.3f}), bored {beyond.bore_t1.iloc[0]:%d %b %H:%M}, measured {beyond.tmeas.iloc[0]:%d %b %H:%M}", C, "Y > upper control limit")
put("SPC rule 2, 8 in a row above the centreline", f"longest run {best}, complete on {done:%d %b %H:%M}", C, "consecutive new parts")
fr = new[new.out].sort_values("tmeas").iloc[0]; put("First reject", f"{fr.part}, measured {fr.tmeas:%d %b %H:%M}, Y {fr.y:+.3f}", C, "first |Y| > 0.025"); put("Days from first point beyond the control limit to first reject", f"{(fr.tmeas-beyond.tmeas.iloc[0]).total_seconds()/86400:.1f}", C, "difference of the two measuring times")
on = d[d.ST != 9]; p2 = on[(on.t < S0) & (on.t >= S0 - pd.Timedelta("2h"))].flow.mean(); q2 = on[(on.t > S1) & (on.t <= S1 + pd.Timedelta("2h"))].flow.mean()
put("Coolant flow, 2 h before / 2 h after the service", f"{p2:.1f} / {q2:.1f} l/min ({100*(q2/p2-1):.0f} %)", L, "mean of AI_022")
day = on.groupby("day").flow.mean(); put("Coolant flow, mean 5 to 28 Oct / today", f"{on[on.t < pd.Timestamp('2026-10-29')].flow.mean():.1f} / {day.iloc[-1]:.1f} l/min", L, "mean of AI_022")
pst = on[on.t > S1]; put("Minutes at or above 20 l/min since the service", f"{int((pst.flow>=20).sum())} of {len(pst)}", L, "AI_022 >= 20"); put("First minute below 16 l/min", f"{pst[pst.flow<16].t.iloc[0]:%d %b %H:%M}", L, "AI_022 < 16")
k = msg[msg.nr == "7041"]; put("Message 7041 (flow low)", f"{len(k)} since {k.t.min():%d %b %H:%M}; before the service {int((k.t<S0).sum())}; before the first reject {int((k.t<fr.tmeas).sum())}", "BAZ3 messages", "number 7041")
put("Cooling supply temperature, before / after", f"{on[on.t<S0].tsupply.mean():.1f} / {pst.tsupply.mean():.1f} C", L, "mean of AI_021")
hm = d.groupby("day").thead.max(); put("Highest head temperature before / after the service", f"{d[d.t<S0].thead.max():.1f} / {d[d.t>S1].thead.max():.1f} C", L, "maximum of AI_018")
cool, hot = z[z.T_bore <= 30], z[z.T_bore > 30]; put("Since the service, bored with the head at up to 30 C", f"{int((~cool.out).sum())} of {len(cool)} good", L + " + " + C, "mean AI_018 in the seat hole step"); put("Since the service, bored with the head above 30 C", f"{int(hot.out.sum())} of {len(hot)} out", L + " + " + C, "same")
early = z[z.run_since_shift_start <= 135]; put("Since the service, bored in the first 2 1/4 running hours of a day", f"{int((~early.out).sum())} of {len(early)} good, largest {early.y.max():+.3f} mm, latest at {max(early.bore_t1.dt.strftime('%H:%M'))}", L + " + " + C, "running minutes since 06:00 <= 135")
z9 = z[(z.bore_t1 >= N9) & (z.run_since_shift_start > 240)]; put("Since 9 Nov, bored after more than 4 running hours", f"{int(z9.out.sum())} of {len(z9)} out", L + " + " + C, "running minutes since 06:00 > 240")
fit = lambda x, y: sm.OLS(y, sm.add_constant(x)).fit()
f1 = fit(z.T_bore.rename("v"), z.y * 1000); put("Y against measured head temperature, after the service", f"{f1.params['v']:.1f} um per K, R2 {f1.rsquared:.2f}", L + " + " + C, f"least squares, n = {len(z)}")
f2 = fit(z.exl.rename("v"), z.y * 1000); ci = f2.conf_int().loc["v"]; put("Y against excess head temperature, after the service", f"{f2.params['v']:.1f} um per K (95 % {ci[0]:.1f} to {ci[1]:.1f}), R2 {f2.rsquared:.2f}", L + " + " + C, "excess = measured minus October behaviour at the same running, delay 75 min")
put("Scatter left over / normal scatter in October", f"{np.sqrt(f2.scale):.1f} / {b.y.std()*1000:.1f} um", C, "residual SD / SD of the baseline")
put("Head temperature while boring, expected / measured since the service", f"{z.T_exp.mean():.1f} / {z.T_bore.mean():.1f} C", L, "mean over the seat hole steps")
pre = b[b.batch == "S-2611"]; put("Batch S-2611, bored before the service", f"{int((~pre.out).sum())} of {len(pre)} good, largest {pre.y.abs().max():.3f} mm", P + " + " + C, "forging batch by order"); o = zn[zn.batch == "S-2588"]; put("Old batch S-2588, bored after the service", f"{int(o.out.sum())} of {len(o)} out", P + " + " + C, "same")
q = zn[zn.batch == "S-2611"]; put("Batch S-2611, bored after the service", f"{int(q.out.sum())} of {len(q)} out", P + " + " + C, "same")
ka = kf[kf.tmeas > S1]; put("Flanges from BAZ1, same steel, same measuring machine, since the service", f"{int((ka.y.abs()<=0.025).sum())} of {len(ka)} good, largest |Y| {ka.y.abs().max():.3f} mm", C, "drawing numbers KF-")
pf = zn[zn.bore_t1 < pd.Timestamp("2026-11-02 06:00")]; put("New parts bored after the service, before the new colleague's first day", f"{len(pf)}; last one {pf.sort_values('bore_t1').part.iloc[-1]} {pf.sort_values('bore_t1').y.iloc[-1]:+.3f} mm", L + " + shift chat", "bored 29 Oct 12:20 to 2 Nov 06:00")
for s in ("early", "late"):
    g = zn[zn["shift"] == s]; put(f"{s.capitalize()} shift, new parts since the service", f"{int(g.out.sum())} of {len(g)} out; on average {g.run_since_shift_start.mean()/60:.1f} running hours before the hole, head {g.T_bore.mean():.1f} C", L + " + " + C, "06:00-14:00 early, 14:00-22:00 late")
zz = z.assign(late=(z["shift"] == "late").astype(int)); f3 = sm.OLS(zz.y * 1000, sm.add_constant(zz[["exl", "late"]])).fit(); put("Shift effect once head temperature is known", f"{f3.params['late']:+.1f} um (p = {f3.pvalues['late']:.2f})", L + " + " + C, "both in one model")
put("Reworks measured / out again", f"{len(rw)} / {int(rw.out.sum())}", C, "file names _NA, _NA2"); bl = new[new.part.isin(rw[rw.k == 2].part)]; put("Blocked after two reworks", ", ".join(sorted(bl.part)), C, "second rework out of tolerance")
long_ = b[b.run_since_shift_start > 360]; put("October, bored after more than 6 running hours", f"{int((~long_.out).sum())} of {len(long_)} good, largest |Y| {long_.y.abs().max():.3f} mm", L + " + " + C, "running minutes > 360")
nl = z[z.y.between(0.0215, 0.02501)].sort_values("tmeas"); put("Passed close to the limit (0.022 to 0.025 mm)", f"{len(nl)}: " + ", ".join(nl.part + nl.k.map({0: '', 1: ' (rework)', 2: ' (2nd rework)'}) + " " + nl.y.map("{:.3f}".format)), C, "0.0215 <= Y <= 0.025")
pal = msg[msg.nr == "5204"]; put("Message 5204 (pallet not locked), before / after the service", f"{int((pal.t<S0).sum())} / {int((pal.t>S1).sum())}, last {pal.t.max():%d %b}", "BAZ3 messages", "number 5204")
n_, xb, sxx = len(z), z.exl.mean(), ((z.exl - z.exl.mean()) ** 2).sum()
def pred(x):
    mu = f2.params["const"] + f2.params["v"] * x; se = np.sqrt(f2.scale * (1 + 1 / n_ + (x - xb) ** 2 / sxx)); t = stats.t.ppf(0.975, n_ - 2); return f"{mu/1000:+.3f} mm (95 % {(mu-t*se)/1000:+.3f} to {(mu+t*se)/1000:+.3f}), chance out {100*(1-stats.t.cdf((25-mu)/se, n_-2)):.0f} %"
g = lambda p: a[a.prg == p].iloc[0]; put("Forecast DH-3370, bored today " + g("DH3370_OP20").bore_t1.strftime("%H:%M"), pred(g("DH3370_OP20").exl), "model", "from excess temperature"); put("Forecast WK-4488 rework, bored today " + g("WK4488_NA").bore_t1.strftime("%H:%M"), pred(g("WK4488_NA").exl), "model", "same"); put("Forecast WK-4639 if it runs on", pred(d.excess.tail(60).mean()), "model", "state of the last hour")
r5 = pd.read_pickle("/srv/desk/c/scratch/runs_fls.pkl"); r5 = r5[r5.off_start.between(-30, 120)]; o1, o2 = r5[r5.start < "2026-10-25"].off_start, r5[r5.start > "2026-10-25"].off_start
put("BAZ3 clock ahead of wall clock", f"{o1.max():.0f} min until 25 Oct, {o2.max():.0f} min since", L + " + " + F, f"largest gap program start minus start booking (people book 0 to 6 min early); n = {len(o1)} and {len(o2)}")
svc = msg[msg.nr.isin(["9000", "9001"])].tm.tolist(); put("Same offset from the service window of 29 Oct", f"{(svc[0]-S0).total_seconds()/60:.1f} and {(svc[1]-S1).total_seconds()/60:.1f} min", "BAZ3 messages + downtime list", "service mode on / off against 10:10 and 12:20")
from scipy.optimize import curve_fit
pp = pst.copy(); pp["h"] = np.arange(len(pp)) / 60; gg = pp.groupby(pp.h // 2).agg(h=("h", "mean"), flow=("flow", "mean")); fn = lambda h, A, Bb, tau: A + Bb * np.exp(-h / tau); po, _ = curve_fit(fn, gg.h, gg.flow, p0=[10, 8, 60])
put("Shape of the flow fall since the service", f"levels off at about {po[0]:.1f} l/min (cut-out 8 l/min, message 7042: {int((msg.nr=='7042').sum())} times)", L, f"exponential fit on 2 h means, residual SD {np.std(gg.flow-fn(gg.h,*po)):.2f}")
wk = a[(a.k == 0) & (a.kind == "WK") & (a.bore_rule == "1,040-1,050 rpm step")]; rem = []
for r in wk.itertuples():
    qq = d[(d.PRG == r.prg) & (d.run == 1)]; semi = qq[(qq.rpm > 2400) & (qq.load > 17)]
    if len(semi): rem.append(len(qq[(qq.t >= semi.t.iloc[0]) & (qq.t < r.bore_t0)]))
g9 = d[(d.PRG == "WK4639_OP20")]; semi = g9[(g9.rpm > 2400) & (g9.load > 17)]; dn = len(g9[g9.t >= semi.t.iloc[0]]); rem = np.array(rem); lf = rem[rem > dn] - dn
put("WK-4639, minutes from 14:00 to its seat hole", f"about {np.median(lf):.0f} (middle half of comparable die heads {np.percentile(lf,25):.0f} to {np.percentile(lf,75):.0f}, shortest {lf.min():.0f})", L, f"{len(lf)} earlier die head programs at the same stage")
pk = a[a.prg == "WK4635_NA"].iloc[0]; res = z.y * 1000 - (f2.params["const"] + f2.params["v"] * z.exl); i = res.abs().idxmax(); put("Largest single miss of the model", f"{z.part[i]}{' rework' if z.k[i] else ''}: measured {z.y[i]:+.3f}, model {(z.y[i]*1000-res[i])/1000:+.3f} mm", "model", "largest residual")
x2 = z[z.batch == "S-2588"]; yld = new.assign(week=new.tmeas.dt.isocalendar().week); yg = yld.groupby("week").out.agg(["size", "sum"]); put("New parts good first time, week 45 / 46 / 47", " / ".join(f"{int(yg.loc[w,'size']-yg.loc[w,'sum'])} of {int(yg.loc[w,'size'])}" for w in (45, 46, 47)), C, "matches the yield list (100 %, 54 %, 30 %)")

lc = lambda s: d[d.rpm.between(8700, 9000) & (d.load < 17) & s].load.mean(); put("Spindle load at 8,700 to 9,000 rpm in light cuts, before / after", f"{lc(d.t < S0):.1f} / {lc(d.t > S1):.1f} %", L, "mean of AI_017; more would mean extra heat from the spindle itself")
d["cumrun"] = d.groupby("day").run.cumsum(); lr = d[(d.cumrun > 360) & (d.run == 1)]; rise = lambda s: (lr[s].thead - lr[s].tsupply).mean(); rb, ra = rise(lr.t < S0), rise(lr.t > pd.Timestamp("2026-11-16")); put("Head minus coolant temperature in long runs, October / last week", f"{rb:.1f} / {ra:.1f} K", L, "AI_018 minus AI_021 after more than 6 running hours")
rs = zn[zn.bore_t1 < pd.Timestamp("2026-11-05 09:11")]; put("New parts bored between the service and the remote session of 5 Nov", f"{len(rs)}, of these above the upper control limit {int((rs.y > ucl).sum())}", L + " + " + C, "remote session starts with the log gap at 09:11")
hrs = len(pst[pst.t < pst[pst.flow < 16].t.iloc[0]]) / 60; put("Power-on hours from the service to the first minute below 16 l/min", f"{hrs:.0f} (16 h = one working day)", L, "count of log minutes")
tr = z[z.tmeas < pd.Timestamp("2026-11-17 10:00")]; te = z[z.bore_t1 > pd.Timestamp("2026-11-17 10:00")]; ft = fit(tr.exl.rename("v"), tr.y * 1000); er = te.y * 1000 - (ft.params["const"] + ft.params["v"] * te.exl); put("Test on unseen parts", f"trained on {len(tr)} holes known on 17 Nov, typical miss on the next {len(te)}: {np.sqrt((er**2).mean()):.0f} um", "model", "root mean square error")
def praw(x):
    mu = f2.params["const"] + f2.params["v"] * x; se = np.sqrt(f2.scale * (1 + 1 / n_ + (x - xb) ** 2 / sxx)); tq = stats.t.ppf(0.975, n_ - 2); return [mu / 1000, (mu - tq * se) / 1000, (mu + tq * se) / 1000, 100 * (1 - stats.t.cdf((25 - mu) / se, n_ - 2))]
for r in B: print(f"{r['key']:75s} | {r['value']}")
json.dump(B, open("/srv/desk/c/scratch/figures.json", "w"), indent=1, ensure_ascii=False)

# raw values for the report text, so that the prose quotes the same computation
V = dict(flow_b=p2, flow_a=q2, flow_now=day.iloc[-1], flow_oct=on[on.t < pd.Timestamp("2026-10-29")].flow.mean(), flow_28=day[pd.Timestamp("2026-10-28").date()], flow_floor=po[0], n7041=len(k), n7041_first=int((k.t < fr.tmeas).sum()),
  cool_n=len(cool), cool_good=int((~cool.out).sum()), hot_n=len(hot), hot_out=int(hot.out.sum()), early_n=len(early), early_good=int((~early.out).sum()), early_max=early.y.max(), hmax_b=d[d.t < S0].thead.max(), hmax_a=d[d.t > S1].thead.max(),
  new_since9=int((new.tmeas >= N9).sum()), out_since9=int(new[new.tmeas >= N9].out.sum()), slope=f2.params["v"], r2=f2.rsquared, left=np.sqrt(f2.scale), normal=b.y.std() * 1000, ucl=ucl, lcl=lcl, cl=cl, nbase=len(b), nafter=len(zn), nbor=len(z), beyond=len(beyond),
  rew_n=len(rw), rew_out=int(rw.out.sum()), T_exp=z.T_exp.mean(), T_meas=z.T_bore.mean(), late_h=zn[zn["shift"] == "late"].run_since_shift_start.mean() / 60, early_h=zn[zn["shift"] == "early"].run_since_shift_start.mean() / 60, late_eff=f3.params["late"], late_p=f3.pvalues["late"], kf_n=len(ka), kf_max=ka.y.abs().max(),
  long_n=len(long_), long_good=int((~long_.out).sum()), long_max=long_.y.abs().max(), fr_part=fr.part, lead=(fr.tmeas - beyond.tmeas.iloc[0]).total_seconds() / 86400, wk4639=float(np.median(lf)), nx=int((m.x.abs() > 0.025).sum()), nm=len(m), f3370=praw(g("DH3370_OP20").exl), f4488=praw(g("WK4488_NA").exl), f4639=praw(d.excess.tail(60).mean()), load_b=lc(d.t < S0), load_a=lc(d.t > S1), rise_b=rb, rise_a=ra, rs_n=len(rs), rs_out=int((rs.y > ucl).sum()), test_n=len(te), test_tr=len(tr), test_rmse=float(np.sqrt((er ** 2).mean())), miss_y=float(z.y[i]), miss_m=float((z.y[i] * 1000 - res[i]) / 1000), hrs16=hrs, late_out=int(zn[zn["shift"] == "late"].out.sum()))
json.dump({k_: (float(v_) if isinstance(v_, (np.floating, float)) else v_) for k_, v_ in V.items()}, open("/srv/desk/c/scratch/values.json", "w"), indent=1)
