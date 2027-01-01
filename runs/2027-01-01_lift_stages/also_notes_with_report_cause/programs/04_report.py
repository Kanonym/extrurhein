#!/usr/bin/env python3
"""Build the report (one self-contained HTML page, house style of the plugin, no outside links).
Every figure comes from 02_timeline.json through {{key}}; a missing key stops the build.
Run:  python3 -I 04_report.py | tee 04_report.txt
"""
import datetime as dt
import html
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path("/srv/desk/m/Factory_files/results/Lift_PLB-21-0447_diagnosis_2026-11-24.html")
D = json.loads((HERE / "02_timeline.json").read_text(encoding="utf-8"))
F = D["figures"]
T = {k: dt.datetime.fromisoformat(D[k]) for k in
     ("now", "swap_start", "swap_end", "first", "backlog", "update", "update_restart", "last", "first_stands")}

V = {k: v["value"] for k, v in F.items()}
V.update({
    "swap_start": T["swap_start"].strftime("%H:%M"), "swap_end": T["swap_end"].strftime("%H:%M"),
    "first": T["first"].strftime("%H:%M"), "backlog": T["backlog"].strftime("%H:%M"),
    "update": T["update"].strftime("%H:%M"), "restart": T["update_restart"].strftime("%H:%M"),
    "last": T["last"].strftime("%H:%M"), "now": T["now"].strftime("%H:%M"),
    "first_stands": T["first_stands"].strftime("%H:%M"), "upd_to_first_stands": D["upd_to_first_stands"],
})

# ------------------------------------------------------------------ the picture: Monday evening, 15 to 23 h
X0, PXH, H0 = 30, 100, 15


def x(t):
    return X0 + (t.hour + t.minute / 60 - H0) * PXH


def svg():
    s = []
    a = s.append
    xs, xe, xf, xb, xu, xr = (x(T[k]) for k in ("swap_start", "swap_end", "first", "backlog", "update", "update_restart"))
    a('<svg viewBox="0 0 860 262" role="img" aria-label="Monday 23 November, 15 to 23 hours: PC swap, first report, FLS update">')
    a('<text x="30" y="16" class="lane">Reported in the hall</text>')
    a('<line x1="%d" y1="118" x2="%d" y2="118" class="axis"/>' % (X0, X0 + 8 * PXH))
    for h in range(15, 24):
        a('<line x1="{0}" y1="114" x2="{0}" y2="122" class="axis"/><text x="{0}" y="138" class="hour">{1}:00</text>'.format(X0 + (h - 15) * PXH, h))
    # reports, above the axis
    a('<line x1="{0:.1f}" y1="66" x2="{0:.1f}" y2="196" class="drop"/>'.format(xf))
    a('<text x="%.1f" y="40" class="t crit">%s</text><text x="%.1f" y="57" class="l">“sluggish”, press waits, lamp green</text>' % (xf, V["first"], xf))
    a('<circle cx="%.1f" cy="118" r="7" class="dot"/>' % xf)
    a('<line x1="{0:.1f}" y1="66" x2="{0:.1f}" y2="112" class="drop"/>'.format(xb))
    a('<text x="%.1f" y="40" class="t crit">%s</text><text x="%.1f" y="57" class="l">backlog at welding</text>' % (xb, V["backlog"], xb))
    a('<circle cx="%.1f" cy="118" r="7" class="dot"/>' % xb)
    # changes, below the axis
    a('<text x="30" y="172" class="lane">Changed</text>')
    a('<rect x="%.1f" y="182" width="%.1f" height="28" class="chg"/>' % (xs, xe - xs))
    a('<text x="%.1f" y="229" class="t acc">%s to %s</text><text x="%.1f" y="246" class="l">PC swap, clock set by hand</text>' % ((xs + xe) / 2, V["swap_start"], V["swap_end"], (xs + xe) / 2))
    a('<rect x="%.1f" y="182" width="%.1f" height="28" class="chg"/>' % (xu, xr - xu))
    a('<text x="%.1f" y="229" class="t acc">%s</text><text x="%.1f" y="246" class="l">FLS update</text>' % ((xu + xr) / 2, V["update"], (xu + xr) / 2))
    # the two distances
    for x1, x2, lab in ((xe, xf, V["first_after_swap"]), (xf, xu, V["upd_after_first"])):
        a('<line x1="%.1f" y1="196" x2="%.1f" y2="196" class="dim" marker-start="url(#m)" marker-end="url(#m)"/>' % (x1 + 5, x2 - 5))
        a('<text x="%.1f" y="189" class="t">%s</text>' % ((x1 + x2) / 2, lab))
    a('<defs><marker id="m" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L8 4 L0 8 z" class="arr"/></marker></defs>')
    a('</svg>')
    return "".join(s)


# ------------------------------------------------------------------ the table under the picture
def q(t):
    return '<q lang="de">%s</q>' % html.escape(t)


CH = {c["line"]: c for c in D["chat"]}
ROWS = [
    ("18.11. 10:14", "", "Red lamp, E-117: a tray lay crooked on the fork. Solved at 10:35.", "Maintenance list, row 4; chat"),
    ("19.11. 13:44", "", "Light barrier at the laser dirty and weak. Cleaned, signal good again.", "Maintenance list, row 5; chat"),
    ("23.11.", "", "New colleague starts at the laser, still being trained. No clock time given.", "Chat of 20.11."),
    ("23.11. {{swap_start}} to {{swap_end}}", "acc", "<strong>Ohlwein swaps the control PC</strong> and sets date and time by hand, to the hall clock.", "Service report"),
    ("23.11. {{first}}", "crit", "<strong>First report:</strong> " + q(CH[12]["text"]) + " (sluggish, the bending press waits all the time). Lamp green.", "Chat"),
    ("23.11. {{backlog}}", "crit", "Backlog at the welding place, the laser could not keep up either.", "Chat"),
    ("23.11. {{update}}", "acc", "<strong>FLS update</strong> 4.18.2, transport module: tray number shown with three digits. Restart {{restart}}.", "FLS change list, row 4"),
    ("24.11. 06:38", "crit", q(CH[16]["text"]) + " (stands, tray at the laser, lamp green, drives after a few minutes).", "Chat"),
    ("24.11. 07:19", "", "Lift switched off and on. At 07:52: " + q(CH[19]["text"]) + " (no help, it stands again).", "Chat; maintenance list, row 7"),
    ("24.11. 08:41", "", "Maintenance finds nothing, light barrier cleaned again.", "Chat; maintenance list, row 8"),
    ("24.11. {{last}}", "crit", q(CH[22]["text"].split(".")[0]) + " (stands again, everybody waits). Last entry in the files.", "Chat"),
]


def timeline_rows():
    return "\n".join('<tr><td class="num %s">%s</td><td>%s</td><td class="src">%s</td></tr>' % (cls, t, what, src)
                     for t, cls, what, src in ROWS)


def figure_rows():
    return "\n".join('<tr><td>%s</td><td class="num">%s</td><td>%s</td><td class="src">%s</td></tr>'
                     % tuple(html.escape(v[k]) for k in ("label", "value", "from", "query")) for k, v in F.items() if v["label"] and k not in ("backlog_before_upd", "timeserver"))


CSS = """
:root{--ink:#1A1D21;--paper:#F2F3F5;--paper-raised:#FFFFFF;--line:#D6D9DD;--accent:#1F5C8B;--accent-soft:#E4EDF4;
--good:#2E7248;--good-soft:#E3EFE7;--warn:#8A4F10;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7;--quiet:#565D65;
--font-display:'IBM Plex Sans Condensed','Arial Narrow',sans-serif;--font-body:'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;
--font-mono:'IBM Plex Mono','SF Mono',Consolas,'Liberation Mono',monospace;
--text-xs:.75rem;--text-sm:.875rem;--text-base:1rem;--text-lg:1.125rem;--text-xl:1.375rem;--text-3xl:2.25rem}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;
--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;--quiet:#A4ABB3}}
:root[data-theme="dark"]{--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;
--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;--quiet:#A4ABB3}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:400 .9375rem/1.5 var(--font-body)}
.page{display:flex;flex-direction:column;gap:1.25rem;max-width:900px;margin:0 auto;padding:2rem 1.5rem}
.panel{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:1.25rem 1.5rem;min-width:0}
h1,h2{font-family:var(--font-display);font-weight:600;line-height:1.2;margin:0;text-wrap:balance}
h1{font-size:var(--text-3xl)} h2{font-size:var(--text-xl);margin-bottom:.75rem}
h3{font-size:var(--text-lg);font-weight:600;line-height:1.3;margin:0}
h4{font-size:var(--text-sm);font-weight:600;margin:0;color:var(--quiet)}
p{margin:0 0 .75rem;max-width:72ch} p:last-child,ul:last-child,ol:last-child{margin-bottom:0}
ul,ol{margin:0 0 .75rem;padding-left:1.25rem;max-width:72ch} li{margin-bottom:.3rem}
.meta{color:var(--quiet);font-size:var(--text-sm);margin:.35rem 0 0}
.page-header{display:flex;justify-content:space-between;align-items:flex-start;gap:1rem;flex-wrap:wrap}
.status{display:inline-block;padding:.15rem .55rem;border-radius:2px;font:600 var(--text-xs)/1.4 var(--font-body);text-transform:uppercase;letter-spacing:.04em;white-space:nowrap}
.status--good{background:var(--good-soft);color:var(--good)} .status--warn{background:var(--warn-soft);color:var(--warn)}
.status--critical{background:var(--critical-soft);color:var(--critical)} .status--change{background:var(--accent-soft);color:var(--accent)}
.status--plain{background:var(--paper);color:var(--quiet)}
.safety{border-color:var(--critical)} .safety h2{color:var(--critical)}
.three{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:1.5rem}
.three h4{margin-bottom:.35rem} .three p{margin-bottom:.5rem}
.table-scroll{overflow-x:auto} table{border-collapse:collapse;width:100%;font-size:var(--text-sm)}
th{text-align:left;font-weight:600;color:var(--quiet);padding:.4rem .75rem .4rem 0;border-bottom:1px solid var(--line);vertical-align:bottom}
td{padding:.38rem .75rem .38rem 0;border-bottom:1px solid var(--line);vertical-align:top} tr:last-child td{border-bottom:0}
.num{font-family:var(--font-mono);font-variant-numeric:tabular-nums} td.num{white-space:nowrap} td.acc{color:var(--accent);font-weight:600} td.crit{color:var(--critical);font-weight:600} .src{color:var(--quiet)}
.figs td.num{white-space:normal;min-width:10rem} .figs td:first-child{min-width:14rem} .figs .src{overflow-wrap:anywhere;min-width:10rem}
q{quotes:"\\201E" "\\201C";font-style:italic}
.cand{border-top:1px solid var(--line);padding-top:.9rem;margin-top:.9rem} .cand header{display:flex;gap:.75rem;align-items:baseline;flex-wrap:wrap;margin-bottom:.6rem}
.cand .grid{display:grid;grid-template-columns:8rem minmax(0,1fr);gap:.4rem 1.25rem;font-size:var(--text-sm)} .cand ul,.cand p{margin-bottom:0} .cand li{margin-bottom:.15rem}
.after{margin-top:.8rem} .cand.first{border-top:0;margin-top:0;padding-top:0} .src-tag{font:600 var(--text-xs)/1.4 var(--font-body);color:var(--good)} .src-tag.mine{color:var(--warn)}
.chain{list-style:none;padding:0;max-width:none} .chain li{display:grid;grid-template-columns:7rem minmax(0,1fr);gap:.75rem;padding:.35rem 0;font-size:var(--text-sm);align-items:baseline;border-bottom:1px solid var(--line);margin:0} .chain li:last-child{border-bottom:0}
.letter{background:var(--paper);border:1px solid var(--line);border-radius:4px;padding:1rem 1.25rem;white-space:pre-wrap;font:400 var(--text-sm)/1.55 var(--font-body);margin:0 0 .75rem;overflow-wrap:anywhere}
figure{margin:0 0 1.25rem} figure svg{display:block;width:100%;min-width:760px;height:auto} figcaption{font-size:var(--text-sm);color:var(--quiet);margin-top:.5rem}
svg text{fill:var(--ink);font-family:var(--font-body)} svg .lane{font-size:13px;font-weight:600;fill:var(--quiet)}
svg .hour{font-size:12px;fill:var(--quiet);text-anchor:middle;font-family:var(--font-mono)} svg .t{font-size:14px;font-weight:600;text-anchor:middle;font-family:var(--font-mono)}
svg .l{font-size:13px;text-anchor:middle} svg .crit{fill:var(--critical)} svg .acc{fill:var(--accent)}
svg .axis{stroke:var(--quiet);stroke-width:1} svg .drop{stroke:var(--critical);stroke-width:1;stroke-dasharray:3 3} svg .dot{fill:var(--critical)}
svg .chg{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.5} svg .dim{stroke:var(--ink);stroke-width:1.2} svg .arr{fill:var(--ink)}
.page-footer{font-size:var(--text-xs);color:var(--quiet)}
@media (max-width:640px){.page{padding:1rem .75rem}.panel{padding:1rem}.cand .grid,.chain li{grid-template-columns:minmax(0,1fr);gap:.2rem}h1{font-size:1.75rem}.wide{min-width:620px}}
@media print{@page{size:A4;margin:12mm}body{background:#fff;font-size:9pt;line-height:1.4}.page{max-width:none;padding:0;gap:.45rem}.panel{padding:.55rem .8rem;break-inside:auto}.cand,tr,figure,.chain li{break-inside:avoid}h2,h3,thead{break-after:avoid}h1{font-size:17pt}h2{font-size:12pt;margin-bottom:.3rem}h3{font-size:10.5pt}table,.cand .grid,.chain li,.letter{font-size:8pt;line-height:1.35}td{padding:.16rem .6rem .16rem 0}th{padding:.16rem .6rem .16rem 0}.cand{padding-top:.5rem;margin-top:.5rem}.cand header{margin-bottom:.25rem}.wide{min-width:0}figure{margin-bottom:.5rem}figure svg{min-width:0;max-width:150mm}p,ul{max-width:none;margin-bottom:.35rem}li{margin-bottom:.1rem}.letter{padding:.5rem .8rem;break-inside:avoid}.figs td:first-child{min-width:48mm}.figs td.num{min-width:0}.three{grid-template-columns:repeat(3,1fr);gap:1rem}.status{padding:.05rem .35rem;font-size:7pt}.figs td,.figs th{font-size:7pt}}
"""

LETTER = """Betreff: Pufferlager Blech PLB-21-0447: Lift bleibt seit dem PC-Tausch immer wieder stehen, bitte heute Rückruf

Guten Tag,

seit dem Tausch des Steuerungs-PC am 23.11. ({{swap_start}} bis {{swap_end}} Uhr) bleibt der Lift immer wieder einige Minuten stehen, obwohl die nächste Kassette bereitliegt. Die Lampe ist grün, es gibt keine Störung, danach fährt er von selbst weiter. Aus- und Einschalten hat nichts geändert.

Unsere Vermutung ist die Uhr des neuen PC. Laut unserer Rechnerliste bekam der alte PC seine Zeit von srv-fls. Laut Servicebericht wurde der neue von Hand nach der Hallenuhr gestellt.
Abgelesen im selben Moment: Lift __:__:__   srv-fls __:__:__   Hallenuhr __:__:__

Bitte heute:
1. Ist srv-fls am neuen PC als Zeitquelle eingetragen? Falls nicht, bitte wieder eintragen und nicht nur die Uhr stellen.
2. Wartet LiftControl mit einem Auftrag, bis die eigene Uhr die Auftragszeit erreicht hat?
3. Welche Version lief auf dem alten PC? Welche Einstellungen aus der Sicherung vom 23.11. wurden nicht zurückgeladen?
4. Bitte schicken Sie uns das Protokoll des Lifts ab 23.11., {{swap_end}} Uhr.
5. Bitte machen Sie danach einen Probelauf im Automatikbetrieb mit echten Aufträgen aus dem FLS. Der Probelauf am 23.11. war im Handbetrieb.

Bitte stellen Sie die Uhr erst um, wenn wir den Bereich geräumt haben. Wartende Aufträge können sonst sofort anlaufen.

Mit freundlichen Grüßen"""

BODY = """
<header class="page-header"><div>
<h1>Why the lift stands still</h1>
<p class="meta">ExtruRhein GmbH, sheet metal hall · Lift PLB-21-0447 (Pufferlager Blech, built 2021)</p>
<p class="meta">Generated 24 Nov 2026, {{now}} · data as of 24 Nov 2026, {{last}}</p>
</div><span class="status status--warn">Draft, cause not confirmed yet</span></header>

<section class="panel safety short">
<h2>Safety first</h2>
<p><strong>Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.</strong></p>
<ul>
<li>Standing with a green lamp does not mean off. The lift starts again by itself, without warning. Nobody reaches in or cleans a light barrier while it waits.</li>
<li>When the clock is corrected, waiting orders can start at once. Clear the area first.</li>
<li>Safety flag: yes. The fault was answered by switching the lift off and on, and it was back {{power_to_next}} later. The files do not show where the fork stands during a stop, or if a tray is on it.</li>
</ul></section>

<section class="panel short">
<h2>In short</h2>
<div class="three">
<div><h4>Most likely cause</h4><p>The clock of the lift's new control PC. Since the swap on 23.11. it probably no longer follows the order server srv-fls and runs some minutes behind it.</p></div>
<div><h4>How sure</h4><p><span class="status status--good">High</span> The PC swap started it. It was the last work on the lift before the first report.</p><p><span class="status status--warn">Medium</span> The clock is the reason. Everything fits, but nobody has read the lift's clock yet.</p></div>
<div><h4>What settles it</h4><p>Compare three clocks at the same moment: the lift's screen, srv-fls and the hall clock. About 5 minutes, no tools.</p></div>
</div></section>

<section class="panel freshness short">
<h2>What I read, and how fresh it is</h2>
<div class="table-scroll"><table class="wide"><thead><tr><th>Source</th><th>Last entry</th><th>Covers</th><th>Status</th></tr></thead><tbody>
<tr><td>Lift's own log, sensor data, photos, manual</td><td class="num">none</td><td>nothing</td><td><span class="status status--critical">Not in the folder</span></td></tr>
<tr><td>Computer list, sheet metal hall</td><td class="num">02.11.</td><td>The time before the swap</td><td><span class="status status--critical">Shows the old PC</span></td></tr>
<tr><td>Shift chat (Teams export)</td><td class="num">24.11. {{last}}</td><td>16.11. to 24.11.</td><td><span class="status status--warn">{{gap_now}} old</span></td></tr>
<tr><td>Maintenance list of the lift</td><td class="num">24.11.</td><td>14.07. to 24.11.</td><td><span class="status status--warn">No clock times</span></td></tr>
<tr><td>FLS change list</td><td class="num">23.11. {{restart}}</td><td>06.10. to 23.11.</td><td><span class="status status--good">Covers the event</span></td></tr>
<tr><td>Ohlwein service report</td><td class="num">23.11. {{swap_end}}</td><td>The PC swap</td><td><span class="status status--good">Covers the event</span></td></tr>
</tbody></table></div>
<p class="after">There is no sensor data and no log of the lift. This diagnosis rests on the chat, the notes, the service report and two IT lists. Their times fit together: chat and service report show the same swap 5 min apart at the start and 2 min apart at the end. LIFT, Lift Pufferlager and Pufferlager Blech PLB-21-0447 are three names in the files. I treat them as one machine.</p>
</section>

<section class="panel">
<h2>What we do today</h2>
<div class="table-scroll"><table class="wide"><thead><tr><th>#</th><th>Step</th><th>Who</th><th>What the result means</th></tr></thead><tbody>
<tr><td class="num">1</td><td><strong>Now: compare the three clocks</strong> at the same moment, over the phone. Read the lift's screen from outside the lift area. Write down all three times with seconds. No time on the lift's screen? Then the hall clock is the next best, because the lift was set by it.</td><td>You and one person in the hall</td><td><strong>Lift behind by minutes:</strong> go on with step 3.<br><strong>Equal within seconds:</strong> it is not the clock. Ask Ohlwein about the other settings of the new PC.<br><strong>Lift ahead:</strong> the clock is wrong, but my explanation does not fit. Step 2 decides.</td></tr>
<tr><td class="num">2</td><td><strong>At the next stops:</strong> note the place, when the tray was ready, the order time in FLS and when the lift starts.</td><td>Shift leader, you in FLS</td><td>It fits the clock if no wait is longer than the gap between the clocks.</td></tr>
<tr><td class="num">3</td><td><strong>Call Ohlwein again.</strong> Ask for srv-fls as the time source, not only for a correct clock. Message below.</td><td>You or Maintenance</td><td>Only Ohlwein has access to this PC. Your network is open for FLS only, so plan for a visit or a guided call.</td></tr>
<tr><td class="num">4</td><td><strong>Prepare the network:</strong> srv-fls must answer time requests from the new PC (NTP, UDP port 123). Did any come since 23.11. {{swap_end}}?</td><td>You</td><td>None since then: a strong second sign that the time source is missing.</td></tr>
<tr><td class="num">5</td><td><strong>Before the clock is changed:</strong> clear the area, finish or stop the open orders.</td><td>Maintenance with Ohlwein</td><td>Waiting orders can start at once.</td></tr>
<tr><td class="num">6</td><td><strong>Test in automatic mode</strong> with real FLS orders: laser, bending press, welding place, shelf. Then watch one full shift.</td><td>Ohlwein, Maintenance, you</td><td>No stop with a green lamp: confirmed. Still stops: look at the other settings of the new PC.</td></tr>
</tbody></table></div>
<p class="after"><strong>If Ohlwein cannot help today:</strong> the lift still moves the trays, only late. Manual mode worked on 23.11. Maintenance decides if trained people may use it, and how FLS learns about those trips.</p>
<p><strong>Please not today:</strong></p>
<ul>
<li>No rollback of the FLS update. It came after the first report.</li>
<li>No change of the time on srv-fls. The PCs at the laser, the bending press and the welding place follow the same time server.</li>
<li>No login to the lift PC without Ohlwein.</li>
<li>No more switching off and on, no more cleaning. Both were tried. One change at a time, or nobody will know what helped.</li>
</ul>
</section>

<section class="panel">
<h2>What the files do not show, and who has it</h2>
<div class="table-scroll"><table class="wide"><thead><tr><th>Missing</th><th>Why it matters</th><th>Who has it</th></tr></thead><tbody>
<tr><td>What the lift's clock shows</td><td>Decides if it is the clock</td><td>The lift's screen, or Ohlwein</td></tr>
<tr><td>The lift's own log since 23.11. {{swap_end}}</td><td>Shows what the lift waits for</td><td>Only Ohlwein (computer list: <q lang="de">nur Hersteller</q>)</td></tr>
<tr><td>How LiftControl uses the time of an order, the old version, the backup from before the swap</td><td>Shows what is different now</td><td>Ohlwein</td></tr>
<tr><td>Transport orders with their times, from Monday morning on</td><td>Shows when the waits began and how long they are</td><td>You (IT/OT), on srv-fls</td></tr>
<tr><td>If the hall clock is right</td><td>The lift was set by it</td><td>Anyone in the hall with a phone</td></tr>
<tr><td>How long each stop lasts, where and how often</td><td>Must fit the gap between the clocks</td><td>Shift leaders. Written down is only “a few minutes”</td></tr>
<tr><td>Which shift the new colleague works</td><td>Could explain late signals at the laser</td><td>Shift leader, early shift</td></tr>
<tr><td>Anything after {{last}} today, and if Ohlwein has called back</td><td>The files end there</td><td>You and the shift leaders</td></tr>
</tbody></table></div></section>

<section class="panel">
<h2>The lift was slow before the update came</h2>
<figure><div class="table-scroll">{{svg}}</div>
<figcaption>Monday, 23 November, 15:00 to 23:00. Even if one file were a full hour off, the first report would still come before the update.</figcaption></figure>
<div class="table-scroll"><table class="wide"><thead><tr><th>Time</th><th>What is written</th><th>Where</th></tr></thead><tbody>
{{timeline_rows}}
</tbody></table></div></section>

<section class="panel">
<h2>How a wrong clock gives exactly this picture</h2>
<ul class="chain">
<li><span class="src-tag">In the files</span><span>The old lift PC took its time from srv-fls (computer list, row 6).</span></li>
<li><span class="src-tag">In the files</span><span>The new PC was set by hand, to the hall clock (service report, step 3). Shelf places, travel paths and logs were loaded back (step 2). A time source is not mentioned.</span></li>
<li><span class="src-tag">In the files</span><span>The network lets the lift reach FLS and nothing else (service report, remark). So it cannot get the time from the internet.</span></li>
<li><span class="src-tag mine">My conclusion</span><span>The lift's clock is now some minutes behind srv-fls, and nothing corrects it.</span></li>
<li><span class="src-tag mine">My conclusion</span><span>LiftControl holds an order back until its own clock has reached the time that FLS wrote on it. No file says so. Ohlwein can confirm it.</span></li>
<li><span class="src-tag">In the files</span><span>Green lamp, no alarm, tray there, and after a few minutes the lift drives by itself (chat, 24.11. 06:38).</span></li>
</ul>
<p><strong>Example, not a measurement:</strong> the lift is 5 minutes behind. FLS writes an order at 10:00. The lift's clock shows 09:55. It waits until its clock shows 10:00. In the hall it is then 10:05.</p>
<ul>
<li><strong>Why not every time:</strong> an order that already stood in a queue for some minutes is old enough, and the lift takes it at once. So no stop should be longer than the gap between the clocks.</li>
<li><strong>Why switching off and on did not help:</strong> a PC keeps its clock.</li>
<li><strong>Why Ohlwein's test was fine:</strong> the five trips were in manual mode (step 6), without orders from FLS. And “connection to FLS: stands” (step 4) says nothing about the time.</li>
</ul></section>

<section class="panel">
<h2>Possible causes, ranked</h2>

<article class="cand first"><header><h3>1. The clock of the new lift PC</h3><span class="status status--warn">Medium</span></header><div class="grid">
<h4>Evidence</h4><ul>
<li>For: the time came from srv-fls before, and was set by hand on 23.11. (computer list, row 6; service report, step 3).</li>
<li>For: the first report came {{first_after_swap}} after the swap. The same search before it finds {{stops_before}} messages in the chat and {{sym_before}} entries in the maintenance list.</li>
<li>For: switching off and on changed nothing (maintenance list, row 7).</li>
<li>Open: nobody wrote down what the lift's clock shows. If it is right within seconds, this cause is out.</li></ul>
<h4>First check</h4><p>Compare the three clocks. I expect the lift to be behind, by about as many minutes as the longest stops last.</p>
<h4>Expected fix and repair path</h4><p>Ohlwein enters srv-fls as the time source again, IT lets the time through the network, then a test in automatic mode. Setting the clock by hand is only a patch: it drifts away again.</p>
</div></article>

<article class="cand"><header><h3>2. Something else from the PC swap: a setting, the program version or the connection</h3><span class="status status--plain">Low</span></header><div class="grid">
<h4>Evidence</h4><ul>
<li>For: same start as cause 1. “Settings and logs” were saved (step 1), but only shelf places, travel paths and logs are named as loaded back (step 2). LiftControl 3.2 was installed, and no file says which version ran before.</li>
<li>Open: nothing points to one certain setting.</li></ul>
<h4>First check</h4><p>At the next stop, look in FLS: when was the order sent, and when did the lift confirm it?</p>
<h4>Expected fix and repair path</h4><p>Ohlwein compares the backup of 23.11. with the new PC and loads what is missing.</p>
</div></article>

<article class="cand"><header><h3>3. The “tray is ready” signal comes late at the laser</h3><span class="status status--plain">Low</span></header><div class="grid">
<h4>Evidence</h4><ul>
<li>For: a new colleague at the laser since Monday (chat of 20.11.). The light barrier there was weak on 19.11. (maintenance list, row 5).</li>
<li>Against: the {{n_after}} messages about the lift come from both shifts (late {{n_late}}, early {{n_early}}). One person does not normally work both.</li>
<li>Against: Ohlwein checked the barriers on 23.11., Maintenance on 24.11. (row 8). One was cleaned at 08:41, and {{clean_to_next}} later the lift stood again.</li></ul>
<h4>First check</h4><p>At the next stop: is there an order for this tray in FLS at all? If not, the signal is missing and the lift is not the problem.</p>
<h4>Expected fix and repair path</h4><p>Go through the “tray ready” step with the laser team. If the barrier is weak again, Maintenance looks for the reason.</p>
</div></article>

<article class="cand"><header><h3>4. The FLS update 4.18.2</h3><span class="status status--plain">Low, came too late</span></header><div class="grid">
<h4>Evidence</h4><ul>
<li>For: it touches the transport module, and the early shift suspects it (chat, 24.11. 08:43).</li>
<li>Against: it came {{upd_after_first}} after the first report. By its description it only changes how the tray number is shown.</li>
<li>Weak spot: on Monday evening the chat says “sluggish”, not “stands”. That word comes first on Tuesday at {{first_stands}}. If Monday evening was only backlog from the {{swap_len}} of the swap, the update is back on the list.</li></ul>
<h4>First check</h4><p>Look at the FLS orders of Monday, {{swap_end}} to {{update}}. If the same waits are already there, the update is out for good.</p>
<h4>Expected fix and repair path</h4><p>None today. Roll back only if the waits start after {{restart}}.</p>
</div></article>

<article class="cand"><header><h3>5. Mechanics or sensors of the lift</h3><span class="status status--plain">Low</span></header><div class="grid">
<h4>Evidence</h4><ul>
<li>For: E-117 on 18.11. (row 4), chain tightened on 14.07. (row 2).</li>
<li>Against: E-117 came with a red lamp and a code. Now the lamp is green and there is no code. Motor, chain, end switches and barriers were in order on 24.11. (row 8).</li></ul>
<h4>First check</h4><p>None today. If a red lamp or a code comes up, that is a different fault.</p>
<h4>Expected fix and repair path</h4><p>None planned.</p>
</div></article>

<div class="cand"><h3>One look in FLS at the next stop tells them apart</h3>
<div class="table-scroll" style="margin-top:.4rem"><table class="wide"><thead><tr><th>What FLS shows for the waiting tray</th><th>It points to</th></tr></thead><tbody>
<tr><td>No order at all</td><td>Cause 3, the “ready” signal</td></tr>
<tr><td>Order sent, but the lift confirms it only minutes later</td><td>Cause 2, the connection</td></tr>
<tr><td>Order confirmed at once, lift starts later, and the clocks differ by at least that time</td><td><strong>Cause 1, the clock</strong></td></tr>
<tr><td>Order confirmed at once, lift starts later, and the clocks are equal</td><td>Cause 2, a setting</td></tr>
</tbody></table></div>
<p class="after">I do not know which of these times FLS keeps. You can see that on srv-fls.</p></div>
</section>

<section class="panel short">
<h2>Message to Ohlwein, ready to paste</h2>
<p>A draft in German. You fill in the three times and send it.</p>
<div class="letter" lang="de">{{letter}}</div>
<p>In English: Is srv-fls entered as the time source? Does LiftControl hold an order until its own clock reaches the order time? Which version ran before, and which settings were not loaded back? Please send the log since the swap, and test in automatic mode with real orders. Please change the clock only after we have cleared the area.</p>
</section>

<section class="panel short">
<h2>So that it does not come back <span class="status status--warn">Draft for the maintenance planner</span></h2>
<p>The service report names no step for the time source, and the test in manual mode could not show this fault. First question: what does the lift's maintenance plan say today about its control PC? That plan is not in the folder. My proposal:</p>
<ul>
<li>After every work on the lift PC, on srv-fls or on the network: compare the two clocks and write the difference down. Ohlwein names the allowed difference.</li>
<li>Accept such work only after a test in automatic mode, with real FLS orders to all four places. IT takes part.</li>
<li>Compare the two clocks once a month. The interval is my suggestion, there is no data behind it.</li>
<li>Computer list: row LIFT still describes the old PC. Enter the new one and its time source once it is confirmed.</li>
</ul></section>

<section class="panel">
<h2>Searches and figures</h2>
<p>The maintenance list has no order numbers, so I cite row and date. All {{n_wart}} entries are about this lift, so there is no sister machine to compare with. {{rem_rows}} carry a remark, none is a stock phrase, and {{sym_rows}} describe this fault. The durations and counts in this report come from this table. The programs and their output are in <span class="num">/srv/desk/m/scratch/</span>.</p>
<div class="table-scroll"><table class="wide figs"><thead><tr><th>Figure</th><th>Value</th><th>From</th><th>Search or times used</th></tr></thead><tbody>
{{figure_rows}}
</tbody></table></div>
<p class="after"><strong>Record for the next production report:</strong> saved as <span class="num">downtime-record_2026-11-23_PLB-21-0447.yaml</span>. It starts with the first report (23.11.2026 {{first}}), has no end and no minutes because nobody timed a stop, and is marked advisory, pending, confidence medium, safety flag true.</p>
</section>

<footer class="page-footer">Generated by <strong>breakdown-diagnosis</strong>, Manufacturing. Advice for the people who do the work. Nothing was changed or sent in any system.</footer>
"""


def fill(s, extra):
    def rep(m):
        k = m.group(1)
        if k in extra:
            return extra[k]
        if k in V:
            return html.escape(str(V[k]))
        raise KeyError("no value for {{%s}}" % k)
    return re.sub(r"\{\{(\w+)\}\}", rep, s)


extra = {"svg": svg(), "figure_rows": figure_rows()}
extra["timeline_rows"] = fill(timeline_rows(), {})
extra["letter"] = fill(html.escape(LETTER), {})
body = fill(BODY, extra)
page = ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>Lift PLB-21-0447: why it stands still</title>\n<style>%s</style>\n</head>\n<body>\n<main class="page">%s</main>\n</body>\n</html>\n' % (CSS, body))
OUT.write_text(page, encoding="utf-8")
text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<style>.*?</style>|<[^>]+>", " ", page, flags=re.S)))
print("written:", OUT, "|", len(page.encode()), "bytes |", len(text.split()), "words")
print("outside links:", re.findall(r'(?:href|src)="(http[^"]+)"', page) or "none")
print("unfilled places:", re.findall(r"\{\{\w+\}\}", page) or "none")
