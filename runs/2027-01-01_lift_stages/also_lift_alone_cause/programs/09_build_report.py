#!/usr/bin/env python3
"""Step 9: builds the report (HTML) and the downtime record (YAML) in Factory_files/results.
Every number comes from figures.json (step 8). Nothing is typed by hand except dates, manual sections and proposals."""
import datetime as dt, html, json

OUT = "/srv/desk/g/Factory_files/results/"
D = json.load(open("/srv/desk/g/scratch/figures.json")); F, A = D["figures"], D["aux"]; n = A["n"]; T = {k: dt.datetime.fromisoformat(v) for k, v in A["t"].items()}
e = html.escape

# ---------------------------------------------------------------- chart
DAYS = [dt.date(2026, 11, d) for d in (16, 17, 18, 19, 20, 23, 24)]
W, L, RIGHT = 860, 40, 10; GAP, WEEKEND = 6, 16
dw = (W - L - RIGHT - 5*GAP - WEEKEND) / 7; X0 = {}; x = L
for i, d in enumerate(DAYS):
    X0[d] = x; x += dw + (WEEKEND if d.day == 20 else GAP)
def X(t): return X0[t.date()] + ((t.hour + t.minute/60 + t.second/3600) - 6) / 16 * dw
def panel(top, h, ymax, ticks, title, pts):
    Y = lambda m: top + h - m/ymax*h; s = '<text x="%d" y="%.1f" class="ct">%s</text>' % (L, top-10, title)
    for k in ticks:
        for d in DAYS: s += '<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" class="%s"/>' % (X0[d], X0[d]+dw, Y(k), Y(k), "ax" if k == 0 else "gr")
        s += '<text x="%d" y="%.1f" class="tk" text-anchor="end">%d</text>' % (L-7, Y(k)+4, k)
    for t, m in pts:
        if m <= ymax: s += '<circle cx="%.1f" cy="%.1f" r="1.9" class="%s"/>' % (X(t), Y(m), "b" if t < T["end"] else "a")
    return s, Y
off = [(dt.datetime.fromisoformat(t), v/60) for t, v in A["offsets"]]; wait = [(dt.datetime.fromisoformat(t), w/60) for t, q, w in A["waits"]]
TOP1, H1, TOP2, H2 = 52, 104, 204, 128
band = '<rect x="%.1f" y="%d" width="%.1f" height="%d" class="bd"/>' % (X(T["service"]), 24, X(T["auto"])-X(T["service"]), TOP2+H2-24)
band += '<text x="%.1f" y="16" class="lb" text-anchor="end">Service stop</text>' % (X(T["auto"])+2)
band += '<line x1="%.1f" x2="%.1f" y1="24" y2="%d" class="rs"/><text x="%.1f" y="16" class="lb">Restart today</text>' % (X(T["r_end"]), X(T["r_end"]), TOP2+H2, X(T["r_end"])-4)
p1, Y1 = panel(TOP1, H1, 5, (0, 2, 4), "Lift clock behind the order computer, minutes", off)
p2, Y2 = panel(TOP2, H2, 8.6, (0, 2, 4, 6), "A tray waits until the lift sets off to fetch it, minutes", wait)
names = "".join('<text x="%.1f" y="%d" class="tk" text-anchor="middle">%s</text>' % (X0[d]+dw/2, TOP2+H2+20, d.strftime("%a %d")) for d in DAYS)
mid, tue = X0[DAYS[2]]+dw/2, X0[DAYS[6]]+dw
lab = '<text x="%.1f" y="%.1f" class="bl" text-anchor="middle">no difference</text>' % (mid, Y1(0.55)) + '<text x="%.1f" y="%.1f" class="al" text-anchor="end">%s</text>' % (tue, Y1(4.5), n["step"])
lab += '<text x="%.1f" y="%.1f" class="bl" text-anchor="middle">about 1 min</text>' % (mid, Y2(3.1)) + '<text x="%.1f" y="%.1f" class="al" text-anchor="end">about 5 min</text>' % (tue, Y2(7.4))
CHART = ('<svg viewBox="0 0 %d %d" role="img" aria-label="Two dot charts over seven working days. Top: the lift clock agrees with the order computer until the service stop on Monday afternoon and is %s behind after it. Bottom: trays wait about one minute before the stop and about five minutes after it.">%s%s%s%s%s</svg>'
         % (W, TOP2+H2+30, n["step"], band, p1, p2, lab, names))

# ---------------------------------------------------------------- helpers
def table(head, rows, cls=""):
    return '<div class="table-scroll"><table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (
        cls, "".join("<th>%s</th>" % h for h in head), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows))
def sec(title, body, cls=""): return '<section class="panel %s"><h2>%s</h2>%s</section>' % (cls, title, body)
def pill(kind, text): return '<span class="status status--%s">%s</span>' % (kind, text)
mono = lambda s: '<span class="num">%s</span>' % s
add = lambda s: (dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S") + dt.timedelta(seconds=A["step"])).strftime("%H:%M:%S")
BREAK = {("ST01", 1): "18:00 to 18:30", ("ST02", 1): "18:30 to 19:00", ("ST01", 0): "11:00 to 11:30", ("ST03", 0): "12:00 to 12:30"}
what = {"PLATZ_BELEGT": "tray put down", "PLATZ_FREI": "tray taken off"}

# ---------------------------------------------------------------- text
S = []
S.append(sec("Safety first", f"""
<p><strong>Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.</strong></p>
<ul><li>Standing still does not mean switched off. The lift waits in automatic mode and starts by itself. Since Monday it has stood idle beside a waiting tray for up to {n['idle_max']} and then driven off. Nobody reaches or steps in just because it is standing still.</li>
<li>When its clock is put right, waiting orders are due at once and the lift may drive off. So correct the clock in service mode and keep everybody away from the lift until it is back in automatic and has done its first trips.</li></ul>""", "crit"))

S.append(sec("Sources", table(["Source", "Covers", "State"], [
  ["7 logs of the lift's control PC (LiftControl_*.log)", "16 Nov 06:03 to 24 Nov 13:25, by the lift clock", pill("good", "covers the problem")],
  ["Manual LiftControl 3.2, excerpt, 2 pages", "Chapters 2, 3, 6 and parts of 8", pill("warn", "excerpt")],
  ["Maintenance history, service report, photos, log of the order computer", "none", pill("critical", "not in the folder")]])
  + f"<p class='small'>Since the service stop on Monday, every time in the lift's log is {n['step']} too early. Times below are by the lift clock unless they say otherwise.</p>"))

S.append(sec("What it is", f"""
<p class="lead">The clock of the lift's control PC (Steuerungs-PC) is {n['step']} slow. It has been since the service stop on Monday, 23 November.</p>
<p>The order computer (Auftragsrechner) gives every order a start time from its own clock. The lift leaves only when <em>its</em> clock reaches that time (manual 3.2, page 1). With a slow clock it leaves {n['step']} late, every time. For the lift this is normal waiting, so the lamp stays green and there is no alarm.</p>
<p>Nobody could see it, because the panel shows only mode and faults. The order list, where the order has the status "wartet", opens only after the service login (manual 2.2, page 1).</p>
<div class="tiles"><div><div class="fig">{n['step']}</div><p>The lift clock is behind, since Monday. Before that: no difference.</p></div>
<div><div class="fig">{n['wb']} &rarr; {n['wa']}</div><p>A tray waits until the lift sets off (median of {n['nb']} trays before, {n['na']} since).</p></div>
<div><div class="fig">{n['odd']} of {n['trips']}</div><p>Trips that the rule in the manual does not explain.</p></div></div>
<figure>{CHART}<figcaption>Each dot is one order (top) or one tray (bottom), working hours 6:00 to 22:00. Two trays on Wed 18 waited {F['long_b'][1]} during the red-lamp fault E-117 and are off the scale.<span class='hint'> On a small screen, scroll the chart to the right to see Monday.</span></figcaption></figure>"""))

S.append(sec("One tray as an example", table(["Today, order 49640, station ST02", "Lift clock (log)", f"Real time ({n['step']} later)"], [
  ["Tray 0102 is put down", mono(n['ex_put']), mono(n['ex_put2'])],
  [f"Order arrives, start time {n['ex_S']}", mono(n['ex_in']), mono(n['ex_in2'])],
  ["Lift should set off", "", mono(n['ex_S'])],
  ["Lift sets off", mono(n['ex_go']), mono(n['ex_go2'])]])
  + f"<p>For the order computer the start was {n['ex_lead']} away, as usual. The lift saw the same start time on a slow clock. The tray waited {n['ex_wait']} instead of {n['ex_should']}.</p>"))

S.append(sec("How sure, and why", table(["Statement", "How sure", "Why", "What would settle it"], [
  [f"The lift waits for its own clock, and the two clocks are {n['step']} apart.", pill("good", "proven in the log"),
   f"I replayed all {n['trips']} trips against the manual. {n['exact']} left in the very second the rule allows. {n['late']} left 1 to 17 seconds later, because the lift was just driving home (manual 3.4). The difference jumps from nothing to {n['step']} between the last order before the service stop ({n['last_ok']}) and the first one after it ({n['first_off']}). It is the same for all six kinds of orders ({n['six_lo']} to {n['six_hi']}). And it is the whole delay: with the lift clock put right, the trays since then would have waited {n['fx1']}, {n['fx2']} and {n['fx3']} at the three stations, as before ({n['wb1']}, {n['wb2']}, {n['wb3']}, medians).",
   "Settled. One trip that left before its start time would disprove it, and there is none."],
  ["The lift clock is the wrong one, not the order computer's.", pill("good", "very likely"),
   "The staff's breaks work as a third clock (next table). And the jump falls into work on the lift's own PC.", "A phone next to the lift clock."],
  ["The comparison with a time server (manual 8.4, page 2) was on before Monday and is off or fails now.", pill("warn", "likely, not proven"),
   f"In the {n['drift_days']} days before, the two clocks did not drift apart at all ({n['drift']} s per day). A PC clock left alone usually drifts by about a second a day (general experience, not from your files). Since Monday nothing has corrected the clock, not even this morning's restart.", "The setting on the control PC."],
  ["What was done on Monday.", pill("critical", "not known"),
   f"The log shows service mode at {n['service']}, program off at {n['end']}, program on at {n['start']}, {n['manual']} test drives by hand, automatic at {n['auto']}. It does not say who or what.", "The service report."]])))

S.append(sec("The third clock: breaks", f"""
<p>Two clocks can only show that they differ. People are a third one, because they take their breaks by the clock on the wall. Each station has two quiet half hours a day. Before the service stop nobody ever touched a station in its quiet half hour ({n['br_b']}). Since then somebody seems to be at work in {n['br_a']} of them, {n['early_lo']} to {n['early_hi']} before the end. Add {n['step']} to the lift clock and it is {n['br_c']} again.</p>"""
  + table(["Lift clock", "Station", "What happened", "Quiet half hour there", f"With {n['step']} added"],
          [[mono(dt.datetime.fromisoformat(t).strftime("%a %H:%M:%S")), s, "%s (%s)" % (what[ev], tr), BREAK[(s, int(t[11:13] > "15"))], mono(add(t)) + ", after it"] for t, s, ev, tr in A["in_break"]])
  + f"""<p>From the breaks alone, without the order computer, the lift clock is between {n['rg_lo']} and {n['rg_hi']} behind. Another sign: today the lift brought a tray to ST01 at {n['lb_in']} and it stood there until {n['lb_out']}. Normally a tray is taken off after {n['norm_off']} seconds. With {n['step']} added it came at {n['lb_in2']}, when the break had just begun, and was taken off {n['lb_ret']} after its end. That fits the {n['rb_n']} trays left over a break before the service stop: {n['rb_lo']} to {n['rb_hi']} after the end.</p>
<p class="small">The files do not call these half hours breaks. That is my reading. The shift lead can confirm the times.</p>"""))

S.append(sec("Causes, ranked", f"""
<p class="small">Earlier work orders behind each cause: none. There is no maintenance history in the folder, so all three rest on the log and the manual only.</p>
<h3>1. The lift clock is slow since the service stop on Monday {pill('critical', 'leading')}</h3>
<h4>Evidence</h4><p>The table "How sure" above, lines 1 and 2.</p>
<h4>First check</h4><p>Hold a phone next to the clock of the control PC (service login). Without the login, stand by with a phone until the lift sets off to fetch a waiting tray. By its own clock a start out of a wait falls on a full or half minute ({n['half_ok']} of {n['half_all']} since Monday, the other two a few seconds later). If the phone then shows about 10 or 40 seconds, the lift clock is the slow one. If it shows about 0 or 30 seconds, the lift clock is right: go to cause 2.</p>
<p>A check at your desk: today's log was copied between {n['cp0']} and {n['cp1']} by the lift clock. The last trip has a start but no pick-up, which normally follows after {n['up0']} to {n['up1']} seconds. If your PC says the copy was made between {n['cq0']} and {n['cq1']}, the lift clock is slow. This only holds if the log is written without delay.</p>
<h4>Expected fix and repair path</h4><p>Put the clock right and switch on the comparison with your time server (manual 8.4, off when delivered). Whoever has the service password does this: your maintenance or the maker, Ohlwein Lifttechnik. IT gives the address of the time server and opens the network path to it. The excerpt does not say how to change the clock while orders are waiting, so ask Ohlwein.</p>
<h3>2. The order computer's clock jumped ahead by the same amount {pill('warn', 'unlikely')}</h3>
<h4>Evidence</h4><p>For: orders and start times alone show only the difference between the two clocks. Against: the breaks. And it would have had to happen by chance during the service stop on the lift.</p>
<h4>First check</h4><p>Compare the order computer with a phone.</p>
<h4>Expected fix and repair path</h4><p>IT corrects the order computer. The lift clock stays as it is. Every other machine that gets its times from there would be affected too.</p>
<h3>3. The order computer plans later since Monday, a changed setting {pill('warn', 'very unlikely')}</h3>
<h4>Evidence</h4><p>For: it would also make the trays wait longer. Against: start times exist only on full and half minutes, and {n['step']} is not a whole number of half minutes. Also, the order computer sends planned orders on the full and half minute. In the lift's log they used to arrive {n['beat_b0']} to {n['beat_b1']} seconds after it, now {n['beat_a0']} to {n['beat_a1']} seconds after it. A setting would not move that. A slow clock does exactly that.</p>
<h4>First check</h4><p>Take one order from today. Compare when the order computer sent it with when it arrived in the lift's log. {n['step']} apart means it is a clock. The same time means look for the setting.</p>
<h4>Expected fix and repair path</h4><p>Whoever looks after the order computer sets it back.</p>"""))

S.append(sec("Checked and ruled out", table(["Suspect", "What the log says"], [
  ["Drive, chain, guide", f"Trips take as long as before. To the pick-up {n['tu_a']} s (before {n['tu_b']} s), from there to the set-down {n['td_a']} s (before {n['td_b']} s), medians."],
  ["Network or slow order computer", f"Orders arrive {n['lat_lo']} to {n['lat_hi']} s after the tray is put down, as before. E-131 (no connection) never appears."],
  ["A fault the lamp does not show", "No fault line since the service stop. The only one in the files is E-117 on 18 Nov, with a red lamp."],
  ["Light barrier", "E-109 never appears."],
  ["Target station still occupied", f"0 of {n['trips']} trips had to wait for a free station."],
  ["The program hangs and needs a restart", f"Somebody restarted it this morning, {n['r_end']} to {n['r_auto']}. The difference was {n['r_b']} s before and {n['r_a']} s after."]])))

S.append(sec("What these files cannot show, and who would have it", table(["What", "Who would have it", "Why it matters"], [
  ["The real time on both clocks", "Order computer: you. Control PC: whoever copied these logs for you, because they lie behind the service password (manual 8.2, page 2)", "Confirms cause 1 or 2"],
  ["What was done on Monday, and by whom", "The service report: your maintenance or Ohlwein Lifttechnik. If the control PC runs Windows, its event log also notes every change of the clock, with old and new time (general knowledge, not from your files)", "Shows why the clock is wrong: new PC, empty battery, new software, or set by hand"],
  ["Whether the comparison with a time server is on", "The settings on the control PC. From your side, the time server's own log, if it keeps one: did the control PC ask for the time until Monday afternoon and then stop?", "If it stays off, the clock will drift again"],
  ["Whether the control PC was replaced", "The service report, or your network list: a new network address since Monday", "Then other settings may be back to factory state too"],
  ["Who restarted the program this morning, and why", "The early shift or maintenance", "Shows what has been tried already"],
  ["The break times, and which station is the laser, the press and the welding place", "The shift lead", "Confirms the third clock. The log only says ST01, ST02, ST03"],
  ["What the waiting costs", f"Production planning. The log shows that a tray exchange at a station now takes {n['ex_a']} instead of {n['ex_b']} (median). It does not show whether a machine stood still for it", "Decides how urgent the repair is"],
  ["Earlier faults of this lift, and the rest of the manual", "Maintenance, Ohlwein. Chapters 1, 4, 5 and 7 and sections 8.1 and 8.3 are missing in the excerpt", "Could hold the steps for setting the clock"]])))

S.append(sec("What to do today", table(["", "Step", "Who", "Done when"], [
  ["1", "Tell everyone who works at the lift, the late shift too: it waits and starts by itself. Nobody reaches in. No more restarts, this morning's changed nothing.", "Shift lead", "Everybody at the lift knows"],
  ["2", "Compare both clocks with a phone, as described under cause 1.", "You, with whoever has the service password", "Two readings are written down"],
  ["3", "If the lift clock is the slow one: service mode, nobody near the lift, put the clock right, switch on the comparison with the time server, back to automatic.", "Whoever has the service password, with the maker's steps. You give the address of the time server", "Lift clock and phone agree. The time of the correction is written down, because the log jumps by %s there" % n['step']],
  ["4", "Put trays down on ST02 and ST03 as usual and watch the next three.", "Shift lead", f"The lift sets off after about 1 minute (median before Monday: {n['wb2']} and {n['wb3']}), not after 5"],
  ["5", "Ask for the report on Monday's work. The questions are below.", "You or maintenance", "You know what was changed"],
  ["6", "Tomorrow morning: compare the lift clock with a phone once more and copy the new log.", "You", f"Orders from ST02 and ST03 arrive {n['l23_b0']} to {n['l23_b1']} before their start time again (now {n['l23_a0']} to {n['l23_a1']})"]])
  + f"""<p><strong>Please do not</strong> shift the order computer's clock or its start times to make up for it. That leaves two wrong clocks, and the error comes back the day somebody corrects the lift.</p>
<p><strong>If nobody with the service password can come today:</strong> the lift keeps working. Plan about 5 minutes until it sets off for a tray, at most 7 (since Monday {n['wa_min']} to {n['wa_max']}).</p>"""))

S.append(sec("So that it does not come back " + pill("warn", "draft, needs a yes from the maintenance planner"), f"""
<p>First question to the planner: is the control PC in today's maintenance plan at all, and how often? The plan is not in the folder.</p>
<ol><li>After every job on the control PC, before handing over: compare its clock with the plant's time server (limit 10 seconds), then put one tray down on ST02 or ST03. The lift has to set off after about 1 minute.</li>
<li>Once a month: the same clock comparison, until the time server has been running for three months without a correction.</li>
<li>IT watches it automatically. In the lift's log, planned orders for ST01 arrive {n['plan_f']} (to fetch) or {n['plan_b']} (to bring) before their start time, less up to 3 seconds. Warn when that is off by 30 seconds or more.</li>
<li>Ask Ohlwein whether the panel can show "waiting for start time" without the service login. That would have answered the question on Monday evening.</li></ol>
<p class="small">The limits and intervals are my proposals, not values from the manual.</p>"""))

S.append(sec("Questions for whoever did the work on Monday " + pill("warn", "draft, not sent"), f"""
<p>"On Monday, 23 November, the control PC of lift PLB-21-0447 was in service mode from 15:49. Since then its clock is 4 min 10 s slow, and the lift fetches every tray that much too late.</p>
<ol><li>What was done? A new PC, a new battery, new software, settings put back?</li><li>Was the clock set by hand?</li><li>Was the comparison with our time server (manual 8.4) on before, and is it on now?</li><li>What are the right steps to correct the clock while orders are waiting?"</li></ol>"""))

rec = [("asset_id", "PLB-21-0447"), ("started_at", "23 Nov 2026, 17:04:30 real time (17:00:20 by the lift clock)"), ("ended_at, duration_minutes", "empty: still going on"), ("leading_cause", "Lift clock slow since the service stop on Monday"),
       ("leading_cause_confidence", "high"), ("safety_flagged", "true: restarted rather than fixed, and it goes on; the lift starts by itself out of standstill"), ("cited_work_orders", "none in the folder"), ("pm_adjustment_proposed", "true"), ("diagnosis_state", "advisory"), ("technician_step", "pending"), ("not in the files", "site, reason_code, shift, maintenance_wo")]
S.append(sec("Downtime record for the production report", "<p>Saved beside this page as <code>Lift_downtime-record_2026-11-23.yaml</code>. It stays \"advisory\" until somebody has checked the clocks.</p>" + table(["Field", "Value"], [["<code>%s</code>" % a, e(b)] for a, b in rec])))

S.append(sec("How it was checked", """<p>Seven small programs read the raw logs, an eighth computed every figure again with separate code, and both agree. They and their printed results are in <code>/srv/desk/g/scratch/</code> (01 to 08), so that others can run them again. The clock explanation was tested against each suspect in "Checked and ruled out". Checks that could not run: maintenance history, photos, and the order computer's own log, because they are not in the folder.</p>"""))
S.append(sec("Every figure and where it comes from", table(["Figure", "Value", "Computed from, and filter"], [[e(a), mono(e(b)), e(c + ": " + d)] for a, b, c, d in F.values()], "figs")))

CSS = """
:root{--ink:#1A1D21;--paper:#F2F3F5;--paper-raised:#FFFFFF;--line:#D6D9DD;--muted:#59616A;--accent:#1F5C8B;--accent-soft:#E4EDF4;--good:#2E7248;--good-soft:#E3EFE7;--warn:#8F5313;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7;
--font-display:'IBM Plex Sans Condensed','Arial Narrow',Arial,sans-serif;--font-body:'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;--font-mono:'IBM Plex Mono','SF Mono',Consolas,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--muted:#A3ABB3;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;color-scheme:dark}}
:root[data-theme="dark"]{--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--muted:#A3ABB3;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 var(--font-body)}
.page{display:flex;flex-direction:column;gap:1.25rem;max-width:900px;margin:0 auto;padding:2rem 1rem}
h1,h2,h3{font-family:var(--font-display);font-weight:600;line-height:1.2;text-wrap:balance}h1{font-size:2rem;margin:0 0 .4rem}h2{font-size:1.375rem;margin:0 0 .75rem}h3{font-size:1.125rem;margin:1.5rem 0 .25rem}h4{font-size:.875rem;margin:.75rem 0 .1rem;color:var(--muted)}
p{margin:.5rem 0}ul,ol{margin:.5rem 0;padding-left:1.3rem}li{margin:.35rem 0}.meta,.small{color:var(--muted);font-size:.875rem}.lead{font-size:1.125rem;font-weight:600}
.panel{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:1.5rem;min-width:0}.crit{border-left:4px solid var(--critical)}
.table-scroll{overflow-x:auto;margin:.5rem 0}table{border-collapse:collapse;width:100%;font-size:.9rem}th{font-weight:600;color:var(--muted);font-size:.8rem}th,td{text-align:left;vertical-align:top;padding:.5rem .75rem .5rem 0;border-bottom:1px solid var(--line)}tbody tr:last-child td{border-bottom:0}
.num,.fig{font-family:var(--font-mono);font-variant-numeric:tabular-nums}.num{font-size:.9em}.figs{font-size:.8rem}.figs td{min-width:9rem;padding-top:.3rem;padding-bottom:.3rem}.hint{display:none}@media (max-width:640px){.hint{display:inline}}
.status{display:inline-block;padding:.15rem .55rem;border-radius:2px;font:600 .75rem var(--font-body);letter-spacing:.02em}.status--good{background:var(--good-soft);color:var(--good)}.status--warn{background:var(--warn-soft);color:var(--warn)}.status--critical{background:var(--critical-soft);color:var(--critical)}
h2 .status,h3 .status{vertical-align:middle;margin-left:.35rem}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem;margin:1.25rem 0}.tiles>div{border-top:2px solid var(--line);padding-top:.5rem}.fig{font-size:1.6rem}.tiles p{margin:.15rem 0;font-size:.875rem;color:var(--muted)}
figure{margin:1.25rem 0 0;overflow-x:auto}figure svg{display:block;width:100%;min-width:620px;height:auto}figcaption{font-size:.8rem;color:var(--muted);margin-top:.5rem}
svg text{font-family:var(--font-body);fill:var(--ink)}.ct{font-size:13px;font-weight:600}.tk{font-size:12px;fill:var(--muted)!important}.lb{font-size:12px;fill:var(--warn)!important;font-weight:600}.bl{font-size:12px;fill:var(--accent)!important;font-weight:600}.al{font-size:13px;fill:var(--critical)!important;font-weight:600}
.gr{stroke:var(--line);stroke-width:1}.ax{stroke:var(--muted);stroke-width:1}.bd{fill:var(--warn-soft)}.rs{stroke:var(--warn);stroke-width:1.2;stroke-dasharray:3 3}circle.b{fill:var(--accent);fill-opacity:.7}circle.a{fill:var(--critical);fill-opacity:.85}
code{font-family:var(--font-mono);font-size:.85em;overflow-wrap:anywhere}.page-footer{font-size:.75rem;color:var(--muted)}
@page{margin:14mm}@media print{html{font-size:13px}body{background:#fff;font-size:9.5pt;line-height:1.38}h1{font-size:17pt}h2{font-size:12.5pt;margin-bottom:.4rem}h3{font-size:10.5pt;margin-top:.8rem}h4{font-size:8.5pt;margin-top:.4rem}.lead{font-size:10.5pt}table{font-size:8.5pt}.figs{font-size:7.5pt}th,td{padding-top:.25rem;padding-bottom:.25rem}.figs td{padding-top:.12rem;padding-bottom:.12rem}p{margin:.3rem 0}li{margin:.15rem 0}.page{max-width:none;padding:0;gap:.5rem}.panel{padding:.6rem .8rem;border-color:#bbb}.crit{border-left-color:var(--critical)}tr,figure,.tiles{break-inside:avoid}h2,h3,h4{break-after:avoid}.table-scroll,figure{overflow:visible}figure svg{min-width:0}}
"""
HTML = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lift in the sheet metal hall: why it stands still</title><style>{CSS}</style></head><body><main class="page">
<header><h1>Lift in the sheet metal hall: why it stands still</h1><p class="meta">Device PLB-21-0447, LiftControl 3.2 &middot; Written 24 Nov 2026, 13:40 &middot; Data as of 24 Nov, {n['last']} by the lift clock &middot; 4:10 means 4 minutes 10 seconds</p>{pill('warn', 'Advisory: nobody has checked the clocks at the machine yet')}</header>
{''.join(S)}
<footer class="page-footer">Generated by <strong>breakdown-diagnosis</strong>, Manufacturing. Nothing was changed in any system. This file is the only copy: no page was put on your account and no dashboard was updated, because this session works in the folder only.</footer></main></body></html>"""
open(OUT + "Lift_diagnosis_2026-11-24.html", "w", encoding="utf-8").write(HTML)

YAML = f"""# Downtime record for the production report (contract version 3). Written by breakdown-diagnosis, 24 Nov 2026.
# Advisory: nobody has checked the clocks at the machine yet.
# The lift's own log is {n['step']} too early since the service stop. The times below are corrected; the time zone (+01:00) is assumed.
contract_version: 3
site: null                      # not named in the files; required, please fill in
asset_id: PLB-21-0447
asset_id_verbatim: "Geraet PLB-21-0447"
started_at: 2026-11-23T{n['auto_real']}+01:00   # lift clock {n['auto']}, automatic on after the service stop
ended_at: null                  # still going on
duration_minutes: null          # the lift runs, but sets off {n['step']} late for every tray
reason_code: null               # the plant's codes are not in the files
reason_text: "Stands still again and again although the next tray is there. Green lamp, no alarm. After some minutes it drives on."
production_wo: null
production_wo_verbatim: null
shift: null                     # shift times are not in the files
production_day: 2026-11-23
source_system: breakdown_diagnosis
source_ref: "LiftControl_20261123.log line 971; diagnosis Lift_diagnosis_2026-11-24.html"
diagnosis_ref: "Lift_diagnosis_2026-11-24.html"
leading_cause: "Clock of the lift's control PC {n['step']} slow since the service stop on 23 Nov; every order waits for its start time on that clock"
leading_cause_confidence: high
cited_work_orders: []           # no maintenance history in the folder
safety_flagged: true
safety_reason: "Restarted rather than fixed, and it goes on: program restart 24 Nov {n['r_end']} to {n['r_auto']}, same delay before and after. The lift stands in automatic mode with a green lamp for up to {n['idle_max']} beside a waiting tray and then starts by itself."
pm_adjustment_proposed: true    # draft, needs a yes from the maintenance planner
maintenance_wo: null
diagnosis_state: advisory
technician_step: pending
"""
open(OUT + "Lift_downtime-record_2026-11-23.yaml", "w", encoding="utf-8").write(YAML)
print("written:", OUT + "Lift_diagnosis_2026-11-24.html", len(HTML), "characters"); print("written:", OUT + "Lift_downtime-record_2026-11-23.yaml")
