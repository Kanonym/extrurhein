#!/usr/bin/env python3
"""The figures block: every number in the report and in the reply is computed here, with its source and its filter.
Writes figures.json (the block) and series.json (tables and chart data). Needs nothing but the folder Factory_files/IT."""
import csv, json, re
from collections import Counter, defaultdict, OrderedDict
from datetime import datetime, timedelta, date, time
from pathlib import Path
from statistics import mean, median

IT = Path("/srv/desk/d/Factory_files/IT")
OUT = Path("/srv/desk/d/scratch")
NOW = datetime(2026, 11, 20, 14, 0)
CHANGE = datetime(2026, 10, 25, 3, 0)               # end of summer time
WEEKS = list(range(41, 48)); BEFORE = WEEKS[:-1]
MON = {k: date(2026, 10, 5) + timedelta(weeks=k - 41) for k in WEEKS}
week = lambda t: t.isocalendar()[1]
cut = lambda k: datetime.combine(MON[k] + timedelta(days=4), time(14, 0))
num = lambda s: float(s.replace(",", "."))
plant = lambda t: t - timedelta(minutes=7 if t < CHANGE else 67)
D = lambda t: "%s %d %s" % (t.strftime("%a"), t.day, t.strftime("%b"))
DT = lambda t: D(t) + t.strftime(" %H:%M")

F = OrderedDict()
_last = [""]
def fig(key, label, value, unit, source, rule):
    assert key not in F, key
    if rule == "same": rule = _last[0]               # every row carries its own rule
    _last[0] = rule
    F[key] = dict(figure=label, value=value, unit=unit, source=source, filter=rule)
    return value
S = OrderedDict()
SB, SP, SL, SM1, SM3 = "FLS bookings", "FLS work packages", "CNC 3 machine log", "CNC 1 message list", "CNC 3 message list"

# ---------------------------------------------------------------- read
bk = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Buchungen_20261005_20261120_ohne_Personal.csv").open(encoding="ascii", newline=""), delimiter=";"))
ap = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Arbeitspakete.csv").open(encoding="ascii", newline=""), delimiter=";"))
for i, r in enumerate(bk): r["t"] = datetime.strptime(r["Buchung"], "%d.%m.%Y %H:%M"); r["line"] = i + 2
moved = [r for r in bk if r["Platz"] == "BAZ1" and r["Terminal"] == "T09"]
fig("moved", "Bookings of one job booked to BAZ1 at the CNC 3 terminal", len(moved), "bookings", SB, "Platz = BAZ1 and Terminal = T09 (FA-205432, 10 Nov 15:30 and 21:48)")
for r in moved: r["Platz"] = "BAZ3"
draw = {r["FA-Nr"]: r["Zeichnung"] for r in ap}; order = {r["FA-Nr"]: r["Auftrag"] for r in ap}
byfa = defaultdict(list)
for r in bk: byfa[r["FA-Nr"]].append(r)
fig("n_bookings", "Bookings read", len(bk), "rows", SB, "all rows")
fig("last_booking", "Last booking", DT(max(r["t"] for r in bk)), "", SB, "latest Buchung")
fig("booked_fa", "Work orders with a booking", len(byfa), "work orders", SB, "distinct FA-Nr")
three = {"Kopfflansch", "Grundrahmen", "Abzugsrahmen", "Zylinder", "Schnecke", "Werkzeugkopf", "Dornhalter"}
m3 = {r["FA-Nr"] for r in bk if r["Platz"] in ("BAZ1", "DZ2", "BAZ3")}
fig("m3_fa", "Work orders booked at CNC 1, 2 or 3", len(m3), "work orders", SB, "distinct FA-Nr with Platz BAZ1, DZ2 or BAZ3")
fig("m3_fa_noorder", "Work orders booked at CNC 1, 2 or 3 without an entry in the work package list", len([f for f in m3 if f not in draw]), "work orders", SB + " and " + SP, "FA-Nr not in FLS_Arbeitspakete.csv")

log = []
for f in sorted((IT / "Machine data").glob("BAZ3_LOG_2026_KW*.csv")):
    for r in csv.DictReader(f.open(encoding="latin-1", newline=""), delimiter=";"):
        raw = datetime.strptime(r["ZEIT"], "%d.%m.%Y %H:%M:%S")
        log.append(dict(raw=raw, t=plant(raw), prg=r["PRG"], st=r["ST"], rpm=num(r["AI_016"]), load=num(r["AI_017"]), head=num(r["AI_018"]), flow=num(r["AI_022"])))
fig("n_log", "Minutes in the CNC 3 log", len(log), "rows", SL, "all rows of the seven weekly files")
fig("log_last_raw", "Last log line, CNC 3's own clock", DT(log[-1]["raw"]), "", SL, "last ZEIT")
fig("log_last", "Last log line, corrected to plant time", DT(log[-1]["t"]), "", SL, "last ZEIT minus 67 min")

runs = []                                            # one entry per program start
for r in log:
    if r["st"] == "2" and runs and runs[-1]["prg"] == r["prg"] and runs[-1]["open"]: runs[-1]["rr"].append(r)
    elif r["st"] == "2": runs.append(dict(prg=r["prg"], rr=[r], open=True))
    elif runs: runs[-1]["open"] = False
on3 = [r for r in bk if r["Terminal"] == "T09" and r["Art"] == "AN"]
runs[0]["fa"] = [r["FA-Nr"] for r in bk if r["Platz"] == "BAZ3" and r["Art"] == "AB"][0]
assert len(runs) - 1 == len(on3)
for x, a in zip(runs[1:], on3): x["fa"], x["an"] = a["FA-Nr"], a["t"]
fit = 0
for x in runs:
    x["start"], x["end"] = x["rr"][0]["t"], x["rr"][-1]["t"] + timedelta(minutes=1)
    x["n"], x["head"], x["flow"] = len(x["rr"]), max(r["head"] for r in x["rr"]), mean(r["flow"] for r in x["rr"])
    x["na"] = x["prg"].endswith("_NA"); x["part"] = x["prg"][:2] + "-" + x["prg"][2:6]
    x["bez"] = {"WK": "Tool head", "DH": "Mandrel holder"}[x["prg"][:2]]
    assert {"WK": "Werkzeugkopf", "DH": "Dornhalter"}[x["prg"][:2]] == byfa[x["fa"]][0]["Bezeichnung"]
    if x["fa"] in draw: assert draw[x["fa"]] == x["part"]; fit += 1
fig("matched", "Program starts on CNC 3 matched one to one with a log-on", len(on3), "pairs", SL + " and " + SB, "n-th program start = n-th log-on at terminal T09; part name fits in every pair")
fig("matched_drawing", "Program starts on CNC 3 with the drawing confirmed by the work package list", sum(1 for x in runs[1:] if x["fa"] in draw), "pairs", SL + " and " + SP, "program WK4476_OP20 = drawing WK-4476 (hyphen differs)")
d0 = [(x["rr"][0]["raw"] - x["an"]).total_seconds() / 60 for x in runs[1:] if x["rr"][0]["raw"] < CHANGE]
d1 = [(x["rr"][0]["raw"] - x["an"]).total_seconds() / 60 for x in runs[1:] if x["rr"][0]["raw"] >= CHANGE]
fig("clock0", "CNC 3 clock minus booking time before 25 Oct", "%d to %d" % (min(d0), max(d0)), "min", SL + " and " + SB, "%d pairs" % len(d0))
fig("clock1", "CNC 3 clock minus booking time since 25 Oct", "%d to %d" % (min(d1), max(d1)), "min", SL + " and " + SB, "%d pairs" % len(d1))
fig("clock", "CNC 3 clock runs ahead since 25 October", 67, "min", SL, "log days run 07:07 to 23:06 instead of 06:00 to 21:59; before 25 October 06:07 to 22:06 (7 min)")

# ---------------------------------------------------------------- output
def shift_min(a, b):
    tot, d = 0, a.date()
    while d <= b.date():
        if d.weekday() < 5:
            lo, hi = max(a, datetime.combine(d, time(6))), min(b, datetime.combine(d, time(22)))
            tot += max(0, (hi - lo).total_seconds() / 60)
        d += timedelta(days=1)
    return tot
fig("h_part", "Shift time Monday 06:00 to Friday 14:00", 72, "h", SL, "two shifts, 06:00 to 22:00, as the log is written and as all bookings fall")
def jobs(p):
    an = [r for r in bk if r["Platz"] == p and r["Art"] == "AN"]; out = []
    for i, a in enumerate(an):
        own = [r["t"] for r in byfa[a["FA-Nr"]] if r["Platz"] == p and r["Art"] == "AB" and r["t"] >= a["t"]]
        nextst = [r["t"] for r in byfa[a["FA-Nr"]] if r["Platz"] != p and r["line"] > a["line"]]
        nxt = [an[i + 1]["t"]] if i + 1 < len(an) else []
        end = min(own + nextst + nxt) if own or nextst else None
        out.append(dict(fa=a["FA-Nr"], bez=a["Bezeichnung"], start=a["t"], end=end))
    return out
J = {"CNC 1": jobs("BAZ1"), "CNC 2": jobs("DZ2")}
pre = [r for r in bk if r["Platz"] == "DZ2" and r["Art"] == "AB" and r["FA-Nr"] not in {j["fa"] for j in J["CNC 2"]}]
for r in pre: J["CNC 2"].insert(0, dict(fa=r["FA-Nr"], bez=r["Bezeichnung"], start=None, end=min([J["CNC 2"][0]["start"]] + [x["t"] for x in byfa[r["FA-Nr"]]])))
running = runs[-1]
J["CNC 3"] = [dict(fa=x["fa"], bez=byfa[x["fa"]][0]["Bezeichnung"], start=x["start"], end=None if x is running else x["end"]) for x in runs if not x["na"]]
NAME = {"Kopfflansch": "Head flange (Kopfflansch)", "Grundrahmen": "Base frame (Grundrahmen)", "Abzugsrahmen": "Haul-off frame (Abzugsrahmen)", "Zylinder": "Barrel (Zylinder)", "Schnecke": "Screw (Schnecke)", "Werkzeugkopf": "Tool head (Werkzeugkopf)", "Dornhalter": "Mandrel holder (Dornhalter)"}
S["output"] = []
for m in J:
    e = [j for j in J[m] if j["end"]]
    part = [sum(week(j["end"]) == k and j["end"] <= cut(k) for j in e) for k in WEEKS]; full = [sum(week(j["end"]) == k for j in e) for k in WEEKS]
    k_ = m.lower().replace(" ", "")
    rule = "finish = end of the first program run in the log" if m == "CNC 3" else "finish = earliest of own log-off, next log-on at the machine, first booking at the next station"
    fig("out_" + k_, m + ": work orders finished this week", part[-1], "work orders", SL if m == "CNC 3" else SB, "week 47 up to Friday 14:00; " + rule)
    fig("avg_" + k_, m + ": average of weeks 41 to 46, same stretch", round(mean(part[:-1]), 1), "work orders", SL if m == "CNC 3" else SB, "Monday 06:00 to Friday 14:00 of each week: " + ", ".join(map(str, part[:-1])))
    S["output"].append(dict(machine=m, part="all", to14=part, full=full))
    for b in sorted({j["bez"] for j in e}): S["output"].append(dict(machine=m, part=NAME[b], to14=[sum(week(j["end"]) == k and j["end"] <= cut(k) and j["bez"] == b for j in e) for k in WEEKS], full=[sum(week(j["end"]) == k and j["bez"] == b for j in e) for k in WEEKS]))

# ---------------------------------------------------------------- right first time
back = defaultdict(list)
for x in runs:
    if x["na"]: back[x["fa"]].append(x)
first = [x for x in runs if not x["na"]]
def measured(fa): return [r for r in byfa[fa] if r["Platz"] == "MESSR"]
open_now = [x for x in first if x is not running and not back[x["fa"]] and measured(x["fa"])[-1]["Art"] == "AN" and measured(x["fa"])[-1]["t"].date() == NOW.date()]
S["rft"] = []
for k in WEEKS:
    a = [x for x in first if x is not running and week(x["end"]) == k]; o = [x for x in a if x in open_now]; c = [x for x in a if back[x["fa"]]]
    S["rft"].append(dict(week=k, first=len(a), open=len(o), back=len(c), ok=len(a) - len(o) - len(c)))
r5 = [x for x in S["rft"] if x["week"] <= 45]; r46, r47 = S["rft"][-2], S["rft"][-1]
fig("rft5_ok", "CNC 3, weeks 41 to 45: right first time", sum(x["ok"] for x in r5), "work orders", SL + " and " + SB, "first run ended in the week, measured, never logged on at CNC 3 again")
fig("rft5_n", "CNC 3, weeks 41 to 45: first runs measured", sum(x["ok"] + x["back"] for x in r5), "work orders", SL + " and " + SB, "same")
fig("rft46_ok", "CNC 3, week 46: right first time", r46["ok"], "work orders", SL + " and " + SB, "same"); fig("rft46_n", "CNC 3, week 46: first runs measured", r46["ok"] + r46["back"], "work orders", SL + " and " + SB, "same")
fig("rft47_ok", "CNC 3, week 47: right first time", r47["ok"], "work orders", SL + " and " + SB, "same"); fig("rft47_n", "CNC 3, week 47: first runs measured", r47["ok"] + r47["back"], "work orders", SL + " and " + SB, "same")
fig("rft47_back", "CNC 3, week 47: first runs that came back", r47["back"], "work orders", SL + " and " + SB, "same")
fig("rft47_open", "CNC 3, week 47: still in the measuring room", r47["open"], "work orders", SB, "measuring log-on today without a log-off: " + ", ".join(x["part"] + " since " + measured(x["fa"])[-1]["t"].strftime("%H:%M") for x in open_now))
fig("back_all", "Work orders that came back to CNC 3 since 9 November", sum(bool(v) for v in back.values()), "work orders", SL + " and " + SB, "second log-on at T09 and a program ending in _NA")
fig("back_runs", "Rework runs started on CNC 3", sum(len(v) for v in back.values()), "runs", SL, "programs ending in _NA")
for x in runs:
    if x["na"]:
        prev = max(y["end"] for y in runs if y["fa"] == x["fa"] and y["end"] <= x["start"])
        assert any(r["Art"] == "AB" and prev <= r["t"] <= x["start"] + timedelta(minutes=10) for r in measured(x["fa"])), x["prg"]
fig("na_after_measure", "Rework runs that started after a measurement of the same work order", sum(x["na"] for x in runs), "runs", SL + " and " + SB, "measuring log-off between the end of the run before and the start of the rework run, checked for each")
fig("back_twice", "Work orders that came back twice", sum(len(v) > 1 for v in back.values()), "work orders", SL, ", ".join(v[0]["part"] for v in back.values() if len(v) > 1))
fig("back_first", "First rework run on CNC 3", DT(min(v[0]["start"] for v in back.values() if v)), "", SL, "first program ending in _NA")
t1 = [x for x in first if x["bez"] == "Tool head" and x is not running and x["end"] >= datetime(2026, 11, 9)]; t2 = [x for x in first if x["bez"] == "Mandrel holder" and x["end"] >= datetime(2026, 11, 9) and x not in open_now]
fig("th_n", "Tool heads finished and measured since 9 November", len(t1), "work orders", SL + " and " + SB, "program WK..., first run ended since 9 November"); fig("th_back", "Tool heads since 9 November that came back", sum(bool(back[x["fa"]]) for x in t1), "work orders", SL + " and " + SB, "same")
fig("mh_n", "Mandrel holders finished and measured since 9 November", len(t2), "work orders", SL + " and " + SB, "program DH..., first run ended since 9 November, without the one being measured"); fig("mh_back", "Mandrel holders since 9 November that came back", sum(bool(back[x["fa"]]) for x in t2), "work orders", SL + " and " + SB, "same")
for m, term in (("cnc1", "T07"), ("cnc2", "T08")):
    fig("back_" + m, "Work orders logged on twice at " + {"cnc1": "CNC 1", "cnc2": "CNC 2"}[m], sum(v > 1 for v in Counter(r["FA-Nr"] for r in bk if r["Terminal"] == term and r["Art"] == "AN").values()), "work orders", SB, "Terminal = " + term)
S["returned"] = [dict(part=x["part"], bez=x["bez"], fa=x["fa"], order=order.get(x["fa"], "none in the files"), ended=DT(x["end"]), head=x["head"], flow=round(x["flow"], 1), returns=len(back[x["fa"]]), rework_min=sum(y["n"] for y in back[x["fa"]]), last=("rework ended " + DT(back[x["fa"]][-1]["end"]) + ", not measured since") if measured(x["fa"])[-1]["t"] < back[x["fa"]][-1]["end"] else "measured again, has not come back") for x in first if back[x["fa"]]]
S["returned_orders"] = Counter(x["order"] for x in S["returned"])
fig("back_noorder", "Returned work orders without an order number in the files", S["returned_orders"]["none in the files"], "work orders", SP, "FA-Nr not in the work package list")
rep = [r["t"] for fa in byfa for r in [q for q in measured(fa) if q["Art"] == "AN"][1:]]
fig("remeasured", "Repeat measurements this week", sum(week(t) == 47 for t in rep), "log-ons", SB, "second or later log-on of a work order in the measuring room, week 47")
others = [fa for fa in byfa if byfa[fa][0]["Bezeichnung"] not in ("Werkzeugkopf", "Dornhalter") and measured(fa) and measured(fa)[0]["t"] >= datetime(2026, 11, 9)]
fig("others_n", "Other work orders measured since 9 November", len(others), "work orders", SB, "parts not made on CNC 3"); fig("others_twice", "Other work orders measured twice since 9 November", sum(sum(q["Art"] == "AN" for q in measured(fa)) > 1 for fa in others), "work orders", SB, "same")

# ---------------------------------------------------------------- how CNC 3 spent its time
S["states"] = []
for k in WEEKS:
    rr = [r for r in log if week(r["t"]) == k and r["t"] < cut(k)]
    c = Counter("service" if r["st"] == "9" else "ready" if r["st"] == "1" else "rework" if r["prg"].endswith("_NA") else "first" for r in rr)
    bl, prev = [], None
    for r in rr:
        if r["st"] == "1":
            if prev is not None and prev["st"] == "1" and r["t"] - prev["t"] <= timedelta(minutes=1): bl[-1] += 1
            else: bl.append(1)
        prev = r
    S["states"].append(dict(week=k, first=c["first"], rework=c["rework"], ready=c["ready"], service=c["service"], missing=4320 - len(rr), blocks=len(bl), longest=max(bl), share=round(100 * (c["first"] + c["rework"]) / len(rr), 1)))
s47, s46 = S["states"][-1], S["states"][-2]; s5 = S["states"][:5]
fig("run47", "CNC 3: share of shift time with a program running, week 47", s47["share"], "%", SL, "ST = 2, Monday 06:00 to Friday 14:00"); fig("run5", "CNC 3: share of shift time with a program running, weeks 41 to 45", "%.0f to %.0f" % (min(x["share"] for x in s5), max(x["share"] for x in s5)), "%", SL, "lowest and highest week")
fig("rework47", "CNC 3: rework programs running, week 47", round(s47["rework"] / 60, 1), "h", SL, "ST = 2 and program ends in _NA, %d min" % s47["rework"])
bl = []
for r in log:
    if bl and bl[-1]["key"] == (r["st"], r["prg"]): bl[-1]["rr"].append(r)
    else: bl.append(dict(key=(r["st"], r["prg"]), rr=[r]))
co = defaultdict(int); allco = []
for a, b in zip(bl, bl[1:]):
    if a["key"][0] == "1" and b["key"][0] == "2":
        if b["key"][1].endswith("_NA"): co[week(b["rr"][0]["t"])] += len(a["rr"])
        allco.append(len(a["rr"]))
fig("change47", "CNC 3: changeover before the rework runs, week 47", round(co[47] / 60, 1), "h", SL, "ready minutes directly before each rework run started in week 47, %d min" % co[47])
lost = s47["rework"] + co[47]
fig("lost47", "CNC 3: time lost to rework, week 47", round(lost / 60, 1), "h", SL, "rework plus changeover, %d min" % lost); fig("lost47_share", "CNC 3: time lost to rework, week 47, share of 72 h", round(100 * lost / 4320), "%", SL, "%d of 4320 min" % lost)
lost_all = sum(x["n"] for v in back.values() for x in v) + sum(co.values())
fig("lost_all", "CNC 3: time lost to rework since 10 November", round(lost_all / 60, 1), "h", SL, "all rework runs plus their changeovers, %d min" % lost_all)
fr = [x["n"] for x in first[1:-1] if x["part"] != "DH-3361"]
fig("first_med", "CNC 3: usual program time of a first run", round(median(fr) / 60, 1), "h", SL, "median of %d first runs (without the running one, the one already running on 5 October and the one with the recording gap)" % len(fr))
fig("lost47_wo", "Work orders that fit into the time lost this week", round(lost / (median(fr) + median(allco)), 1), "work orders", SL, "lost time divided by a usual first run plus a usual changeover (%d + %d min)" % (median(fr), median(allco)))
fig("ready47", "CNC 3: ready without a program, week 47", round(s47["ready"] / 60, 1), "h", SL, "ST = 1, %d min in %d blocks, no reason recorded" % (s47["ready"], s47["blocks"])); fig("ready5", "CNC 3: ready without a program, average of weeks 41 to 45", round(mean(x["ready"] for x in s5) / 60, 1), "h", SL, "ST = 1, Monday 06:00 to Friday 14:00")
fig("longest47", "CNC 3: longest time without a program, week 47", s47["longest"], "min", SL, "longest ready block"); fig("ready_blocks47", "CNC 3: ready blocks without a reason, week 47", s47["blocks"], "blocks", SL, "ST = 1")
gap = [(a, b) for a, b in zip(log, log[1:]) if timedelta(minutes=1) < b["raw"] - a["raw"] < timedelta(hours=7)]
fig("gap", "CNC 3: minutes missing in the log", sum(int((b["raw"] - a["raw"]).total_seconds() // 60) - 1 for a, b in gap), "min", SL, "one gap, " + "; ".join(DT(a["t"] + timedelta(minutes=1)) + " to " + (b["t"]).strftime("%H:%M") for a, b in gap) + ", while DH-3361 was running")

# ---------------------------------------------------------------- cooling
svc = [r for r in log if r["st"] == "9"]; b4 = [r for r in log if r["t"] < svc[0]["t"]]; aft = [r for r in log if r["t"] > svc[-1]["t"]]
fig("svc", "CNC 3: service mode", DT(svc[0]["t"]) + " to " + (svc[-1]["t"] + timedelta(minutes=1)).strftime("%H:%M"), "", SL, "ST = 9, %d min; same in the message list (9000, 9001)" % len(svc))
fig("svc_noflow", "CNC 3: minutes with zero cooling flow in the whole log", sum(r["flow"] == 0 for r in log), "min", SL, "AI_022 = 0, all of them during the service: %s" % all(r["st"] == "9" for r in log if r["flow"] == 0))
fig("flow_b4", "Spindle cooling flow before the service", round(mean(r["flow"] for r in b4), 1), "l/min", SL, "mean of AI_022, 5 October to the start of the service")
fig("flow_aft", "Spindle cooling flow in the first five hours after the service", round(mean(r["flow"] for r in aft[:300]), 1), "l/min", SL, "mean of the first 300 minutes")
today = [r for r in log if r["t"].date() == NOW.date()]
fig("flow_now", "Spindle cooling flow today", round(mean(r["flow"] for r in today), 1), "l/min", SL, "mean, 20 November 06:00 to 13:59"); fig("flow_share", "Spindle cooling flow today as a share of the old level", round(100 * mean(r["flow"] for r in today) / mean(r["flow"] for r in b4)), "%", SL, "flow today divided by flow before the service")
days = OrderedDict()
for r in log: days.setdefault(r["t"].date(), []).append(r)
S["days"] = [dict(day=D(d), iso=d.isoformat(), flow=round(mean(r["flow"] for r in rr if r["st"] != "9"), 1), head=max(r["head"] for r in rr), first=sum(x["end"].date() == d for x in first if x is not running), back=sum(x["end"].date() == d and bool(back[x["fa"]]) for x in first), run=sum(r["st"] == "2" for r in rr)) for d, rr in days.items()]
fig("head_b4", "Highest spindle head temperature before the service", max(r["head"] for r in b4), "°C", SL, "maximum of AI_018, 5 October to the service"); fig("head47", "Highest spindle head temperature, week 47", max(r["head"] for r in log if week(r["t"]) == 47), "°C", SL, "maximum of AI_018")
done = [x for x in first if x is not running and x not in open_now]; lo = [x for x in done if x["head"] < 30]; hi = [x for x in done if x["head"] >= 30]
fig("lo_n", "First runs with the spindle head always below 30 °C", len(lo), "work orders", SL, "highest AI_018 during the run below 30, measured"); fig("lo_back", "First runs below 30 °C that came back", sum(bool(back[x["fa"]]) for x in lo), "work orders", SL + " and " + SB, "same")
fig("hi_n", "First runs with the spindle head at 30 °C or more", len(hi), "work orders", SL, "highest AI_018 during the run 30 or more, measured"); fig("hi_back", "First runs at 30 °C or more that came back", sum(bool(back[x["fa"]]) for x in hi), "work orders", SL + " and " + SB, "same")
late = [x for x in done if x["end"].hour >= 14 or x["end"].hour < 6]
fig("late_b4_n", "First runs ended in the late shift before 9 November", sum(x["end"] < datetime(2026, 11, 9) for x in late), "work orders", SL, "end 14:00 to 22:00"); fig("late_b4_back", "Late shift before 9 November: came back", sum(x["end"] < datetime(2026, 11, 9) and bool(back[x["fa"]]) for x in late), "work orders", SL + " and " + SB, "same")
fig("late_n", "First runs ended in the late shift since 9 November", sum(x["end"] >= datetime(2026, 11, 9) for x in late), "work orders", SL, "end 14:00 to 22:00, measured"); fig("late_back", "Late shift since 9 November: came back", sum(x["end"] >= datetime(2026, 11, 9) and bool(back[x["fa"]]) for x in late), "work orders", SL + " and " + SB, "same")
early = [x for x in done if x not in late and x["end"] >= datetime(2026, 11, 9)]
fig("early_n", "First runs ended in the early shift since 9 November", len(early), "work orders", SL, "end 06:00 to 14:00, measured"); fig("early_back", "Early shift since 9 November: came back", sum(bool(back[x["fa"]]) for x in early), "work orders", SL + " and " + SB, "same")
ld = lambda a, b: mean(r["load"] for r in log if a <= week(r["t"]) <= b and r["st"] == "2" and r["rpm"] and not r["prg"].endswith("_NA"))
fig("load_b4", "Spindle load in first runs, weeks 41 to 43", round(ld(41, 43), 1), "%", SL, "mean of AI_017 with the spindle turning"); fig("load47", "Spindle load in first runs, week 47", round(ld(47, 47), 1), "%", SL, "same")

# ---------------------------------------------------------------- messages and stops
def msgs(name):
    out = []
    for line in (IT / "Machine data" / name).read_text(encoding="latin-1").splitlines():
        m = re.match(r"(\d{8}) (\d{6})\s+(\d{4})\s+(.*?)(?:\s{2,}(.*))?$", line)
        if m: out.append(dict(t=datetime.strptime(m[1] + m[2], "%Y%m%d%H%M%S"), code=m[3], kind=m[4].strip(), text=(m[5] or "").strip()))
    return out
M1, M3 = msgs("MELDUNGEN_BAZ1_EXPORT.txt"), msgs("MELDUNGEN_BAZ3_EXPORT.txt")
fig("n_m1", "Messages of CNC 1", len(M1), "lines", SM1, "all lines"); fig("n_m3", "Messages of CNC 3", len(M3), "lines", SM3, "all lines")
fig("m1_last", "Last message of CNC 1", DT(M1[-1]["t"]), "", SM1, "last line"); fig("m3_last_raw", "Last message of CNC 3, its own clock", DT(M3[-1]["t"]), "", SM3, "last line, later than now"); fig("m3_last", "Last message of CNC 3, corrected", DT(plant(M3[-1]["t"])), "", SM3, "minus 67 min")
low = [plant(m["t"]) for m in M3 if m["code"] == "7041"]
fig("low_all", "CNC 3 notes 'spindle cooling flow low'", len(low), "notes", SM3, "code 7041 (Durchfluss Spindelkuehlung niedrig), class HINWEIS"); fig("low47", "CNC 3 notes 'spindle cooling flow low' this week", sum(week(t) == 47 for t in low), "notes", SM3, "week 47"); fig("low_first", "First note 'spindle cooling flow low'", DT(low[0]), "", SM3, "first 7041, corrected time")
ev, op = [], None
for m in M1:
    if m["code"] == "4417" and "KOMMT" in m["kind"]: op = m["t"]
    elif m["code"] == "4417": ev.append((op, m["t"]))
S["clamp"] = [dict(start=DT(a), end=DT(b), clock=round((b - a).total_seconds() / 60, 1), shift=round(shift_min(a, b), 1), week=week(a), job=next((j["fa"] + " " + draw.get(j["fa"], "") + " " + NAME[j["bez"]] for j in reversed(J["CNC 1"]) if j["start"] <= a), "")) for a, b in ev]
c5 = [x for x, (a, b) in zip(S["clamp"], ev) if a >= datetime(2026, 11, 5)]; c0 = [x for x, (a, b) in zip(S["clamp"], ev) if a < datetime(2026, 11, 5)]
fig("clamp_all", "CNC 1 clamping faults since 5 October", len(ev), "stops", SM1, "code 4417 (Werkstueckspannung nicht bestaetigt, Vorschub gesperrt)"); fig("clamp_allh", "CNC 1 clamping faults since 5 October, shift time lost", round(sum(x["shift"] for x in S["clamp"]) / 60, 1), "h", SM1, "minutes between 06:00 and 22:00 only")
fig("clamp47", "CNC 1 clamping faults this week", sum(x["week"] == 47 for x in S["clamp"]), "stops", SM1, "week 47"); fig("clamp47h", "CNC 1 clamping faults this week, shift time lost", round(sum(x["shift"] for x in S["clamp"] if x["week"] == 47) / 60, 1), "h", SM1, "%.1f min" % sum(x["shift"] for x in S["clamp"] if x["week"] == 47))
fig("clamp_avg", "CNC 1 clamping faults, average shift time lost per week, weeks 41 to 46", round(sum(x["shift"] for x in S["clamp"] if x["week"] < 47) / 6 / 60, 1), "h", SM1, "weeks 41 to 46")
fig("clamp5_n", "CNC 1 clamping faults since 5 November", len(c5), "stops", SM1, "start on or after 5 November"); fig("clamp5_h", "CNC 1 clamping faults since 5 November, shift time lost", round(sum(x["shift"] for x in c5) / 60, 1), "h", SM1, "same"); fig("clamp5_rng", "CNC 1 clamping faults since 5 November, length of each", "%.0f to %.0f" % (min(x["shift"] for x in c5), max(x["shift"] for x in c5)), "min", SM1, "same")
fig("clamp0_n", "CNC 1 clamping faults before 5 November", len(c0), "stops", SM1, "start before 5 November"); fig("clamp0_short", "CNC 1 clamping faults before 5 November cleared within three minutes", sum(x["shift"] < 3 for x in c0), "stops", SM1, "same")
fig("clamp_night", "Clamping fault of 20 October: clock time and shift time", "%.1f and %.1f" % (max(x["clock"] for x in c0) / 60, max(x["shift"] for x in c0) / 60), "h", SM1, "21:07 to 07:03 next day, the plant was closed from 22:00 to 06:00")
s1 = [m["t"] for m in M1 if m["code"] in ("9000", "9001")]
fig("svc1", "CNC 1: service mode", DT(s1[0]) + " to " + s1[1].strftime("%H:%M"), "", SM1, "9000, 9001, %.0f min" % ((s1[1] - s1[0]).total_seconds() / 60))

# ---------------------------------------------------------------- CNC 1 and CNC 2 without a job, queues
S["nojob"] = []
for m in ("CNC 1", "CNC 2"):
    g, cur = [], datetime(2026, 10, 5, 6) if J[m][0]["start"] else J[m][0]["end"]
    for j in J[m]:
        if j["start"] is None: continue
        if j["start"] > cur and shift_min(cur, j["start"]) > 0: g.append((cur, j["start"]))
        cur = max(cur, j["end"] or NOW)
    w = [sum(shift_min(max(a, datetime.combine(MON[k], time(6))), min(b, cut(k))) for a, b in g if min(b, cut(k)) > max(a, datetime.combine(MON[k], time(6)))) / 60 for k in WEEKS]
    S["nojob"].append(dict(machine=m, hours=[round(x, 1) for x in w], gaps=[dict(start=DT(a), end=DT(b), hours=round(shift_min(a, b) / 60, 1)) for a, b in g if shift_min(a, b) >= 60 and b > datetime(2026, 11, 16, 6)]))
    k_ = m.lower().replace(" ", "")
    fig("nojob_" + k_, m + ": shift time without a booked job, week 47", round(w[-1], 1), "h", SB, "Monday 06:00 to Friday 14:00, from the earliest sign of finish to the next log-on")
    fig("nojobavg_" + k_, m + ": shift time without a booked job, average of weeks 41 to 46", round(mean(w[:-1]), 1), "h", SB, ", ".join("%.1f" % x for x in w[:-1]))
ready = []
for fa, rr in byfa.items():
    b = rr[0]["Bezeichnung"]
    m = {"Kopfflansch": "BAZ1", "Grundrahmen": "BAZ1", "Abzugsrahmen": "BAZ1", "Zylinder": "DZ2", "Schnecke": "DZ2", "Werkzeugkopf": "BAZ3", "Dornhalter": "BAZ3"}.get(b)
    if not m: continue
    pv = "ROBSW" if b in ("Grundrahmen", "Abzugsrahmen") else "WE"
    ab = [r["t"] for r in rr if r["Platz"] == pv and r["Art"] == "AB"]; an = [r["t"] for r in rr if r["Platz"] == m and r["Art"] == "AN"]
    if ab: ready.append(dict(m=m, fa=fa, bez=b, t=min(ab), start=min(an) if an else None))
S["queue"] = {n: [dict(fa=x["fa"], part=draw.get(x["fa"], "no drawing in the files"), bez=NAME[x["bez"]], order=order.get(x["fa"], "none in the files"), since=DT(x["t"])) for x in sorted(ready, key=lambda x: x["t"]) if x["m"] == p and x["start"] is None] for n, p in (("CNC 1", "BAZ1"), ("CNC 2", "DZ2"), ("CNC 3", "BAZ3"))}
for n in S["queue"]: fig("queue_" + n.lower().replace(" ", ""), n + ": work orders waiting now", len(S["queue"][n]), "work orders", SB, "previous station logged off, machine not logged on, 20 November 14:00")
fig("queue3_hist", "CNC 3: waiting on Fridays at 14:00, weeks 41 to 47", ", ".join(str(sum(x["m"] == "BAZ3" and x["t"] <= cut(k) and (x["start"] is None or x["start"] > cut(k)) for x in ready)) for k in WEEKS), "work orders", SB, "same rule at each Friday 14:00")
ga = [g for g in S["nojob"][0]["gaps"]][0]
fig("gap1_h", "CNC 1: gap at the start of the week, hours inside week 47", round(shift_min(datetime(2026, 11, 16, 6), datetime(2026, 11, 17, 18, 6)) / 60, 1), "h", SB, "Monday 16 November 06:00 to Tuesday 18:06; no work order for CNC 1 was ready in front of it")
fig("gap1_ready", "CNC 1: work orders ready during that gap before Tuesday 17:52", sum(x["m"] == "BAZ1" and x["t"] < datetime(2026, 11, 17, 17, 52) and (x["start"] is None or x["start"] >= datetime(2026, 11, 17, 18, 6)) for x in ready), "work orders", SB, "previous station logged off, CNC 1 not logged on")
wkrun = [x["n"] for x in first[1:-1] if x["bez"] == "Tool head"]
fig("now3", "On CNC 3 now", running["part"] + " (" + running["fa"] + "), since " + running["start"].strftime("%H:%M"), "", SL, "last program in the log"); fig("now3_end", "On CNC 3 now: expected end", (lambda q: q - timedelta(minutes=q.minute % 10, seconds=q.second))(running["start"] + timedelta(minutes=median(wkrun) + 5)).strftime("%H:%M"), "", SL, "start plus the median program time of %d tool heads, %.0f min, rounded to 10 min; estimate" % (len(wkrun), median(wkrun)))
for n, p in (("CNC 1", "BAZ1"), ("CNC 2", "DZ2")):
    j = J[n][-1]; fig("now" + n[-1], "On " + n + " now", "%s (%s), since %s" % (draw.get(j["fa"], j["fa"]), j["fa"], j["start"].strftime("%H:%M")), "", SB, "last log-on, no log-off")

# ---------------------------------------------------------------- quality of the bookings
miss = {}
for n, p in (("CNC 1", "BAZ1"), ("CNC 2", "DZ2"), ("CNC 3", "BAZ3")):
    cur = {"CNC 1": J["CNC 1"][-1]["fa"], "CNC 2": J["CNC 2"][-1]["fa"], "CNC 3": running["fa"]}[n]
    miss[n] = [fa for fa, rr in byfa.items() if fa != cur and sum(r["Platz"] == p and r["Art"] == "AN" for r in rr) > sum(r["Platz"] == p and r["Art"] == "AB" for r in rr)]
fig("miss_off", "Jobs at the three machines without a log-off", sum(map(len, miss.values())), "jobs", SB, "; ".join("%s: %s" % (k, ", ".join(v)) for k, v in miss.items()))
lateoff = []
for x in runs[:-1]:
    ab = [r["t"] for r in byfa[x["fa"]] if r["Platz"] == "BAZ3" and r["Art"] == "AB" and r["t"] >= x["end"] - timedelta(minutes=10)]
    if ab: lateoff.append(((min(ab) - x["end"]).total_seconds() / 60, min(ab)))
fig("late_off_n", "Log-offs on CNC 3 that can be compared with the program end", len(lateoff), "log-offs", SB + " and " + SL, "every run with a log-off"); fig("late_off", "Log-offs on CNC 3 more than 30 minutes late", sum(d > 30 for d, _ in lateoff), "log-offs", SB + " and " + SL, "log-off minus program end"); fig("late_off_eve", "Late log-offs on CNC 3 booked between 21:30 and 22:00", sum(d > 30 and t.hour == 21 and t.minute >= 30 for d, t in lateoff), "log-offs", SB + " and " + SL, "same")
hold = [(fa, NAME[byfa[fa][0]["Bezeichnung"]], draw.get(fa, ""), DT(measured(fa)[-1]["t"])) for fa in byfa if byfa[fa][0]["Bezeichnung"] in three and measured(fa) and measured(fa)[-1]["Art"] == "AN" and fa not in {x["fa"] for x in open_now}]
fig("hold", "Parts of the three machines logged on in the measuring room and never logged off", len(hold), "work orders", SB, "; ".join("%s %s %s since %s" % h for h in hold)); S["hold"] = hold
S["progress"] = []
for o in sorted({r["Auftrag"] for r in ap}):
    row = dict(order=o)
    for n, p in (("CNC 1", "BAZ1"), ("CNC 2", "DZ2"), ("CNC 3", "BAZ3")):
        fa = [r["FA-Nr"] for r in ap if r["Auftrag"] == o and r["Platz"] == p]
        seq = lambda f: [r["Platz"] for r in ap if r["FA-Nr"] == f]
        st = sum(any(r["Platz"] == p for r in byfa[f]) or any(r["Platz"] in seq(f)[seq(f).index(p) + 1:] for r in byfa[f]) for f in fa if f in byfa)
        row[n] = "%d of %d" % (st, len(fa))
    S["progress"].append(row)
S["open113"] = [(r["FA-Nr"], r["Zeichnung"]) for r in ap if r["Auftrag"] == "26-113" and r["Platz"] == "BAZ3" and r["FA-Nr"] not in byfa]
fig("open113", "Order 26-113: parts for CNC 3 without any booking", len(S["open113"]), "work orders", SB + " and " + SP, ", ".join("%s %s" % x for x in S["open113"]))
fig("weekend", "Bookings or log lines on a Saturday or Sunday", sum(r["t"].weekday() > 4 for r in bk) + sum(r["t"].weekday() > 4 for r in log), "rows", SB + " and " + SL, "all seven weeks")

# ---------------------------------------------------------------- extra figures for the report only
fig("rework47_share", "CNC 3: rework programs as a share of shift time, week 47", round(100 * s47["rework"] / 4320, 1), "%", SL, "%d of 4320 min" % s47["rework"])
fig("lost46", "CNC 3: time lost to rework, whole of week 46", round((sum(1 for r in log if week(r["t"]) == 46 and r["prg"].endswith("_NA")) + co[46]) / 60, 1), "h", SL, "rework plus changeover, Monday to Friday 22:00")
fig("unc_ev", "Stops and standstills this week without a reason code", s47["blocks"], "of %d events" % (s47["blocks"] + F["clamp47"]["value"]), SL + " and " + SM1, "CNC 3 ready blocks against all events of CNC 1 and CNC 3")
fig("unc_min", "Standstills this week without a reason code, minutes", s47["ready"], "of %.0f min" % (s47["ready"] + sum(x["shift"] for x in S["clamp"] if x["week"] == 47)), SL + " and " + SM1, "same")
fig("unc_min_share", "Standstills this week without a reason code, share of minutes", round(100 * s47["ready"] / (s47["ready"] + sum(x["shift"] for x in S["clamp"] if x["week"] == 47))), "%", SL + " and " + SM1, "same")
fig("backs_since", "CNC 3: first runs measured since 9 November", r46["ok"] + r46["back"] + r47["ok"] + r47["back"], "work orders", SL + " and " + SB, "weeks 46 and 47")
fl = {k: round(mean(r["flow"] for r in log if week(r["t"]) == k and r["st"] != "9" and r["t"] < cut(k)), 1) for k in WEEKS}; hd = {k: max(r["head"] for r in log if week(r["t"]) == k and r["t"] < cut(k)) for k in WEEKS}
pct = lambda a, b: "%.0f %% (%d of %d)" % (100 * a / b, a, b)
o = {x["machine"]: x["to14"] for x in S["output"] if x["part"] == "all"}; cl = {k: round(sum(x["shift"] for x in S["clamp"] if x["week"] == k) / 60, 1) for k in WEEKS}; nj = S["nojob"][0]["hours"]
av5 = lambda a: round(mean(a[:5]), 1)
S["movers"] = [["CNC 1: work orders finished", av5(o["CNC 1"]), o["CNC 1"][5], o["CNC 1"][6]], ["CNC 2: work orders finished", av5(o["CNC 2"]), o["CNC 2"][5], o["CNC 2"][6]], ["CNC 3: work orders finished", av5(o["CNC 3"]), o["CNC 3"][5], o["CNC 3"][6]],
    ["CNC 3: right first time", pct(F["rft5_ok"]["value"], F["rft5_n"]["value"]), pct(r46["ok"], r46["ok"] + r46["back"]), pct(r47["ok"], r47["ok"] + r47["back"])],
    ["CNC 3: rework programs, hours", 0.0, round(s46["rework"] / 60, 1), round(s47["rework"] / 60, 1)], ["CNC 3: ready without a program, hours", F["ready5"]["value"], round(s46["ready"] / 60, 1), round(s47["ready"] / 60, 1)],
    ["CNC 3: spindle cooling flow, l/min", av5([fl[k] for k in WEEKS]), fl[46], fl[47]], ["CNC 3: highest spindle head temperature, °C", av5([hd[k] for k in WEEKS]), hd[46], hd[47]],
    ["CNC 1: clamping fault, hours", av5([cl[k] for k in WEEKS]), cl[46], cl[47]], ["CNC 1: without a booked job, hours", av5(nj), nj[5], nj[6]]]
for r in S["movers"]: fig("mv_" + re.sub(r"\W+", "_", r[0].lower())[:40], "Mover, " + r[0], " | ".join(map(str, r[1:])), "weeks 41-45 | 46 | 47", "as the metric above", "Monday 06:00 to Friday 14:00; right first time uses whole weeks; flow without the service minutes")
fig("svc3_min", "CNC 3 service, 29 October", len(svc), "min", SL, "ST = 9"); fig("svc1_min", "CNC 1 service, 19 October", round((s1[1] - s1[0]).total_seconds() / 60), "min", SM1, "9000 to 9001"); fig("clamp_allmin", "CNC 1 clamping faults since 5 October, shift time", round(sum(x["shift"] for x in S["clamp"])), "min", SM1, "06:00 to 22:00 only")
imp = (IT / "MES (FLS)" / "Import" / "Import_20261103.log").read_text(encoding="latin-1")
fig("import113", "Import of order 26-113 on 3 November", "failed 02:00, loaded by hand 07:42", "", "FLS import log", "FEHLER in line 14 of 26113.ORD, then 15 work orders created; %d of them are in the work package list" % len({r["FA-Nr"] for r in ap if r["Auftrag"] == "26-113"}))

fig("shifts", "Shifts in week 47 so far", "9 of 10", "", SL, "two shifts a day, Monday early shift to Friday early shift")
fig("clock_old", "CNC 3 clock ran ahead before 25 October", 7, "min", SL, "log days ran 06:07 to 22:06 instead of 06:00 to 21:59")
fig("wk4488_end", "WK-4488: rework ended today", back["FA-204808"][-1]["end"].strftime("%H:%M"), "", SL, "end of the program WK4488_NA; last booking in the measuring room " + DT(measured("FA-204808")[-1]["t"]) + ", before the rework")
fig("dh3370_since", "DH-3370: being measured since", measured("FA-204814")[-1]["t"].strftime("%H:%M"), "", SB, "log-on without a log-off today")
fig("cover_m1", "Message list of CNC 1 covers", DT(M1[0]["t"]) + " to " + DT(M1[-1]["t"]), "", SM1, "first and last line"); fig("cover_m3", "Message list of CNC 3 covers, its own clock", DT(M3[0]["t"]) + " to " + DT(M3[-1]["t"]), "", SM3, "first and last line")
fig("gap_when", "CNC 3: gap in the log", "%s to %s" % (DT(gap[0][0]["t"] + timedelta(minutes=1)), gap[0][1]["t"].strftime("%H:%M")), "", SL, "corrected time")
fig("fa204570", "Bookings of FA-204570 (GR-2128, order 26-107)", len(byfa.get("FA-204570", [])), "bookings", SB, "FA-Nr = FA-204570; every other part of order 26-107 has bookings or was finished by 5 October: %s" % all(r["FA-Nr"] in byfa for r in ap if r["Auftrag"] == "26-107" and r["FA-Nr"] != "FA-204570"))
fig("off2", "FA-205454: log-offs at CNC 3", sum(r["Platz"] == "BAZ3" and r["Art"] == "AB" for r in byfa["FA-205454"]), "log-offs", SB, "13 Nov 21:56 for the first run, 16 Nov 07:35 for the rework")

json.dump(F, open(OUT / "figures.json", "w"), indent=1, ensure_ascii=False); json.dump(S, open(OUT / "series.json", "w"), indent=1, ensure_ascii=False)
print("%d figures" % len(F))
for k, v in F.items(): print("%-14s %-72s %-28s %-11s | %s | %s" % (k, v["figure"][:72], v["value"], v["unit"], v["source"], v["filter"]))
print(); print(json.dumps({k: S[k] for k in ("output", "rft", "states", "returned", "clamp", "nojob", "queue", "progress")}, indent=0, ensure_ascii=False)[:200000])

# ---------------------------------------------------------------- the block has to add up
v = lambda k: F[k]["value"]
assert v("rft47_ok") + v("rft47_back") == v("rft47_n") and v("rft47_n") + v("rft47_open") == v("out_cnc3")
assert sum(x["back"] for x in S["rft"]) == v("back_all") == len(S["returned"]) == v("th_back") + v("mh_back") == v("lo_back") + v("hi_back") == v("late_back") + v("early_back") + v("late_b4_back")
assert v("lo_n") + v("hi_n") == sum(x["ok"] + x["back"] for x in S["rft"]) == v("rft5_n") + v("rft46_n") + v("rft47_n")
assert all(x["first"] + x["rework"] + x["ready"] + x["service"] + x["missing"] == 4320 for x in S["states"])
assert v("clamp5_n") + v("clamp0_n") == v("clamp_all") and sum(x["returns"] for x in S["returned"]) == v("back_runs")
print("checks passed: returns, first runs, hours per week and clamping stops all add up")
