"""The computed checks behind the 8D: control chart (SPC), groups (lot, shift, tool, machine), service, repairs.
Run: python3 13_checks.py | tee 13_checks.txt    (needs 01, 11 and 12 run before). Writes checks.json."""
import csv, glob, re, json, math, datetime as dt, collections, statistics as st
import numpy as np
S = "/srv/cases/holes/scratch/"; B = "/srv/cases/holes/CNC3_holes/"
num = lambda s: float(s.replace(",", ".")); R = {}
H = list(csv.DictReader(open(S + "holes.csv", encoding="utf-8")))
for h in H:
    h["t"] = dt.datetime.strptime(h["finish"], "%Y-%m-%d %H:%M"); h["n"] = int(h["n"])
    for k in ("head", "expected", "excess", "flow", "supply", "finish_load"): h[k] = float(h[k])
    h["T14"] = float(h["T14_run_h"]) if h["T14_run_h"] else None
    if h["Y"]: h["y"], h["x"] = num(h["Y"]), num(h["X"])
SERV = dt.datetime(2026, 10, 29, 10, 10); M = [h for h in H if h["Y"]]
first = sorted((h for h in M if h["n"] == 0), key=lambda h: h["t"]); old = [h for h in first if h["t"] < SERV]; newf = [h for h in first if h["t"] > SERV]
new = sorted((h for h in M if h["t"] > SERV), key=lambda h: h["t"]); out = lambda h: abs(h["y"]) > .0250001

print("1. Control chart for single values (I-MR), first measurement of each part, in the order of boring")
def imr(v): mr = [abs(a - b) for a, b in zip(v, v[1:])]; c = st.mean(v); s = st.mean(mr) / 1.128; return c, c + 3 * s, c - 3 * s, s
def rules(hh, key, c, u, l):
    beyond = [h for h in hh if h[key] > u or h[key] < l]; side = run = 0; r8 = None; best = 0
    for h in hh:
        s = (h[key] > c) - (h[key] < c); run = run + 1 if s and s == side else (1 if s else 0); side = s; best = max(best, run)
        if run == 8 and r8 is None: r8 = h
    return beyond, r8, best
for key, tag in (("y", "Y"), ("x", "X")):
    c, u, l, s = imr([h[key] for h in old]); b0, r0, k0 = rules(old, key, c, u, l); b1, r1, k1 = rules(newf, key, c, u, l)
    print("   %s basis: %d parts bored %s to %s, before the service | centre %+.4f  upper %+.4f  lower %+.4f mm" % (tag, len(old), old[0]["t"].strftime("%d.%m."), old[-1]["t"].strftime("%d.%m."), c, u, l))
    print("      before the service: beyond a limit %d, longest run on one side %d" % (len(b0), k0))
    print("      after the service:  %d parts, beyond a limit %d%s, longest run on one side %d%s" % (len(newf), len(b1), " (first %s, bored %s, %+.3f)" % (b1[0]["part"], b1[0]["t"].strftime("%d.%m."), b1[0][key]) if b1 else "", k1, " (8 in a row complete with %s, bored %s)" % (r1["part"], r1["t"].strftime("%d.%m.")) if r1 else ""))
    R["spc_" + tag] = dict(n=len(old), centre=c, upper=u, lower=l, before_beyond=len(b0), after_n=len(newf), after_beyond=len(b1), first=b1[0]["part"] if b1 else None, first_t=b1[0]["t"].strftime("%d.%m.") if b1 else None, run8=r1["part"] if r1 else None, run8_t=r1["t"].strftime("%d.%m.") if r1 else None, longest_before=k0, longest_after=k1)
rep = [r for r in csv.DictReader(open(S + "measurements.csv", encoding="utf-8")) if r["part"].startswith("KF")]
for r in rep: r["y"] = num(r["Y"]); r["t"] = dt.datetime.strptime(r["date"], "%d.%m.%Y %H:%M")
rep.sort(key=lambda r: r["t"]); ka = [r for r in rep if r["t"] < SERV]; kb = [r for r in rep if r["t"] >= SERV]
c, u, l, s = imr([r["y"] for r in ka]); b, r8, k = rules(kb, "y", c, u, l)
print("   KF (not on CNC 3), Y: basis %d parts, centre %+.4f upper %+.4f lower %+.4f | after 29 Oct %d parts, beyond a limit %d, highest %+.3f" % (len(ka), c, u, l, len(kb), len(b), max(r["y"] for r in kb))); R["kf"] = dict(n0=len(ka), upper=u, n1=len(kb), beyond=len(b), hi=max(r["y"] for r in kb))

print("\n2. Head temperature at the end of the run")
hot = min(h["head"] for h in new if out(h)); om = max(h["head"] for h in M if h["t"] < SERV)
A = [h for h in new if h["head"] >= hot]; C = [h for h in new if h["head"] < hot]; cool = [h for h in new if h["head"] <= om]
print("   before the service: %d holes, head %.1f to %.1f, Y %+.3f to %+.3f" % (sum(h["t"] < SERV for h in M), min(h["head"] for h in M if h["t"] < SERV), om, min(h["y"] for h in M if h["t"] < SERV), max(h["y"] for h in M if h["t"] < SERV)))
print("   after: rejected holes %d, coolest of them %.1f degrees" % (sum(map(out, new)), hot))
print("   after, head %.1f or more: %d holes, %d rejected | below: %d holes, %d rejected, highest Y %+.3f" % (hot, len(A), sum(map(out, A)), len(C), sum(map(out, C)), max(h["y"] for h in C)))
print("   after, head not above the October maximum of %.1f: %d holes, Y %+.3f to %+.3f" % (om, len(cool), min(h["y"] for h in cool), max(h["y"] for h in cool)))
f = lambda hh, a, b: float(np.corrcoef([h[a] for h in hh], [h[b] for h in hh])[0, 1]); B4 = [h for h in M if h["t"] < SERV]
R["heat"] = dict(n0=len(B4), t0=[min(h["head"] for h in B4), om], y0=[min(h["y"] for h in B4), max(h["y"] for h in B4)], r0=f(B4, "head", "y"), n1=len(new), r1=f(new, "head", "y"), rx=f(new, "head", "x"), rex=f(new, "excess", "y"), hot=hot, hot_n=len(A), hot_rej=sum(map(out, A)), below_n=len(C), below_rej=sum(map(out, C)), below_max=max(h["y"] for h in C), cool_n=len(cool), cool_y=[min(h["y"] for h in cool), max(h["y"] for h in cool)], tmax=max(h["head"] for h in new))
print("   correlation Y with head: before %.2f, after %.2f | X with head after: %.2f" % (R["heat"]["r0"], R["heat"]["r1"], R["heat"]["rx"]))

print("\n3. Steel lot, against its base rate")
w2 = [h for h in newf if h["t"] >= dt.datetime(2026, 11, 6, 21, 0)]       # from WK-4623 back to the first part measured on 9 Nov (WK-4619)
R["lots"] = {}
for L in ("S-2611", "S-2588"):
    a = [h for h in w2 if h["lot"] == L]; o = [h for h in first if h["lot"] == L and h["t"] < dt.datetime(2026, 11, 6, 21, 0)]
    print("   %s: measured from 9 Nov %d parts, %d rejected (%.0f %%), mean head %.1f | before that %d parts, %d rejected | finish load mean %.1f" % (L, len(a), sum(map(out, a)), 100 * sum(map(out, a)) / len(a), st.mean(h["head"] for h in a), len(o), sum(map(out, o)), st.mean(h["finish_load"] for h in a + o)))
    R["lots"][L] = [len(a), sum(map(out, a)), len(o), sum(map(out, o))]
rows = []
for p in sorted(glob.glob(B + "IT/BAZ3_LOG_2026_KW*.csv")):
    for r in csv.DictReader(open(p, encoding="ascii", newline=""), delimiter=";"): rows.append((r["PRG"], num(r["AI_016"]), num(r["AI_017"]), dt.datetime.strptime(r["ZEIT"], "%d.%m.%Y %H:%M:%S"), num(r["AI_022"]), num(r["AI_021"]), num(r["AI_018"])))
lotof = {h["part"].replace("-", ""): h["lot"] for h in H}; heavy = collections.defaultdict(list)
for prg, rpm, load, *_ in rows:
    if prg.endswith("_OP20") and 900 <= rpm <= 1750 and load > 35: heavy[lotof.get(prg[:6], "")].append(load)
for L in ("S-2588", "S-2611"): print("   spindle load while roughing (900 to 1750 1/min, above 35 %%), %s: %d minutes, mean %.1f %%, spread %.1f" % (L, len(heavy[L]), st.mean(heavy[L]), st.pstdev(heavy[L])))
R["load"] = {L: [len(heavy[L]), st.mean(heavy[L]), st.pstdev(heavy[L])] for L in ("S-2588", "S-2611")}

print("\n4. Shift (end of the run, clock put right), all holes after the service")
R["shift"] = {}
for s_ in ("early", "late"):
    a = [h for h in new if h["shift"] == s_]; wm = [h for h in a if h["head"] >= hot]
    print("   %-5s %d holes, %d rejected | of these warm (%.1f or more) %d, rejected %d | mean head %.1f" % (s_, len(a), sum(map(out, a)), hot, len(wm), sum(map(out, wm)), st.mean(h["head"] for h in a))); R["shift"][s_] = [len(a), sum(map(out, a)), len(wm), sum(map(out, wm))]

print("\n5. Tool T14: hours of spindle running since the last change")
tt = [h for h in new if h["T14"] is not None]
def partial(a, b, c): rab, rac, rbc = f(tt, a, b), f(tt, a, c), f(tt, b, c); return (rab - rac * rbc) / math.sqrt((1 - rac ** 2) * (1 - rbc ** 2))
print("   correlation Y with T14 hours after the service %.2f, with the head temperature held fixed %.2f | Y with head, T14 hours held fixed %.2f" % (f(tt, "T14", "y"), partial("y", "T14", "head"), partial("y", "head", "T14")))
rj = sorted((h for h in new if out(h)), key=lambda h: h["T14"]); print("   rejected holes with the newest T14: %s %.1f h, Y %+.3f | with the oldest: %s %.1f h, Y %+.3f" % (rj[0]["part"], rj[0]["T14"], rj[0]["y"], rj[-1]["part"], rj[-1]["T14"], rj[-1]["y"]))
fr = [h for h in new if h["T14"] <= 14]; print("   holes in the first 14 h after a change: %d, rejected %d" % (len(fr), sum(map(out, fr))))
R["tool"] = dict(r=f(tt, "T14", "y"), partial=partial("y", "T14", "head"), new=[rj[0]["part"], rj[0]["n"], rj[0]["T14"], rj[0]["y"]], old=[rj[-1]["part"], rj[-1]["n"], rj[-1]["T14"], rj[-1]["y"]])

print("\n6. Service on 29 October: cooling flow and supply temperature")
off = lambda t: dt.timedelta(minutes=7 if t < dt.datetime(2026, 10, 25, 3) else 67)
q = [(t - off(t), fl, su, hd, rpm) for _, rpm, _, t, fl, su, hd in rows]
g = lambda a, b, i=1: [x[i] for x in q if a <= x[0] < b and x[1] > 0]
b1 = g(dt.datetime(2026, 10, 5), SERV); h0 = g(SERV - dt.timedelta(hours=1), SERV); h1 = g(dt.datetime(2026, 10, 29, 12, 25), dt.datetime(2026, 10, 29, 13, 25)); td = g(dt.datetime(2026, 11, 20), dt.datetime(2026, 11, 21))
print("   flow 5 Oct to the service: mean %.1f, daily means %.1f to %.1f l/min | last hour before %.1f | first hour after %.1f | today %.1f" % (st.mean(b1), *((min(z), max(z)) if (z := [st.mean(g(dt.datetime(2026, 10, d), dt.datetime(2026, 10, d) + dt.timedelta(days=1))) for d in list(range(5, 10)) + list(range(12, 17)) + list(range(19, 24)) + [26, 27, 28]]) else (0, 0)), st.mean(h0), st.mean(h1), st.mean(td)))
sv = [x for x in q if x[1] == 0]; print("   flow is zero only from %s to %s (%d minutes)" % (sv[0][0].strftime("%d.%m. %H:%M"), sv[-1][0].strftime("%d.%m. %H:%M"), len(sv)))
su0, su1 = [x[2] for x in q if x[0] < SERV], [x[2] for x in q if x[0] > SERV]; print("   supply temperature before %.1f to %.1f, mean %.2f | after %.1f to %.1f, mean %.2f" % (min(su0), max(su0), st.mean(su0), min(su1), max(su1), st.mean(su1)))
lo = next(x for x in q if x[1] < 16 and x[1] > 0); print("   first minute below 16 l/min: %s | first day with a daily mean below 16: %s" % (lo[0].strftime("%d.%m. %H:%M"), next(d for d in sorted({x[0].date() for x in q}) if st.mean(x[1] for x in q if x[0].date() == d and x[1] > 0) < 16)))
dm = {str(d): st.mean(x[1] for x in q if x[0].date() == d and x[1] > 0 and (d != SERV.date() or x[0] > SERV + dt.timedelta(hours=2, minutes=12))) for d in sorted({x[0].date() for x in q})}
R["flow"] = dict(before=st.mean(b1), dmin=min(z), dmax=max(z), h0=st.mean(h0), h1=st.mean(h1), today=st.mean(td), supply0=[min(su0), max(su0)], supply1=[min(su1), max(su1)], daily=dm)
ga, gb = dt.datetime(2026, 11, 5, 9, 11), dt.datetime(2026, 11, 5, 11, 34); f0, f1 = g(ga - dt.timedelta(minutes=30), ga), g(gb, gb + dt.timedelta(minutes=30))
print("   gap in the log on 5 Nov (PC restarted): flow in the half hour before %.1f, after %.1f l/min" % (st.mean(f0), st.mean(f1))); R["gap"] = [st.mean(f0), st.mean(f1)]
msg = [l.split() for l in open(B + "IT/MELDUNGEN_BAZ3_EXPORT.txt", encoding="ascii") if re.match(r"\d{8} \d{6}\s+7041", l)]
R["n7041"] = [len(msg), msg[0][0], msg[0][1], len({m[0] for m in msg})]; print("   note 7041: %d times on %d days, first on %s" % (len(msg), len({m[0] for m in msg}), msg[0][0]))
print("   note 7042 (stop at 8 l/min):", sum("7042" in l for l in open(B + "IT/MELDUNGEN_BAZ3_EXPORT.txt", encoding="ascii")), "times")

print("\n7. Repairs: the same piece of steel bored again")
nn = [h for h in new if h["n"] > 0]; gd, bd = [h for h in nn if not out(h)], [h for h in nn if out(h)]
print("   good after repair %d, mean head %.1f (%.1f to %.1f) | outside again %d, mean head %.1f (%.1f to %.1f)" % (len(gd), st.mean(h["head"] for h in gd), min(h["head"] for h in gd), max(h["head"] for h in gd), len(bd), st.mean(h["head"] for h in bd), min(h["head"] for h in bd), max(h["head"] for h in bd)))
R["repair"] = dict(good=[len(gd), st.mean(h["head"] for h in gd)], bad=[len(bd), st.mean(h["head"] for h in bd)])
print("\n8. The new colleague started on Monday 2 November. Parts bored after the service and before that day:")
pre = [h for h in newf if h["t"] < dt.datetime(2026, 11, 1)]; [print("   %s bored %s head %.1f Y %+.3f" % (h["part"], h["t"].strftime("%a %d.%m. %H:%M"), h["head"], h["y"])) for h in pre]
R["pre"] = [[h["part"], h["t"].strftime("%d.%m."), h["head"], h["y"]] for h in pre]
json.dump(R, open(S + "checks.json", "w"), indent=1, ensure_ascii=False)
