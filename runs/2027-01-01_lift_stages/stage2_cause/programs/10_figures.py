# Every number that the report and the reply use, computed once, with its source and filter. Run after 02, 03, 04.
from common import *
import numpy as np, json, openpyxl
d = pd.read_pickle("/srv/desk/o/scratch/orders.pkl"); e = pd.read_pickle("/srv/desk/o/scratch/e.pkl"); s = load_st(); s["kind"] = s.Meldung.str.split(" FA").str[0]
V, rows = {}, []
def fig(key, label, value, src, flt): V[key] = value; rows.append((key, label, value, src, flt))
O, ST_, B = "order files FLS, KW47 and KW48", "station files laser, press, welding", "order files and station files"
ok = d.done.notna(); flag = d.Meldung != ""
before = d[(d.sent < SWAP_A) & ok & ~flag]; since = d[(d.sent >= SWAP_A) & ok]; sent_since = d[d.sent >= SWAP_A]
fig("n_orders", "Transport orders in the files", f"{len(d):,}", O, "all rows")
fig("n_station", "Station messages in the files", f"{len(s):,}", ST_, "all rows")
fig("n_fault", "Orders caught in the red-lamp fault of 18 Nov", str(int(flag.sum())), O, "Meldung = 'ueberfaellig'")
fig("n_before", "Normal orders before the swap", f"{len(before):,}", O, "sent before 23 Nov 15:42, without the five above")
fig("n_before_all", "All orders before the swap, the five included", f"{len(before) + int(flag.sum()):,}", O, "sent before 23 Nov 15:42")
fig("n_since_sent", "Orders sent since the swap", str(len(sent_since)), O, "sent from 23 Nov 15:42 on")
fig("n_since", "Orders finished since the swap", str(len(since)), O, "same, 'Fertig gemeldet' filled")
fig("n_open", "Orders still open at the end of the file", str(int((~ok).sum())), O, "'Fertig gemeldet' empty")
fig("late_before", "Done after 'Start ab', before the swap: fastest / median / slowest", " / ".join(mmss(x) for x in (before.late.min(), before.late.median(), before.late.max())), O, "normal orders before the swap")
fig("slow_before", "Slowest normal order before the swap", mmss(before.late.max()), O, "same")
fig("late_since", "Done after 'Start ab', since the swap: fastest / median / slowest", " / ".join(mmss(x) for x in (since.late.min(), since.late.median(), since.late.max())), O, "finished since the swap")
fig("fast_since", "Fastest order since the swap", mmss(since.late.min()), O, "same"); fig("slow_since", "Slowest order since the swap", mmss(since.late.max()), O, "same")
fig("over4", "Orders done more than 4:00 after 'Start ab': before / since", f"{int((before.late > 240).sum())} of {len(before):,} / {int((since.late > 240).sum())} of {len(since)}", O, "late > 240 s")
fr = e[(e.gap > 0) & (e.Meldung == "")]; fb, fa = fr[~fr.after], fr[fr.after]
mb, ma, na = fb.groupby("route").late.median(), fa.groupby("route").late.median(), fa.groupby("route").size()
shift = float(((ma - mb) * na).sum() / na.sum())
rng = np.random.default_rng(1); bs = []
for _ in range(2000):
    t = 0
    for r in na.index:
        x, y = fb[fb.route == r].late.to_numpy(), fa[fa.route == r].late.to_numpy(); t += (np.median(rng.choice(y, len(y))) - np.median(rng.choice(x, len(x)))) * len(y)
    bs.append(t / na.sum())
lo, hi = np.percentile(bs, [2.5, 97.5])
fig("shift", "Extra wait per order", f"{shift:.1f} s, about {mmss(round(shift/10)*10)}", O, f"orders that found the lift free (n = {len(fb)} before, {len(fa)} since), median per route, weighted")
fig("shift_ci", "Extra wait, 95 % range", f"{lo:.0f} to {hi:.0f} s", O, "bootstrap, 2,000 draws")
fa = fa.assign(sh=fa.late - fa.route.map(mb)); h = (fa.done - fa.done.min()).dt.total_seconds() / 3600; c = np.polyfit(h, fa.sh, 1); res = fa.sh - np.polyval(c, h)
se = float(np.sqrt((res**2).sum() / (len(h) - 2) / ((h - h.mean())**2).sum()))
fig("drift", "Change of the extra wait over time", f"{abs(c[0]):.2f} s per hour, give or take {1.96*se:.1f}", O, f"straight line through {len(fa)} orders over {h.max():.0f} hours")
fig("hours", "Time span of that line", f"{h.max():.0f} hours", O, "first to last of these orders")
tr = e[(e.gap < -20) & (e.Meldung == "")]; tr = tr.assign(trip=(tr.done - tr.prev_done).dt.total_seconds()); tr = tr[tr.trip < 400]
fig("trip_before", "One trip, before", mmss(tr[~tr.after].trip.median()), O, f"done to done when the next order was already due, n = {int((~tr.after).sum())}")
fig("trip_since", "One trip, since", mmss(tr[tr.after].trip.median()), O, f"same, n = {int(tr.after.sum())}")
q = fa[fa.lead < 3600]
for k, lab, col in [("sp_start", "'Start ab'", "start_ab"), ("sp_sent", "'Gesendet'", "sent")]:
    x = (q.done - q[col]).dt.total_seconds(); fig(k, f"Done measured from {lab}: shortest to longest", f"{mmss(x.min())} to {mmss(x.max())}", O, f"orders since the swap that found the lift free, same day, n = {len(q)}")
def err(x, off):
    x = x.sort_values("done"); due = x.start_ab + pd.Timedelta(seconds=off); st = np.maximum(due, x.prev_done.where(x.prev_done.notna(), due)); return ((x.done - st).dt.total_seconds() - x.route.map(mb)).abs()
m = err(e[e.after], shift)
fig("model", "Finish times explained by one changed number (lift clock 4:10 back)", f"all {len(m)} within {int(np.ceil(m.max()))} s, 95 % within {int(np.ceil(m.quantile(.95)))} s", O, "start = later of (previous trip done, 'Start ab' + 4:10), then the usual trip")
fig("model_max", "Largest miss of that model", f"{int(np.ceil(m.max()))} seconds", O, "same")
late_pre_upd = since[since.done < UPD_A]
fig("n_pre_update", "Late orders finished before the FLS update", str(len(late_pre_upd)), O, "since the swap, done before 23 Nov 22:15"); 
fig("h_pre_update", "First late order came before the update by", f"{(UPD_A - since.start_ab.iloc[0]).total_seconds()/3600:.0f} hours", O, "'Start ab' of TA-49356 to 22:15")
u1, u2 = fa[fa.done < UPD_A].late.median(), fa[fa.done > UPD_B].late.median(); fig("upd", "Done after 'Start ab', before / after the FLS update", f"{mmss(u1)} / {mmss(u2)}", O, "median, orders that found the lift free")
p1, p2 = fa[(fa.done > UPD_B) & (fa.done < POWER)].late.median(), fa[fa.done > POWER].late.median(); fig("pow", "Same, before / after switching off and on", f"{mmss(p1)} / {mmss(p2)}", O, "Tuesday only, split at 07:19")
fig("ack", "Lift PC accepts an order after", f"{int(d.ack.min())} to {int(d.ack.max())} s, none missing of {len(d):,}", O, "'Angenommen' minus 'Gesendet', before and since")
g = lambda a, b: (d.start_ab >= a) & (d.start_ab < b) & (d.station == "LASER1")
fig("barrier", "Laser orders on 19 Nov while the light barrier was dirty", f"median {mmss(d[g('2026-11-19 06:00','2026-11-19 13:44')].late.median())}, n = {int(g('2026-11-19 06:00','2026-11-19 13:44').sum())}", O, "19 Nov, 06:00 to 13:44")
pl = fa.groupby("station").late.median(); fig("places", "Done after 'Start ab' since the swap: laser / press / welding", " / ".join(mmss(pl[k]) for k in ["LASER1", "KANT2", "SCHWEISS1"]), O, "median, orders that found the lift free")
k = d[ok & d.phys.notna() & (d.phys_minus_done.abs() <= 120)]; kk = [k[(k.dir == a) & ((k.sent >= SWAP_A) == b)].phys_minus_done for a in ("collect", "deliver") for b in (False, True)]
fig("clocks", "Station clock against FLS clock, before / since", f"collect {kk[0].median():.0f} / {kk[1].median():.0f} s, deliver {kk[2].median():+.0f} / {kk[3].median():+.0f} s", B, "median of 'Platz frei' or 'Kassette eingezogen' minus 'Fertig gemeldet'")
lead = d[(d["lead"] < 3600) & (d.dir == "collect") & (d.sent >= SWAP_B) & (d.station != "LASER1")]["lead"]; lead0 = d[(d["lead"] < 3600) & (d.dir == "collect") & (d.sent < SWAP_A) & (d.station != "LASER1")]["lead"]
fig("leads", "FLS sets 'Start ab' after sending: press and welding, before / since", f"{int(lead0.min())} to {int(lead0.max())} s / {int(lead.min())} to {int(lead.max())} s", O, "collect orders"); fig("lead_min", "Shortest notice since the swap", f"{int(lead.min())} seconds", O, "'Start ab' minus 'Gesendet'")
fig("lead_max", "Longest notice since the swap", f"{sent_since['lead'].max()/3600:.0f} hours", O, "TA-49470 and TA-49471, sent in the evening for the next morning")
cs = d[(d.dir == "collect") & (d.sent >= SWAP_B)]; room = (cs.start_ab - cs.out).dt.total_seconds(); fig("tray_ready", "Trays already out at 'Start ab' since the swap", f"{int((room >= 0).sum())} of {len(cs)}", B, "'Kassette ausgeschoben' before 'Start ab', collect orders from 17:20 on")
L = d[(d.dir == "collect") & (d.station == "LASER1") & (d["lead"] == 870)]; r2 = (L.start_ab - L.out).dt.total_seconds(); fig("room", "Laser: tray is out before 'Start ab' by", f"{int(r2.min())} to {int(r2.max())} seconds", B, f"laser collect orders planned 14:30 ahead, n = {len(L)}")
fig("flag_from", "FLS flagged orders as 'ueberfaellig' from", mmss(d[flag].late.min()), O, "shortest delay with the flag, 18 Nov"); fig("noflag_to", "Latest order without that flag", mmss(d[ok & ~flag].late.max()), O, "longest delay without the flag")
fig("lim3", "Test: FLS warns from 3:00. Warnings before / since", f"{int((before.late > 180).sum())} of {len(before):,} / {int((since.late > 180).sum())} of {len(since)}", O, "late > 180 s"); fig("lim3_at", "First such warning would have come at", (since.start_ab.iloc[0] + pd.Timedelta("180s")).strftime("%H:%M"), O, "'Start ab' of TA-49356 plus 3:00")
# tray change
ch = []
for st, x in s[s.kind.isin(["Kassette ausgeschoben", "Kassette eingezogen"])].groupby("station"):
    x = x.sort_values("t"); x["nk"], x["nt"] = x.kind.shift(-1), x.t.shift(-1); ch.append(x[(x.kind == "Kassette ausgeschoben") & (x.nk == "Kassette eingezogen")])
ch = pd.concat(ch); ch["chg"] = (ch.nt - ch.t).dt.total_seconds(); ch = ch[ch.t.dt.date == ch.nt.dt.date]
brk = d[(d.dir == "deliver") & (d.phys_minus_done > 120)]; ch["brk"] = [((brk.station == a) & (brk.phys == b)).any() for a, b in zip(ch.station, ch.nt)]; ch = ch[~ch.brk]
cb = ch[(ch.nt < SWAP_A) & ~((ch.t >= "2026-11-18 09:54") & (ch.t < "2026-11-18 10:40"))]; ca = ch[ch.t >= SWAP_B]; md = cb.groupby("station").chg.median(); ex = ca.chg - ca.station.map(md)
fig("chg", "Tray change at a place, before / since", f"{mmss(cb.chg.median())} / {mmss(ca.chg.median())}", ST_, f"'Kassette ausgeschoben' to next 'Kassette eingezogen', median, n = {len(cb)} / {len(ca)}, without changes where the delivered tray was pulled in more than 2 minutes later (looks like staff breaks)")
fig("n_chg", "Tray changes since 23 Nov 17:20", str(len(ca)), ST_, "same"); fig("loss_min", "Extra waiting at the three places together", f"{ex.sum()/60:.0f} minutes", ST_, "sum of (change minus median before) per place"); fig("loss_h", "Same in hours", f"{ex.sum()/3600:.1f} hours", ST_, "same")
V["shift_ci_ms"] = f"{mmss(lo)} to {mmss(hi)}"; V["about"] = mmss(round(shift/10)*10); V["about_words"] = f"{round(shift/10)*10//60} minutes {round(shift/10)*10%60} seconds"
lie = d[(d.dir == "collect") & d.phys.notna() & (d.sent >= SWAP_B)]; lie = (lie.phys - lie.out).dt.total_seconds(); fig("lies", "A tray lies pushed out since the swap: median / longest", f"{mmss(lie.median())} / {mmss(lie.max())}", ST_, "'Kassette ausgeschoben' to 'Platz frei', from 23 Nov 17:20 on")
V["loss_tab"] = [(a, int((ca.station == a).sum()), mmss(md[a]), mmss(ca[ca.station == a].chg.median()), f"{ex[ca.station == a].sum()/60:.0f}") for a in ["LASER1", "KANT2", "SCHWEISS1"]]
w = s[(s.kind == "Fertig") & (s.t.dt.strftime("%H:%M") >= "06:00") & (s.t.dt.strftime("%H:%M") < "13:25")]; jd = w.groupby(w.t.dt.date).size(); td = pd.Timestamp("2026-11-24").date(); pv = jd[jd.index < td]
fig("jobs", "Jobs finished 06:00 to 13:25 today / on the six working days before", f"{jd[td]} / {pv.min()} to {pv.max()}", ST_, "message 'Fertig', all three places"); fig("jobs_today", "Jobs today", str(jd[td]), ST_, "same"); fig("jobs_prev", "Jobs on the days before", f"{pv.min()} to {pv.max()}", ST_, "same")
ws = openpyxl.load_workbook(BASE/"Maintenance/Wartungsliste_2026_Lift.xlsx").active; n = [[c.value for c in r] for r in ws.iter_rows(min_row=2) if r[0].value]
fig("mnt", "Maintenance records for this lift / for other machines", f"{sum(r[1]=='Lift Pufferlager' for r in n)} / {sum(r[1]!='Lift Pufferlager' for r in n)}", "maintenance list 2026", "Anlage = 'Lift Pufferlager'"); fig("mnt_dup", "Same note text on more than one record", str(len(n) - len({r[2] for r in n})), "maintenance list 2026", "grouped by exact text")
V["mnt_rows"] = [[str(x or "") for x in r] for r in n]; V["since_s"] = shift
o = d[~ok]; prev = d.done.max(); pr = []
for r in o.itertuples():
    st = max(r.start_ab + pd.Timedelta(seconds=shift), prev); fin = st + pd.Timedelta(seconds=float(mb[r.Von + ">" + r.Nach])); prev = fin; pr.append((r.Auftrag, r.start_ab.strftime("%H:%M:%S"), fin.strftime("%H:%M")))
V["open"] = pr; V["end_orders"] = d.done.max().strftime("%H:%M"); V["end_station"] = s.t.max().strftime("%H:%M")
json.dump({"V": V, "rows": rows}, open("/srv/desk/o/scratch/figures.json", "w"), indent=1, ensure_ascii=False)
for r in rows: print("%-13s | %-72s | %-40s | %s | %s" % r)
print("\nper place:", V["loss_tab"]); print("open orders, expected done:", pr); print("end of files:", V["end_orders"], V["end_station"])
