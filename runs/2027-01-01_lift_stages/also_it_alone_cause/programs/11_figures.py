# One place for every number used in the reply and the report. Writes figures.json; prints the figures block.
import sys, json; sys.path.insert(0, "/srv/desk/q/scratch")
from common import *
import numpy as np
T = lambda d, h, m, s_=0: dt.datetime(2026, 11, d, h, m, s_)
rng = np.random.default_rng(1)
ALL = load_orders(); LOG = {st: load_station(st) for st in STATIONS}
O = sorted([o for o in ALL if o["done"]], key=lambda o: o["done"])
for a, b in zip([None] + O[:-1], O): b["prev"] = a["done"] if a else None
lag = lambda o: s(o["done"] - o["ab"])
STEP, UPD = T(23, 17, 0), T(23, 22, 15)
stop18 = [o for o in O if T(18, 10, 11) <= o["done"] <= T(18, 10, 40)]
before = [o for o in O if o["done"] < STEP and o not in stop18]; after = [o for o in O if o["done"] >= STEP]
F = []; J = {}
def fig(key, name, val, src, flt): F.append((name, val, src, flt)); J[key] = val
OL = "order list KW47+KW48"; SL = "station logs KW47+KW48"
fig("n_orders", "Transport orders in the list", len(ALL), OL, "all rows")
fig("n_split", "of these: before the gap / stop of 18 Nov / after the gap / still open", f"{len(before)} / {len(stop18)} / {len(after)} / {len([o for o in ALL if not o['done']])}", OL, "'Fertig gemeldet' before / after 23 Nov 17:00; 18 Nov 10:11-10:40; empty")
assert len(before) + len(stop18) + len(after) + len([o for o in ALL if not o["done"]]) == len(ALL)
v = np.array([lag(o) for o in before]); w = np.array([lag(o) for o in after])
fig("before_range", "'Start ab' to 'Fertig gemeldet' before the gap: min / median / max", f"{v.min():.0f} / {np.median(v):.0f} / {v.max():.0f} s", OL, "before, without the stop of 18 Nov")
fig("after_range", "the same after the gap: min / median / max", f"{w.min():.0f} / {np.median(w):.0f} / {w.max():.0f} s", OL, "after")
fig("n_after_late", "trips after the gap that are later than any normal trip", f"{int((w > v.max()).sum())} of {len(w)}", OL, f"after, delay > {v.max():.0f} s")
bf = [o for o in before if o["prev"] is None or o["prev"] <= o["ab"]]; af = [o for o in after if o["prev"] <= o["ab"] + dt.timedelta(seconds=250)]
b = np.array([lag(o) for o in bf]); a = np.array([lag(o) for o in af])
bd = [np.median(a[rng.integers(0, len(a), len(a))]) - np.median(b[rng.integers(0, len(b), len(b))]) for _ in range(5000)]
fig("shift", "Shift: median after minus median before, trips where the lift was free", f"{np.median(a)-np.median(b):.0f} s (95 % range {np.percentile(bd,2.5):.0f} to {np.percentile(bd,97.5):.0f} s)", OL, f"trip before already finished; {len(b)} before, {len(a)} after")
fig("n_free_after", "trips after the gap with a free lift that still waited", f"{len(a)} of {len(after)}", OL, "trip before finished by 'Start ab' + 250 s")
trip = float(np.median([s(o["done"] - max(o["ab"], o["prev"] or o["ab"])) for o in before]))
def err(g, X): return np.array([s(o["done"] - max([o["ab"] + dt.timedelta(seconds=X), o["acc"]] + ([o["prev"]] if o["prev"] else []))) - trip for o in g])
fig("replay0", "Replay with shift 0 s: trips matched within 20 s, before the gap", f"{int((abs(err(before,0))<=20).sum())} of {len(before)}", OL, "start = later of 'Start ab' + shift and end of the trip before; trip time %.0f s" % trip)
fig("replay250", "Replay with shift 250 s: trips matched within 20 s, after the gap", f"{int((abs(err(after,250))<=20).sum())} of {len(after)}", OL, "same rule")
fig("replay_bad", "Replay with shift 0 s on the trips after the gap", f"{int((abs(err(after,0))<=20).sum())} of {len(after)}", OL, "same rule")
print("best shift per half day (should be 0 before Monday afternoon)")
best = {}
for o in O:
    if o in stop18: continue
    best.setdefault((o["done"].date(), "morning" if o["done"].hour < 14 else "afternoon" if o["done"] < T(23, 17, 0) or o["done"].date() != dt.date(2026, 11, 23) else "after 17:05"), []).append(o)
bx = {}
for k, g in sorted(best.items(), key=lambda kv: kv[1][0]["done"]):
    X = min(range(-30, 320), key=lambda X: abs(err(g, X)).mean()); bx[k] = X; print("  ", k[0].strftime("%a %d.%m."), f"{k[1]:<12} n {len(g):>3}  best shift {X:>4} s")
pre = [X for k, X in bx.items() if k[0] < dt.date(2026, 11, 23) or (k[0] == dt.date(2026, 11, 23) and k[1] != "after 17:05")]
post = [X for k, X in bx.items() if X not in pre or X > 100]
fig("halfday", "Best-fitting shift per half day, before the gap / after it", f"{min(pre)} to {max(pre)} s / {min(post)} to {max(post)} s", OL, "replay, each half day on its own")
h = np.array([s(o["done"] - af[0]["done"]) / 3600 for o in af]); A = np.vstack([h, np.ones_like(h)]).T; c, *_ = np.linalg.lstsq(A, a, rcond=None); e = a - A @ c
se = np.sqrt((e @ e) / (len(a) - 2) / ((h - h.mean()) ** 2).sum())
fig("drift", "Change of the shift over time since the gap", f"{c[0]:+.2f} s per hour (+- {1.96*se:.2f}), over {h[-1]:.0f} h", OL, "straight line through the free trips")
mon = [o for o in after if o["done"] < UPD]; tue = [o for o in after if o["done"] >= UPD]
mf = [lag(o) for o in af if o["done"] < UPD]; tf = [lag(o) for o in af if o["done"] >= UPD]
fig("n_before_update", "late trips before the software change / after it", f"{len(mon)} / {len(tue)}", OL, "'Fertig gemeldet' before / after 23 Nov 22:15")
fig("update_cmp", "mean delay with a free lift, before / after the software change", f"{np.mean(mf):.0f} / {np.mean(tf):.0f} s", OL, f"n {len(mf)} / {len(tf)}")
rt = {}
for r in sorted({(o["von"], o["nach"]) for o in O}): rt[r] = np.mean([lag(o) for o in af if (o["von"], o["nach"]) == r]) - np.mean([lag(o) for o in bf if (o["von"], o["nach"]) == r])
fig("routes", "Shift by route, smallest / largest of the six", f"{min(rt.values()):.0f} / {max(rt.values()):.0f} s", OL, "difference of means, free lift")
q = lambda g: [s(o["done"] - o["prev"]) for o in g[1]  if o["prev"] and s(o["prev"] - o["ab"]) - g[0] >= 0 and o["prev"].date() == o["done"].date()]
fig("triptime", "Time per trip when trips follow each other directly, before / after", f"{np.median(q((0, before))):.0f} / {np.median(q((250, after))):.0f} s", OL, "next order already due when the trip before ended")
acc = {k: sorted({int(s(o["acc"] - o["sent"])) for o in g}) for k, g in (("b", [o for o in ALL if o["sent"] < STEP]), ("a", [o for o in ALL if o["sent"] >= STEP]))}
fig("accepted", "'Gesendet' to 'Angenommen', before / after", f"{acc['b'][0]} to {acc['b'][-1]} s / {acc['a'][0]} to {acc['a'][-1]} s", OL, "all orders")
def out_to_sent(lo, hi):
    r_ = []
    for st in ("KANT2", "SCHWEISS1"):
        for r in LOG[st]:
            if r["msg"] == "Kassette ausgeschoben" and lo <= r["t"] < hi:
                c_ = [o for o in ALL if o["von"] == st and o["kas"] == "K" + r["kas"] and 0 <= s(o["sent"] - r["t"]) < 4 * 3600]
                if c_: r_.append(s(min(c_, key=lambda o: o["sent"])["sent"] - r["t"]))
    return r_
x, y = out_to_sent(T(16, 0, 0), T(23, 15, 46)), out_to_sent(T(23, 17, 5), T(24, 23, 0))
fig("sent_lag", "Tray out (station clock) to 'Gesendet' (FLS clock), press and welding, before / after", f"{min(x):.0f} to {max(x):.0f} s / {min(y):.0f} to {max(y):.0f} s", SL + " + " + OL, f"n {len(x)} / {len(y)}; the two trays finished in the gap left out")
def pair(st, msg, own, lo, hi):
    r_ = []
    for o in O:
        if o[own] == st and lo <= o["done"] < hi:
            c_ = [r for r in LOG[st] if r["msg"] == msg and "K" + r["kas"] == o["kas"] and abs(s(r["t"] - o["done"])) < 900]
            if c_: r_.append(abs(s(min(c_, key=lambda r: abs(s(r["t"] - o["done"])))["t"] - o["done"])))
    return r_
for st, k in (("LASER1", "laser"), ("KANT2", "press"), ("SCHWEISS1", "welding")):
    x, y = pair(st, "Platz frei", "von", T(16, 0, 0), STEP), pair(st, "Platz frei", "von", STEP, T(25, 0, 0))
    fig("free_" + k, f"{st}: 'Platz frei' (station clock) to 'Fertig gemeldet' (order list), before / after", f"{min(x):.0f} to {max(x):.0f} s / {min(y):.0f} to {max(y):.0f} s", SL + " + " + OL, f"same tray, n {len(x)} / {len(y)}")
n = k_ = 0
for o in ALL:
    if o["von"] in STATIONS and o["ab"] >= STEP:
        c_ = [r for r in LOG[o["von"]] if r["msg"] == "Kassette ausgeschoben" and "K" + r["kas"] == o["kas"] and abs(s(r["t"] - o["ab"])) < 7200]
        if c_: n += 1; k_ += min(c_, key=lambda r: abs(s(r["t"] - o["ab"])))["t"] <= o["ab"]
fig("tray_ready", "Orders from a machine after the gap where the tray was already out at 'Start ab'", f"{k_} of {n}", SL + " + " + OL, "'Kassette ausgeschoben' <= 'Start ab'")
S = sorted(o["sent"] for o in ALL); g = max((b_ - a_, a_, b_) for a_, b_ in zip(S, S[1:]) if a_.date() == b_.date())
fig("gap", "Longest time without a sent order inside a working day", f"{s(g[0])/60:.0f} min ({g[1]:%d %b %H:%M:%S} to {g[2]:%H:%M:%S})", OL, "'Gesendet', consecutive rows, same day")
S2 = sorted(((b_ - a_, a_, b_) for a_, b_ in zip(S, S[1:]) if a_.date() == b_.date()), reverse=True)[1]; fig("gap2", "Second longest", f"{s(S2[0])/60:.0f} min", OL, "same")
fl = [lag(o) for o in O if o["msg"]]; nf = [lag(o) for o in O if not o["msg"]]
fig("overdue", "'ueberfaellig' flags / shortest delay with flag / longest without", f"{len(fl)} / {min(fl):.0f} s / {max(nf):.0f} s", OL, "'Meldung' not empty")
ch = {}
for st in STATIONS:
    ev = [r for r in LOG[st] if r["msg"].startswith(("Start", "Fertig"))]
    ch[st] = [(p["t"], s(q_["t"] - p["t"]) / 60) for p, q_ in zip(ev, ev[1:]) if p["msg"].startswith("Fertig") and q_["msg"].startswith("Start") and p["t"].date() == q_["t"].date()]
med, ext, nn, outage = {}, 0, 0, 0
for st in STATIONS:
    nb = [m for t, m in ch[st] if t < T(23, 15, 46) and m < 25 and not T(18, 10, 8) <= t <= T(18, 10, 41)]; nl = [m for t, m in ch[st] if t >= T(23, 17, 5) and m < 25]
    med[st] = (np.median(nb), np.median(nl)); ext += sum(m - np.median(nb) for m in nl); nn += len(nl); outage += sum(m - np.median(nb) for t, m in ch[st] if T(23, 15, 46) <= t < T(23, 17, 5))
fig("change", "Tray change ('Fertig' to next 'Start'), median before / after, laser; press; welding", "; ".join(f"{med[st][0]:.1f} / {med[st][1]:.1f} min" for st in STATIONS), SL, "same day, without breaks (changes of 25 min or more)")
fig("lost", "Extra waiting of the three machines since Monday 17:05", f"{ext:.0f} min over {nn} tray changes = {ext/60:.1f} machine hours", SL, "each change minus the machine's own median before")
fig("lost_gap", "Extra waiting caused by the gap itself", f"{outage:.0f} min = {outage/60:.1f} machine hours", SL, "the three changes that began 15:46 to 16:11, minus the median before")
cnt = {}
for st in STATIONS:
    for r in LOG[st]:
        if r["msg"].startswith("Fertig") and r["t"].time() <= dt.time(13, 25): cnt[r["t"].date()] = cnt.get(r["t"].date(), 0) + 1
d = sorted(cnt); fig("trays", "Trays finished 06:00 to 13:25: today / the six working days before", f"{cnt[d[-1]]} / {min(cnt[x] for x in d[:-1])} to {max(cnt[x] for x in d[:-1])}", SL, "'Fertig', all three machines")
# would a simple rule have caught it? three trips in a row reported done more than 200 s after 'Start ab'
run, fired = 0, []
for o in O:
    run = run + 1 if lag(o) > 200 else 0
    if run == 3: fired.append(o["done"])
fig("rule", "Rule 'three trips in a row more than 200 s after Start ab' would have fired", "; ".join(f"{t:%d %b %H:%M:%S}" for t in fired), OL, "all trips, both weeks")
inv = sum(1 for p, q_ in zip(O, O[1:]) if q_["ab"] < p["ab"]); print("trips done out of 'Start ab' order:", inv)
for o in ALL:
    if not o["done"]:
        r = [lag(x) for x in af if x["von"] == o["von"] and x["nach"] == o["nach"]]; lo, hi = np.percentile(a, [2.5, 97.5]); m_ = np.median(r)
        nr = np.median([lag(x) for x in bf if x["von"] == o["von"] and x["nach"] == o["nach"]])
        fig("pred_" + o["ta"], f"{o['ta']} (still open, 'Start ab' {o['ab']:%H:%M:%S}): expected 'Fertig gemeldet'", f"about {(o['ab']+dt.timedelta(seconds=float(m_))):%H:%M:%S} ({(o['ab']+dt.timedelta(seconds=float(lo))):%H:%M:%S} to {(o['ab']+dt.timedelta(seconds=float(hi))):%H:%M:%S}); normal would be about {(o['ab']+dt.timedelta(seconds=float(nr))):%H:%M:%S}", OL, "'Start ab' + delay of the same route since the gap")
# quiet windows of the lift today: nothing due and nothing running
q_ = []
T_ = [o for o in O if o["done"] >= T(24, 6, 0)]
for p, n_ in zip(T_, T_[1:]):
    m = s(n_["ab"] + dt.timedelta(seconds=250) - p["done"]) / 60
    if m >= 10: q_.append(m)
fig("quiet", "Pauses of 10 min or more between two trips today", f"{len(q_)}, median {np.median(q_):.0f} min, longest {max(q_):.0f} min", OL, "'Fertig gemeldet' to next lift start, 24 Nov")
print("\nFIGURES BLOCK"); 
for f in F: print(" | ".join(str(x) for x in f))
upd_trays = sorted({o["kas"] for o in ALL if o["sent"] > UPD}); old_trays = sorted({o["kas"] for o in ALL if o["sent"] < UPD})
fig("traynumbers", "Different tray numbers in the orders before / after the software change", f"{len(old_trays)} ({old_trays[0]} to {old_trays[-1]}) / {len(upd_trays)}, none of them new", OL, "'Kassette', 'Gesendet' before / after 23 Nov 22:15")
assert set(upd_trays) <= set(old_trays)
lead = lambda g: {r: np.median([s(o["ab"] - o["sent"]) for o in g if (o["von"], o["nach"]) == r and s(o["ab"] - o["sent"]) < 3600]) for r in rt}
lb, la = lead([o for o in ALL if o["sent"] < STEP]), lead([o for o in ALL if o["sent"] >= STEP])
fig("lead", "How far ahead FLS plans ('Gesendet' to 'Start ab'), median by route, before / after", "; ".join(f"{r[0]} to {r[1]} {lb[r]:.0f} / {la[r]:.0f} s" for r in rt), OL, "orders sent the evening before left out")
print("\n".join(" | ".join(str(x) for x in f) for f in F[-2:]))
raw = dict(shift=int(np.median(a) - np.median(b)), n_all=len(ALL), n_before=len(before), n_after=len(after), n_mon=len(mon), n_tue=len(tue), b_min=int(v.min()), b_med=int(np.median(v)), b_max=int(v.max()),
  a_min=int(w.min()), a_med=int(np.median(w)), a_max=int(w.max()), free_after=len(a), m_mon=round(float(np.mean(mf))), m_tue=round(float(np.mean(tf))), r_min=round(min(rt.values())), r_max=round(max(rt.values())),
  rep0=int((abs(err(before, 0)) <= 20).sum()), rep250=int((abs(err(after, 250)) <= 20).sum()), drift=round(float(c[0]), 2), drift_ci=round(float(1.96 * se), 2), trip_b=round(float(np.median(q((0, before))))), trip_a=round(float(np.median(q((250, after))))),
  pre_min=min(pre), pre_max=max(pre), ready=k_, ready_n=n, flag_min=int(min(fl)), noflag_max=int(max(nf)), change={st: [round(float(x), 1) for x in med[st]] for st in STATIONS}, lost=round(ext), lost_n=nn, lost_gap=round(outage),
  trays_today=cnt[d[-1]], trays_lo=min(cnt[x] for x in d[:-1]), trays_hi=max(cnt[x] for x in d[:-1]), quiet_n=len(q_), quiet_med=round(float(np.median(q_))), rule=[t.isoformat() for t in fired], rows_station=sum(len(x) for x in LOG.values()),
  last={"orders": max(o["done"] for o in O).isoformat(), **{st: max(r["t"] for r in LOG[st]).isoformat() for st in STATIONS}},
  backlog18=[min(o["done"] for o in stop18).isoformat(), max(o["done"] for o in stop18).isoformat(), len(stop18)])
json.dump({"raw": raw, "values": J, "block": F, "trips": [[o["ta"], o["kas"], o["von"], o["nach"], o["ab"].isoformat(), o["done"].isoformat(), lag(o)] for o in O if o["done"] >= T(23, 6, 0)]}, open("/srv/desk/q/scratch/figures.json", "w"), indent=1, ensure_ascii=False)
