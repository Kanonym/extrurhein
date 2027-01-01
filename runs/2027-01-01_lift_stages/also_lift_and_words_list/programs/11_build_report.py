"""Writes results/Lift_report_24_Nov_2026.html: the details behind the list.

Every number comes from lift_model.figures() or is counted here from the same records.
The page loads nothing from the internet.
"""
import collections
import datetime as dt
import html
import os

from lift_common import hms
from lift_findings import decisions, findings
from lift_model import NEW_PC_ON, SHIFT, build, figures
from lift_texts import NOLOG, ONLY, gap, others

OUT = "/srv/desk/j/Factory_files/results/Lift_report_24_Nov_2026.html"
XLSX = "Lift_transports_16-24_Nov_2026.xlsx"
M = build()
F = figures(M)
T = M["T"]
OTH = others(M, F)
X = findings(M, F)
DEC = decisions(F)
n = lambda x: format(x, ",")
e = lambda s: html.escape(str(s), quote=False)
h = lambda t: t.strftime("%H:%M:%S")


def table(heads, rows, num=(), cls=""):
    out = ['<div class="scroll"><table class="%s"><thead><tr>' % cls]
    out += ['<th%s>%s</th>' % (' class="num"' if k in num else "", x) for k, x in enumerate(heads)]
    out.append("</tr></thead><tbody>")
    for r in rows:
        out.append("<tr>" + "".join('<td%s>%s</td>' % (' class="num"' if k in num else "", x) for k, x in enumerate(r)) + "</tr>")
    return "".join(out) + "</tbody></table></div>"


pill = lambda text, kind: '<span class="status status--%s">%s</span>' % (kind, text)

# ------------------------------------------------------------------ the picture: one dot for each order
pts = [t for t in T.values() if t["from"] in ("ST02", "ST03") and t["arrived"].date() == t["planned"].date()]
days = sorted({t["arrived"].date() for t in T.values()})
W, H, LEFT, TOPY, BOT = 860, 300, 46, 30, 34
pw = (W - LEFT - 10) / len(days)
ymax = 6.0
x = lambda t: LEFT + (days.index(t.date()) + ((t.hour + t.minute / 60 + t.second / 3600) - 6) / 16) * pw
y = lambda s: TOPY + (1 - s / 60 / ymax) * (H - TOPY - BOT)
svg = ['<svg viewBox="0 0 %d %d" role="img" aria-label="Each order for a pick-up at ST02 or ST03: minutes between its arrival and its planned start. About 1 minute until the PC swap on 23 November, about 5 minutes since then.">' % (W, H)]
for m in range(0, 7):
    yy = y(m * 60)
    svg.append('<line class="grid" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/><text class="ax" x="%d" y="%.1f" text-anchor="end">%d</text>' % (LEFT, W - 10, yy, yy, LEFT - 8, yy + 4, m))
svg.append('<text class="ax" x="%d" y="%d">minutes before the planned start</text>' % (4, 14))
for k, d in enumerate(days):
    xx = LEFT + k * pw
    if k:
        svg.append('<line class="grid" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/>' % (xx, xx, TOPY, H - BOT))
    svg.append('<text class="ax" x="%.1f" y="%d" text-anchor="middle">%s</text>' % (xx + pw / 2, H - 12, d.strftime("%a %d Nov").replace(" 0", " ")))
sw = x(dt.datetime(2026, 11, 23, 16, 48, 10))
svg.append('<line class="swap" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/>' % (sw, sw, TOPY, H - BOT))
svg.append('<text class="lab" x="%.1f" y="%.1f" text-anchor="end">PC swapped, 23 Nov</text>' % (sw - 8, y(4.3 * 60)))
for t in pts:
    s = (t["planned"] - t["arrived"]).total_seconds()
    svg.append('<circle class="dot" cx="%.1f" cy="%.1f" r="3"><title>order %d, %s: %s before its planned start</title></circle>' % (
        x(t["arrived"]), y(s), t["id"], t["arrived"].strftime("%d.%m. %H:%M:%S"), hms(s)))
svg.append('<text class="lab" x="%.1f" y="%.1f">about 1 minute</text>' % (LEFT + 10, y(1.75 * 60)))
svg.append('<text class="lab" x="%.1f" y="%.1f" text-anchor="end">about 5 minutes</text>' % (W - 14, y(5.65 * 60)))
svg.append("</svg>")

# ------------------------------------------------------------------ tables
a, b, c, d = F["lead ST01 old"], F["lead ST01 new"], F["lead ST02+ST03 old"], F["lead ST02+ST03 new"]
step = [
    ["An order for a pick-up at ST01 arrives before its planned start by", "%s to %s<br><small>%d orders</small>" % (hms(a["min"]), hms(a["max"]), a["n"]),
     "%s to %s<br><small>%d orders</small>" % (hms(b["min"]), hms(b["max"]), b["n"]), "+%s" % hms(b["median"] - a["median"])],
    ["An order for a pick-up at ST02 or ST03 arrives before its planned start by", "%s to %s<br><small>%d orders</small>" % (hms(c["min"]), hms(c["max"]), c["n"]),
     "%s to %s<br><small>%d orders</small>" % (hms(d["min"]), hms(d["max"]), d["n"]), "+%s" % hms(d["median"] - c["median"])],
]
for s in ("ST01", "ST02", "ST03"):
    o, w = F["tray wait %s old" % s], F["tray wait %s new" % s]
    step.append(["A tray waits at %s until the lift picks it up (median)" % s, hms(o["median"]), hms(w["median"]), "+%s" % hms(w["median"] - o["median"])])
step.append(["Time of one trip (median)", "%g s" % F["trip time old"], "%g s" % F["trip time new"], "the same"])

ch = M["chat"]
auto24 = [r for r in M["rows"] if r["event"] == "BETRIEBSART" and r["t"].date() == dt.date(2026, 11, 24)][0]["t"]
auto18 = [r for r in M["rows"] if r["event"] == "BETRIEBSART" and r["info"] == "Automatik"][0]["t"]
fault = [r for r in M["rows"] if r["event"] == "STOERUNG"][0]["t"]
t84, t60 = T[49484], T[49560]
chat_rows = [
    ["18 Nov: red lamp", h(fault), ch[3]["t"].strftime("%H:%M"), gap(ch[3]["t"], fault), "–"],
    ["18 Nov: works again", h(auto18), ch[4]["t"].strftime("%H:%M"), gap(ch[4]["t"], auto18), "–"],
    ["24 Nov: tray at the laser, then the lift does move (order 49484)", h(t84["started"]), ch[14]["t"].strftime("%H:%M"), gap(ch[14]["t"], t84["started"]), gap(ch[14]["t"], t84["started"], 250)],
    ["24 Nov: switched off and on", h(auto24), ch[16]["t"].strftime("%H:%M"), gap(ch[16]["t"], auto24), gap(ch[16]["t"], auto24, 250)],
    ["24 Nov: lift stands still again (order 49560, tray waits from %s to %s)" % (h(t60["put"]), h(t60["started"])), h(t60["started"]), ch[20]["t"].strftime("%H:%M"),
     "after the tray's waiting was over", "in the middle of its waiting (%s to %s)" % (h(t60["put"] + SHIFT), h(t60["started"] + SHIFT))],
]

other = [
    ["Dirty light barrier", "No trip on any day had to wait for a light barrier signal. Cleaning it again will not help."],
    ["Motor, chain, guides", "One trip takes as long as before: %g s and %g s (median)." % (F["trip time old"], F["trip time new"])],
    ["Network to the order computer", "An order still arrives 1 to 4 s after a tray is put on ST02 or ST03, as before."],
    ["New colleague at the laser", "The step is the same at all three stations, and it starts with the PC swap, not with the early shift on Monday."],
    ["New program version", "Same version as before: LiftControl 3.2."],
    ["Needs a restart", "The restart on 24 November changed nothing."],
]

ex = []
for i in (49552, 49545):
    t = T[i]
    ex.append(["%d, %s → %s" % (i, t["from"], t["to"]), h(t["arrived"]), h(t["arrived"] + SHIFT), h(t["planned"]),
               hms(t["planned"] - t["arrived"]), hms(t["planned"] - t["arrived"] - SHIFT)])

flow = collections.Counter()
seq = collections.defaultdict(list)
for r in M["rows"]:
    if r["event"] == "LHM_AB" and r["info"].startswith("ST"):
        seq[r["lhm"]].append(r["info"])
for v in seq.values():
    for p, q in zip(v, v[1:]):
        flow[(p, q)] += 1
moves = sum(flow.values())
assert set(flow) == {("ST01", "ST02"), ("ST02", "ST03"), ("ST03", "ST01")}

res = collections.Counter(o["result"] for o in OTH)
one_sided = res[ONLY] + res[NOLOG]
last_log = max(r["t"] for r in M["rows"])
future = sum(1 for r in M["rows"] if r["t"] > dt.datetime(2026, 11, 24, 13, 40))
backwards = sum(1 for p, q in zip(M["rows"], M["rows"][1:]) if q["t"] < p["t"])

classes = [
    ["Outside the days of the logs (class 7)", str(res["before the first log"]), "maintenance entries of 14 July and 2 October", "0. No fix needed."],
    ["Only on one side (class 6)", str(one_sided), "light barrier at the laser on 19 November: in the chat and in the maintenance list, not in the log", "0. No automatic fix, these are notes and not errors."],
    ["No partner at all (class 1)", "0", "every trip has its order, every light barrier line has its transport", "–"],
    ["Different spelling, lost zeros, version letters, spaces (classes 2 to 5)", "does not apply", "order numbers and tray numbers are only in the lift log, so there is no second spelling to compare", "–"],
    ["The same number twice (class 8)", "0", "no order number has the same step twice", "–"],
    ["Clock (not one of the eight classes)", "%d transports" % F["since the swap"], "order 49552, see above", "%d, if you say yes" % F["since the swap"]],
]

sources = [
    [pill("missing", "critical"), "Order list of the order computer (FLS)", "–", "–", "–"],
    [pill("clock doubtful", "warn"), "LiftControl_20261123.log (from 16:48:10) and LiftControl_20261124.log", "23 Nov 16:48:10 to 24 Nov %s" % h(last_log), "new control PC of the lift", "newest line 24 Nov, %s" % h(last_log)],
    [pill("ends early", "warn"), "Chat of the shift leaders (Teams export)", "16 Nov 13:46 to 24 Nov 09:31", "chat, without seconds", "nothing after 09:31"],
    [pill("dates only", "warn"), "Maintenance list", "14 July to 24 Nov", "no times at all", "saved 24 Nov, 10:20"],
    [pill("excerpt", "warn"), "Manual of LiftControl 3.2", "parts of chapters 2, 3, 6 and 8", "–", "chapters 1, 4, 5 and 7 are missing"],
    [pill("complete", "good"), "LiftControl logs of 16, 17, 18, 19, 20 and 23 Nov (until 15:50:25)", "16 Nov 06:03:14 to 23 Nov 15:50:25", "old control PC of the lift", "no log for the weekend, and the order numbers go on without a jump"],
    [pill("complete", "good"), "Service report of Ohlwein", "23 Nov, 15:42 to 17:20", "clock not known", "one visit"],
]

figs = [
    ["Log lines read", n(F["log lines read"]), "seven logs, without the two header lines of each"],
    ["Log lines that could not be read", "%d" % F["log lines that could not be read"], "lines that do not have five fields"],
    ["Transports in the list", n(F["transports"]), "different order numbers (ID=) in the logs"],
    ["= finished + under way + waiting", "%s + %d + %d" % (n(F["finished"]), F["under way at the end of the log"], F["waiting at the end of the log"]), "line FERTIG; line FAHRT_START without FERTIG; neither"],
    ["= before the swap + since the swap", "%s + %d" % (n(F["before the swap"]), F["since the swap"]), "order arrived before 23.11. 15:50:25, after 16:48:10"],
    ["= fits + fits, red lamp + clock + open and clock", "%s + %d + %d + %d" % (n(F["result: Fits"]), F["result: Fits (red lamp 18 Nov)"], F["result: Does not fit: clock"], F["result: Open, and clock does not fit"]), "column Result of the list"],
    ["= picked up at a station + brought to a station", "%d + %d" % (F["pick-ups at a station"], F["deliveries to a station"]), "Q= or Z= starts with ST"],
    ["Light barrier lines", n(F["light barrier lines"]), "PLATZ_BELEGT and PLATZ_FREI"],
    ["Light barrier lines with a transport", n(F["light barrier lines with a transport"]), "same station, same tray, next to the lift's own line"],
    ["Trips started", n(F["trips started"]), "line FAHRT_START"],
    ["= at planned start + after the trip before + on its way to base + after the red lamp", "%s + %d + %d + %d" % (n(F["start: planned start"]), F["start: trip before"], F["start: base position"], F["start: after the red lamp"]), "0 trips are left without a reason"],
    ["Step of the clock", "%s (%d s)" % (hms(F["shift ST01 (s)"]), F["shift ST01 (s)"]), "difference of the two medians for ST01; the same for ST02 and ST03"],
    ["Orders with the old distance again, if 4:10 is added", "%d of %d" % (F["as before with 250 s added"], F["orders tested"]), "orders since the swap with planned start on the same day; with nothing added: %d; every other number of seconds gives fewer" % F["as before with 0 s added"]],
    ["Times that a yes would touch", "%d in %d transports" % (F["times of the new clock in the list"], F["since the swap"]), "times of the new PC in the list, without the planned start"],
    ["Moves of trays from station to station", "%d of %d" % (moves, moves), "ST01 → ST02 → ST03 → ST01"],
    ["Lines of the other files", "%d" % len(OTH), "chat %d, maintenance list %d, service report 10, manual 9" % (len(M["chat"]), len(M["list"]))],
    ["Order numbers from 47011 to 49642 that are not in the logs", n(F["order numbers not in the logs"]), "what they are cannot be seen in these files"],
    ["Log times that run backwards", "%d" % backwards, "each line against the line before"],
    ["Log times after 24 November, 13:40", "%d" % future, "all log lines"],
]


def decision(dd, extra, found, sure, touches, words):
    return """<div class="decision"><h3>{no}. {title}</h3><p class="q">{q}</p>{extra}
<dl><dt>What I found</dt><dd>{found}</dd><dt>How sure</dt><dd>{sure}</dd><dt>It touches</dt><dd>{touches}</dd>
<dt>If you approve</dt><dd>{yes}</dd><dt>If you reject</dt><dd>{nix}</dd><dt>Please answer</dt><dd>{words}</dd></dl></div>""".format(
        no=dd["no"], title=e(dd["title"]), q=e(dd["q"]), extra=extra, found=found, sure=sure, touches=touches, yes=e(dd["yes"]), nix=e(dd["no_text"]), words=words)


D1 = dict(DEC[0], no_text=DEC[0]["no"], no=1)
D2 = dict(DEC[1], no_text=DEC[1]["no"], no=2)
block1 = decision(
    D1, '<p class="cap">Two examples, not applied. With 4:10 added, the time from arrival to planned start is again as before the swap (%s to %s at ST01, %s to %s at ST02 and ST03).</p>' % (
        hms(F["lead ST01 old"]["min"]), hms(F["lead ST01 old"]["max"]), hms(F["lead ST02+ST03 old"]["min"]), hms(F["lead ST02+ST03 old"]["max"]))
    + table(["Order", "Order arrived, as printed", "with 4:10 added", "Planned start, not touched", "From arrival to planned start, as printed", "with 4:10 added"], ex, num=(1, 2, 3, 4, 5)),
    "The distance between the arrival of an order and its planned start jumped by 4:10 at the PC swap. The technician set the new clock by the hall clock (service report, item 3).",
    "Very sure about the 4:10: with it, %d of %d orders have the same distance as before the swap, without it none. The other two (%s) were sent at short notice, because the PC had been off. "
    "Not proven: which of the two clocks is wrong. The PC swap and the chat point to the lift, but these files cannot settle it. <b>So read both clocks first, then answer.</b>" % (
        F["as before with 250 s added"], F["orders tested"], " and ".join(map(str, F["not as before with 250 s added"]))),
    "%d transports, %d times, from 23 November, 16:48:10 on." % (F["since the swap"], F["times of the new clock in the list"]),
    "\"Clock: approve\" or \"Clock: reject\", and the name I should note for it.")
block2 = decision(
    D2, "", "No file says which station is which machine. Every tray goes round in the same order: ST01, ST02, ST03 and back to ST01 (%d of %d moves). That is the way of a part: cut, bend, weld. Orders for ST01 come 14 minutes ahead, as for a machine whose running time is known." % (moves, moves),
    "Likely, but it is my reading of the log. Only you or the lift's settings can confirm it.",
    "All %s transports. Each one starts or ends at one of the three stations." % n(F["transports"]),
    "\"Stations: approve\" or the right names, and the name I should note for it.")

css = """
:root{--ink:#1A1D21;--paper:#F2F3F5;--raised:#FFFFFF;--line:#D6D9DD;--muted:#5B636B;--accent:#1F5C8B;--accent-soft:#E4EDF4;--good:#2E7248;--good-soft:#E3EFE7;--warn:#8A4F10;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7;
--display:'IBM Plex Sans Condensed','Arial Narrow',Arial,sans-serif;--body:'IBM Plex Sans',-apple-system,'Segoe UI',Arial,sans-serif;--mono:'IBM Plex Mono','SF Mono',Consolas,'Liberation Mono',monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#E8EAEC;--paper:#15181B;--raised:#1D2126;--line:#2E343A;--muted:#9BA4AD;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;color-scheme:dark}}
:root[data-theme="dark"]{--ink:#E8EAEC;--paper:#15181B;--raised:#1D2126;--line:#2E343A;--muted:#9BA4AD;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:1rem/1.55 var(--body)}
.page{display:flex;flex-direction:column;gap:1.25rem;max-width:940px;margin:0 auto;padding:2rem 1.25rem}
h1,h2,h3{font-family:var(--display);font-weight:600;line-height:1.25;margin:0}h1{font-size:2rem}h2{font-size:1.375rem;margin-bottom:.6rem}h3{font-size:1.125rem}
p{margin:.35rem 0 .7rem;max-width:72ch}.meta,small,.cap{color:var(--muted);font-size:.875rem}.cap{margin-bottom:.3rem}
.panel{background:var(--raised);border:1px solid var(--line);border-radius:4px;padding:1.25rem 1.4rem;min-width:0}
.panel.safety{border-left:5px solid var(--critical)}.panel.first{border-left:5px solid var(--accent)}.panel.ask{border-left:5px solid var(--warn)}
ol{margin:.4rem 0 0;padding-left:1.3rem}li{margin:.45rem 0;max-width:74ch}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.9rem}th,td{text-align:left;vertical-align:top;padding:.45rem .6rem;border-bottom:1px solid var(--line)}
th{font-size:.78rem;color:var(--muted);font-weight:600}td.num,th.num{text-align:right;font-family:var(--mono);font-variant-numeric:tabular-nums;font-size:.85rem}th.num{font-family:var(--body);font-size:.78rem}.step td.num{white-space:nowrap}.src th:nth-child(1){width:15%}.src th:nth-child(2){width:31%}.src th:nth-child(3){width:20%}.src th:nth-child(4){width:15%}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:1.25rem}.fig{font:600 1.9rem/1.15 var(--mono);font-variant-numeric:tabular-nums}.tl{font-weight:600}.tiles p{font-size:.875rem;color:var(--muted);margin:.25rem 0 0}
.status{display:inline-block;white-space:nowrap;padding:.15rem .55rem;border-radius:2px;font:600 .72rem var(--body);text-transform:uppercase;letter-spacing:.04em}
.status--good{background:var(--good-soft);color:var(--good)}.status--warn{background:var(--warn-soft);color:var(--warn)}.status--critical{background:var(--critical-soft);color:var(--critical)}
.decision{border-top:1px solid var(--line);padding-top:1rem;margin-top:1rem}.q{font-weight:600}dl{display:grid;grid-template-columns:9.5rem 1fr;gap:.35rem 1rem;margin:.8rem 0 0;font-size:.95rem}dt{color:var(--muted)}dd{margin:0;max-width:66ch}
.gapitem{border-top:1px solid var(--line);padding:.8rem 0}.gapitem:first-of-type{border-top:0}.gapitem p{margin:.25rem 0}
svg{width:100%;height:auto;display:block;min-width:640px}.grid{stroke:var(--line);stroke-width:1}.ax{fill:var(--muted);font:12px var(--body)}.lab{fill:var(--ink);font:600 13px var(--body)}.dot{fill:var(--accent);fill-opacity:.6}.swap{stroke:var(--ink);stroke-width:1.5;stroke-dasharray:4 4}
footer{color:var(--muted);font-size:.75rem}
@media (max-width:640px){dl{grid-template-columns:1fr}dt{margin-top:.5rem}}
@media print{@page{size:A4;margin:13mm}:root:root{--paper:#fff;--raised:#fff}html{font-size:12px}.page{padding:0;max-width:none;gap:.7rem}.panel{padding:.8rem 1rem;break-inside:auto}.tiles{grid-template-columns:repeat(4,1fr);gap:.7rem;break-inside:avoid}.gapitem,tr,svg{break-inside:avoid}h2,h3,.cap{break-after:avoid}th,td{padding:.3rem .5rem}svg{min-width:0}p,li,dd{max-width:none}}
"""

items = []
for k, (title, text, tr, seen, fix) in enumerate(X["notfit"]):
    if k == 0:
        text = "All transports since the PC swap. The reasons are above, under \"Why I point to the clock\"."
    items.append('<div class="gapitem"><h3>%s</h3><p>%s</p><p><small>Transports: %s. Seen in: %s.</small></p><p><b>%s</b></p></div>' % (
        e(title), e(text), e(tr if tr != "-" else "none"), e(", ".join(seen)), e(fix)))

page = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lift in the sheet metal hall: report, 24 November 2026</title><style>{css}</style></head><body><main class="page">
<header><h1>Lift in the sheet metal hall: what fits and what does not</h1>
<p class="meta">ExtruRhein, device PLB-21-0447. 16 to 24 November 2026. Made on 24 November 2026, newest log line {last}. The list itself is in <b>{xlsx}</b>.</p></header>

<section class="panel safety"><h2>Safety first</h2>
<p><b>The lift can start by itself while it stands still with a green lamp.</b> It is waiting for a start time, it is not switched off. The maintenance list says that motor, chain and limit switches were looked at today. The log shows no change to hand or service mode after {auto24}.</p>
<p>Please tell the hall today: before anyone reaches in, also to clean a light barrier, switch the lift off and lock it, as your safety rules say. This report is not a safety check.</p></section>

<section class="panel first"><h2>Look at this first: the clock of the lift</h2>
<p>Since the control PC was swapped on 23 November, the lift's clock seems to be <b>4 min 10 s behind the order computer (FLS)</b>. The lift starts a trip only when its own clock reaches the planned start (manual 3.2). So each trip since the swap starts about 4 minutes too late. Nobody in the hall can see why: the lamp is green, and the order list is behind the service login (manual 2.1, 2.2).</p>
<ol><li><b>Read both clocks at the same moment:</b> the lift's control PC and the FLS. Compare them with your time server. Look at the hall clock too, because the technician set the PC by it. The PC needs the service password. A way without it: wait until the lift stands still, pick the next order in the FLS, note its planned start, and watch by the FLS clock when the lift starts. If it starts about 4 minutes late, the clocks differ.</li>
<li><b>If they differ by about 4:10,</b> the clock has to be set right, and it has to stay right. The manual (8.4) has an option to synchronise with your own time server. It is off by default. The service report says that your network lets the lift talk only to the FLS. So IT has to open the way to the time server, and Ohlwein, the maker of the lift, has to switch the option on.</li>
<li><b>Before the clock is set forward:</b> lift out of automatic and nobody at the stations. Waiting orders can become due at once, and then the lift starts.</li></ol></section>

<section class="panel ask"><h2>DECISION REQUIRED: APPROVE OR REJECT</h2>
<p>I have changed nothing. Two points wait for you.</p>{block1}{block2}</section>

<section class="panel"><h2>The files, and how fresh they are</h2>{sources}
<p class="cap" style="margin-top:.7rem">No file names a time zone. I read all times as local time. Everything comes from files, nothing was read live.</p></section>

<section class="tiles">
<div class="panel"><div class="fig">{tr}</div><div class="tl">transports in the list</div><p>from {lines} log lines, none unreadable</p></div>
<div class="panel"><div class="fig">{fit}</div><div class="tl">fit in everything</div><p>{red} of them were stuck or held up by the red lamp on 18 November</p></div>
<div class="panel"><div class="fig">{new}</div><div class="tl">do not fit: clock</div><p>every transport since the PC swap; {op} of them were still open</p></div>
<div class="panel"><div class="fig">{oth}</div><div class="tl">lines from the other files</div><p>each one is in the tab "Other files", with the transport it belongs to</p></div></section>

<section class="panel"><h2>Why I point to the clock</h2>
<p><b>At the PC swap, the distance between an order and its planned start jumps from about 1 minute to about 5.</b></p>
<p class="cap">Each dot is one order for a pick-up at ST02 or ST03, {npts} orders. Times as printed in the lift log.</p>
<div class="scroll">{svg}</div>
<h3 style="margin-top:1.1rem">Before and since the swap</h3>{step}
<p>The step is the same from 23 November, 17:17 to 24 November, 13:06. So the clock does not drift. It looks as if it was set wrong once.</p>
<h3 style="margin-top:1.1rem">The chat says the same</h3>
<p>The chat has its own clock. On 24 November its messages fit the lift log better when 4:10 is added.</p>{chat}
<h3 style="margin-top:1.1rem">What speaks against other causes</h3>{other}</section>

<section class="panel"><h2>What fits together</h2>{fits}</section>
<section class="panel"><h2>What does not fit</h2>{items}</section>
<section class="panel"><h2>The same by kind of gap</h2>{classes}</section>
<section class="panel"><h2>What I cannot match, and the file that is missing</h2>{missing}
<p>The order list from the FLS is the most useful one. It answers the first three points.</p>
<p><b>A question for Ohlwein when they call back:</b> was the clock of the old PC synchronised? From 16 to 23 November it kept step with the FLS to the second. The service report says the settings were saved (item 1), but it names only shelf places, routes and logs as loaded back (item 2). Was the setting for the clock among the saved ones?</p></section>

<section class="panel"><h2>The numbers, and how each one is counted</h2>{figs}</section>

<section class="panel"><h2>How the list was made</h2><ul style="margin:0;padding-left:1.2rem">
<li>Nothing was corrected and no spelling was changed. Every time is the printed time. Differences between times are formulas in the Excel file.</li>
<li>One line is one order number. Light barrier lines have no order number. They were matched by station and tray, next to the lift's own line.</li>
<li>Chat, maintenance list and service report name no order numbers. I matched them by what they say and when. In the list, "probably" marks a match that depends on your answers above.</li>
<li>Each line of the list names its log lines, so you can look them up.</li>
<li>Your files were only read. I had no live connection to any system.</li>
<li>The standard tables of this tool are made for parts, work orders and machines. Lift transports have no table there, so your list has its own form.</li>
<li>There is no saved plant setup in this folder, and it was not needed. If you want to do this more often, ask me to set up the plugin once.</li>
<li>The words "tray", "station" and "transport" are yours or mine, not the plant's. If the hall uses other words, tell me and I change them.</li></ul></section>
<footer>Generated by <b>data-consolidate</b>, Claude for Manufacturing</footer>
</main></body></html>""".format(
    css=css, last=last_log.strftime("%H:%M:%S"), xlsx=XLSX, auto24=h(auto24), block1=block1, block2=block2,
    sources=table(["State", "File", "Covers", "Whose clock", "How fresh"], sources, cls="src"),
    tr=n(F["transports"]), lines=n(F["log lines read"]), fit=n(F["result: Fits"] + F["result: Fits (red lamp 18 Nov)"]), red=F["result: Fits (red lamp 18 Nov)"],
    new=F["since the swap"], op=F["result: Open, and clock does not fit"], oth=len(OTH), npts=len(pts), svg="".join(svg),
    step=table(["", "Before the swap", "Since the swap", "Step"], step, num=(1, 2, 3), cls="step"),
    chat=table(["What happened", "Lift log", "Chat", "Chat comes later by", "With 4:10 added"], chat_rows, num=(1, 2)),
    other=table(["Other cause", "What the files show"], [[e(p), e(q)] for p, q in other]),
    fits=table(["What", "Details", "Seen in"], [["<b>%s</b>" % e(p), e(q), e(", ".join(s))] for p, q, r, s in X["fits"]]),
    items="".join(items), classes=table(["Kind of gap", "How many", "Example", "Would match after a fix"], [[e(z) for z in r] for r in classes]),
    missing=table(["What I cannot match", "Transports", "Missing file", "Who may have it"], [[e(p), e(q if q != "-" else "–"), "<b>%s</b>" % e(r), e(s if s != "-" else "–")] for p, q, r, s in X["missing"]], num=(1,)),
    figs=table(["Figure", "Value", "Counted from"], [[e(z) for z in r] for r in figs], num=(1,)))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(page)
print("written:", OUT, len(page), "characters |", len(pts), "dots |", moves, "moves |", one_sided, "one-sided lines")
for r in step + chat_rows + classes + figs:
    print("  ", " | ".join(str(z) for z in r))
