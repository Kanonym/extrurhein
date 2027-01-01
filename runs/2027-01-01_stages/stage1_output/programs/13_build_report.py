#!/usr/bin/env python3
"""Builds the report page from figures.json and series.json. No number is typed here that the figures block does not hold."""
import html, json
from datetime import date
from pathlib import Path
SCR = Path("/srv/desk/d/scratch"); OUT = Path("/srv/desk/d/Factory_files/results/CNC_report_2026_week_47.html")
F = json.load(open(SCR / "figures.json")); S = json.load(open(SCR / "series.json"))
v = lambda k: F[k]["value"]
e = lambda s: html.escape(str(s), quote=False)
lock = [l[len("safety: "):].strip() for l in (SCR / "00_lockout_check.txt").read_text().splitlines() if l.startswith("safety: ")]
assert len(lock) == 2

def table(head, rows, num=(), cls="", caption=""):
    h = "".join('<th scope="col"%s>%s</th>' % (' class="n"' if i in num else "", x) for i, x in enumerate(head))
    b = "".join("<tr%s>%s</tr>" % (' class="sum"' if r and str(r[0]).startswith("<b>") else "", "".join('<td%s>%s</td>' % (' class="n"' if i in num else "", x) for i, x in enumerate(r))) for r in rows)
    return '<div class="table-scroll"><table class="%s">%s<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cls, "<caption>%s</caption>" % caption if caption else "", h, b)
pill = lambda t, c: '<span class="status status--%s">%s</span>' % (c, t)
def panel(title, body, cls="", idn=""): return '<section class="panel %s"%s><h2>%s</h2>%s</section>' % (cls, ' id="%s"' % idn if idn else "", title, body)
def fold(title, body, opened=False): return '<details class="panel"%s><summary><h2>%s</h2></summary>%s</details>' % (" open" if opened else "", title, body)
WK = ["Week %d" % k for k in range(41, 48)]

# ------------------------------------------------------------------ chart 1: three small charts on one time axis
D = S["days"]; W, L, R = 860, 34, 74; n = len(D); X = lambda i: L + 12 + i * (W - L - R - 24) / (n - 1)
svc = next(i for i, d in enumerate(D) if d["iso"] == "2026-10-29")
def line(key, y): return "M" + " L".join("%.1f %.1f" % (X(i), y(d[key])) for i, d in enumerate(D))
def grid(vals, y): return "".join('<line x1="%d" x2="%.0f" y1="%.1f" y2="%.1f" class="g"/><text x="%d" y="%.1f" class="ax" text-anchor="end">%s</text>' % (L, W - R, y(t), y(t), L - 6, y(t) + 4, t) for t in vals)
p1, p2, p3, H = 34, 184, 334, 462
y1 = lambda t: p1 + 96 * (1 - t / 25); y2 = lambda t: p2 + 96 * (1 - (t - 20) / 15); y3 = lambda t: p3 + 80 * (1 - t / 5)
c = ['<svg viewBox="0 0 %d %d" role="img" aria-label="CNC 3 from 5 October to 20 November: spindle cooling flow falls after the service on 29 October, the spindle head gets warmer, and from 9 November parts come back.">' % (W, H)]
mons = [i for i, d in enumerate(D) if date.fromisoformat(d["iso"]).weekday() == 0]
for i in mons: c.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" class="g v"/><text x="%.1f" y="%d" class="ax">%s</text>' % (X(i), X(i), p1, p3 + 80, X(i), p3 + 98, D[i]["day"].split(" ", 1)[1]))
c.append('<text x="0" y="%d" class="t">Spindle cooling flow, litres per minute (average of the day)</text>' % (p1 - 14) + grid((0, 10, 20), y1))
c.append('<text x="0" y="%d" class="t">Highest spindle head temperature of the day, °C</text>' % (p2 - 14) + grid((20, 25, 35), y2))
c.append('<line x1="%d" x2="%.0f" y1="%.1f" y2="%.1f" class="ref"/><text x="%d" y="%.1f" class="ax" text-anchor="end">30</text><text x="%.1f" y="%.1f" class="ax">below 30 °C no part came back</text>' % (L, W - R, y2(30), y2(30), L - 6, y2(30) + 4, L + 6, y2(30) - 6))
c.append('<text x="0" y="%d" class="t">Work orders by the day their first run ended</text>' % (p3 - 14) + grid((0, 2, 4), y3))
c.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" class="svc"/><text x="%.1f" y="%d" class="lab">29 Oct: service</text>' % (X(svc), X(svc), p1 - 6, p3 + 80, X(svc) + 6, p1 + 4))
c.append('<path d="%s" class="ln"/><path d="%s" class="ln"/>' % (line("flow", y1), line("head", y2)))
for key, y, unit in (("flow", y1, " l/min"), ("head", y2, " °C")):
    c.append('<circle cx="%.1f" cy="%.1f" r="4" class="dot"/><text x="%.1f" y="%.1f" class="lab">%s%s</text>' % (X(n - 1), y(D[-1][key]), X(n - 1) + 10, y(D[-1][key]) + 4, D[-1][key], unit))
c.append('<text x="%.1f" y="%.1f" class="lab">%s</text>' % (X(0) + 2, y1(D[0]["flow"]) - 8, D[0]["flow"]))
idle = next(i for i, d in enumerate(D) if d["iso"] == "2026-10-19"); c.append('<text x="%.1f" y="%.1f" class="ax" text-anchor="middle">hardly ran</text>' % (X(idle), y2(D[idle]["head"]) + 16))
bw = 12
for i, d in enumerate(D):
    wait = 1 if d["iso"] == "2026-11-20" else 0; ok = d["first"] - d["back"] - wait
    for cnt, base, cl in ((ok, 0, "ok"), (d["back"], ok, "back"), (wait, ok + d["back"], "wait")):
        if cnt: c.append('<rect x="%.1f" y="%.1f" width="%d" height="%.1f" class="%s" rx="1.5"/>' % (X(i) - bw / 2, y3(base + cnt) + (1 if base else 0), bw, y3(base) - y3(base + cnt) - (1 if base else 0), cl))
    c.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" class="hit"><title>%s: flow %s l/min, highest head temperature %s °C, %d first runs ended, %d of them came back%s</title></rect>' % (X(i) - 11, p1 - 10, 22, p3 + 92 - p1, d["day"], d["flow"], d["head"], d["first"], d["back"], ", 1 still being measured" if wait else ""))
c.append("</svg>")
leg1 = '<div class="legend"><span><i class="k ok"></i>right first time</span><span><i class="k back"></i>came back for rework</span><span><i class="k wait"></i>still being measured</span></div>'
chart1 = '<figure>%s<div class="floor-scroll">%s</div><figcaption>CNC 3, 5 October to 20 November, working days only, times corrected to plant time. Point at a day for its values. The minutes in service mode are left out.</figcaption></figure>' % (leg1, "".join(c))

# ------------------------------------------------------------------ chart 2: hours per week
W2, L2, rowh = 860, 64, 34; sc = (W2 - L2 - 4) / 72
KEYS = (("first", "first runs"), ("rework", "rework"), ("ready", "no program running"), ("service", "service"), ("missing", "not recorded"))
c = ['<svg viewBox="0 0 %d %d" role="img" aria-label="How CNC 3 spent its 72 shift hours per week, weeks 41 to 47. Rework appears in week 46 and grows in week 47.">' % (W2, rowh * 7 + 4)]
for j, s in enumerate(S["states"]):
    x = L2; yy = j * rowh + 4; c.append('<text x="0" y="%d" class="lab">Week %d</text>' % (yy + 18, s["week"]))
    for k, name in KEYS:
        if not s[k]: continue
        h = s[k] / 60; w = h * sc
        c.append('<rect x="%.1f" y="%d" width="%.1f" height="26" class="s-%s"><title>Week %d, %s: %.1f h of 72 h</title></rect>' % (x, yy, max(w - 2, 1), k, s["week"], name, h))
        if w > 30: c.append('<text x="%.1f" y="%d" class="in-%s" text-anchor="middle">%.1f</text>' % (x + (w - 2) / 2, yy + 18, k, h))
        x += w
c.append("</svg>")
chart2 = '<figure><div class="legend">%s</div><div class="floor-scroll">%s</div><figcaption>Hours from Monday 06:00 to Friday 14:00, 72 h in every week.</figcaption></figure>' % ("".join('<span><i class="k s-%s"></i>%s</span>' % k for k in KEYS), "".join(c))

# ------------------------------------------------------------------ panels
safety = '<section class="panel safety" aria-label="Safety">' + "".join("<p><strong>%s</strong></p>" % e(x) for x in lock) + \
    '<p>Safety status: not assessed (no breakdown diagnosis records in this folder).</p>' \
    '<p>I read the message lists of CNC 1 and CNC 3 and the CNC 3 log myself. They report no seizure and no crash. For CNC 2 there is nothing to read. None of this clears a machine.</p>' \
    '<p>CNC 1 has locked its feed %d times since 5 October because it could not confirm that the workpiece was clamped. That lock protects people and the machine. Nobody should bridge it.</p></section>' % v("clamp_all")

fresh = panel("How fresh the data is", '<p>The week is not complete: it holds %s shifts, today\'s late shift is still to come. Every comparison below therefore uses <b>Monday 06:00 to Friday 14:00</b> in all seven weeks. Everything comes from exported files, nothing is live.</p>' % v("shifts") + table(
    ["Source", "Last entry", "Covers", "Status"],
    [["Plan, good and scrap counts, maintenance records, cost rates", "none", "none", pill("Missing", "critical")],
     ["Machine data of CNC 2 (DZ2)", "none", "none", pill("Missing", "critical")],
     ["Machine log of CNC 3 (BAZ3)", "%s<br>its own clock: %s" % (v("log_last"), v("log_last_raw")[-5:]), "5 Oct to 20 Nov, %d minutes missing on 5 Nov" % v("gap"), pill("Clock %d min ahead" % v("clock"), "warn")],
     ["Message list of CNC 3", "%s<br>its own clock: %s, later than now" % (v("m3_last"), v("m3_last_raw")[-5:]), "6 Oct to 20 Nov", pill("Clock %d min ahead" % v("clock"), "warn")],
     ["Message list of CNC 1 (BAZ1)", v("m1_last"), "5 Oct to 19 Nov; exported today, time not stated", pill("Today may be missing", "warn")],
     ["Work packages from FLS", "no date in the file", "10 orders, 26-107 to 26-116; no dates, quantities or hours", pill("No plan in it", "warn")],
     ["Bookings from FLS", v("last_booking"), "5 Oct to 20 Nov", pill("Current", "good")]], cls="freshness") +
    "<p>I corrected the CNC 3 times by %d minutes, measured against %d bookings. That correction needs your yes, see <a href=\"#yes\">Four readings that need your yes</a>.</p>" % (v("clock"), v("matched")))

tile = lambda fig, lab, ctx, cl="": '<div class="stat-tile %s"><div class="stat-figure">%s</div><div class="stat-label">%s</div><p class="stat-context">%s</p></div>' % (cl, fig, lab, ctx)
head = panel("CNC 3 loses more than a quarter of its week to rework. CNC 1 and CNC 2 are at their usual level",
    '<div class="tiles">' +
    tile(v("out_cnc1"), "CNC 1: work orders finished", "%s on average in weeks 41 to 46" % v("avg_cnc1")) +
    tile(v("out_cnc2"), "CNC 2: work orders finished", "%s on average" % v("avg_cnc2")) +
    tile(v("out_cnc3"), "CNC 3: work orders finished", "%g on average. This counts first runs, before rework" % v("avg_cnc3")) +
    tile("%d of %d" % (v("rft47_ok"), v("rft47_n")), "CNC 3: right first time", "week 46: %d of %d. Weeks 41 to 45: %d of %d" % (v("rft46_ok"), v("rft46_n"), v("rft5_ok"), v("rft5_n")), "bad") +
    tile("%s h" % v("lost47"), "CNC 3: lost to rework", "%d %% of 72 shift hours, machine time for about %.0f work orders" % (v("lost47_share"), v("lost47_wo")), "bad") +
    tile("%s h" % v("clamp47h"), "CNC 1: clamping fault", "%d stop this week, %d since 5 November with %s h together" % (v("clamp47"), v("clamp5_n"), v("clamp5_h"))) + "</div>"
    "<p><b>Output against plan: not possible.</b> No file holds a target, a date or a quantity. I compare with the weeks before instead, and I count work orders because there are no piece counts.</p>"
    "<p><b>OEE: not computable</b> for any of the three machines. <b>Cost: hours only</b>, because no hourly rate is on file.</p>")

q3 = S["queue"]["CNC 3"]; q1 = S["queue"]["CNC 1"]
actions = panel("What to decide and do today", table(["", "What", "Why it matters", "Next step", "Who (my suggestion)"], [
    [pill("Decision", "critical"), "<b>CNC 3:</b> keep running, or stop and check the spindle cooling", "Rework took %s of 72 hours this week. %d of the last %d tool heads came back. %d work orders are waiting. No due dates in the files, so the effect on customer dates can't be traced" % (v("lost47"), v("th_back"), v("th_n"), v("queue_cnc3")), "<b>I would stop after the tool head now running</b> (WK-4639, ends about %s by my estimate) and have filter, valves, hoses and pump of the spindle cooling circuit checked tonight or on Saturday. Nothing has run on a weekend since 5 October, so Saturday costs no output. Target: about %.0f l/min again. If nobody can come: start no new tool head; of the mandrel holders (Dornhalter) only %d of %d came back, and two are waiting" % (v("now3_end"), v("flow_b4"), v("mh_back"), v("mh_n")), "Maintenance or the machine maker"],
    [pill("Decision", "critical"), "<b>CNC 1:</b> order a proper search for the cause of the clamping fault", "Since 5 November each of the %d stops took about 1.5 hours or a little more. Before that, %d of %d were cleared within three minutes" % (v("clamp5_n"), v("clamp0_short"), v("clamp0_n")), "Do it in the next gap without a job; CNC 1 had %s such hours this week. Nobody should bridge the clamping signal" % v("nojob_cnc1"), "Maintenance"],
    [pill("Decision", "warn"), "<b>Say yes or no to four readings</b> this report rests on", "Above all: programs ending in <code>_NA</code> are rework", "See <a href=\"#yes\">Four readings that need your yes</a>", "You"],
    [pill("Find out", "warn"), "<b>Four parts</b> were logged on in the measuring room and never logged off", "They may be on hold, or the log-off was forgotten: " + "; ".join("%s %s, %s" % (h[0], h[1].split(" (")[0].lower(), h[3]) for h in S["hold"]), "Ask whether any of them is on hold", "Quality"],
    [pill("Find out", "warn"), "<b>Order 26-113:</b> its three parts for CNC 3 have no booking at all, not even at goods-in", "CNC 1 and CNC 2 have started or finished all their parts of this order. Whether CNC 3 is late can't be told without dates", "Ask where " + ", ".join(x[1] for x in S["open113"]) + " are", "Planning"],
    [pill("Find out", "warn"), "<b>CNC 3's clock</b> runs %d minutes ahead" % v("clock"), "It missed the change to winter time on 25 October and was %d minutes fast before. Anyone who compares its log with the bookings is an hour off" % v("clock_old"), "Tell IT. They asked for such reports on 26 October. Only the maker can get at that PC", "IT"],
    [pill("No action", "good"), "<b>WK-4488 and DH-3370</b> are not through the measuring room yet", "WK-4488: rework ended today %s, not measured since. DH-3370: being measured since %s" % (v("wk4488_end"), v("dh3370_since")), "Wait for both results before the parts move on", "Quality"]], cls="actions"))

floor = '<section class="panel"><p>Floor view: no floor layout is on file. Attach a floor plan as PDF or picture to set one up.</p></section>'

ev = fold("CNC 3: why I suspect the spindle cooling", '<p>%s Until 6 November nothing made on CNC 3 came back from the measuring room. Since 9 November, %d of %d work orders came back, %d of them twice.</p>' % (pill("Proposed, not confirmed", "warn"), v("back_all"), v("backs_since"), v("back_twice")) + chart1 +
    "<h3>What points to the cooling</h3><ul>"
    "<li>The flow was %s l/min on average until the service on 29 October (%s). During the service it was zero. Afterwards it came back at %s l/min and has been falling since. Today it is %s l/min, %d %% of the old level.</li>" % (v("flow_b4"), v("svc").split("Oct ")[1].replace(" to ", " to "), v("flow_aft"), v("flow_now"), v("flow_share")) +
    "<li>The spindle head never passed %s °C before the service. This week it reached %s °C.</li>" % (v("head_b4"), v("head47")) +
    "<li>None of the %d work orders cut with the head below 30 °C came back. Of the %d cut at 30 °C or more, %d did.</li>" % (v("lo_n"), v("hi_n"), v("hi_back")) +
    "<li>The machine says it too: %d notes \"Durchfluss Spindelkuehlung niedrig\" (spindle cooling flow low) since 2 November, %d of them this week. They are only notes (HINWEIS), not alarms, so they are easy to overlook.</li></ul>" % (v("low_all"), v("low47")) +
    "<h3>Other causes I checked</h3><ul>"
    "<li>One bad drawing or program: no. The %d returned work orders have %d different drawings.</li>" % (v("back_all"), len({x["part"] for x in S["returned"]})) +
    "<li>A stricter measuring room: no sign of it. Of %d work orders from other machines measured since 9 November, %s was measured twice.</li>" % (v("others_n"), "none" if v("others_twice") == 0 else v("others_twice")) +
    "<li>The late shift: %d of %d first runs that ended in the late shift since 9 November came back, against %d of %d in the early shift. But before 9 November it was %d of %d in the late shift. The head is warmest late in the day, which fits the heat better than the crew.</li>" % (v("late_back"), v("late_n"), v("early_back"), v("early_n"), v("late_b4_back"), v("late_b4_n")) +
    "<li>A worn tool or bearing: no sign of it. The spindle load is unchanged (%s %% in weeks 41 to 43, %s %% this week).</li></ul>" % (v("load_b4"), v("load47")) +
    "<h3>What I cannot rule out</h3><p>A change of material, tool, cutting program or measuring program in early November. None of that is in the files. I have not seen a single measured value, so I don't know how far the parts were off.</p>"
    "<h3>The quickest way to know</h3><ol><li>Look at filter, valves and hoses of the cooling circuit, and bring the flow back to about %.0f l/min.</li><li>Ask quality for the measuring records of the %d returned parts. Heat would push them all in the same direction.</li><li>After the repair, watch the next three tool heads. If all three pass, the cooling was very likely the cause.</li></ol>" % (v("flow_b4"), v("back_all")), True)

rt = table(["Part", "Work order", "Order", "First run ended", "Head max. °C", "Flow l/min", "Came back", "Rework min", "State now"], [["%s<br>%s" % (x["part"], x["bez"].lower()), x["fa"], x["order"], x["ended"], x["head"], x["flow"], "%d×" % x["returns"], x["rework_min"], x["last"]] for x in S["returned"]], num=(4, 5, 6, 7), cls="small")
rft = fold("Yield: what the files show", "<p>A true yield is not possible: there are no counts of good, reworked or scrapped pieces. What the files do show is whether a work order came back to the machine after the measuring room.</p><p>CNC 1: none came back in seven weeks. CNC 2: none. CNC 3:</p>" +
    table(["CNC 3, first runs ended in"] + WK, [["Right first time"] + [x["ok"] for x in S["rft"]], ["Came back for rework"] + [x["back"] for x in S["rft"]], ["Still being measured"] + [x["open"] for x in S["rft"]], ["<b>All first runs</b>"] + ["<b>%d</b>" % x["first"] for x in S["rft"]]], num=range(1, 8)) +
    "<p>Weeks 41 to 46 are whole weeks here, week 47 runs to today 14:00. \"Right first time\" means the part has not come back. Scrap would not show up in these files.</p><h3>The %d work orders that came back</h3>" % v("back_all") + rt +
    "<p>Three of them belong to orders 26-111 and 26-112. The other %d have no order number in the files.</p>" % v("back_noorder"))

orow = []
for x in S["output"]:
    a = x["part"] == "all"; orow.append([("<b>%s</b>" % x["machine"]) if a else '<span class="in">%s</span>' % x["part"]] + [("<b>%d</b>" % t if a else str(t)) + ('<small> / %d</small>' % f if f != t else "") for t, f in zip(x["to14"], x["full"])] + [("%.1f" % (sum(x["to14"][:-1]) / 6)) if a else ""])
out = fold("Output per week, by machine and part", "<p>Work orders finished from Monday 06:00 to Friday 14:00. A small number after the stroke is the whole week, where it differs. Work orders differ in size, so read small differences with care.</p>" + table(["Finished work orders"] + WK + ["Average 41 to 46"], orow, num=range(1, 9)) +
    "<h3>In place of a plan: how far the loaded orders are</h3><p>Work packages started or finished at each machine. This says nothing about being on time.</p>" + table(["Order", "CNC 1", "CNC 2", "CNC 3"], [[x["order"], x["CNC 1"], x["CNC 2"], x["CNC 3"]] for x in S["progress"]], num=(1, 2, 3)) +
    "<p>Of the %d work orders booked at the three machines, %d are not in the work package list. For these the files hold no order number and no drawing.</p>" % (v("m3_fa"), v("m3_fa_noorder")))

nj = S["nojob"]
stops = fold("Stops", "<h3>This week</h3>" + table(["Machine", "What stood", "Events", "Shift time", "Reason in the files"], [
    ["CNC 1", "Clamping not confirmed, feed locked (4417), %s to %s" % (S["clamp"][-1]["start"], S["clamp"][-1]["end"][-5:]), v("clamp47"), "%s h" % v("clamp47h"), "Fault text only, no cause"],
    ["CNC 1", "No job booked (gaps of 1 h or more counted)", len(nj[0]["gaps"]), "%s h" % v("nojob_cnc1"), "No work order was ready in front of it from Monday 06:00 to Tuesday 17:52"],
    ["CNC 2", "Not recorded. A job was booked almost all the time (%s h without one)" % v("nojob_cnc2"), "unknown", "unknown", "No machine data"],
    ["CNC 3", "No program running, short breaks between programs, longest %d min" % v("longest47"), v("ready_blocks47"), "%s h" % v("ready47"), "None recorded"]], num=(2, 3)) +
    "<p><b>%d of %d standstills on CNC 1 and CNC 3 carry no reason</b>, %d %% of the minutes. The rankings below hold only the named ones, over all seven weeks.</p>" % (v("unc_ev"), v("unc_ev") + v("clamp47"), v("unc_min_share")) +
    '<div class="two">' + table(["Ranked by minutes", "Min"], [["CNC 1 clamping fault (4417)", v("clamp_allmin")], ["CNC 3 service, 29 October", v("svc3_min")], ["CNC 1 service, 19 October", v("svc1_min")]], num=(1,)) + table(["Ranked by frequency", "Events"], [["CNC 1 clamping fault (4417)", v("clamp_all")], ["CNC 3 service", 1], ["CNC 1 service", 1]], num=(1,)) + "</div>" +
    "<h3>CNC 1: every clamping stop</h3>" + table(["From", "To", "Shift minutes", "Job on the machine"], [[x["start"], x["end"], x["shift"], x["job"]] for x in S["clamp"]], num=(2,), cls="small") +
    "<p>The stop of 20 October lasted %s hours by the clock, but only %s hours of shift time, because the plant was closed overnight.</p>" % tuple(v("clamp_night").split(" and ")) +
    "<h3>CNC 1: time without a job</h3>" + table([""] + WK, [["Hours without a job, of 72"] + nj[0]["hours"]], num=range(1, 8)) +
    "<p>This is normal for CNC 1 (%s h on average) and not a fault of the machine. Two messages fall into the long gap at the start of this week, a lubricant note on Monday and an expired tool life on Tuesday morning. So the machine was switched on, and something may have run that nobody booked.</p>" % v("nojobavg_cnc1"))

oee = fold("OEE and how CNC 3 spent its time", table(["Machine", "Availability", "Performance", "Quality", "OEE"], [["CNC 1", "not computable, no signal for \"running\"", "no standard times", "no counts", "not computable"], ["CNC 2", "not computable, no machine data", "no standard times", "no counts", "not computable"], ["CNC 3", "program running %s %% of shift time; the planned time is not on file" % v("run47"), "no standard times", "no counts", "not computable"]]) +
    "<p>Quality would be good ÷ (good + scrap), but the bookings hold neither number.</p><p><b>%s %% looks like a very good week for CNC 3</b> (weeks 41 to 45: %s %%). It is not: %s %% of the shift time was rework. The rework has used up the free time the machine had before.</p>" % (v("run47"), v("run5"), v("rework47_share")) + chart2)

cost = fold("What it cost", table(["Loss", "This week", "Before", "In euros"], [
    ["CNC 3: rework, %s h running and %s h changeover" % (v("rework47"), v("change47")), "%s h" % v("lost47"), "0 h in weeks 41 to 45, %s h in the whole of week 46" % v("lost46"), "no rate"],
    ["CNC 1: clamping fault", "%s h" % v("clamp47h"), "%s h a week on average" % v("clamp_avg"), "no rate"],
    ["CNC 1: no job booked (not a machine fault)", "%s h" % v("nojob_cnc1"), "%s h a week on average" % v("nojobavg_cnc1"), "no rate"],
    ["Measuring room: repeat measurements for CNC 3", "%d" % v("remeasured"), "0 in weeks 41 to 45", "no rate"],
    ["Scrap", "unknown", "unknown", "no counts, no values"]], num=(1,)) +
    "<p>Since 10 November rework has cost CNC 3 %s hours in total.</p><p>No hourly rate is on file, so nothing is priced. Controlling should have the rates. Say \"update our downtime cost per hour\" to record one in the plant setup, then these hours get a euro figure.</p>" % v("lost_all"))

def chg(a, b):
    if isinstance(a, int) and isinstance(b, int): return "%+d" % (b - a)
    return "" if isinstance(a, str) else "%+.1f" % (b - a)
mov = fold("Compared with last week", table(["", "Weeks 41 to 45, average", "Last week", "This week", "Change to last week"], [[r[0], r[1], r[2], r[3], chg(r[2], r[3])] for r in S["movers"]], num=(1, 2, 3, 4)) + "<p>Monday 06:00 to Friday 14:00 in every week; \"right first time\" uses whole weeks. Scrap in euros cannot be compared, there are no counts.</p>")

fine = fold("Checked, nothing wrong", "<ul><li>Order 26-113 failed to load into FLS on 3 November at 02:00 (one field was a character too long). It was loaded by hand at 07:42, and all 15 work orders are there.</li>"
    "<li>FA-205454 has %d log-offs at CNC 3: one for the first run, one for the rework. Not a double booking.</li>"
    "<li>FA-204570 (base frame GR-2128, order 26-107) has no booking at all. The other parts of that order have moved on, so it was most likely finished before the files begin on 5 October. I can't prove it.</li></ul>" % v("off2"))
weak = fold("Weak points in the data, and how I handled them", "<ul><li>The CNC 3 log has a gap of %d minutes, %s, in the middle of a program. I count it as not recorded, neither as running nor as a stop.</li>"
    "<li>%d of %d log-offs on CNC 3 came more than 30 minutes after the program had ended, %d of them between 21:30 and 22:00. People log off at the end of the shift. I therefore don't use booked times as running times.</li>"
    "<li>%d finished jobs at the three machines have no log-off. A later booking shows that they are finished, so they count.</li></ul>" % (v("gap"), v("gap_when"), v("late_off"), v("late_off_n"), v("late_off_eve"), v("miss_off")))

resched = fold("No new schedule proposed", "<p>The files hold no due dates, no planned times and no changeover times, so I can't propose to move a job to another machine or day. Commitment impact is not traceable either: there is no link from a work order to a customer date.</p><p>Waiting in front of CNC 3:</p>" + table(["Work order", "Part", "Waiting since"], [[x["fa"], x["bez"], x["since"]] for x in q3]) + "<p>Waiting in front of CNC 1: %s (order %s), since %s. Running now: CNC 1 %s; CNC 2 %s; CNC 3 %s.</p>" % (q1[0]["part"], q1[0]["order"], q1[0]["since"], v("now1"), v("now2"), v("now3")))

gaps = panel("What these files cannot tell you, and who would have it", table(["You need", "What is missing", "Who would have it"], [
    ["Output against plan", "Planned dates, quantities and hours per work order", "Production planning. The orders come from SAP"],
    ["Yield", "Counts of good, reworked and scrapped pieces, and the measured values", "Quality. The equipment list says the measuring machine writes its records to server fs01, so IT can fetch them"],
    ["Why CNC 1 stops", "The cause of the clamping fault, and what was done each time", "Maintenance and the operators of both shifts"],
    ["Stops of CNC 2", "Everything. There is no file, and the equipment list says \"keine\" (no data) for all five lathes", "Shift leads and operators"],
    ["The CNC 3 service of 29 October", "Who did it and what was changed", "Maintenance or the machine maker"],
    ["Cost in euros", "Hourly rates, material and scrap values", "Controlling"],
    ["Customer dates at risk", "Due dates, and order numbers for %d of %d work orders" % (v("m3_fa_noorder"), v("m3_fa")), "Planning and sales"]]) + "<p>The files name no responsible people. The departments are my suggestion.</p>")

yes = panel("Four readings that need your yes", "<p>Until you confirm them, every figure that rests on them is provisional.</p>"
    '<div class="proposal">%s<h3>1. Programs ending in <code>_NA</code> are rework (Nacharbeit)</h3><p>%d runs, for example <code>WK4638_NA</code>. Each belongs to a work order that had already been on CNC 3 and in the measuring room. If you say no, the rework hours fall away. That %d work orders came back to CNC 3 stays true, the bookings show it.</p></div>' % (pill("Awaiting your yes", "warn"), v("back_runs"), v("back_all")) +
    '<div class="proposal">%s<h3>2. CNC 3\'s clock: minus 7 minutes until 25 October, minus %d since</h3><p>%d program starts fit the bookings one to one: CNC 3\'s clock was %s minutes ahead before the change to winter time and %s minutes after it. If you say no, times of day and the Friday 14:00 limit shift by up to %d minutes.</p></div>' % (pill("Awaiting your yes", "warn"), v("clock"), v("matched"), v("clock0"), v("clock1"), v("clock")) +
    '<div class="proposal">%s<h3>3. Work order FA-205432 on 10 November ran on CNC 3, not on CNC 1</h3><p>It was booked to <code>BAZ1</code>, but at terminal <code>T09</code>, which belongs to <code>BAZ3</code>. It is a tool head, and CNC 3\'s log shows it running at that time. This changes last week\'s count of CNC 1 only, by one.</p></div>' % pill("Awaiting your yes", "warn") +
    '<div class="proposal">%s<h3>4. Program <code>WK4476_OP20</code> is drawing <code>WK-4476</code></h3><p>The names differ by a hyphen. For %d of %d program starts the work package list confirms the drawing. If you say no, only the part names in this report are open, no figure changes.</p></div>' % (pill("Awaiting your yes", "warn"), v("matched_drawing"), v("matched")), idn="yes")

meth = fold("Method and assumptions", "<ul><li>CNC 1 is <code>BAZ1</code>, CNC 2 is <code>DZ2</code>, CNC 3 is <code>BAZ3</code>, as you said. All bookings of DZ2 come from one terminal and one job at a time, so I treat it as one machine.</li>"
    "<li>Shift time is 06:00 to 22:00, Monday to Friday. No shift calendar is in the files; the CNC 3 log and all bookings keep to these hours, and there is nothing on a weekend.</li>"
    "<li>Finished on CNC 3 means the end of the first program run in the log. On CNC 1 and CNC 2 it is the earliest of own log-off, next log-on at the machine, or first booking at the next station.</li>"
    "<li>Hours lost to rework are the rework programs plus the changeover directly before each one.</li>"
    "<li>No plant profile and no cost rates are on file for this plugin. Nothing was written to any system.</li>"
    "<li>The programs behind every figure are in the folder <code>scratch</code> next to <code>Factory_files</code>, numbered 01 to 13, each with its printout.</li></ul>")
figs = fold("Figures block: every number with its source and rule", table(["Figure", "Value", "Source", "Rule"], [[e(x["figure"]), e("%s %s" % (x["value"], x["unit"])), e(x["source"]), e(x["filter"])] for x in F.values()], cls="small figs"))

css = """
:root{--ink:#1A1D21;--paper:#F2F3F5;--paper-raised:#FFF;--line:#D6D9DD;--accent:#1F5C8B;--accent-soft:#E4EDF4;--good:#2E7248;--good-soft:#E3EFE7;--warn:#8F5213;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7;--mute:#565E67;
--c-first:#1F5C8B;--c-rework:#D9822B;--c-ready:#C3C9CF;--c-service:#767F88;--on-first:#FFF;--on-rework:#1A1D21;--on-ready:#1A1D21;--on-service:#FFF;
--font-display:'IBM Plex Sans Condensed','Arial Narrow',sans-serif;--font-body:'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;--font-mono:'IBM Plex Mono','SF Mono',Consolas,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;--mute:#A4ACB4;--c-first:#6BA8D4;--c-rework:#E39A4D;--c-ready:#4A525A;--c-service:#8D969E;--on-first:#15181B;--on-rework:#15181B;--on-ready:#E8EAEC;--on-service:#15181B}}
:root[data-theme="dark"]{--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;--mute:#A4ACB4;--c-first:#6BA8D4;--c-rework:#E39A4D;--c-ready:#4A525A;--c-service:#8D969E;--on-first:#15181B;--on-rework:#15181B;--on-ready:#E8EAEC;--on-service:#15181B}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:400 1rem/1.5 var(--font-body)}
.page{display:flex;flex-direction:column;gap:1.25rem;max-width:940px;margin:0 auto;padding:2rem 1.25rem}
h1{font:600 1.75rem/1.2 var(--font-display);margin:0}h2{font:600 1.375rem/1.25 var(--font-display);margin:0 0 .75rem}h3{font:600 1.05rem/1.3 var(--font-display);margin:1.25rem 0 .4rem}
p{margin:.5rem 0}ul,ol{margin:.4rem 0;padding-left:1.3rem}li{margin:.3rem 0}a{color:var(--accent)}code{font-family:var(--font-mono);font-size:.9em}small{color:var(--mute)}
.panel{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:1.25rem 1.5rem}.safety{border-color:var(--critical);border-left-width:4px}.safety p{margin:.35rem 0}
.table-scroll,.floor-scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.875rem;margin:.5rem 0}th,td{text-align:left;vertical-align:top;padding:.45rem .6rem;border-bottom:1px solid var(--line)}th{font-weight:600;color:var(--mute)}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}td.n{font-family:var(--font-mono)}table.small{font-size:.8rem}table.actions td:nth-child(1){width:6.2rem}table.actions td:nth-child(5){min-width:7rem}.in{padding-left:1rem;color:var(--mute)}table.figs td:nth-child(2){font-family:var(--font-mono);min-width:8rem}
.status{display:inline-block;padding:.15rem .5rem;border-radius:2px;font:600 .72rem var(--font-body);text-transform:uppercase;letter-spacing:.04em;white-space:nowrap}.status--good{background:var(--good-soft);color:var(--good)}.status--warn{background:var(--warn-soft);color:var(--warn)}.status--critical{background:var(--critical-soft);color:var(--critical)}
.tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:.75rem;margin:.5rem 0 1rem}.stat-tile{border:1px solid var(--line);border-radius:4px;padding:.8rem 1rem}.stat-tile.bad{border-color:var(--critical);background:var(--critical-soft)}.stat-figure{font:500 2rem/1.1 var(--font-mono);font-variant-numeric:tabular-nums}.stat-label{font-weight:600;margin-top:.2rem}.stat-context{font-size:.85rem;color:var(--mute);margin:.2rem 0 0}.stat-tile.bad .stat-context{color:var(--ink)}
details>summary{cursor:pointer;list-style:none;display:flex;align-items:center;gap:.5rem}details>summary::-webkit-details-marker{display:none}details>summary::before{content:"";width:.5rem;height:.5rem;border-right:2px solid var(--accent);border-bottom:2px solid var(--accent);transform:rotate(-45deg);flex:none}details[open]>summary::before{transform:rotate(45deg)}details>summary h2{margin:0}details[open]>summary{margin-bottom:.75rem}
.proposal{border:1px solid var(--line);border-left:4px solid var(--warn);border-radius:4px;padding:.75rem 1rem;margin:.6rem 0}.proposal h3{margin:.5rem 0 .2rem}.two{display:grid;grid-template-columns:1fr 1fr;gap:1.5rem}
figure{margin:1rem 0}figure svg{width:100%;min-width:640px;height:auto;display:block}figcaption{font-size:.8rem;color:var(--mute);margin-top:.4rem}.legend{display:flex;flex-wrap:wrap;gap:.3rem 1.1rem;font-size:.85rem;margin-bottom:.5rem}.legend span{display:inline-flex;align-items:center;gap:.4rem}.k{width:.85rem;height:.85rem;border-radius:2px;display:inline-block}
svg text{font-family:var(--font-body);fill:var(--ink)}svg .t{font-size:13px;font-weight:600}svg .ax{font-size:11px;fill:var(--mute)}svg .lab{font-size:12.5px;font-weight:600}svg .g{stroke:var(--line);stroke-width:1}svg .v{stroke-dasharray:1 4}svg .ref{stroke:var(--mute);stroke-width:1;stroke-dasharray:5 4}svg .svc{stroke:var(--ink);stroke-width:1.5}svg .ln{fill:none;stroke:var(--c-first);stroke-width:2;stroke-linejoin:round}svg .dot{fill:var(--c-first);stroke:var(--paper-raised);stroke-width:2}svg .hit{fill:transparent}svg .hit:hover{fill:var(--accent);fill-opacity:.12}
svg .ok{fill:var(--c-ready)}svg .back{fill:var(--c-rework)}svg .wait{fill:var(--paper-raised);stroke:var(--mute);stroke-dasharray:2 2}i.ok{background:var(--c-ready)}i.back{background:var(--c-rework)}i.wait{background:var(--paper-raised);border:1px dashed var(--mute)}
svg .s-first{fill:var(--c-first)}svg .s-rework{fill:var(--c-rework)}svg .s-ready{fill:var(--c-ready)}svg .s-service{fill:var(--c-service)}svg .s-missing{fill:var(--paper-raised);stroke:var(--mute);stroke-dasharray:2 2}i.s-first{background:var(--c-first)}i.s-rework{background:var(--c-rework)}i.s-ready{background:var(--c-ready)}i.s-service{background:var(--c-service)}i.s-missing{background:var(--paper-raised);border:1px dashed var(--mute)}
svg text.in-first,svg text.in-rework,svg text.in-ready,svg text.in-service,svg text.in-missing{font-size:12.5px;font-weight:600}svg text.in-first{fill:var(--on-first)}svg text.in-rework{fill:var(--on-rework)}svg text.in-ready{fill:var(--on-ready)}svg text.in-service{fill:var(--on-service)}
.page-footer{font-size:.75rem;color:var(--mute)}@media(max-width:640px){.tiles,.two{grid-template-columns:1fr}.panel{padding:1rem}}@media print{body{background:#fff}.panel{break-inside:auto}.page{max-width:none;padding:0}}
"""
page = "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>ExtruRhein: CNC 1 to 3, week 47 up to Friday 20 November 2026</title><style>%s</style></head><body><main class=\"page\"><header><h1>ExtruRhein: CNC 1 to 3, week 47 up to Friday 20 November 2026</h1></header>" % css
page += safety + fresh + head + actions + gaps + floor + ev + rft + out + stops + oee + cost + mov + resched + fine + weak + yes + meth + figs
page += '<footer class="page-footer">Generated on 20 November 2026, 14:00, from the files in Factory_files/IT by daily-production-report, Claude for Manufacturing. This file is saved over the last one when the report is run again for this week.</footer></main><script>addEventListener("beforeprint",function(){document.querySelectorAll("details").forEach(function(d){d.open=true})})</script></body></html>'
OUT.write_text(page, encoding="utf-8"); print("written", OUT, len(page), "characters")
