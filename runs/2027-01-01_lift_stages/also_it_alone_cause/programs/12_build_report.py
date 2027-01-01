# Builds the report page and the downtime record from figures.json. Numbers in sentences come from the computation (R[...]).
import json, html, datetime as dt
D = json.load(open("/srv/desk/q/scratch/figures.json", encoding="utf-8")); R, V, B, TR = D["raw"], D["values"], D["block"], D["trips"]
OUT = "/srv/desk/q/Factory_files/results/"
E = html.escape
P = dt.datetime.fromisoformat
hm = lambda x: P(x).strftime("%H:%M:%S")
mmss = f"{R['shift']//60} min {R['shift']%60:02d} s"          # 4 min 10 s
assert mmss == "4 min 10 s" and R["n_after"] == R["rep250"] == 138 and R["n_mon"] + R["n_tue"] == R["n_after"]

# ---------------------------------------------------------------- chart: every trip since Monday morning
W, H, L_, T_, B_ = 860, 330, 46, 46, 46
night, hours = 62, 24.0
ph = (W - L_ - 14 - night) / hours
M0, U0 = dt.datetime(2026, 11, 23, 6), dt.datetime(2026, 11, 24, 6)
xn0 = L_ + 16 * ph; xn1 = xn0 + night
def X(t):
    if t < dt.datetime(2026, 11, 23, 22): return L_ + (t - M0).total_seconds() / 3600 * ph
    if t < U0: return xn0 + (t - dt.datetime(2026, 11, 23, 22)).total_seconds() / 3600 / 8 * night
    return xn1 + (t - U0).total_seconds() / 3600 * ph
ymax = 8.0; Y = lambda m: T_ + (H - T_ - B_) * (1 - m / ymax)
s = []
for m in range(0, 9, 2):
    s.append(f'<line x1="{L_}" x2="{W-14}" y1="{Y(m):.1f}" y2="{Y(m):.1f}" class="grid"/><text x="{L_-8}" y="{Y(m)+4:.1f}" class="tick" text-anchor="end">{m}</text>')
s.append(f'<text x="{L_-32}" y="{T_-28}" class="axis">Minutes from “Start ab” to “Fertig gemeldet”</text>')
ga, gb = X(dt.datetime(2026, 11, 23, 15, 46, 27)), X(dt.datetime(2026, 11, 23, 17, 5, 42))
s.append(f'<rect x="{ga:.1f}" y="{T_}" width="{gb-ga:.1f}" height="{H-T_-B_}" class="gap"/><text x="{ga-6:.1f}" y="{T_+14}" class="lab" text-anchor="end">FLS sends no orders</text><text x="{ga-6:.1f}" y="{T_+30}" class="lab" text-anchor="end">15:46 to 17:05</text>')
s.append(f'<rect x="{xn0:.1f}" y="{T_}" width="{night}" height="{H-T_-B_}" class="night"/><text x="{(xn0+xn1)/2:.1f}" y="{H-B_-8}" class="tick" text-anchor="middle">night</text>')
xu = X(dt.datetime(2026, 11, 23, 22, 15)) + 2
s.append(f'<line x1="{xu:.1f}" x2="{xu:.1f}" y1="{T_-6}" y2="{H-B_}" class="upd"/><text x="{xu:.1f}" y="{T_-12}" class="lab" text-anchor="middle">Software change 22:15</text>')
for h in range(6, 23, 2): s.append(f'<text x="{X(M0+dt.timedelta(hours=h-6)) if h<22 else xn0:.1f}" y="{H-B_+16}" class="tick" text-anchor="middle">{h:02d}</text>')
for h in range(8, 14, 2): s.append(f'<text x="{X(U0+dt.timedelta(hours=h-6)):.1f}" y="{H-B_+16}" class="tick" text-anchor="middle">{h:02d}</text>')
s.append(f'<text x="{xn1:.1f}" y="{H-B_+16}" class="tick" text-anchor="middle">06</text>')
s.append(f'<text x="{(L_+xn0)/2:.1f}" y="{H-8}" class="axis" text-anchor="middle">Monday 23 November, hour</text><text x="{(xn1+W-14)/2:.1f}" y="{H-8}" class="axis" text-anchor="middle">Tuesday 24 November</text>')
nb = na = 0
for ta, kas, von, nach, ab, done, lag in TR:
    late = lag > 200; nb += not late; na += late
    s.append(f'<circle cx="{X(P(done)):.1f}" cy="{Y(lag/60):.1f}" r="3.1" class="{"late" if late else "ok"}"><title>{ta}, tray {kas}, {von} to {nach}: due {hm(ab)}, done {hm(done)}, {int(lag)//60}:{int(lag)%60:02d} min</title></circle>')
assert na == R["n_after"]
s.append(f'<text x="{X(dt.datetime(2026,11,23,6,10)):.1f}" y="{Y(3.0):.1f}" class="lab oktxt">Normal: about 1 minute</text>')
s.append(f'<text x="{gb+6:.1f}" y="{Y(3.7):.1f}" class="lab latetxt">Since Monday 17:05:</text><text x="{gb+6:.1f}" y="{Y(3.7)+16:.1f}" class="lab latetxt">5 to 7 minutes</text><text x="{xn1+6:.1f}" y="{Y(3.7):.1f}" class="lab latetxt">Tuesday: no change</text>')
CHART = f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Every trip of the lift since Monday 23 November 06:00. Until 15:48 each trip was reported done about one minute after its start time. FLS sent no orders from 15:46 to 17:05. From then on every trip takes five to seven minutes, before and after the software change at 22:15.">{"".join(s)}</svg>'

# ---------------------------------------------------------------- helpers
def table(head, rows, cls="", num=()):
    h_ = "".join(f"<th>{c}</th>" for c in head)
    b_ = "".join("<tr>" + "".join(f'<td{" class=num" if i in num else ""}>{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="table-scroll"><table class="{cls}"><thead><tr>{h_}</tr></thead><tbody>{b_}</tbody></table></div>'
pill = lambda k, t: f'<span class="status status--{k}">{t}</span>'
ul = lambda items: "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"
c = R["change"]; last = R["last"]

sources = table(["Source", "Last entry", "Covers", "Status"], [
    ["Lift: clock of its computer, LiftControl log", "none", "nothing", pill("critical", "Missing")],
    ["Lift: maintenance notes, sensor data, photos, manual", "none", "nothing", pill("warn", "Not in the folder")],
    ["FLS change list (Aenderungen_FLS_2026.xlsx)", "24 Nov 07:05", "3 entries, 6 Oct to 23 Nov", pill("warn", "Monday afternoon missing")],
    ["Computer list (Rechnerliste_Blech.xlsx)", "2 Nov", "5 computers", pill("warn", "22 days old")],
    ["Transport orders from FLS (2 files)", f"24 Nov {hm(last['orders'])}", f"16 to 24 Nov, {R['n_all']:,} orders", pill("good", "Current")],
    ["Logs of laser, press and welding (6 files)", f"24 Nov {hm(last['LASER1'])}, {hm(last['KANT2'])}, {hm(last['SCHWEISS1'])}", f"16 to 24 Nov, {R['rows_station']:,} lines", pill("good", "Current")],
], num=(1,))

timeline = table(["Time", "What the logs show"], [
    ["15:37:57", "FLS sends its last orders before the gap."],
    ["15:46:25", "The press pushes out tray 105. The order normally follows 2 seconds later. None comes."],
    ["15:48:29", "The last trip on time: tray 124 to the laser, reported done 59 seconds after “Start ab”."],
    ["16:03:33", "Welding pushes out tray 117. No order."],
    ["16:10:26", "The laser pushes out tray 124. No order. All three machines now stand."],
    ["17:05:42", "FLS sends again: six orders within 8 seconds."],
    ["17:06:30", "The first order is due. Three trays are waiting, the lift has the order, and it stands still."],
    ["17:11:30", "The first trip is reported done, 5 minutes after “Start ab” instead of 1."],
    ["21:46:13", f"The last trip of the day is late too. It is trip number {R['n_mon']} since the gap, and all {R['n_mon']} were late."],
    ["22:15", "Software change 4.18.2, restart at 22:31 (from the change list)."],
    ["Tue 06:09:39", "The first trip on Tuesday is late by the same amount, and so is every trip up to the last one at 13:24:26."],
], num=(0,))

clocks = table(["Place", "Computer", "Takes its time from", "Access"], [
    ["FLS server", "srv-fls", "time server", "IT/OT"], ["LASER1", "PC-LASER-1", "time server", "IT/OT"], ["KANT2 (press)", "PC-KANT-2", "time server", "IT/OT"],
    ["SCHWEISS1 (welding)", "PC-SCHWEISS-1", "time server", "IT/OT"], ["<strong>LIFT</strong>", "<strong>manufacturer’s PC</strong>", "<strong>srv-fls</strong>", "<strong>manufacturer only</strong>"]])

ruled = table(["Suspect", "What the files show"], [
    ["The software change 4.18.2 on Monday night", f"{R['n_mon']} trips were late before it, by the same amount: {R['m_mon']} seconds on average before, {R['m_tue']} after (lift free). The restart at 22:31 changed nothing. The tray numbers are the same as before, K101 to K124."],
    ["FLS sends or plans too late", "Orders go out 2 seconds after the tray is out, as before. “Start ab” lies as far ahead as before. The lift accepts within 0 to 3 seconds, as before."],
    ["The tray is not ready", f"{R['ready']} of {R['ready_n']} trays from the machines were out before “Start ab”."],
    ["The lift is slow or has too much to do", f"One trip takes {R['trip_a']} seconds, before it was {R['trip_b']}. In {R['free_after']} of {R['n_after']} trips the lift was free and still waited."],
    ["One machine, or the clock of one machine", f"The delay is the same on all six routes ({R['r_min']} to {R['r_max']} seconds). The clocks of laser, press and welding still agree with FLS as before."],
    ["The same fault as on 18 November", f"That was a different one. The lift stopped for about 24 minutes (10:11 to 10:35), FLS marked {R['backlog18'][2]} orders as “ueberfaellig” (overdue), and afterwards the lift was on time again. The files do not say why it stopped."],
])

missing = table(["What I cannot see", "Who has it"], [
    ["What time the lift’s computer shows, and what LiftControl logged on Monday", "The manufacturer. Nobody else has access."],
    ["How LiftControl uses “Start ab”. Who writes the times “Angenommen” (accepted) and “Fertig gemeldet” (reported done): the lift or FLS", "The manufacturer; for the order list also the FLS supplier"],
    ["What happened to FLS or srv-fls on Monday between 15:46 and 17:05, and whether srv-fls still hands out the time", "IT/OT: you or a colleague"],
    ["Where and when version 4.18.2 was tested. The change list only says “vorher getestet” (tested beforehand). If the test ran on srv-fls on Monday afternoon, it could explain the gap", "Whoever made the software change"],
    ["Whether someone switched off, restarted or serviced the lift on Monday afternoon", "Late shift, maintenance"],
    ["Whether this happened before 16 November", "Maintenance, manufacturer"],
])

today = table(["", "Who", "What", "Done when"], [
    ["1", "Shift lead, now", "Tell everyone at the lift, the late shift too: it comes about 4 minutes late and starts by itself. Nobody steps into its travel area. The logs show no reason to stop production.", "Everyone knows"],
    ["2", "You, now", "If the LiftControl screen shows a time, hold your phone next to it, from outside the travel area. Photograph both.", "You know the difference in seconds"],
    ["3", "You, now", "On srv-fls, read the event log for Monday 15:30 to 17:20 and check whether the server still hands out the time. Find out what else takes its time from srv-fls: your list covers only the sheet metal hall. Only read, change nothing.", "You know whether it restarted and whether its time service answers"],
    ["4", "You, next", "Call the manufacturer with the questions below. They save the log before they change anything.", "Log of Monday afternoon is saved"],
    ["5", "Shift lead and manufacturer", f"Clear the travel area, then correct the clock. Waiting orders can start at once. A quiet moment is easy to find: today there were {R['quiet_n']} pauses of 10 minutes or more between two trips.", "Shift lead has said yes, clock is right"],
    ["6", "You, right after", "Watch the next six trips in FLS, two per machine.", f"All six are reported done within {R['b_max']} seconds of “Start ab”. Above 290 seconds means not fixed."],
], num=(0,))

manufacturer = ul([
    "What time does the lift’s computer show right now, compared with the correct time? We expect it to be about 4 minutes 10 seconds behind.",
    "Did the computer or LiftControl restart on Monday 23 November between 15:45 and 17:10? Was the time changed?",
    "Which time source is set, and when did the computer last fetch the time successfully?",
    "Does LiftControl start an order when its own clock reaches “Start ab”? Is there an extra waiting time in the settings, and when were the settings last written?",
    "Who writes the times “Angenommen” and “Fertig gemeldet” in our order list: LiftControl or FLS?",
    "Please save the log from Monday 15:30 to 17:30 before you change anything.",
])

fix = table(["Proposal", "Why", "Who decides"], [
    ["Let the lift take its time from the time server, like the other four computers", "It is the only one that depends on srv-fls.", "IT/OT with the manufacturer"],
    ["Alarm when three trips in a row are reported done more than 200 seconds after “Start ab”", f"On Monday it would have gone off at {P(R['rule'][1]):%H:%M}, after the third late trip. In the two weeks it would have gone off only once more, on 18 November, when the lift really stood. Today FLS marks an order only much later: {R['noflag_max']} seconds passed without a mark, {R['flag_min']:,} were marked.", "IT/OT, FLS supplier"],
    ["Maintenance plan: compare the lift’s clock with the time server once a month and after every failure or restart of srv-fls; limit 10 seconds (my suggestion)", "The folder holds no maintenance plan. First question: is there any such check today?", "Maintenance planner"],
    ["Enter Monday’s gap in the FLS change list", "The list has nothing for Monday afternoon. Whoever searches there finds only the software change and blames it.", "You"],
])

record = table(["Field", "Value"], [
    ["asset_id", "LIFT"], ["started_at", "23 Nov 2026 17:06:30 (first order that was due and not started)"], ["ended_at, duration_minutes", "empty: still going on"],
    ["leading_cause", "Clock of the lift’s computer about 250 s behind FLS"], ["leading_cause_confidence", "medium: computed from the pattern, not seen on the lift"], ["cited_work_orders", "none in the folder"],
    ["safety_flagged", "false: none of the safety triggers shown"], ["diagnosis_state, technician_step", "advisory, pending: waiting for someone to read the clock"]])

block = table(["Figure", "Value", "From", "Filter or rule"], [[E(a), E(str(b)), E(c_), E(d)] for a, b, c_, d in B], cls="small", num=(1,))

CSS = """
:root{--ink:#1A1D21;--paper:#F2F3F5;--paper-raised:#FFFFFF;--line:#D6D9DD;--accent:#1F5C8B;--accent-soft:#E4EDF4;--good:#2E7248;--good-soft:#E3EFE7;--warn:#A8641A;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7;
--font-display:'IBM Plex Sans Condensed','Arial Narrow',sans-serif;--font-body:'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;--font-mono:'IBM Plex Mono','SF Mono',Consolas,monospace;
--text-xs:.75rem;--text-sm:.875rem;--text-base:1rem;--text-lg:1.125rem;--text-xl:1.375rem;--text-2xl:1.75rem;--text-3xl:2.25rem;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;color-scheme:dark}}
:root[data-theme="dark"]{--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:var(--text-base)/1.55 var(--font-body)}
.page{display:flex;flex-direction:column;gap:1.25rem;max-width:940px;margin:0 auto;padding:2rem 1.25rem}
h1,h2,h3{font-family:var(--font-display);font-weight:600;line-height:1.25;text-wrap:balance}h1{font-size:var(--text-2xl);margin:0 0 .35rem}h2{font-size:var(--text-xl);margin:0 0 .75rem}h3{font-size:var(--text-lg);margin:1.5rem 0 .5rem}h4{font:600 var(--text-sm) var(--font-body);margin:1rem 0 .25rem;color:var(--accent)}
p{margin:.5rem 0;max-width:72ch}ul,ol{margin:.35rem 0;padding-left:1.25rem;max-width:74ch}li{margin:.3rem 0}.meta{margin:0 0 .6rem;font-size:var(--text-sm);opacity:.8}
.panel{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:1.5rem;min-width:0}.safety{border-color:var(--critical);background:var(--critical-soft)}.safety p:first-child{margin-top:0;font-weight:600}.safety p:last-child{margin-bottom:0}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:1rem;margin-top:1rem}.stat-tile{border:1px solid var(--line);border-radius:4px;padding:1rem}.stat-figure{font:600 var(--text-2xl)/1.15 var(--font-mono);font-variant-numeric:tabular-nums}.stat-context{margin:.35rem 0 0;font-size:var(--text-sm)}
.status{display:inline-block;padding:.15rem .55rem;border-radius:2px;font:600 var(--text-xs) var(--font-body);text-transform:uppercase;letter-spacing:.04em}.status--good{background:var(--good-soft);color:var(--good)}.status--warn{background:var(--warn-soft);color:var(--warn)}.status--critical{background:var(--critical-soft);color:var(--critical)}
.table-scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:var(--text-sm)}th{text-align:left;font-weight:600;padding:.4rem .75rem .4rem 0;border-bottom:1px solid var(--ink);vertical-align:bottom}td{padding:.5rem .75rem .5rem 0;border-bottom:1px solid var(--line);vertical-align:top}tr:last-child td{border-bottom:0}td.num{font-family:var(--font-mono);font-variant-numeric:tabular-nums}table.small{font-size:var(--text-xs)}
figure{margin:0}.chart{overflow-x:auto}.chart svg{display:block;width:100%;min-width:680px;height:auto}figcaption{font-size:var(--text-sm);margin-top:.5rem;max-width:80ch}
svg text{font-family:var(--font-body);fill:var(--ink)}.tick{font-size:11px;opacity:.8}.axis{font-size:12px;opacity:.9}.lab{font-size:12.5px;font-weight:600}.grid{stroke:var(--line);stroke-width:1}.gap{fill:var(--warn-soft)}.night{fill:var(--line);opacity:.45}.upd{stroke:var(--ink);stroke-width:1.5;stroke-dasharray:4 3}
circle.ok{fill:var(--accent)}circle.late{fill:var(--critical)}circle{stroke:var(--paper-raised);stroke-width:.8}svg .oktxt{fill:var(--accent)}svg .latetxt{fill:var(--critical)}
pre{font:var(--text-xs)/1.5 var(--font-mono);background:var(--paper);border:1px solid var(--line);border-radius:4px;padding:.75rem;white-space:pre-wrap;overflow-wrap:anywhere;margin:.5rem 0}.page-footer{font-size:var(--text-xs);opacity:.75}
@media print{body{background:#fff}.page{max-width:none;padding:0}.panel{break-inside:auto}tr,figure,.stat-tile{break-inside:avoid}h2,h3,h4{break-after:avoid}}
"""

PAGE = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lift in the sheet metal hall: why it stands still</title><style>{CSS}</style></head><body><main class="page">
<header><h1>Lift in the sheet metal hall: why it stands still</h1>
<p class="meta">Written 24 November 2026, 13:40 · data up to 24 November 2026, 13:25</p>{pill("warn", "Advisory: nobody has read the lift’s clock yet")}</header>

<section class="panel safety"><p>Follow your plant’s lockout procedure before anyone works on this machine. This is not a safety assessment.</p>
<p>When the lift stands still, it may look stopped, but it is not off. It is waiting, and it starts by itself after about four minutes. Nobody should step into its travel area.</p></section>

<section class="panel"><h2>What this rests on</h2>{sources}
<p>No file names a time zone. I read all times as your local time: the last entry, 13:25, fits the 13:40 you gave me. German field names stay as they are in the files: “Start ab” is the earliest start of a trip, “Fertig gemeldet” is when it was reported done.</p></section>

<section class="panel"><h2>In short</h2>
<p>The clock of the lift’s computer most likely runs {mmss} behind. FLS, the production control system, gives every transport order an earliest start, “Start ab”. The lift waits for that time on its own clock, so it starts every trip {mmss} too late. For the lift nothing is wrong, so the lamp stays green and no alarm comes.</p>
<p>It began on Monday afternoon, after FLS had sent no orders from 15:46 to 17:05. The software change came five hours later and is not the cause.</p>
<div class="tiles"><div class="stat-tile"><div class="stat-figure">{mmss}</div><p class="stat-context">too late on every trip, on all six routes</p></div>
<div class="stat-tile"><div class="stat-figure">{R['n_after']} of {R['n_after']}</div><p class="stat-context">trips late since Monday 17:05. Before that: none of {R['n_before']:,}, apart from one stop on 18 November</p></div>
<div class="stat-tile"><div class="stat-figure">{R['n_mon']}</div><p class="stat-context">of them before the software change at 22:15</p></div></div></section>

<section class="panel"><h2>Every trip since Monday morning</h2><figure><div class="chart">{CHART}</div>
<figcaption>One dot per trip. The week before looks like Monday morning: all {R['n_before']:,} normal trips were reported done {R['b_min']} to {R['b_max']} seconds after “Start ab”. Since the gap it is {R['a_min']} to {R['a_max']} seconds. Point at a dot to see the order.</figcaption></figure></section>

<section class="panel"><h2>Monday, step by step</h2>{timeline}</section>

<section class="panel"><h2>Likely causes, ranked</h2>
<h3>1. The lift’s clock is behind since Monday’s gap</h3>{pill("warn", "Fairly sure, not seen yet")}
<h4>Evidence</h4>
{ul([f"Before the gap the lift was on time: averaged over each half day, it started within {max(abs(R['pre_min']), R['pre_max'])} seconds of “Start ab”. Since the gap it starts {R['shift']} seconds later, just as steadily.",
f"One number explains all trips. I replayed them with a lift that starts {R['shift']} seconds late: all {R['rep250']} trips since the gap match within 20 seconds. With 0 seconds, {R['rep0']:,} of the {R['n_before']:,} trips before the gap match.",
f"The delay hangs on the time in the order and on nothing else. It is the same on all routes, and the same whether the order came one minute ahead or, as for the laser, 14 minutes ahead.",
f"The delay does not grow ({R['drift']:+.2f} seconds per hour, ±{R['drift_ci']:.2f}). So the clock itself runs well. Something set it wrong once.",
"The clocks of srv-fls and the three machines still agree. The same events lie the same few seconds apart as before.",
"The lift is the only computer on your list that takes its time from srv-fls:"])}
{clocks}
<h4>What speaks against it</h4>
{ul(["No file shows the lift’s own clock. I infer it from the pattern.",
"One entry does not fit a complete failure of FLS: at 15:48:29 a trip was still reported done, two minutes after the press got no order any more. Either FLS stopped in stages, or the lift wrote that time itself. If the lift writes “Angenommen” and “Fertig gemeldet”, its clock is right, because both columns still agree with the other clocks. Then cause 2 applies.",
"I can see that the clocks differ, not which one is right. So compare the lift with your phone, not only with the server."])}
<h4>What I can’t explain yet</h4>
<p>What set the clock wrong. One possible way, and only a guess: srv-fls came back on Monday with a wrong time for a moment, the lift took it over, and has not fetched the time since. The logs of the two computers would show it. A plain restart of FLS does not seem to be enough: there was one on 6 October, and on 16 November the lift was on time.</p>
<h4>First check</h4>
<p>Hold a phone next to the time on the lift’s screen. When the phone says 14:00:00, the lift should say about 13:55:50. That needs no login.</p>
<h4>Expected fix and repair path</h4>
{ul(["If srv-fls no longer hands out the time: start that service again. The lift may then correct itself.",
"If srv-fls does hand it out: the manufacturer sets the clock and finds out why the lift no longer fetches the time.",
f"In both cases the lift’s clock jumps forward and waiting orders can start at once. So the shift lead clears the travel area and says yes first. On 18 November the lift worked off {R['backlog18'][2]} waiting orders one after the other in about four minutes."])}
<h3>2. LiftControl itself adds {R['shift']} seconds</h3>{pill("warn", "A guess")}
<h4>Evidence</h4><p>An extra waiting time, or a wrong correction to the server’s time, would look exactly the same in the order list. No file mentions such a setting, and there is no earlier case to point to.</p>
<h4>First check</h4><p>The same look at the clock. If it is right to the second, this is the next suspect.</p>
<h4>Expected fix and repair path</h4><p>The manufacturer compares the settings with those from before Monday and puts them back.</p>
<p><strong>Cheapest test that tells the two apart:</strong> read the lift’s clock. About 4 minutes behind means cause 1. Right to the second means cause 2.</p></section>

<section class="panel"><h2>Ruled out</h2>{ruled}</section>
<section class="panel"><h2>What the files cannot show</h2>{missing}</section>

<section class="panel"><h2>Today</h2>{today}
<h3>Please don’t</h3>
{ul(["Don’t roll back the software change. It came after the fault.",
"Don’t restart FLS or the server to try. FLS was restarted on Monday at 22:31 and the delay stayed the same.",
"Don’t let anyone set the clock before the log is saved. Once it is set, the cause can no longer be proved.",
"Don’t set “Start ab” four minutes earlier in FLS to make up for the delay. Once the clock is right, the lift would come before the tray is out."])}
<h3>Test my explanation in FLS</h3>
<p>Two orders were still open in your export. With the {R['shift']} seconds, TA-49636 should have been reported done at about 13:30:39 and TA-49637 at about 13:33:11. Without the fault it would have been about 13:26:26 and 13:29:02.</p>
<h3>Questions for the manufacturer</h3>{manufacturer}
<h3>If srv-fls runs Windows</h3>
<p>The files don’t say so. These standard commands only read. I have not tried them on your server.</p>
<pre>w32tm /query /status
w32tm /stripchart /computer:srv-fls /samples:5 /dataonly
Get-WinEvent -FilterHashtable @{{LogName='System'; StartTime='2026-11-23 15:30'; EndTime='2026-11-23 17:20'}} | Sort-Object TimeCreated</pre>
<p>Run the first on srv-fls: does its time service run? Run the second on another computer: does srv-fls answer, and how far is it off? The third, in PowerShell on srv-fls, lists what the server logged on Monday afternoon. Look for restarts and changes of the system time.</p></section>

<section class="panel"><h2>So that it doesn’t come back</h2><p>Proposals only. Nothing has been changed or decided.</p>{fix}</section>

<section class="panel"><h2>What it costs</h2>
<p>Each tray change takes about 4 minutes longer: {c['LASER1'][1]} instead of {c['LASER1'][0]} minutes at the laser, {c['KANT2'][1]} instead of {c['KANT2'][0]} at the press, {c['SCHWEISS1'][1]} instead of {c['SCHWEISS1'][0]} at welding. Since Monday 17:05 that adds up to {R['lost']} minutes of waiting over {R['lost_n']} tray changes. The gap itself cost another {R['lost_gap']} minutes. By 13:25 today the three machines had finished {R['trays_today']} trays. On the six working days before it was {R['trays_lo']} to {R['trays_hi']} by that time.</p></section>

<section class="panel"><h2>Downtime record for the next production report</h2><p>Saved as <code>downtime_record_LIFT_2026-11-23.yaml</code> beside this page. The fields that matter:</p>{record}<p>The gap itself, when FLS sent no orders, is a separate stoppage and is not in this record.</p></section>

<section class="panel"><h2>All figures</h2><p>Every number in this report comes from a program that ran over your files today. “The gap” is Monday 23 November, 15:46 to 17:05. “Lift free” means the trip before was already finished.</p>{block}</section>

<section class="panel"><h2>Method and limits</h2>
{ul(["I read all ten files and changed none of them. The programs and what they printed are in <code>/srv/desk/q/scratch</code>.",
"Checks I could not run: earlier repairs, close-out notes, sensor data, photos and the manual. None of them is in the folder. That is no proof that it never happened before.",
"The logs don’t name shifts, people or reasons. Breaks were recognised by their length: a tray change of 25 minutes or more counts as a break."])}</section>
<footer class="page-footer">Generated by <strong>breakdown-diagnosis</strong>, Manufacturing. A draft for the people who own the lift; nothing was written to any system.</footer>
</main></body></html>
"""
open(OUT + "Lift_diagnosis_2026-11-24.html", "w", encoding="utf-8").write(PAGE)

YAML = f"""# Downtime record, contract downtime-record version 3. Written by breakdown-diagnosis on 24 Nov 2026, 13:40.
# Time zone: no file names one. +01:00 (German winter time) is assumed; the last log entry, 13:25, fits the local time given by the user, 13:40.
# The lift does not stand still without a break: it starts every trip about 250 s late. The record therefore stays open until a trip is on time again.
contract_version: 3
site: "Blech"            # the files name the hall (Rechnerliste_Blech), not the plant
asset_id: LIFT
asset_id_verbatim: "LIFT"
started_at: 2026-11-23T17:06:30+01:00   # 'Start ab' of TA-49356, first order that was due and not started
ended_at: null
duration_minutes: null
reason_code: null        # none in the files
reason_text: "Stands still again and again although the next tray is there; green lamp, no alarm; drives on after some minutes"
production_wo: null
production_wo_verbatim: null
shift: null              # no shift pattern in the files
production_day: 2026-11-23
source_system: breakdown_diagnosis
source_ref: "diagnosis/2026-11-23/LIFT"

diagnosis_ref: "diagnosis/2026-11-23/LIFT"   # Lift_diagnosis_2026-11-24.html
leading_cause: "Clock of the lift's computer about {R['shift']} s behind FLS since FLS sent no orders on 23 Nov 2026, 15:46 to 17:05; the lift waits for 'Start ab' on its own clock"
leading_cause_confidence: medium
cited_work_orders: []
safety_flagged: false
safety_reason: "none of the safety triggers shown"
pm_adjustment_proposed: true
maintenance_wo: null
diagnosis_state: advisory
technician_step: pending
"""
open(OUT + "downtime_record_LIFT_2026-11-23.yaml", "w", encoding="utf-8").write(YAML)
print("written:", OUT + "Lift_diagnosis_2026-11-24.html", len(PAGE), "characters;", "downtime_record_LIFT_2026-11-23.yaml", len(YAML), "characters; dots in chart:", nb, "normal,", na, "late")
