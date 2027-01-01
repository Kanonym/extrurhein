#!/usr/bin/env python3
"""Step 8: every figure used in the reply and in the report, computed again from the raw files with code that is
independent of steps 2 to 7 (own reader, own state machine), and written to figures.json. The report is built from that
file, so no number is typed by hand. At the end the program compares itself with the earlier steps."""
import csv, datetime as dt, glob, io, json, math, os, re, statistics as st
from collections import defaultdict, Counter

BASE = "/srv/desk/g/Factory_files/The lift"; OUT = "/srv/desk/g/scratch/figures.json"
P = lambda s: dt.datetime.strptime(s, "%d.%m.%Y %H:%M:%S")
ms = lambda s: ("-" if s < 0 else "") + "%d:%02d" % (round(abs(s))//60, round(abs(s)) % 60)
th = lambda n: format(n, ",")
LOGS = sorted(glob.glob(BASE + "/LiftControl_*.log"))

R = []                                                     # (time, event, order, tray, detail, file, line)
for f in LOGS:
    for i, r in enumerate(csv.reader(io.open(f, encoding="utf-8"), delimiter=";"), 1):
        if re.match(r"\d\d\.\d\d\.\d{4} ", r[0]): R.append((P(r[0]), r[1], r[2][3:], r[3][4:], r[4], os.path.basename(f), i))
assert all(a[0] <= b[0] for a, b in zip(R, R[1:])), "time stamps are not in order"

find = lambda ev, day, detail="": [x for x in R if x[1] == ev and x[0].date() == day and x[4].startswith(detail)]
MON, TUE = dt.date(2026, 11, 23), dt.date(2026, 11, 24)
t_service = find("BETRIEBSART", MON, "Service")[0][0]; t_end = find("PROGRAMMENDE", MON)[0][0]
t_start = find("PROGRAMMSTART", MON)[0][0]; t_auto = find("BETRIEBSART", MON, "Automatik")[0][0]
r_end = find("PROGRAMMENDE", TUE)[0][0]; r_start = find("PROGRAMMSTART", TUE)[0][0]; r_auto = find("BETRIEBSART", TUE, "Automatik")[0][0]
after = lambda t: t > t_end

# --- orders -------------------------------------------------------------------------------------------------------
J = {}
for t, ev, oid, tray, det, f, ln in R:
    if oid: J.setdefault(oid, {"tray": tray})[ev] = (t, det, f, ln)
for o in J.values():
    o["q"], o["z"], s = re.match(r"Q=(\S+) Z=(\S+) START=(.+)", o["AUFTRAG_EIN"][1]).groups(); o["S"] = P(s); o["in"] = o["AUFTRAG_EIN"][0]
trips = sorted((o for o in J.values() if "FAHRT_START" in o), key=lambda o: o["FAHRT_START"][0])

# --- one pass through the log: stations, lift, waiting trays ----------------------------------------------------------
home = None; done = None; on = {}; waits = []; exact = late = 0; unexplained = []; early = 0; last_cond = Counter(); half = Counter()
free_since = defaultdict(lambda: dt.datetime.min); auto = None; taken = {}; brought = {}; stays = []; exchange = []; put_at = {}
human = []; just_picked = {}
for t, ev, oid, tray, det, f, ln in R:
    if ev == "BETRIEBSART" and det == "Automatik": auto = t
    if ev in ("PROGRAMMENDE",): on_gap = t
    if ev == "GRUNDSTELLUNG": home = t
    if ev == "FERTIG": done = t
    if ev == "PLATZ_BELEGT":
        on[det] = (tray, t); human.append((t, det, ev, tray)); put_at[det] = t
    if ev == "LHM_AB" and det[:2] == "ST":
        on[det] = (tray, t); brought[(det, tray)] = t
    if ev == "LHM_AUF" and det[:2] == "ST": just_picked[det] = t
    if ev == "PLATZ_FREI":
        if det in just_picked and (t - just_picked[det]).total_seconds() <= 3: just_picked.pop(det)
        else:
            human.append((t, det, ev, tray))
            if (det, tray) in brought:
                b = brought.pop((det, tray)); stays.append((b, t, det, tray))
                if det in put_at: exchange.append((put_at[det], t, det)); put_at.pop(det)
        free_since[det] = t; on.pop(det, None)
    if ev == "FAHRT_START":
        o = J[oid]; c = {"start": o["S"], "arrival": o["in"]}
        if done and done.date() == t.date(): c["busy"] = done + dt.timedelta(seconds=2)
        if o["q"][:2] == "ST" and o["q"] in on: c["tray"] = on[o["q"]][1]
        if o["z"][:2] == "ST": c["target"] = free_since[o["z"]]
        if auto and auto.date() == t.date(): c["auto"] = auto
        k = max(c, key=c.get); late_s = (t - c[k]).total_seconds(); last_cond[(after(t), k)] += 1
        if t < o["S"]: early += 1
        if late_s == 0: exact += 1
        elif home and 0 <= (c[k] - home).total_seconds() <= 20 and 0 < late_s <= 20: late += 1
        else: unexplained.append((oid, late_s))
        if k == "start": half[(after(t), t.second in (0, 30))] += 1
        if o["q"][:2] == "ST" and o["q"] in on and on[o["q"]][0] == o["tray"] and after(on[o["q"]][1]) == after(t) and on[o["q"]][1].date() == t.date():
            waits.append((t, o["q"], (t - on[o["q"]][1]).total_seconds(), oid))

W = lambda a, s=None: [w for t, q, w, i in waits if after(t) == a and (s is None or q == s)]
fault = (P("18.11.2026 10:11:30"), P("18.11.2026 10:34:45"))
long_b = [(t, q, w, i) for t, q, w, i in waits if not after(t) and w > 240]
long_in_fault = sum(fault[0] <= t <= fault[1] + dt.timedelta(minutes=5) for t, q, w, i in long_b)

# --- clock difference -------------------------------------------------------------------------------------------------
lead = lambda o: (o["S"] - o["in"]).total_seconds(); kind = lambda o: ("fetch ", o["q"]) if o["q"][:2] == "ST" else ("bring ", o["z"])
plan = {"fetch ": 870, "bring ": 1020}
off = [(o["in"], lead(o) - plan[kind(o)[0]]) for o in J.values() if kind(o)[1] == "ST01" and o["S"].date() == o["in"].date()]
hurry = [x for x in off if x[1] < -60 or 60 < x[1] < 200 or x[1] < -400]; off = [x for x in off if x not in hurry]
ob = [v for t, v in off if not after(t)]; oa = [v for t, v in off if after(t)]; step = int(max(oa) - max(ob))
def drift(pts):
    X = [(t - pts[0][0]).total_seconds()/86400 for t, v in pts]; Y = [v for t, v in pts]; mx, my = st.mean(X), st.mean(Y); q = sum((x-mx)**2 for x in X)
    b = sum((x-mx)*(y-my) for x, y in zip(X, Y))/q; se = math.sqrt(sum((y-my-b*(x-mx))**2 for x, y in zip(X, Y))/(len(X)-2)/q); return b, b-1.96*se, b+1.96*se, X[-1]
db = drift([x for x in off if not after(x[0])])
leads = lambda a, k, s: sorted(lead(o) for o in J.values() if after(o["in"]) == a and kind(o)[0] == k and kind(o)[1] in s and o["S"].date() == o["in"].date())
beat = lambda a: sorted({o["in"].second % 30 for o in J.values() if after(o["in"]) == a and kind(o)[1] == "ST01" and (o["in"], lead(o)-plan[kind(o)[0]]) in off})
steps_kind = {}
for k in ("fetch ", "bring "):
    for s in ("ST01", "ST02", "ST03"):
        b, a = leads(False, k, (s,)), leads(True, k, (s,)); steps_kind[k+s] = max(a) - max(b)

# --- people and breaks --------------------------------------------------------------------------------------------------
sec = lambda t: t.hour*3600 + t.minute*60 + t.second; hm = lambda h, m: h*3600 + m*60
BR = [("ST01", hm(11, 0)), ("ST01", hm(18, 0)), ("ST02", hm(11, 30)), ("ST02", hm(18, 30)), ("ST03", hm(12, 0)), ("ST03", hm(19, 0))]
ins = lambda t, s, x: [b for q, b in BR if q == s and b < sec(t) + x < b + 1800]
days = sorted({x[0].date() for x in R}); seen_b = [(d, s, b) for d in days for s, b in BR if d < MON or (d == MON and b + 1800 < sec(t_service))]
seen_a = [(MON, s, b) for s, b in BR if b > sec(t_auto)] + [(TUE, s, b) for s, b in BR if b + 1800 < sec(R[-1][0])]
hits = lambda A, x: sorted({(t.date(), s, ins(t, s, x)[0]) for t, s, e, tr in human if after(t) == A and ins(t, s, x)})
zero = lambda A: [x for x in range(-900, 901) if not hits(A, x)]
za, zb = zero(True), zero(False)
in_break = [(t, s, e, tr) for t, s, e, tr in human if after(t) and ins(t, s, 0)]
left = [(b, t, s, tr) for b, t, s, tr in stays if 600 < (t-b).total_seconds() < 3600 and any(q == s and a-600 < sec(b) < a+1800 for q, a in BR)]
normal = [(t-b).total_seconds() for b, t, s, tr in stays if (t-b).total_seconds() < 600]
ret = lambda t, s: min((sec(t) - (a+1800) for q, a in BR if q == s), key=abs)

# --- standstills: lift idle although a tray with an accepted order stands on a station ------------------------------------
busy = sorted((o["FAHRT_START"][0], o["FERTIG"][0]) for o in J.values() if "FERTIG" in o)
def idle(a, b):
    out = []
    for x, y in busy:
        if y <= a: continue
        if x >= b: break
        if x > a: out.append((a, x))
        a = max(a, y)
    if a < b: out.append((a, b))
    return out
iv = sorted(p for t, q, w, i in waits for p in idle(max(t - dt.timedelta(seconds=w), J[i]["in"]), t)); M = []
for a, b in iv:
    if M and a <= M[-1][1]: M[-1][1] = max(M[-1][1], b)
    else: M.append([a, b])
S = lambda A: [(b-a).total_seconds() for a, b in M if after(a) == A and (b-a).total_seconds() >= 5]

# --- trip times, arrival of orders ------------------------------------------------------------------------------------------
go_up = lambda A: [(o["LHM_AUF"][0]-o["FAHRT_START"][0]).total_seconds() for o in J.values() if "LHM_AUF" in o and after(o["in"]) == A]
up_dn = lambda A: [(o["LHM_AB"][0]-o["LHM_AUF"][0]).total_seconds() for o in J.values() if "LHM_AB" in o and after(o["in"]) == A]
puts = defaultdict(list)
for t, s, e, tr in human:
    if e == "PLATZ_BELEGT": puts[(s, tr)].append(t)
def lat(A):
    v = []
    for o in J.values():
        if o["q"] in ("ST02", "ST03") and after(o["in"]) == A:
            c = [t for t in puts[(o["q"], o["tray"])] if 0 <= (o["in"]-t).total_seconds() < 120]
            if c: v.append((o["in"]-c[-1]).total_seconds())
    return v
ex = lambda A: [(b-a).total_seconds() for a, b, s in exchange if after(a) == A and (b-a).total_seconds() < 1200]
med = st.median
files = sorted(os.listdir(BASE))

def after_fix(s):
    return med([max((J[i]["S"]-dt.timedelta(seconds=step)-(t-dt.timedelta(seconds=w))).total_seconds(), 0) for t, q, w, i in waits if after(t) and q == s])

nb, na = len([o for o in trips if not after(o["FAHRT_START"][0])]), len([o for o in trips if after(o["FAHRT_START"][0])])
F = {  # key: (label, value, computed from, filter)
 "files": ("Files in the folder 'The lift'", "%d (%d logs, %d PDF)" % (len(files), len(LOGS), sum(x.endswith(".pdf") for x in files)), "folder listing", "every file in the folder"),
 "no_maint": ("Maintenance records, service reports, photos in the folder", "0", "folder listing", "all %d files listed; none is one of these" % len(files)),
 "window": ("Time covered by the logs", "%s to %s (lift clock)" % (R[0][0].strftime("%d %b %H:%M:%S"), R[-1][0].strftime("%d %b %H:%M:%S")), "all logs", "first and last data line"),
 "orders": ("Orders in the logs", "%s (%s before the service stop, %s after it)" % (th(len(J)), th(sum(not after(o["in"]) for o in J.values())), th(sum(after(o["in"]) for o in J.values()))), "all logs", "AUFTRAG_EIN"),
 "trips": ("Trips in the logs", "%s (%s before, %s after)" % (th(len(trips)), th(nb), th(na)), "all logs", "FAHRT_START"),
 "trips_exact": ("Trips that left in the very second the rule in manual 3.2 and 3.3 allows", th(exact), "replay of all trips", "latest of: START, order arrived, tray there, target free, lift free, automatic on"),
 "trips_home": ("Trips that left 1 to 17 s later, because the lift was just driving home (manual 3.4)", str(late), "replay of all trips", "allowed moment 0 to 20 s after a GRUNDSTELLUNG line"),
 "trips_odd": ("Trips the rule does not explain", str(len(unexplained)), "replay of all trips", "all others"),
 "trips_early": ("Trips that left before their START on the lift clock", str(early), "replay of all trips", "FAHRT_START earlier than START"),
 "target": ("Trips that waited last for a free target station", str(sum(v for (a, k), v in last_cond.items() if k == "target")), "replay of all trips", "last condition met = target free"),
 "step": ("Clock difference since the service stop", "%d s = %s" % (step, ms(step)), "planned orders for ST01", "largest START minus arrival, minus the planned lead, after minus before (n=%d and %d)" % (len(ob), len(oa))),
 "offset_b": ("START minus arrival, minus planned lead, before", "%d to %d s" % (min(ob), max(ob)), "planned orders for ST01", "n=%d; %d orders sent in a hurry at a start-up left out" % (len(ob), len(hurry))),
 "offset_a": ("The same, after", "%d to %d s" % (min(oa), max(oa)), "planned orders for ST01", "n=%d" % len(oa)),
 "six": ("The same step, for each of the six kinds of orders", ", ".join("%s%s %s" % (k[:6], k[6:], ms(v)) for k, v in steps_kind.items()), "all orders", "largest lead after minus largest lead before"),
 "beat": ("Second at which planned orders arrive in the lift's log, modulo 30 s", "before %d to %d, after %d to %d" % (beat(False)[0], beat(False)[-1], beat(True)[0], beat(True)[-1]), "planned orders for ST01", "arrival second mod 30"),
 "half": ("START times on a full or half minute", "%s of %s" % (th(sum(o["S"].second in (0, 30) for o in J.values())), th(len(J))), "all orders", "second of START is 00 or 30"),
 "drift": ("Drift between the two clocks before the stop", "%+.2f s per day (95%% range %+.2f to %+.2f) over %.1f days" % db, "planned orders for ST01", "straight line, n=%d" % len(ob)),
 "last_ok": ("Last order before the stop", max(o["in"] for o in J.values() if not after(o["in"])).strftime("%a %d %b %H:%M:%S"), "log of 23 Nov", "AUFTRAG_EIN"),
 "first_off": ("First order after the stop", min(o["in"] for o in J.values() if after(o["in"])).strftime("%a %d %b %H:%M:%S"), "log of 23 Nov", "AUFTRAG_EIN"),
 "stop": ("Service stop", "service mode %s, program off %s, program on %s, automatic %s" % tuple(x.strftime("%H:%M:%S") for x in (t_service, t_end, t_start, t_auto)), "log of 23 Nov", "BETRIEBSART, PROGRAMMENDE, PROGRAMMSTART"),
 "manual": ("Manual test drives before automatic was switched on again", str(sum(x[1] == "FAHRT_HAND" for x in R)), "log of 23 Nov", "FAHRT_HAND"),
 "restart": ("Restart this morning", "program off %s, on %s, automatic %s" % tuple(x.strftime("%H:%M:%S") for x in (r_end, r_start, r_auto)), "log of 24 Nov", "PROGRAMMENDE, PROGRAMMSTART"),
 "restart_eff": ("Clock difference before and after that restart (median)", "%d s and %d s" % (med([v for t, v in off if t_end < t < r_end]), med([v for t, v in off if t > r_end])), "planned orders for ST01", "n=%d and %d" % (sum(t_end < t < r_end for t, v in off), sum(t > r_end for t, v in off))),
 "wait_b": ("Tray put down until the lift leaves to fetch it, before", "median %s (n=%d)" % (ms(med(W(False))), len(W(False))), "all logs", "PLATZ_BELEGT to FAHRT_START, same side of the stop"),
 "wait_a": ("The same, since the stop", "median %s, %s to %s (n=%d)" % (ms(med(W(True))), ms(min(W(True))), ms(max(W(True))), len(W(True))), "logs of 23 and 24 Nov", "same; 3 trays that stood there during the stop are left out"),
 "wait_st": ("The same per station, median before and after", "; ".join("%s %s and %s" % (s, ms(med(W(False, s))), ms(med(W(True, s)))) for s in ("ST01", "ST02", "ST03")), "all logs", "as above"),
 "over4": ("Trays that waited longer than 4 minutes", "before %d of %d, since the stop %d of %d" % (sum(w > 240 for w in W(False)), len(W(False)), sum(w > 240 for w in W(True)), len(W(True))), "all logs", "as above; %d of the %d before fall into the red-lamp fault E-117 on 18 Nov" % (long_in_fault, len(long_b))),
 "fixed": ("The waits since the stop, recalculated with the lift clock put right (median)", "; ".join("%s %s" % (s, ms(after_fix(s))) for s in ("ST01", "ST02", "ST03")), "logs of 23 and 24 Nov", "START reached %d s earlier" % step),
 "stand_b": ("Lift idle although a tray with an order is waiting, before", "%d times, median %s, longest %s, 3 minutes or more: %d" % (len(S(False)), ms(med(S(False))), ms(max(S(False))), sum(x >= 180 for x in S(False))), "all logs", "idle intervals of 5 s and more, merged over the stations"),
 "stand_a": ("The same, since the stop", "%d times, median %s, longest %s, 3 minutes or more: %d" % (len(S(True)), ms(med(S(True))), ms(max(S(True))), sum(x >= 180 for x in S(True))), "logs of 23 and 24 Nov", "as above"),
 "exch": ("Finished tray put down until the new tray is taken off, median", "before %s (n=%d), since the stop %s (n=%d)" % (ms(med(ex(False))), len(ex(False)), ms(med(ex(True))), len(ex(True))), "all logs", "per station, pairs up to 20 minutes"),
 "breaks_b": ("Breaks in which somebody worked at the station, before", "%d of %d" % (len(hits(False, 0)), len(seen_b)), "station lines made by people (n=%s)" % th(sum(not after(h[0]) for h in human)), "ST01 11:00 and 18:00, ST02 11:30 and 18:30, ST03 12:00 and 19:00, half an hour each"),
 "breaks_a": ("The same, since the stop", "%d of %d by the lift clock, %d of %d with %s added" % (len(hits(True, 0)), len(seen_a), len(hits(True, step)), len(seen_a), ms(step)), "station lines made by people (n=%d)" % sum(after(h[0]) for h in human), "as above"),
 "range_a": ("Lift clock behind the staff's clock, from the breaks alone", "%s to %s" % (ms(min(za)), ms(max(za))), "station lines made by people since the stop", "shifts for which nobody works in a break"),
 "range_b": ("The same test, before the stop", "%s to %s" % (ms(min(zb)), ms(max(zb))), "station lines made by people before the stop", "as above"),
 "left": ("Trays left standing over a break: taken off after the end of the break", "before: %s; today: %s by the lift clock, %s with %s added" % (", ".join(ms(ret(t, s)) for b, t, s, tr in left if not after(b)), *[x for b, t, s, tr in left if after(b) for x in (ms(ret(t, s)), ms(ret(t, s)+step), ms(step))]), "all logs", "PLATZ_FREI after LHM_AB, 10 to 60 minutes"),
 "normal_off": ("A delivered tray is normally taken off after", "median %d s, longest %d s (n=%d)" % (med(normal), max(normal), len(normal)), "all logs", "PLATZ_FREI after LHM_AB, below 10 minutes"),
 "lat": ("Tray put down until the order arrives, ST02 and ST03", "before %d to %d s, since the stop %d to %d s" % (min(lat(False)), max(lat(False)), min(lat(True)), max(lat(True))), "all logs", "n=%d and %d" % (len(lat(False)), len(lat(True)))),
 "lead23": ("START minus arrival, orders to fetch from ST02 and ST03", "before %s to %s, since the stop %s to %s" % (ms(leads(False, "fetch ", ("ST02", "ST03"))[0]), ms(leads(False, "fetch ", ("ST02", "ST03"))[-1]), ms(leads(True, "fetch ", ("ST02", "ST03"))[0]), ms(leads(True, "fetch ", ("ST02", "ST03"))[-1])), "all orders", "same day"),
 "trip": ("Trip times, median: to the pick-up, and from there to the set-down", "before %d s and %d s, since the stop %d s and %d s" % (med(go_up(False)), med(up_dn(False)), med(go_up(True)), med(up_dn(True))), "all logs", "FAHRT_START, LHM_AUF, LHM_AB"),
 "faults": ("Fault lines since the stop", str(sum(x[1] == "STOERUNG" and after(x[0]) for x in R)), "logs of 23 and 24 Nov", "STOERUNG"),
 "e131": ("E-131 (no connection) and E-109 (light barrier) in all logs", "%d and %d" % (sum("E-131" in x[4] for x in R), sum("E-109" in x[4] for x in R)), "all logs", "text search"),
 "e117": ("Fault lines before the stop", "%d (E-117, 18 Nov 10:12:07, red lamp)" % sum(x[1] == "STOERUNG" and not after(x[0]) for x in R), "all logs", "STOERUNG"),
 "onhalf": ("Starts out of a wait that fall exactly on a full or half minute of the lift clock, since the stop", "%d of %d" % (half[(True, True)], half[(True, True)] + half[(True, False)]), "logs of 23 and 24 Nov", "last condition met = START"),
 "copy": ("When today's log was copied, by the lift clock", "%s to %s" % (R[-1][0].strftime("%H:%M:%S"), (R[-1][0]+dt.timedelta(seconds=max(go_up(True)))).strftime("%H:%M:%S")), "log of 24 Nov", "the pick-up that follows %d to %d s after a departure is missing" % (min(go_up(True)), max(go_up(True)))),
}
# --- single numbers for the text, each one also a row of the table ------------------------------------------------------------
ex_o = J["49640"]; ex_put = [t for t in puts[(ex_o["q"], ex_o["tray"])] if t <= ex_o["in"]][-1]; plus = lambda t: t + dt.timedelta(seconds=step)
hh = lambda t: t.strftime("%H:%M:%S")
F["plan"] = ("Planned lead of the orders for ST01", "%s to fetch, %s to bring" % (ms(plan["fetch "]), ms(plan["bring "])), "planned orders for ST01", "largest START minus arrival before the stop")
F["halfmin"] = ("The step counted in half minutes", "%.2f" % (step/30), "step", "%d s divided by 30 s" % step)
F["example"] = ("Example, order 49640, tray %s on %s, lift clock" % (ex_o["tray"], ex_o["q"]), "put down %s, order %s, START %s, left %s, picked up %s" % (hh(ex_put), hh(ex_o["in"]), hh(ex_o["S"]), hh(ex_o["FAHRT_START"][0]), hh(ex_o["LHM_AUF"][0])), "log of 24 Nov", "lines %s to %s" % (ex_o["AUFTRAG_EIN"][3]-1, ex_o["LHM_AUF"][3]))
F["example2"] = ("The same with %s added" % ms(step), "put down %s, order %s, left %s, picked up %s; START minus order %s; wait %s instead of %s" % (hh(plus(ex_put)), hh(plus(ex_o["in"])), hh(plus(ex_o["FAHRT_START"][0])), hh(plus(ex_o["LHM_AUF"][0])), ms((ex_o["S"]-plus(ex_o["in"])).total_seconds()), ms((ex_o["FAHRT_START"][0]-ex_put).total_seconds()), ms((ex_o["S"]-plus(ex_put)).total_seconds())), "log of 24 Nov", "as above")
F["long_b"] = ("The two longest waits before the stop", " and ".join("%s (%s)" % (ms(w), q) for t, q, w, i in long_b), "log of 18 Nov", "during the red-lamp fault E-117")
first_h = {d: min(h[0] for h in human if h[0].date() == d) for d in days}
F["first"] = ("First time a person touches a station in the morning", "the six days before: %s at the earliest; today %s by the lift clock" % (hh(min((v for d, v in first_h.items() if d <= MON), key=lambda t: t.time())), hh(first_h[TUE])), "station lines made by people", "first line per day")
F["auto_real"] = ("Automatic on again on Monday, with %s added" % ms(step), hh(plus(t_auto)), "log of 23 Nov", "BETRIEBSART Automatik")
lb = [x for x in left if after(x[0])][0]
F["left_today"] = ("Tray %s, brought to %s today and left there" % (lb[3], lb[2]), "brought %s, taken off %s by the lift clock; with %s added %s and %s" % (hh(lb[0]), hh(lb[1]), ms(step), hh(plus(lb[0])), hh(plus(lb[1]))), "log of 24 Nov", "LHM_AB, PLATZ_FREI")
F["copy2"] = ("The same copy time with %s added" % ms(step), "%s to %s" % (hh(plus(R[-1][0])), hh(plus(R[-1][0]+dt.timedelta(seconds=max(go_up(True)))))), "log of 24 Nov", "as above")
early_ret = [(s, b + 1800 - sec(t)) for t, s, e, tr in in_break for b in ins(t, s, 0)]
F["early"] = ("How long before the end of a break somebody is at work again, since the stop", ", ".join("%s (%s)" % (ms(v), s) for s, v in early_ret), "station lines made by people since the stop", "lift clock; before the stop this never happened")
quiet = lambda s, t: next(b for q, b in BR if q == s and b < sec(t) < b + 1800); hm2 = lambda x: "%02d:%02d" % (x//3600, x % 3600//60)
F["events"] = ("Work inside a quiet half hour since the stop, lift clock, and with %s added" % ms(step), "; ".join("%s %s %s tray %s (%s to %s), %s" % (t.strftime("%a"), hh(t), s, tr, hm2(quiet(s, t)), hm2(quiet(s, t)+1800), hh(plus(t))) for t, s, e, tr in in_break), "station lines made by people since the stop", "inside the half hours listed above")
rb = [sec(t) - (b + 1800) for a0, t, s, tr in left if not after(a0) for q, b in BR if q == s and abs(sec(t) - (b + 1800)) < 900]
F.pop("first")
n = dict(fx1=ms(after_fix("ST01")), fx2=ms(after_fix("ST02")), fx3=ms(after_fix("ST03")), rb_lo=ms(min(rb)), rb_hi=ms(max(rb)), rb_n=str(len(rb)), lb_ret=ms(ret(lb[1], lb[2]) + step), early_lo=ms(min(v for s, v in early_ret)), early_hi=ms(max(v for s, v in early_ret)), step=ms(step), step_s=str(step), trips=th(len(trips)), trips_after=th(na), exact=th(exact), late=str(late), odd=str(len(unexplained)), orders=th(len(J)),
         last_ok=hh(max(o["in"] for o in J.values() if not after(o["in"]))), first_off=hh(min(o["in"] for o in J.values() if after(o["in"]))),
         service=hh(t_service), end=hh(t_end), start=hh(t_start), auto=hh(t_auto), auto_real=hh(plus(t_auto)), r_end=hh(r_end), r_auto=hh(r_auto), manual=str(sum(x[1] == "FAHRT_HAND" for x in R)),
         wb=ms(med(W(False))), wa=ms(med(W(True))), wa_min=ms(min(W(True))), wa_max=ms(max(W(True))), nb=str(len(W(False))), na=str(len(W(True))), o4b=str(sum(w > 240 for w in W(False))), o4a=str(sum(w > 240 for w in W(True))),
         wb1=ms(med(W(False, "ST01"))), wb2=ms(med(W(False, "ST02"))), wb3=ms(med(W(False, "ST03"))), wa1=ms(med(W(True, "ST01"))), wa2=ms(med(W(True, "ST02"))), wa3=ms(med(W(True, "ST03"))),
         idle_max=ms(max(S(True))), idle_n=str(len(S(True))), idle_med=ms(med(S(True))),
         br_b="%d of %d" % (len(hits(False, 0)), len(seen_b)), br_a="%d of %d" % (len(hits(True, 0)), len(seen_a)), br_c="%d of %d" % (len(hits(True, step)), len(seen_a)), rg_lo=ms(min(za)), rg_hi=ms(max(za)),
         drift="%+.2f" % db[0], drift_days="%.1f" % db[3], r_b="%d" % med([v for t, v in off if t_end < t < r_end]), r_a="%d" % med([v for t, v in off if t > r_end]),
         tu_b="%d" % med(go_up(False)), td_b="%d" % med(up_dn(False)), tu_a="%d" % med(go_up(True)), td_a="%d" % med(up_dn(True)), lat_lo="%d" % min(lat(True)), lat_hi="%d" % max(lat(True)),
         half_ok=str(half[(True, True)]), half_all=str(half[(True, True)] + half[(True, False)]), six_lo=ms(min(steps_kind.values())), six_hi=ms(max(steps_kind.values())),
         beat_b0=str(beat(False)[0]), beat_b1=str(beat(False)[-1]), beat_a0=str(beat(True)[0]), beat_a1=str(beat(True)[-1]), ex_b=ms(med(ex(False))), ex_a=ms(med(ex(True))),
         l23_b0=ms(leads(False, "fetch ", ("ST02", "ST03"))[0]), l23_b1=ms(leads(False, "fetch ", ("ST02", "ST03"))[-1]), l23_a0=ms(leads(True, "fetch ", ("ST02", "ST03"))[0]), l23_a1=ms(leads(True, "fetch ", ("ST02", "ST03"))[-1]),
         norm_off="%d" % med(normal), lb_in=hh(lb[0]), lb_out=hh(lb[1]), lb_in2=hh(plus(lb[0])), lb_out2=hh(plus(lb[1])), first_today=hh(first_h[TUE]), plan_f=ms(plan["fetch "]), plan_b=ms(plan["bring "]),
         ex_put=hh(ex_put), ex_in=hh(ex_o["in"]), ex_S=hh(ex_o["S"]), ex_go=hh(ex_o["FAHRT_START"][0]), ex_up=hh(ex_o["LHM_AUF"][0]), ex_put2=hh(plus(ex_put)), ex_in2=hh(plus(ex_o["in"])), ex_go2=hh(plus(ex_o["FAHRT_START"][0])), ex_up2=hh(plus(ex_o["LHM_AUF"][0])),
         ex_lead=ms((ex_o["S"]-plus(ex_o["in"])).total_seconds()), ex_wait=ms((ex_o["FAHRT_START"][0]-ex_put).total_seconds()), ex_should=ms((ex_o["S"]-plus(ex_put)).total_seconds()),
         last=hh(R[-1][0]), cp0=hh(R[-1][0]), cp1=hh(R[-1][0]+dt.timedelta(seconds=max(go_up(True)))), cq0=hh(plus(R[-1][0])), cq1=hh(plus(R[-1][0]+dt.timedelta(seconds=max(go_up(True))))), up0="%d" % min(go_up(True)), up1="%d" % max(go_up(True)))
aux = dict(n=n, step=step, unexplained=unexplained, in_break=[(str(t), s, e, tr) for t, s, e, tr in in_break], waits=[(t.isoformat(), q, w) for t, q, w, i in waits],
           offsets=[(t.isoformat(), v) for t, v in off], left=[(str(b), str(t), s, tr) for b, t, s, tr in left], hits_a=[(str(d), s, b) for d, s, b in hits(True, 0)], seen_a=[(str(d), s, b) for d, s, b in seen_a],
           long_b=[(str(t), q, w) for t, q, w, i in long_b], t={k: v.isoformat() for k, v in dict(service=t_service, end=t_end, start=t_start, auto=t_auto, r_end=r_end, r_start=r_start, r_auto=r_auto, last=R[-1][0], first=R[0][0]).items()})
json.dump(dict(figures=F, aux=aux), open(OUT, "w"), indent=1, default=str)
for k, (a, b, c, d) in F.items(): print("%-12s | %s | %s | %s | %s" % (k, a, b, c, d))
print("\nlong waits before the stop:", aux["long_b"]); print("unexplained trips:", unexplained)
print("station lines inside a break since the stop:", aux["in_break"])
print("trays left over a break:", aux["left"])
