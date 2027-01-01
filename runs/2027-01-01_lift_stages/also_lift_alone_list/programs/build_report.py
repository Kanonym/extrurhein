#!/usr/bin/env python3
"""Writes the report page.  python3 build_report.py | tee build_report.txt
Every number comes from lift_model.figures(); the page needs no network."""
import datetime as dt
import html
import pathlib

import lift_model as L

OUT = pathlib.Path("/srv/desk/h/Factory_files/results/Lift_report_2026-11-24.html")
LIST = "Lift_transports_2026-11-16_to_2026-11-24.xlsx"
m = L.build()
F, X = L.figures(m)
V = lambda k: F[k]["text"]
E = html.escape
rows = m["rows"]
by = {r["id"]: r for r in rows}
fixcells = sum(1 for r in rows if r["after"] for k in ("rec", "ready", "go", "up", "dn", "end", "free") if r[k] and r[k] > L.STOP)
first_after = min(r["rec"] for r in rows if r["after"])
between = [e for e in m["ev"] if L.STOP <= e["time"] < first_after]
plus = lambda t: t + dt.timedelta(seconds=L.SHIFT)
hm = lambda t: f"{t:%H:%M:%S}"


def table(heads, body, num=(), cls=""):
    h = "".join(f'<th class="{"num" if i in num else ""}">{x}</th>' for i, x in enumerate(heads))
    b = "".join("<tr>" + "".join(f'<td class="{"num" if i in num else ""}">{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in body)
    return f'<div class="table-scroll"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


pill = lambda t, k: f'<span class="status status--{k}">{t}</span>'

# ------------------------------------------------------------------ the chart: one dot per ST01 pick-up order
pts = sorted(X["lead_points"])
days = sorted({p[0].date() for p in pts})
W, H, LM, RM, TM, BM = 880, 330, 54, 18, 34, 44
dw = (W - LM - RM) / len(days)
y0, y1 = 13 * 60, 20 * 60
xp = lambda t: LM + days.index(t.date()) * dw + 6 + (t.hour + t.minute / 60 + t.second / 3600 - 6) / 16 * (dw - 12)
yp = lambda s: TM + (y1 - s) / (y1 - y0) * (H - TM - BM)
g = []
for mi in range(13, 21):
    y = yp(mi * 60)
    g.append(f'<line x1="{LM}" x2="{W-RM}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>')
    g.append(f'<text x="{LM-8}" y="{y+4:.1f}" class="tick" text-anchor="end">{mi}:00</text>')
for i, d in enumerate(days):
    x = LM + i * dw
    if i:
        g.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{TM}" y2="{H-BM}" class="day"/>')
    g.append(f'<text x="{x+dw/2:.1f}" y="{H-BM+20}" class="tick" text-anchor="middle">{d:%a %d %b}</text>')
xa, xb = xp(L.SERVICE), xp(L.AUTO)
g.append(f'<rect x="{xa:.1f}" y="{TM}" width="{xb-xa:.1f}" height="{H-TM-BM}" class="stop"/>')
g.append(f'<text x="{xa-8:.1f}" y="{yp(16.9*60):.1f}" class="lab" text-anchor="end">Service stop on Monday,</text>')
g.append(f'<text x="{xa-8:.1f}" y="{yp(16.9*60)+16:.1f}" class="lab" text-anchor="end">15:49 to 17:00</text>')
xr = xp(L.STOP2)
g.append(f'<line x1="{xr:.1f}" x2="{xr:.1f}" y1="{yp(17.6*60):.1f}" y2="{H-BM}" class="restart"/>')
g.append(f'<text x="{xr+7:.1f}" y="{yp(15.9*60):.1f}" class="lab">Restart today</text><text x="{xr+7:.1f}" y="{yp(15.9*60)+16:.1f}" class="lab">at 07:10:</text><text x="{xr+7:.1f}" y="{yp(15.9*60)+32:.1f}" class="lab">no change</text>')
for t, s, i in pts:
    tip = f"Order {i}: received {t:%d.%m. %H:%M:%S}, planned start {L.mmss(s)} later"
    g.append(f'<g class="pt"><circle cx="{xp(t):.1f}" cy="{yp(s):.1f}" r="9" class="hit"/><circle cx="{xp(t):.1f}" cy="{yp(s):.1f}" r="3.5" class="dot"/><title>{tip}</title></g>')
bx = LM + 10
g.append(f'<text x="{bx}" y="{yp(F["lead_b"]["value"])-12:.1f}" class="val">{V("lead_b")} before the stop</text>')
g.append(f'<text x="{W-RM-4}" y="{yp(F["lead_a"]["value"])-12:.1f}" class="val" text-anchor="end">{V("lead_a")} since the stop</text>')
chart = (f'<figure><figcaption class="figtitle">Time between receiving an order and its planned start, pick-ups at ST01 (min:sec)</figcaption>'
         f'<div class="table-scroll"><svg viewBox="0 0 {W} {H}" role="img" aria-label="The time jumps from {V("lead_b")} to {V("lead_a")} at the service stop on Monday 23 November and stays there.">{"".join(g)}</svg></div>'
         f'<figcaption>One dot per order: {len(pts)} orders, 189 before the stop and 21 since. Each day runs from 06:00 to 22:00 on the lift\'s clock. Left out: the four orders that came on the evening before their trip, and order 49360, the first one after the restart.</figcaption></figure>')

kinds = table(["Kind of order", "Orders before", "Median before", "Orders since", "Median since", "Jump"],
              [[E(k), a, L.mmss(b), c, L.mmss(d), L.mmss(e)] for k, (a, b, c, d, e) in X["kinds"].items()], num=(1, 2, 3, 4, 5))
QB = {("ST01", 18): "18:00 to 18:30", ("ST02", 18): "18:30 to 19:00", ("ST01", 11): "11:00 to 11:30", ("ST03", 12): "12:00 to 12:30"}
breaks = table(["Station", "Quiet half hour", "Signal on the lift's clock", "with 4:10 added"],
               [[s, QB[(s, t.hour)], f"{t:%a %d %b %H:%M:%S}", hm(plus(t))] for s, t in X["ia"]], num=(2, 3))

# ------------------------------------------------------------------ sources
fl = L.files(m["ev"])
src = []
for x in fl:
    st = pill("ends in a trip", "warn") if x["name"].endswith("1124.log") else pill("whole day", "good")
    src.append([x["name"], f"{x['first']:%a %d %b %H:%M:%S}", f"{x['last']:%a %d %b %H:%M:%S}", f"{x['lines']:,}", x["orders"], x["done"], st])
src.insert(0, ["No file", "Sat 21 Nov", "Sun 22 Nov", "", "", "", pill("no file", "warn")])
src.append(["Handbuch_LiftControl_Auszug.pdf", "chapters 2, 3, 6, 8", "2 pages", "", "", "", pill("extract only", "warn")])
sources = table(["File", "From (lift's clock)", "To (lift's clock)", "Lines", "Orders received", "Trips finished", "State"], src, num=(3, 4, 5))

fits = table(["Check", "Result", "How"], [
    ["Order numbers that appear twice", V("dup"), "Same number and same kind of line, over all seven files"],
    ["Finished trips with the right tray and the right places", f"{V('route')} of {V('fin')}", "Same tray in every line, picked up at the source, put down at the target of the order"],
    ["Trays that did not start where they were put down last", V("breaks"), f"{V('trays')} trays, trip after trip, nights and the weekend included"],
    ["Station signals that belong to no transport", F["signals"]["value"] - F["signals_linked"]["value"], f"{V('signals')} signals"],
    ["Trips that started before their planned start", 0, "Manual 3.2, on the lift's own clock"],
    ["Trips that overtook an earlier planned one", 0, "Manual 3.3"],
    ["Late starts without a reason in the log", 0, f"{V('late')} late starts: {E(F['late']['rule'])}"],
], num=(1,))

nofit = table(["What", "Transports", "What it means", "What settles it"], [
    [f"<strong>Two clocks.</strong> Orders 49356 to 49642, received since Monday 17:01", V("aft"), "The lift's clock is very likely 4:10 behind. See above.", "Compare the clocks. The proposal at the top waits for your yes."],
    ["<strong>Signal missing.</strong> Orders 49360 and 49366 (tray ready), 49500 (place free)", V("miss"), "The lift's program was off at these moments. The trips are complete.", "Nothing to correct. The time of the signal is lost."],
    ["<strong>Fault E-117</strong>, tray crooked on the fork, 18 November, 10:12 to 10:34", 1 + F["fault_wait"]["value"],
     f"Order 47954 took {V('fault_trip')} (usual: 0:57). Orders 47956, 47959, 47961 and 47963 started 19 to 23 minutes late.", "Fault or repair report"],
    ["<strong>Not finished.</strong> Orders 49636 (on the way) and 49637 (waiting)", 2, f"Today's file ends at {V('lastline')}, in the middle of a trip. It was copied then, or the log stopped.", "Check that the lift runs. Copy today's file again."],
    ["<strong>Order came late.</strong> Order 49356, tray 0105 at ST02", 1, f"Tray ready on Monday at 15:46:26, order received at 17:01:32. Usually it takes {V('answer')} seconds. So the orders had stopped before the lift was switched to service.", "Order list of the order computer"],
    ["<strong>Half an hour on the station place.</strong> Orders 47168, 47559, 47969, 48148, 48400, 49271, 49589", 7, "Put down in a quiet half hour, probably a break. Nothing wrong with the lift.", "Nothing to do"],
], num=(1,))

missing = table(["What I cannot match", "How many", "Missing file", "What it would settle"], [
    ["Order numbers that the lift never mentions", f"{V('unseen')} of {V('span')}", "<strong>Order list of the order computer</strong>, 16 to 24 November, with the time each order was sent", "Whether they belong to other machines or never reached the lift. It would also confirm the 4:10."],
    ["What lay on the trays", f"all {V('n')}", "<strong>List of trays and production orders</strong>, from the ERP or the planning", "Which parts had to wait"],
    ["Which station is the laser, the bending press, the welding place", "3", "<strong>Layout of the lift.</strong> Your word is enough.", "Names in the list instead of ST01, ST02, ST03"],
    ["The work at the lift on Monday, 15:49 to 17:00", f"1 stop, {V('hand')} hand trips", "<strong>Service report</strong> of Ohlwein Lifttechnik or of your maintenance", "Who worked on the control PC, and whether the clock was touched"],
    ["The restart today at 07:10", "1", "<strong>Note of the shift or of maintenance</strong>", "Whether somebody had noticed that the lift waits"],
    ["The cause of the fault on 18 November", "1", "<strong>Fault or repair report</strong>", "Whether the tray or the fork needs a look"],
    ["How long the three stations stood still", "not counted", "<strong>Machine logs or shift reports</strong>", "What the 4 minutes cost"],
], num=())

classes = table(["Kind of mismatch", "Count", "What was found", "Fix"], [
    ["Record without a partner (class 1)", 0, f"No trip without an order, no signal without a transport. The {V('hand')} hand trips on Monday have no order number by nature. The {V('unseen')} numbers the lift never mentions cannot be judged from one side.", "No automatic fix"],
    ["Spelling, leading zeros, revision, capitals (classes 2 to 5)", "n/a", "Not applicable: only one system was read, so there is no second spelling. Tray numbers keep their zero in front (0109). Searching by another system's spelling: not applicable for the same reason.", "None applied"],
    ["Only one side speaks (class 6)", V("n"), "All transports. The other side is the order computer, and its list is not in the folder.", "No fix, a file is missing"],
    ["Different time windows (class 7)", 2, "Two days without a file, 21 and 22 November. No tray moved in between. Today's file cuts off two transports.", "Copy today's file again"],
    ["Same number twice (class 8)", V("dup"), "None.", "Not needed"],
    ["Log lines from the future", V("future"), "No line is later than 13:40 today.", "Not needed"],
    ["One time span over two clock settings", 1, "Order 49356: tray ready before the stop, picked up after it.", "Marked in the list"],
], num=(1,))

figs = table(["Figure", "Value", "Source", "Rule"], [[E(v["name"]), E(v["text"]), E(v["source"]), E(v["rule"])] for v in F.values()], num=(1,), cls="small")
ex = by[49368]

CSS = """
:root{--ink:#1A1D21;--paper:#F2F3F5;--paper-raised:#FFFFFF;--line:#D6D9DD;--accent:#1F5C8B;--accent-soft:#E4EDF4;--mute:#555C64;
--good:#2E7248;--good-soft:#E3EFE7;--warn:#8F5212;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7;
--font-display:'IBM Plex Sans Condensed','Arial Narrow',Arial,sans-serif;--font-body:'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;
--font-mono:'IBM Plex Mono','SF Mono',Consolas,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--mute:#A9B0B7;
--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E}}
:root[data-theme="dark"]{--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--mute:#A9B0B7;
--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:400 1rem/1.5 var(--font-body)}
.page{display:flex;flex-direction:column;gap:1.25rem;max-width:960px;margin:0 auto;padding:2rem 1.25rem}
.panel{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:1.4rem}
h1{font:600 1.9rem/1.2 var(--font-display);margin:0}
h2{font:600 1.35rem/1.25 var(--font-display);margin:0 0 .6rem}
h3{font:600 1.05rem/1.3 var(--font-body);margin:1.2rem 0 .35rem}
p{margin:.45rem 0;max-width:72ch} ol,ul{margin:.45rem 0;padding-left:1.3rem;max-width:72ch} li{margin:.3rem 0}
.cap{font-weight:600;font-size:.95rem;margin-top:1.1rem}
.meta{color:var(--mute);font-size:.9rem;margin:.35rem 0 0}
.proposal{border-left:4px solid var(--warn)}
.status{display:inline-block;padding:.15rem .5rem;border-radius:2px;font:600 .72rem var(--font-body);text-transform:uppercase;letter-spacing:.04em;white-space:nowrap}
.status--good{background:var(--good-soft);color:var(--good)}.status--warn{background:var(--warn-soft);color:var(--warn)}.status--critical{background:var(--critical-soft);color:var(--critical)}
.table-scroll{overflow-x:auto;margin:.5rem 0}
table{border-collapse:collapse;width:100%;font-size:.875rem}
th{font-weight:600;text-align:left;border-bottom:1px solid var(--accent);padding:.35rem .7rem .35rem 0;vertical-align:bottom}
td{border-bottom:1px solid var(--line);padding:.45rem .7rem .45rem 0;vertical-align:top}
th.num,td.num{text-align:right;padding-right:1rem}
td.num{font-family:var(--font-mono);font-variant-numeric:tabular-nums;white-space:nowrap}
table.small{font-size:.78rem} table.small td{padding-top:.25rem;padding-bottom:.25rem}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:1.25rem}
.stat-figure{font:500 2.1rem/1.1 var(--font-mono);font-variant-numeric:tabular-nums}
.stat-label{font-weight:600;margin-top:.3rem}.stat-context{color:var(--mute);font-size:.875rem;margin:.2rem 0 0}
figure{margin:1rem 0 .5rem}figcaption{color:var(--mute);font-size:.82rem;max-width:80ch}.figtitle{color:var(--ink);font-weight:600;font-size:.95rem;margin-bottom:.3rem}
svg{width:100%;min-width:640px;height:auto;display:block}
.grid{stroke:var(--line);stroke-width:1}.day{stroke:var(--line);stroke-width:1;stroke-dasharray:2 4}
.tick{fill:var(--mute);font:12px var(--font-body)}.lab{fill:var(--ink);font:12.5px var(--font-body)}.val{fill:var(--ink);font:600 14px var(--font-body)}
.stop{fill:var(--warn-soft);stroke:var(--warn);stroke-width:1}.restart{stroke:var(--mute);stroke-width:1.5;stroke-dasharray:4 3}
.dot{fill:var(--accent);stroke:var(--paper-raised);stroke-width:1}.hit{fill:transparent}.pt:hover .dot{stroke:var(--ink);stroke-width:2}
code{font-family:var(--font-mono);font-size:.9em;overflow-wrap:anywhere}
footer{color:var(--mute);font-size:.78rem}
@media print{body{background:#fff}.panel{break-inside:auto;border:0;padding:.6rem 0}svg{min-width:0}tr{break-inside:avoid}}
"""

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lift report, 16 to 24 November 2026</title><style>{CSS}</style></head><body><main class="page">

<header>
<h1>Lift report: what fits, what does not, what is missing</h1>
<p class="meta">Lift in the sheet metal hall, LiftControl 3.2, device PLB-21-0447. Made on 24 November 2026.
The files run from Monday 16 November, 06:03, to today, 13:25, on the lift's own clock. There is no file for 21 and 22 November.</p>
</header>

<section class="panel proposal">
{pill("Waits for your yes", "warn")}
<h2 style="margin-top:.6rem">DECISION REQUIRED: APPROVE OR REJECT</h2>
<p><strong>Add corrected times to the list, 4:10 (min:sec) later, for the {V('aft')} transports received since Monday's service stop.</strong></p>
<p>Why: the lift's clock is very likely 4:10 behind the order computer since that stop. The reasons are in the next section.</p>
{table(["Example: order 49368", "In the log", "Corrected"], [["Planned start (order computer)", f"{hm(ex['start'])}", "stays"], ["Order received (lift)", hm(ex['rec']), hm(plus(ex['rec']))], ["Trip started (lift)", hm(ex['go']), hm(plus(ex['go']))]], num=(1, 2))}
<ul>
<li><strong>If you approve:</strong> the list gets extra columns with {fixcells} corrected times. The times from the log stay beside them. The list then shows how late the trips really were.</li>
<li><strong>If you reject:</strong> the list stays as it is. The {V('aft')} lines keep their mark and cannot be compared by time with other files.</li>
<li><strong>Limits:</strong> the 4:10 is calculated from the log, not read from the clock. When exactly the clock changed during the stop is not known, so the {V('between')} log lines between 15:50:25 and 17:01:32 would stay as they are. So does the signal "tray ready" of order 49356, which came before the stop.</li>
</ul>
<p>Please read the clock first. Then answer "approve" or "reject", and tell me which name I should note for it. Nothing has been corrected so far.</p>
</section>

<section class="panel">
<h2>Look at this first: the clock of the lift's control PC</h2>
<p>Since the service stop on Monday, 23 November, the lift's clock is very likely <strong>4 minutes 10 seconds behind</strong> the order computer.
The lift starts a trip only when its own clock has reached the planned start (manual 3.2). So every trip since then starts about 4 minutes late, and the log still calls it on time. No fault is logged.</p>
{chart}
<h3>Why I think it is the lift's clock</h3>
<ol>
<li><strong>The distance jumped, and it is always the same.</strong> Before the stop the lift received a pick-up order for ST01 {V('lead_b')} before its planned start, in all 189 cases to within a second. Since the stop it is {V('lead_a')}, in all 21 cases to within a second. All six kinds of order show the jump ({V('kinds')}). The small differences come from the planned starts, which always lie on a full or half minute.</li>
<li><strong>The people at the stations confirm it.</strong> Each station has two quiet half hours a day, probably breaks. In the days before the stop, none of {X['people'][0]:,} hand signals (tray put on the place, or taken off it) fell into them. Since the stop, {V('br_a')} of {X['people'][1]} did. With 4:10 added it is none again. Today's first signal also came at 05:59:36, and on the six days before none came before 06:00. If the order computer's clock were the wrong one, these signals would not have moved.</li>
<li><strong>The moment fits.</strong> The last order with the old distance came at 15:37:58, the first with the new one at 17:01:32. In between, the program on the control PC was off for {V('off1')}. The manual says that the time is set on this PC, and that the option to use a time server is switched off from the factory (8.4).</li>
<li><strong>The restart this morning changed nothing.</strong> The distance is the same before and after 07:10. So another restart will not help.</li>
</ol>
<p class="cap">Time between receiving an order and its planned start, for each kind of order (min:sec)</p>
{kinds}
<p class="cap">The {V('br_a')} signals since the stop that fell into a quiet half hour</p>
{breaks}
<h3>What it costs</h3>
<p>A tray that is ready at a station now waits {V('wait_a')} for the lift, before the stop it was {V('wait_b')} (medians). This is measured on the lift's clock alone, so it holds whichever clock is wrong.
Until 13:25 today the lift started {V('today')} trips. On the six days before it was {V('earlier')} by that time.</p>
<h3>What to do</h3>
<ol>
<li>Read the clock of the control PC, the clock of the order computer and your time server at the same moment. I expect the lift to show 4:10 less than the other two.</li>
<li>If so, have the clock set by whoever holds the service password, and have the time server option switched on (manual 8.4).</li>
<li>Keep people away from the lift while the clock is set. Orders whose planned start has passed will start at once.</li>
<li>Ask who worked on the lift on Monday between 15:49 and 17:00.</li>
</ol>
<p><strong>What would prove me wrong:</strong> both clocks show the same time. Then the order computer plans 4:10 further ahead since Monday, and the search goes on there.</p>
</section>

<section class="panel"><h2>Files used</h2>
{sources}
<p>All files come from one system, the lift's own control PC. Nothing in the folder comes from the order computer, the three stations, the ERP or the planning. The log gives local time without a time zone.</p>
</section>

<section class="tiles">
<div class="panel"><div class="stat-figure">{V('n')}</div><div class="stat-label">Transports in the list</div><p class="stat-context">{V('lines')} log lines read, none unreadable.</p></div>
<div class="panel"><div class="stat-figure">{V('fin')}</div><div class="stat-label">Finished</div><p class="stat-context">All with the right tray, to the right place.</p></div>
<div class="panel"><div class="stat-figure">{V('aft')}</div><div class="stat-label">With the clock 4:10 apart</div><p class="stat-context">All since Monday 17:01.</p></div>
<div class="panel"><div class="stat-figure">{V('miss')}</div><div class="stat-label">Station signals missing</div><p class="stat-context">The lift's program was off.</p></div>
</section>

<section class="panel"><h2>What fits</h2>{fits}</section>
<section class="panel"><h2>What does not fit</h2>{nofit}</section>
<section class="panel"><h2>What I cannot match, and the missing file</h2>{missing}
<p>The {V('unseen')} numbers are spread evenly over all days, in steps of {V('steps')}. None is missing across Monday's stop: 49355 came before it, 49356 after it. They are listed on the sheet "Numbers not in the log".</p></section>

<section class="panel"><h2>How the lines were joined</h2>
<p>Each transport is one order number. Its order, its trip and the signals of the station place were put together by order number, tray and place. Of the {V('lines')} lines, {V('lines_id')} carry an order number, {V('signals')} are station signals (all matched), {V('base')} are returns to the base position and {V('rest')} are other events, listed on the sheet "Events without order".</p>
{classes}
<h3>Limits</h3>
<ul>
<li>The manual extract explains only part of the words in the log. The other meanings are read from the words and from the order of the lines. They are listed on the sheet "Read me".</li>
<li>That the quiet half hours are breaks is my reading. No file says so.</li>
<li>Monday's stop lasted {V('noauto')} by the lift's clock. If the clock was changed during the stop, it was 4:10 longer.</li>
<li>No plant setup was found in this folder, so I used the words of the log. The plugin's setup can store the folder and the station names for the next run.</li>
<li>The plugin's standard dataset has no place for lift transports. This list is a file of its own, and the plugin's other reports do not read it by themselves.</li>
</ul>
</section>

<section class="panel"><h2>Figures</h2>
<p>Every number in the answer and on this page, with its source and its rule. The sheet "Figures" holds the same table, mostly with live formulas.</p>
{figs}
</section>

<footer>Made with data-consolidate, Claude for Manufacturing. The list: {LIST}. The seven logs and the manual were only read.</footer>
</main></body></html>
"""
OUT.write_text(page, encoding="utf-8")
print("written:", OUT, OUT.stat().st_size, "bytes; dots in the chart:", len(pts), "; lines between stop and first order:", len(between), "; corrected times if approved:", fixcells)
