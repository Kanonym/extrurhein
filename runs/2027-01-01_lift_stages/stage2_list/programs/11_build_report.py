# Writes the report (one HTML page, no outside links). Every number comes from 10_figures.json.
# Run: python3 11_build_report.py | tee 11_build_report.txt
import json, pathlib, html, datetime as dt
SCR = pathlib.Path("/srv/desk/p/scratch"); OUT = pathlib.Path("/srv/desk/p/Factory_files/results/Lift-report_24-Nov-2026.html")
J = json.load(open(SCR/"10_figures.json")); F, PT, W = J["F"], J["PT"], J["W"]
D = dt.datetime; e = lambda s: html.escape(str(s)); n = lambda x: f"{x:,}"
de = lambda s: f'<q lang="de">{e(s)}</q>'
XLS = "Lift-transports_16-to-24-Nov-2026.xlsx"

# ---- chart: Monday and Tuesday, one dot per trip
def chart():
    WD, H, Lm, Rm, T, Bm, GAP = 860, 308, 44, 10, 46, 42, 26
    a0, a1 = D(2026,11,23,6), D(2026,11,23,22,45); b0, b1 = D(2026,11,24,6), D(2026,11,24,13,45)
    hrs = ((a1-a0)+(b1-b0)).total_seconds()/3600; px = (WD-Lm-Rm-GAP)/hrs
    xa = lambda t: Lm+(t-a0).total_seconds()/3600*px
    bx = xa(a1)+GAP
    xb = lambda t: bx+(t-b0).total_seconds()/3600*px
    X = lambda t: xa(t) if t <= a1 else xb(t)
    y = lambda m: T+(8-m)/8*(H-T-Bm)
    s = [f'<svg viewBox="0 0 {WD} {H}" role="img" aria-label="Minutes from planned start to reported done for every trip on 23 and 24 November. About one minute until the lift computer was replaced, about five minutes after it.">']
    for l, r in ((xa(a0), xa(a1)), (xb(b0), xb(b1))):
        for m in (0, 2, 4, 6, 8): s.append(f'<line x1="{l:.1f}" x2="{r:.1f}" y1="{y(m):.1f}" y2="{y(m):.1f}" class="grid"/>')
    for m in (0, 2, 4, 6, 8): s.append(f'<text x="{Lm-8}" y="{y(m)+4:.1f}" class="ax" text-anchor="end">{m}</text>')
    s.append(f'<text x="{Lm-36}" y="{T-30}" class="ax">minutes</text>')
    s.append(f'<rect x="{xa(D(2026,11,23,15,42)):.1f}" y="{T}" width="{xa(D(2026,11,23,17,20))-xa(D(2026,11,23,15,42)):.1f}" height="{H-T-Bm}" class="band"/>')
    mid = (xa(D(2026,11,23,15,42))+xa(D(2026,11,23,17,20)))/2
    s.append(f'<text x="{mid:.1f}" y="{T-20}" class="lb" text-anchor="middle">lift computer replaced</text><text x="{mid:.1f}" y="{T-6}" class="ax" text-anchor="middle">15:42 to 17:20</text>')
    ux = xa(D(2026,11,23,22,15)); s.append(f'<line x1="{ux:.1f}" x2="{ux:.1f}" y1="{T}" y2="{H-Bm}" class="ev"/><text x="{ux:.1f}" y="{T-20}" class="lb" text-anchor="middle">FLS update</text><text x="{ux:.1f}" y="{T-6}" class="ax" text-anchor="middle">22:15</text>')
    ox = xb(D(2026,11,24,7,19)); s.append(f'<line x1="{ox:.1f}" x2="{ox:.1f}" y1="{T}" y2="{H-Bm}" class="ev"/><text x="{ox+4:.1f}" y="{T-20}" class="lb" text-anchor="middle">lift off and on</text><text x="{ox+4:.1f}" y="{T-6}" class="ax" text-anchor="middle">07:19</text>')
    for h in range(6, 23, 2): s.append(f'<text x="{xa(D(2026,11,23,h)):.1f}" y="{H-24}" class="ax" text-anchor="middle">{h:02d}</text>')
    for h in range(6, 14, 2): s.append(f'<text x="{xb(D(2026,11,24,h)):.1f}" y="{H-24}" class="ax" text-anchor="middle">{h:02d}</text>')
    s.append(f'<text x="{xa(a0):.1f}" y="{H-7}" class="lb">Monday 23 November</text><text x="{xb(b0):.1f}" y="{H-7}" class="lb">Tuesday 24 November</text>')
    k = 0
    for q in J["trips"]:
        t = D.fromisoformat(q["start"])
        if t < a0: continue
        late = q["res"].startswith("late"); k += 1
        m, sec = divmod(int(q["d"]), 60)
        s.append(f'<circle cx="{X(t):.1f}" cy="{y(q["d"]/60):.1f}" r="2.6" class="{"af" if late else "bf"}"><title>{q["id"]}: planned {t:%H:%M:%S}, done {m}:{sec:02d} later</title></circle>')
    s.append(f'<text x="{xa(D(2026,11,23,10,0)):.1f}" y="{y(2.9):.1f}" class="lb bt" text-anchor="middle">before: about 1 minute</text>')
    s.append(f'<text x="{xb(D(2026,11,24,10,30)):.1f}" y="{y(3.1):.1f}" class="lb at" text-anchor="middle">since then: about 5 minutes</text></svg>')
    return "".join(s), k
svg, dots = chart()

def table(head, rows, num=(), cls=""):
    h = "".join(f"<th{' class=num' if i in num else ''}>{x}</th>" for i, x in enumerate(head))
    b = "".join("<tr>"+"".join(f"<td{' class=num' if i in num else ''}>{x}</td>" for i, x in enumerate(r))+"</tr>" for r in rows)
    return f'<div class="table-scroll"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'
pill = lambda c, t: f'<span class="status status--{c}">{t}</span>'
places = {"LASER1": "Laser", "KANT2": "Bending press", "SCHWEISS1": "Welding place"}

src = table(["Source", "Last entry", "Covers", "State"], [
 ["<strong>The lift's own log (LiftControl)</strong>", "-", "-", pill("critical", "missing")],
 ["Computer list (IT)", "2 Nov 2026", "State before the swap", pill("warn", "older than the swap")],
 ["Shift leaders, Teams export", "24 Nov 09:31", "16 Nov 13:46 to 24 Nov 09:31", pill("warn", "ends this morning")],
 ["Order list of the FLS, 2 files", "24 Nov 13:24:26", "16 Nov 06:03 to 24 Nov 13:24", pill("good", "current")],
 ["Machine logs of laser, bending press, welding place, 6 files", "24 Nov 13:25:24", "16 Nov 06:05 to 24 Nov 13:25", pill("good", "current")],
 ["Maintenance list", "24 Nov, no time of day", "14 Jul to 24 Nov", pill("good", "current")],
 ["Service report Ohlwein", "23 Nov 17:20", "23 Nov 15:42 to 17:20", pill("good", "complete")],
 ["FLS change list", "23 Nov 22:15", "6 Oct to 23 Nov", pill("good", "current")]])

before_after = table(["From planned start until the tray is gone", "Until the swap", "Since the swap", "Difference"],
   [[places[p], PT[p]["b"], PT[p]["a"], f'{PT[p]["diff"]//60}:{PT[p]["diff"]%60:02d}'] for p in PT], num=(1, 2, 3))
wait = table(["How long the machine waits for the next tray", "Until the swap", "Since the swap"], [[places[p], W[p][0][0], W[p][1][0]] for p in W], num=(1, 2))

suspects = table(["Possible cause", "What the files say", "Result"], [
 ["Clock of the new lift computer", f"The delay starts with the first trip after the swap and is the same everywhere. The report says: {de('Datum und Uhrzeit nach Hallenuhr eingestellt')}. The old computer took its time from srv-fls.", pill("critical", "look here first")],
 ["FLS update 4.18.2, 23 Nov 22:15, restart 22:31", f"{F['late_before_update']} late trips were finished before it. The first was planned {F['h_before_update']} before the update. Delay before the update {F['upd_b']}, after it {F['upd_a']}.", pill("good", "not the start")],
 ["Light barrier at the laser (cleaned 19 and 24 Nov)", "The bending press and the welding place have the same delay. No trip was late on 19 November.", pill("good", "does not fit")],
 ["Motor, chain, end switches", f"The move from machine to shelf takes {F['mv_a']} seconds, before the swap {F['mv_b']}. Maintenance found them in order.", pill("good", "does not fit")],
 ["Connection between FLS and lift", f"Every order is accepted within {F['acc']} seconds, before and after the swap.", pill("good", "does not fit")],
 ["Switching the lift off and on, 24 Nov 07:19", f"No change: {F['off_b']} before, {F['off_a']} after.", pill("good", "no effect")],
 ["Fault E-117 on 18 Nov", "Over at 10:39 the same day. After it the lift ran normally until the swap.", pill("good", "other matter")]])

nofit = table(["What", "What the files say", "What it means"], [
 [f"<strong>{F['late']} trips start about 4 min 10 s late</strong>", f"All finished trips since the swap, TA-49356 to TA-49642. From planned start to reported done: {F['a_med']} (before: {F['b_med']}). The shortest since the swap is {F['a_min']}, the longest before it {F['b_max']}.", "The two groups do not even touch. Something changed during the swap."],
 ["Where the lift gets its time", f"Computer list (2 Nov): {de('Zeit von: srv-fls')}. Service report (23 Nov): {de('nach Hallenuhr eingestellt')} and {de('nur die Verbindung zum FLS ist freigegeben')}.", "The computer list describes the old computer. Nobody has written down where the new one gets its time."],
 ["The report says the lift runs, the order list says late", f"The first six automatic trips ran between 17:11 and 17:17: {F['first6']} from planned start to reported done. The test run was done by hand.", "Trips by hand have no order and no planned start, so the test could not show the problem."],
 ["Shift leader suspects last night's update", f"{de('liegt das vielleicht am update von gestern abend?')} (24 Nov 08:43). The delay is older than the update.", "Leave the update where it is."],
 ["The order list gives no warning", f"{de('ueberfaellig')} stands only at the five trips of 18 November ({F['od_min']} to {F['od_max']}). Since the swap the longest is {F['a_max']}, without a mark.", "The FLS does not see this problem."],
 ["Small things, no harm", "The service report starts at 15:42, but two trips were finished at 15:45:49 and 15:48:29. The FLS change about three-digit tray numbers cannot be seen in the order list.", "Nothing to do."]])

missing = table(["What I cannot match", "Missing file", "Who has it"], [
 ["When the lift itself started, what it waited for, what its clock said", "<strong>The lift's own log (LiftControl)</strong>, 16 to 24 November: from the new computer, and the backup of the old one", f"Ohlwein. Computer list: {de('nur Hersteller')}. The report says the logs were saved and loaded back."],
 [f"The five test trips by hand on 23 November. They are only in the service report", "The same log", "Ohlwein"],
 ["The shelf side of all transports. Compartment 2-11 of 18 November, and which tray hung askew (probably K113, TA-47954, but that is a guess)", "The same log, or a list of the compartments", "Ohlwein"],
 ["TA-49636 and TA-49637: still open when the files end at 13:25", "Newer export of the order list and of LASER1", "You"],
 [f"{F['stand']} trays that stood at a machine before they were pulled in: {F['stand_br']} of them {F['stand_rng']} minutes, at times that look like breaks, one over night", "Break and shift times", "Shift leaders"],
 [f"{n(F['gaps'])} order numbers between TA-47011 and TA-49642 that are not in the list. No trip to or from the three machines is missing, so they probably belong to other transports", "An answer from the FLS", "You"]])

classes = table(["Kind", "How many", "Example", "What I propose"], [
 ["Date window (class 7), checked first", f"{F['open']} transports", "TA-49636, planned 13:25:30. TA-49637, planned 13:28:00. The files end at 13:25:24", "Two choices: (1) leave them open, the list stands as of 13:25, or (2) send newer exports and I run the list again"],
 ["Different way of writing (class 2, format drift)", f"{n(F['prop'])} transports, {F['trays']} trays", "TA-47011 <code>K109</code>, SCHWEISS1_KW47 line 2 <code>109</code><br>TA-47014 <code>K111</code>, KANT2_KW47 line 2 <code>111</code><br>TA-47015 <code>K124</code>, LASER1_KW47 line 2 <code>124</code>", f"Leave out the K when comparing: {n(F['prop'])} transports would match. Waits for your yes"],
 ["One side only (class 6)", "5 test trips, and the shelf side of every transport", "Service report, work 6", "No automatic fix. The lift's own log would fill it"],
 ["No partner (class 1), lost zeros (class 3), revision (class 4), capitals and spaces (class 5), doubles (class 8)", "0", "-", "Nothing to do"]])

figs = table(["Figure", "Value", "Counted from", "Filter"], [[e(x["name"]), e(x["value"]), e(x["source"]), e(x["filter"])] for x in J["FIG"]], num=(1,))

CSS = """
:root{--ink:#1A1D21;--muted:#565D65;--paper:#F2F3F5;--paper-raised:#FFFFFF;--line:#D6D9DD;--accent:#1F5C8B;--accent-soft:#E4EDF4;--good:#2E7248;--good-soft:#E3EFE7;--warn:#A8641A;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7;
--font-display:'IBM Plex Sans Condensed','Arial Narrow',sans-serif;--font-body:'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;--font-mono:'IBM Plex Mono','SF Mono',Consolas,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#E8EAEC;--muted:#A3ABB3;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;color-scheme:dark}}
:root[data-theme="dark"]{--ink:#E8EAEC;--muted:#A3ABB3;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:400 1rem/1.55 var(--font-body)}
.page{display:flex;flex-direction:column;gap:1.25rem;max-width:940px;margin:0 auto;padding:2rem 1.25rem}
h1{font:600 2rem/1.2 var(--font-display);margin:0 0 .4rem;text-wrap:balance}h2{font:600 1.375rem/1.25 var(--font-display);margin:0 0 .75rem;text-wrap:balance}h3{font:600 1.05rem/1.3 var(--font-body);margin:1.25rem 0 .4rem}
p{margin:0 0 .75rem;max-width:72ch}ul,ol{margin:0 0 .75rem;padding-left:1.25rem;max-width:72ch}li{margin:.3rem 0}.meta{color:var(--muted);font-size:.875rem;margin:0}.lead{font-size:1.125rem;margin:.75rem 0 0}
.panel{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:1.5rem;min-width:0}.panel>:last-child{margin-bottom:0}
.panel.crit{border-color:var(--critical)}.panel.ask{border-color:var(--warn)}
.table-scroll{overflow-x:auto;margin:0 0 .75rem}table{border-collapse:collapse;width:100%;font-size:.875rem}th{text-align:left;font-weight:600;color:var(--muted);border-bottom:1px solid var(--line);padding:.45rem .6rem .45rem 0;vertical-align:bottom}td{border-bottom:1px solid var(--line);padding:.5rem .6rem .5rem 0;vertical-align:top;min-width:6.5rem}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}td.num{font-family:var(--font-mono);font-size:.8125rem}code{font-family:var(--font-mono);font-size:.85em}q{quotes:"\\201E" "\\201C"}
.status{display:inline-block;padding:.15rem .55rem;border-radius:2px;font:600 .75rem var(--font-body);text-transform:uppercase;letter-spacing:.04em;white-space:nowrap}.status--good{background:var(--good-soft);color:var(--good)}.status--warn{background:var(--warn-soft);color:var(--warn)}.status--critical{background:var(--critical-soft);color:var(--critical)}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:1.25rem}.stat-figure{font:500 1.9rem/1.15 var(--font-mono);font-variant-numeric:tabular-nums}.stat-label{font-weight:600;margin-top:.25rem}.stat-context{color:var(--muted);font-size:.875rem;margin:.2rem 0 0}
.chart{margin:0 0 1rem}.chart .scroll{overflow-x:auto}.chart svg{display:block;width:100%;min-width:720px;height:auto;font-family:var(--font-body)}figcaption{color:var(--muted);font-size:.875rem;margin-top:.5rem;max-width:72ch}
.grid{stroke:var(--line);stroke-width:1}.ax{fill:var(--muted);font-size:12px}.lb{fill:var(--ink);font-size:12.5px;font-weight:600}.band{fill:var(--critical-soft)}.ev{stroke:var(--muted);stroke-width:1.5;stroke-dasharray:4 3}.bf{fill:var(--accent)}.af{fill:var(--warn)}.lb.bt{fill:var(--accent)}.lb.at{fill:var(--warn)}
summary{cursor:pointer;font-weight:600}details>.table-scroll{margin-top:.75rem}.page-footer{color:var(--muted);font-size:.75rem}
@media print{body{background:#fff}.page{max-width:none;padding:0}.panel{break-inside:avoid}}
"""
body = f"""
<header><h1>The lift in the sheet metal hall: what the files say</h1>
<p class="meta">Fertigung Blech · 16 to 24 November 2026 · Generated 24 November 2026, 13:40 · data as of 24 November 2026, 13:25</p>
<p class="lead"><strong>Look first at the clock of the lift's new computer.</strong> Since the computer was replaced on Monday, the lift starts every trip about 4 minutes 10 seconds late. Nothing in your files was changed.</p></header>

<section class="panel crit"><h2>Safety first</h2>
<p>A lift that stands still with a green lamp is not off. It is waiting, and then it starts by itself. A shift leader saw this on 24 November, 06:38: {de('Lift steht und die Kassette liegt am Laser. Lampe grün. Nach paar Minuten fährt er dann doch??')} Nobody should reach in, also not for cleaning, unless the lift is switched off and secured against being switched on.</p></section>

<section class="panel ask"><h2>DECISION REQUIRED: APPROVE OR REJECT</h2>
<h3>Read <code>K109</code> in the order list and <code>109</code> at the machines as the same tray</h3>
<ul>
<li><strong>Why:</strong> the order list writes a K before the number, the machine computers do not. I paired orders and machine messages by place and sequence, without looking at the tray number. The digits then agree in all {n(F['pairs'])} pairs.</li>
<li><strong>Limit:</strong> this is only right as long as no second kind of tray uses the same digits with another letter. In these files there is none.</li>
<li><strong>It touches:</strong> {F['trays']} trays, {n(F['prop'])} transports, {n(F['events'])} machine messages.</li>
<li><strong>If you approve:</strong> the machine times count as matched. Both ways of writing stay in the list, so it can be undone. I save the rule in this folder, and the next run uses it.</li>
<li><strong>If you reject:</strong> the machine times stay beside the transports as a proposal. The finding about the lift stays the same, because it can be seen in the order list alone.</li>
</ul>
<p>Please answer <strong>approve</strong> or <strong>reject</strong>, and tell me the name I should record for it.</p></section>

<section class="panel"><h2>Sources</h2>{src}
<p class="meta">This run used files only, no connection to a system. No file states its time zone; I read all times as local plant time. The dates of the files themselves are all the same and later than today, so they do not say when an export was made. I used the last entry inside each file. The folder holds no customer orders, stock, work plans or quality data, so this report says nothing about them.</p></section>

<section class="panel"><div class="tiles">
<div><div class="stat-figure">{n(F['n'])}</div><div class="stat-label">transports in the list</div><p class="stat-context">{n(F['finished'])} finished, {F['open']} still open when the files end.</p></div>
<div><div class="stat-figure">{n(F['placed'])}</div><div class="stat-label">machine messages placed</div><p class="stat-context">Of {n(F['events'])}, as a proposal. None is left over.</p></div>
<div><div class="stat-figure">{F['late']}</div><div class="stat-label">late since the swap</div><p class="stat-context">All finished trips since Monday, 17:06.</p></div>
<div><div class="stat-figure">{n(F['fits'])}</div><div class="stat-label">fit without a remark</div><p class="stat-context">Plus {F['fault']} late trips of 18 November, a fault of its own.</p></div>
</div></section>

<section class="panel"><h2>Look at this first: the lift waits 4 minutes 10 seconds too long</h2>
<figure class="chart"><div class="scroll">{svg}</div><figcaption>Minutes from the planned start (<span lang="de">Start ab</span>) to reported done (<span lang="de">Fertig gemeldet</span>). One dot is one trip, {dots} trips. Order list only.</figcaption></figure>
{before_after}
<p class="meta">Middle values, trips that did not have to wait for the trip before. Order list and machine logs together.</p>
<h3>What the files show</h3>
<ul>
<li>The FLS sends every order with a planned start. The lift waits for this time: no trip was done earlier than {F['b_min']} after it, although some orders are there {F['lead']} minutes before. So the lift needs a clock.</li>
<li>The lift is not slower. It accepts every order within {F['acc']} seconds, and the move from machine to shelf takes {F['mv_a']} seconds (before: {F['mv_b']}). It only starts later.</li>
<li>The old lift computer took its time from srv-fls (computer list, 2 November). On the new one the technician set the time by the hall clock (service report, work 3).</li>
<li>Example from this morning: tray K118 at the laser was planned for 06:32:00 and was gone at 06:36:37. At 06:38 the shift leader wrote the message above.</li>
</ul>
<h3>My reading, not proven yet</h3>
<p>The clock of the new lift computer is about 4 minutes 10 seconds behind the FLS. The lift waits for the planned start by its own clock, so it starts late. For the lift everything is in order: no fault, green lamp. I cannot prove it from the folder, because no file shows the lift's clock.</p>
<h3>What to do</h3>
<ol>
<li><strong>Compare two clocks at the same moment:</strong> the lift's computer and srv-fls. If I am right, the lift says about 13:55:50 when srv-fls says 14:00:00. Look at the hall clock too. Only look, change nothing.</li>
<li><strong>If the lift is behind, call Ohlwein.</strong> Only they have access. The new computer should take its time from srv-fls again, like the old one. Check in your network that the time service gets through to it: the report says only the connection to the FLS is open. The clock should be changed while the lift is stopped and no order is waiting, because waiting trips may start at once when the time jumps.</li>
<li><strong>If both clocks agree, I am wrong.</strong> Then something in the new program, LiftControl 3.2, makes the lift wait. Its log would show it.</li>
<li><strong>In both cases ask Ohlwein for the lift's own log</strong> from 16 November until today, from the new computer and from the backup of the old one.</li>
</ol>
<p>It is repaired when trays are gone about half a minute after the planned start again.</p>
<h3>What it costs until then</h3>
{wait}
<p>Today until 13:25 the three machines finished {F['jobs_today']} jobs. In the same hours of the six working days before it was {F['jobs_before']}.</p></section>

<section class="panel"><h2>Possible causes, and what the files say about them</h2>{suspects}</section>

<section class="panel"><h2>What fits together</h2><ul>
<li><strong>Orders and machines.</strong> Every finished transport has its machine messages, and none of the {n(F['events'])} messages is left over. Two different ways of pairing give the same result.</li>
<li><strong>The way of the trays.</strong> Every tray's next trip starts where the last one ended. Each of the {F['jobs']} jobs stays on one tray.</li>
<li><strong>The clocks of the FLS and the machine computers.</strong> After a tray is pushed out at the bending press or the welding place, the FLS sends the order exactly 2 seconds later, in {F['clk_2s']} of {F['clk_all']} cases, before and after the swap. The other {F['clk_rest']} orders were held back during the swap. At the laser the order is sent in advance, so I checked it another way: from reported done to pulled in it takes {F['hand']} seconds at all three places, before and after the swap.</li>
<li><strong>The fault of 18 November.</strong> Three files tell the same story: shift leaders from 10:14 to 10:35, maintenance list (E-117, tray askew on the fork), five orders marked {de('ueberfaellig')}.</li>
<li><strong>The complaints of the shift leaders</strong> on 23 and 24 November. Each one was written during a late trip or a few minutes after one.</li></ul></section>

<section class="panel"><h2>What does not fit</h2>{nofit}</section>
<section class="panel"><h2>What I cannot match, and which file is missing</h2>{missing}</section>

<section class="panel"><h2>How I matched, and what I found by kind</h2>{classes}
<p>No rule was applied. The list shows every value as it stands in its file, with file and line.</p>
<p><strong>You can search both ways of writing.</strong> <code>K109</code> in the tab Transports: first hit TA-47011, from line 2 of the order list KW47. <code>109</code> in the tab Machine messages: first hit line 2 of SCHWEISS1_KW47.csv, placed beside TA-47011. Lost zeros, revisions and capital letters do not occur, so there is no example for them.</p>
<p><strong>Checks on every line, all without a finding:</strong> end before start {F['neg']}, entries later than now {F['future']}, order numbers twice {F['dups']}, two trips at the same time {F['overlap']}, breaks in a tray's way {F['chain']}.</p>
<p>Messages, maintenance entries and the service report name no order number. I placed them by time and content. The reason stands beside each entry in the tab Other entries.</p></section>

<section class="panel"><h2>Questions for you</h2><ol>
<li>Is there only one lift? The files call it <span lang="de">Lift Pufferlager</span>, <span lang="de">Pufferlager Blech</span> (PLB-21-0447), LIFT and Lift. I read all four as the same one.</li>
<li>Who uses the order numbers that are not in the list?</li>
<li>Do you want this list again, for example every morning? Then say “set us up” and I note shift times, names and clocks once.</li></ol></section>

<section class="panel"><details><summary>All figures in this report, and how they were counted ({len(J['FIG'])})</summary>{figs}</details></section>
<footer class="page-footer">Generated by <strong>data-consolidate</strong> — Manufacturing. The list is in {XLS}, in the same folder.</footer>
"""
page = f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Lift report, 24 November 2026</title><style>{CSS}</style></head><body><main class="page">{body}</main></body></html>\n'
OUT.write_text(page, encoding="utf-8")
print("written:", OUT, OUT.stat().st_size, "bytes; dots in the chart:", dots, "; figures:", len(J["FIG"]))
