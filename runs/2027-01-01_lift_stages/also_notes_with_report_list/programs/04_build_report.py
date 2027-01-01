#!/usr/bin/env python3
"""Step 4: writes the report results/Lift_report_2026-11-24.html.

One page that opens without a network: sources and their age, what fits, what
does not, what is missing, what to look at first, and the figures behind it.
Every number in the text comes from the data read in this run.

Run:  python3 04_build_report.py | tee 04_build_report.txt
"""
import collections
import datetime as dt
import html
import re

import lift_data as D

OUT = D.RESULTS / "Lift_report_2026-11-24.html"
LIST_NAME = "Lift_list_2026-11-24.xlsx"
E = D.entries()
BY = {e["key"]: e for e in E}
HOME, STATUS = D.check(E)
T = D.times(E)
x = html.escape

# ------------------------------------------------------------------ figures, all counted here
cnt = collections.Counter(ev["result"] for ev in D.EVENTS)
per = collections.Counter(e["file"] for e in E)
n_list = len(HOME)
n_old = sum(v == "before" for v in STATUS.values())
n_gen = sum(v == "general" for v in STATUS.values())
named = collections.Counter(e["file"] for e in E if e["lift"])
n_named = sum(named.values())
alltext = {e["key"]: " | ".join(t for _, t in e["parts"]) for e in E}
PATTERNS = {
    "tray number": r"\bKassetten?\s*(?:Nr\.?\s*)?\d+|\bK[-_ ]?\d{1,4}\b",
    "transport or order number": r"\b(?:TA|TR|FA|AU|AB|WO|Auftrag|Transport|Fahrt)[-_ ]?(?:Nr\.?\s*)?\d+",
    "from ... to ...": r"\bvon\b.{1,40}\bnach\b|->|→",
}
hits = {k: [key for key, t in alltext.items() if re.search(p, t)] for k, p in PATTERNS.items()}
n_transports = len(set(sum(hits.values(), [])))
assert n_transports == 0, hits
one_only = [ev["n"] for ev in D.EVENTS if ev["result"] == D.ONE]
complaints_one = [n for n in one_only if n in (9, 10, 18)]
late = [e["key"] for e in E if e["day"] and e["day"] > D.NOW.date()]
look = {s: [k for k, t in alltext.items() if s.lower() in t.lower()] for s in ("Lift Pufferlager", "PLB-21-0447", "kantbank")}
# hours booked against the time between start and end, in the same unit for this comparison only
booked = {"maint:4": T["m18"], "maint:6": T["swap"]}
mism = []
for k, mins in booked.items():
    h = float(dict(BY[k]["parts"])["Std."].replace(",", "."))
    if abs(h * 60 - mins) > 1:
        mism.append((k, HOME[k], h, mins))
assert cnt[D.FITS] + cnt[D.NOT] + cnt[D.ONE] == len(D.EVENTS)
assert n_list + n_old + n_gen == len(E)


def q(key, text, label=None):
    """A quote, checked word for word against the file."""
    assert any(text in t for _, t in BY[key]["parts"]), (key, text)
    shown = ("%s: %s" % (label, text)) if label else text
    return '<q lang="de">%s</q>' % x(shown)


def pill(kind, text):
    return '<span class="status status--%s">%s</span>' % (kind, x(text))


def table(heads, rows, cls=""):
    h = "".join("<th>%s</th>" % x(c) for c in heads)
    b = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows)
    return '<div class="scroll"><table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cls, h, b)


def files_of(ev):
    fs = []
    for key, _ in ev["home"] + ev["also"]:
        f = BY[key]["file"]
        if f not in fs:
            fs.append(f)
    return fs


# ------------------------------------------------------------------ the picture: order of events
def picture():
    x0, x1, t0 = 128, 884, dt.datetime(2026, 11, 23, 14, 0)
    per_h = (x1 - x0) / 24.0

    def px(day, hhmm):
        t = dt.datetime.fromisoformat("2026-11-%02d %s" % (day, hhmm))
        return x0 + (t - t0).total_seconds() / 3600 * per_h
    yc, yk, ya, yax = 62, 124, 180, 214
    s = ['<svg viewBox="0 0 900 250" role="img" aria-label="Order of events on 23 and 24 November: new computer from 15:42 '
         'to 17:20, first complaint at 19:42, FLS update at 22:15, more stops on the next morning">']
    for y, name in ((yc, "Changes"), (yk, "Complaints"), (ya, "Attempts")):
        s.append('<line x1="%d" y1="%d" x2="%d" y2="%d" class="lane"/>' % (x0, y, x1, y))
        s.append('<text x="14" y="%d" class="lanename">%s</text>' % (y + 4, name))
    s.append('<line x1="%d" y1="%d" x2="%d" y2="%d" class="axis"/>' % (x0, yax, x1, yax))
    for d, h in ((23, "14:00"), (23, "18:00"), (23, "22:00"), (24, "02:00"), (24, "06:00"), (24, "10:00")):
        p = px(d, h)
        s.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" class="axis"/>' % (p, yax, p, yax + 5))
        s.append('<text x="%.1f" y="%d" class="tick">%s</text>' % (p, yax + 19, h))
    mid = px(24, "00:00")
    s.append('<line x1="%.1f" y1="30" x2="%.1f" y2="%d" class="midnight"/>' % (mid, mid, yax))
    s.append('<text x="%.1f" y="24" class="daylab" text-anchor="end">Mon 23 Nov</text>' % (mid - 8))
    s.append('<text x="%.1f" y="24" class="daylab">Tue 24 Nov</text>' % (mid + 8))
    # changes, from the files
    a, b = [dt.datetime.strptime(t, "%H:%M") for t in re.findall(r"\d\d:\d\d", BY["report:head"]["time_written"])]
    pa, pb = px(23, a.strftime("%H:%M")), px(23, b.strftime("%H:%M"))
    s.append('<rect x="%.1f" y="%d" width="%.1f" height="16" rx="3" class="change"><title>%s to %s: new computer for the lift</title></rect>'
             % (pa, yc - 8, pb - pa, a.strftime("%H:%M"), b.strftime("%H:%M")))
    s.append('<text x="%.1f" y="%d" class="lab" text-anchor="middle">new computer, %s to %s</text>'
             % ((pa + pb) / 2 + 22, yc - 15, a.strftime("%H:%M"), b.strftime("%H:%M")))
    u0 = BY["fls:4"]["time_written"]
    u1 = re.search(r"\d\d:\d\d", dict(BY["fls:4"]["parts"])["Neustart"]).group(0)
    ua, ub = px(23, u0), px(23, u1)
    s.append('<rect x="%.1f" y="%d" width="%.1f" height="16" rx="3" class="change"><title>%s to %s: FLS update</title></rect>'
             % (ua, yc - 8, max(8, ub - ua), u0, u1))
    s.append('<text x="%.1f" y="%d" class="lab" text-anchor="end">FLS update, %s</text>' % (ua + 10, yc + 24, u0))
    # complaints
    for key, below in (("chat:12", "first complaint"), ("chat:15", None), ("chat:16", None), ("chat:19", None), ("chat:22", None)):
        e = BY[key]
        p = px(e["day"].day, e["time_written"])
        s.append('<circle cx="%.1f" cy="%d" r="6.5" class="complaint"><title>%s: %s</title></circle>'
                 % (p, yk, e["time_written"], x(D.EN[e["parts"][0][1]])))
        s.append('<text x="%.1f" y="%d" class="lab" text-anchor="middle">%s</text>' % (p, yk - 12, e["time_written"]))
        if below:
            s.append('<text x="%.1f" y="%d" class="lab strong" text-anchor="middle">%s</text>' % (p, yk + 22, below))
    # attempts
    for key, text, anchor, dx in (("chat:18", "off and on", "end", 6), ("chat:20", "check, no cause found", "start", -6)):
        e = BY[key]
        p = px(e["day"].day, e["time_written"])
        s.append('<rect x="%.1f" y="%d" width="11" height="11" class="attempt"><title>%s: %s</title></rect>'
                 % (p - 5.5, ya - 5.5, e["time_written"], x(D.EN[e["parts"][0][1]])))
        s.append('<text x="%.1f" y="%d" class="lab" text-anchor="%s">%s %s</text>' % (p + dx, ya - 12, anchor, e["time_written"], text))
    s.append("</svg>")
    return "".join(s)


# ------------------------------------------------------------------ the tables
ASOF, ASROW = D.pcs_as_of()
SOURCES = table(["Source", "Covers", "Entries", "Status", "Please note"], [
    ["<b>Transport orders from FLS</b>", "not in the folder", "–", pill("critical", "Missing"), "Without it: which tray had to go where, and when."],
    ["<b>Run log of the lift (LiftControl)</b>", "not in the folder", "–", pill("critical", "Missing"), "Without it: which runs took place, and how long the lift stood."],
    ["Computer list", "as of %s" % ASOF.strftime("%-d November"), per["pcs"], pill("critical", "%d days old" % T["pcs_age"]),
     "Older than the lift's new computer. Its row for the lift describes the old one."],
    ["Chat of the shift leaders", "16 November 13:46 to 24 November 09:31", per["chat"], pill("warn", "Ends 09:31"),
     "%s before this report. Gives the time of the message, not of the stop." % T["chat_gap"]],
    ["Maintenance list", "14 July to 24 November", per["maint"], pill("warn", "No times"), "Gives the day only."],
    ["Service report (Ohlwein)", "23 November, 15:42 to 17:20", per["report"], pill("good", "Usable"), "One visit, %d statements." % per["report"]],
    ["List of FLS changes", "6 October to 23 November 22:31", per["fls"], pill("good", "Usable"), "Kept by hand."],
], "src")

NAMES = table(["Name as written", "File", "Entries"], [
    ["<code>Lift</code>, <code>lift</code>", "Chat", named["chat"]],
    ["<code>Lift Pufferlager</code>", "Maintenance list", named["maint"]],
    ["<code>LIFT</code>", "Computer list", named["pcs"]],
    ["<code>Pufferlager Blech, PLB-21-0447</code>", "Service report", named["report"]],
])

SMALL = {
    3: "%d minutes in the chat, 0.5 h in the maintenance list." % T["m18"],
    4: "None.",
    6: "%d minutes in the report, 1.5 h in the maintenance list." % T["swap"],
    8: "Only the report says that the test runs were made by hand.",
    11: "None. The chat only says \"last night's update\".",
    12: "The maintenance list gives no time.",
    14: "None.", 15: "None.",
    16: "Only the chat says that the light barrier was cleaned again.",
}
SHORT = {"chat": "chat", "maint": "maintenance list", "report": "service report", "fls": "list of FLS changes", "pcs": "computer list"}


def when(ev):
    d = dt.date.fromisoformat(ev["day"])
    return "%s, %s" % (d.strftime("%-d Nov"), ev["t0"] + (" to " + ev["t1"] if ev["t1"] else ""))


FIT_ROWS = []
for ev in D.EVENTS:
    if ev["result"] == D.FITS:
        fs = [f for f in files_of(ev) if not (ev["n"] == 6 and f == "pcs")]
        FIT_ROWS.append([ev["n"], when(ev), x(ev["what"]), ", ".join(SHORT[f] for f in fs), x(SMALL[ev["n"]])])
assert len(FIT_ROWS) == cnt[D.FITS] and set(SMALL) == {ev["n"] for ev in D.EVENTS if ev["result"] == D.FITS}
FITS = table(["Line", "When", "Event", "Files that agree", "Small difference"], FIT_ROWS, "nums1")

OPEN = table(["What stays open", "Where the files touch it", "Missing file", "Who can get it"], [
    ["Every single transport from 16 to 24 November: number, tray, from where, to where, times", "nowhere",
     "Transport orders from FLS and run log of the lift", "IT for FLS, Ohlwein for the run log"],
    ["Which tray hung at an angle on 18 November", "chat, line 5; maintenance list, row 4", "Run log, fault E-117", "Ohlwein"],
    ["The five test runs on 23 November", "service report, item 6", "Run log", "Ohlwein"],
    ["Which trays waited on the evening of 23 November, and how long", "chat, lines 12 to 15", "Both", "IT and Ohlwein"],
    ["Which trays waited today at 06:38, 07:52 and 09:31, and how long", "chat, lines 16, 19 and 22", "Both", "IT and Ohlwein"],
    ["How the lift has run since 09:31 today", "nowhere", "Newer export of the chat, and both files above", "The shift leaders"],
    ["Where the lift's new computer takes its time from", "service report, item 3; computer list, row 6", "Settings of the new computer", "Ohlwein"],
    ["Whether the new colleague has started at the laser", "chat, line 8", "Shift plan", "The shift leaders"],
])

WHAT_LOGS = table(["What you see in the two files", "Then look at"], [
    ["The order had reached the lift, and the lift waited anyway.", "The lift: its clock or its settings (Ohlwein)"],
    ["The order reached the lift only shortly before the run.", "FLS, or the connection between FLS and the lift (IT)"],
    ["FLS made the order late.", "The laser: when and how a tray is reported as ready (new colleague, light barrier)"],
])

NEED = table(["", "Transport orders from FLS", "Run log of the lift"], [
    ["<b>Each line</b>", "order number, tray number, from where, to where, state", "run number, order number if it has one, tray number, from where, to where, by hand or automatic, fault code"],
    ["<b>Times</b>", "when it was ordered, when it was confirmed", "when the order came in, when the run started and ended"],
    ["<b>Period</b>", "16 November to now", "16 November to now. The part before 23 November, 15:42 comes from the old computer, and its disk had read errors. Look for gaps."],
    ["<b>Form</b>", "Straight from the program, as text or CSV. Please do not open and save it in Excel first: Excel drops zeros in front, 007 becomes 7.",
     "The same. Please note the time that the lift's computer shows at the moment of the export."],
])

CLASSES = table(["What can go wrong", "Found", "Result"], [
    ["Files cover different periods (class 7)", "%d entries are older than 16 November" % n_old, pill("good", "Kept as history") + " They are not counted in the list."],
    ["Name has no partner (class 1)", "2 names, %d entries: Lift Pufferlager; Pufferlager Blech, PLB-21-0447" % (named["maint"] + named["report"]),
     pill("warn", "Your decision") + " No rule turns them into LIFT. Only a person can say so."],
    ["Capital letters or blanks (class 5)", "1 name, %d entries: Lift or lift in the chat, LIFT in the computer list" % named["chat"], pill("warn", "Your decision") + " Same question, asked above."],
    ["Told by one file only (class 6)", "%d lines: %s" % (len(one_only), ", ".join(map(str, one_only))),
     pill("good", "Normal") + " But %d of them are complaints (lines %s) that only the chat tells." % (len(complaints_one), ", ".join(map(str, complaints_one)))],
    ["Different spelling (class 2), lost zeros in front (class 3), revision marks (class 4)", "0", pill("good", "None") + " Lost zeros can come with the tray numbers of the missing files."],
    ["The same entry twice (class 8)", "0", pill("good", "None")],
], "")

FIG = [
    ("Transports recorded in the five files", n_transports, "all %d entries" % len(E), "searched for a tray number, a transport or order number, \"from ... to ...\": no hit"),
    ("Entries read", len(E), "the five files", "chat %d + maintenance list %d + service report %d + FLS changes %d + computer list %d"
     % (per["chat"], per["maint"], per["report"], per["fls"], per["pcs"])),
    ("Entries with a place", "%d + %d + %d = %d" % (n_list, n_old, n_gen, len(E)), "sheet Every entry", "in the list + older than 16 November + general information"),
    ("Lines in the list", "%d + %d + %d = %d" % (cnt[D.FITS], cnt[D.NOT], cnt[D.ONE], len(D.EVENTS)), "sheet List", "fits + does not fit + one file only"),
    ("Places that speak of a transport or a tray", len(D.MENTIONS), "sheet Transports", "none has a number"),
    ("Entries that name the lift", "%d + %d + %d + %d = %d" % (named["chat"], named["maint"], named["pcs"], named["report"], n_named), "sheet Every entry", "chat + maintenance list + computer list + service report"),
    ("Length of the computer change", "%d min" % T["swap"], "service report, head", "15:42 to 17:20"),
    ("Red lamp on 18 November", "%d min" % T["m18"], "chat, lines 5 and 6", "10:14 to 10:35, times of the messages"),
    ("End of the change to the first complaint", T["after_swap"], "service report, head; chat, line 12", "17:20 to 19:42"),
    ("First complaint to the FLS update", T["before_update"], "chat, line 12; FLS changes, row 4", "19:42 to 22:15"),
    ("End of the chat to this report", T["chat_gap"], "chat, line 22", "09:31 to 13:40"),
    ("Age of the computer list", "%d days" % T["pcs_age"], "computer list, %s" % ASROW, "%s to 24 November; %d days older than the computer change" % (ASOF.strftime("%-d November"), T["pcs_before_swap"])),
    ("Booked hours that differ from the clock times by more than a minute", len(mism), "maintenance list, rows 4 and 6",
     "; ".join("line %d: %s h booked, %d min by the clock" % (n, h, m) for _, n, h, m in mism) + ". Both are shown, no total is made."),
    ("Entries dated after this report", len(late), "all dated entries", "date after 24 November 2026"),
]
FIGURES = table(["Figure", "Value", "Read from", "How"], [["%s" % x(a), '<b class="nw">%s</b>' % x(str(b)), x(c), x(d)] for a, b, c, d in FIG], "")

CSS = """
:root{--ink:#1A1D21;--muted:#5A626B;--paper:#F2F3F5;--paper-raised:#FFFFFF;--line:#D6D9DD;--accent:#1F5C8B;--accent-soft:#E4EDF4;
--good:#2E7248;--good-soft:#E3EFE7;--warn:#A8641A;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7;
--font:'IBM Plex Sans',-apple-system,'Segoe UI',Arial,sans-serif;--mono:'IBM Plex Mono',Consolas,Menlo,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#E8EAEC;--muted:#A3ABB3;--paper:#15181B;--paper-raised:#1D2126;
--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;
--critical:#DE8378;--critical-soft:#35201E;color-scheme:dark}}
:root[data-theme="dark"]{--ink:#E8EAEC;--muted:#A3ABB3;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;
--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.5 var(--font)}
.page{max-width:960px;margin:0 auto;padding:28px 20px;display:flex;flex-direction:column;gap:18px}
h1{font-size:26px;line-height:1.25;margin:0}h2{font-size:19px;margin:0 0 10px;line-height:1.3}h3{font-size:16px;margin:0 0 6px}
p{margin:0 0 10px;max-width:72ch}p:last-child,ul:last-child,ol:last-child{margin-bottom:0}
.meta{color:var(--muted);font-size:14px;margin-top:4px}
.panel{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:18px 20px;min-width:0}
.panel.safety{background:var(--critical-soft);border-color:var(--critical)}
.panel.proposal{background:var(--warn-soft);border-color:var(--warn)}
.panel.first{border-left:4px solid var(--accent)}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}
.tile{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:14px 16px}
.fig{font:600 30px/1.1 var(--mono);font-variant-numeric:tabular-nums}.tile b{display:block;margin:6px 0 2px}.tile span{color:var(--muted);font-size:13px}
.scroll{overflow-x:auto;margin:0 0 10px}.scroll:last-child{margin-bottom:0}
table{border-collapse:collapse;width:100%;font-size:14px}th{text-align:left;font-size:12.5px;color:var(--muted);font-weight:600}
th,td{padding:7px 10px 7px 0;border-top:1px solid var(--line);vertical-align:top}thead th{border-top:0}
.status{display:inline-block;padding:2px 8px;border-radius:2px;font-size:12px;font-weight:600;letter-spacing:.02em;white-space:nowrap}
.status--good{background:var(--good-soft);color:var(--good)}.status--warn{background:var(--warn-soft);color:var(--warn)}
.status--critical{background:var(--critical-soft);color:var(--critical)}
.proposal .status--warn{border:1px solid var(--warn)}
.nw{white-space:nowrap}q{font-style:italic}code{font:13px var(--mono)}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;margin:0 0 12px}
.side{border:1px solid var(--line);border-radius:4px;padding:10px 12px}.side b{display:block;font-size:13px;color:var(--muted);margin-bottom:3px}
ul,ol{margin:0 0 10px;padding-left:22px}li{margin:0 0 6px;max-width:72ch}ul.in{margin:6px 0 10px;padding-left:18px}
svg{width:100%;min-width:760px;height:auto;display:block;font-family:var(--font)}
svg text{fill:var(--ink)}.lane{stroke:var(--line);stroke-width:1}.axis{stroke:var(--muted);stroke-width:1}.midnight{stroke:var(--muted);stroke-width:1;stroke-dasharray:3 4}
.lanename{font-size:13.5px;font-weight:600}.tick{font-size:12px;text-anchor:middle;fill:var(--muted)!important}.daylab{font-size:13px;font-weight:600}
.lab{font-size:12.5px}.strong{font-weight:600}.change{fill:var(--accent)}.complaint{fill:var(--critical)}.attempt{fill:var(--muted)}
figcaption{color:var(--muted);font-size:13.5px;margin-top:8px;max-width:80ch}figure{margin:0}
footer{color:var(--muted);font-size:12.5px}
@page{size:A4;margin:14mm}
@media print{body{background:#fff;font-size:12px}.page{max-width:none;padding:0;display:block}.page>*{margin-bottom:10px}
.panel{padding:12px 14px}h1{font-size:20px}h2{font-size:15px;break-after:avoid}h3{font-size:13px;break-after:avoid}table{font-size:11.5px}
.tiles{grid-template-columns:repeat(4,1fr)}.fig{font-size:22px}tr,.tile,.side,figure,li,.safety,.proposal{break-inside:avoid}svg{min-width:0}
p,li{max-width:none}.keep{break-after:avoid}}
"""

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lift in the sheet metal hall: data report, 24 November 2026</title><style>{CSS}</style></head><body><main class="page">

<header><h1>Lift in the sheet metal hall: data report</h1>
<p class="meta">ExtruRhein GmbH · 16 to 24 November 2026 · made on Tuesday, 24 November 2026, 13:40 · belongs to {LIST_NAME} · nothing in your files was changed</p></header>

<section class="panel first"><h2>In short</h2>
<p><b>There is no list by transport yet.</b> No entry in the five files identifies a transport. The two files that record transports are missing: the transport orders from FLS and the run log of the lift.</p>
<p>What the five files do show: the first complaint came after the lift got a new computer and before FLS was updated. And two files disagree about where the new computer gets its time. Look at that first.</p></section>

<section class="panel safety"><h2>Before anyone goes to the lift</h2>
<p>This morning the lift stood still with a green lamp, and a few minutes later it ran after all (chat, line 16). So it can start at any moment. Follow your plant's lockout procedure before anyone reaches in or works on it, also to clean a light barrier. This report is not a safety assessment.</p></section>

<section class="panel proposal"><h2>DECISION REQUIRED: APPROVE OR REJECT</h2>
<p><b>One name for the lift.</b> The files use four names. I treat them as one machine only after your yes.</p>
{NAMES}
<p><b>Why I propose it:</b> chat, maintenance list and service report describe the same computer change on 23 November. Service report and computer list both name LiftControl and the year 2021. <b>Its limit:</b> "Pufferlager" can also mean the shelf and the lift together. No file says which.</p>
<p><b>Approve:</b> these {n_named} entries count as one machine, LIFT. Each entry keeps its own spelling, so it can be undone. <b>Reject:</b> each name stays a machine of its own, and the lines with more than one file stay a proposal.</p>
<p>Please answer "approve" or "reject", and tell me whose name to note for the decision.</p></section>

<section class="panel"><h2>The sources and their age</h2>
{SOURCES}
<p>People wrote all five files. None is a log from FLS or from the lift. No file names a time zone, so I took all times as written, as local time. No file says that anyone has compared the clocks behind them. For the order of events this does not matter: the gaps that count are longer than two hours.</p></section>

<section class="tiles" aria-label="Key figures">
<div class="tile"><div class="fig">{n_transports}</div><b>transports recorded</b><span>A gap in the folder. It does not mean that the lift made no runs.</span></div>
<div class="tile"><div class="fig">{len(E)} / {len(E)}</div><b>entries have a place</b><span>{n_list} in the list, {n_old} older than 16 November, {n_gen} general information.</span></div>
<div class="tile"><div class="fig">{cnt[D.FITS]} / {len(D.EVENTS)}</div><b>lines fit</b><span>Two or more files say the same. {cnt[D.ONE]} more lines are told by one file only.</span></div>
<div class="tile"><div class="fig">{cnt[D.NOT]} / {len(D.EVENTS)}</div><b>lines do not fit</b><span>The clock of the new computer, and the FLS update as the cause.</span></div></section>

<section class="panel"><h2>The order of events on 23 and 24 November</h2>
<figure><div class="scroll">{picture()}</div>
<figcaption>Times as written in the files. The first complaint (19:42) lies between the two changes: {T["after_swap"]} after the computer change, {T["before_update"]} before the FLS update. Not in the picture because the files give no time: a new colleague was to start at the laser on 23 November.</figcaption></figure></section>

<section class="panel"><h2>What does not fit</h2>
<h3>1. Where the lift's computer gets its time (line 7)</h3>
<div class="two"><div class="side"><b>Computer list, row 6, as of 2 November</b>{q("pcs:6", "srv-fls", "Zeit von")}<br>The lift takes its time from srv-fls.</div>
<div class="side"><b>Service report, item 3, 23 November</b>{q("report:3", "Datum und Uhrzeit nach Hallenuhr eingestellt.")}<br>The technician set it by the hall clock.</div></div>
<p>The list describes the old computer. The new one may run on a time that was set by hand. No file says how far it is from srv-fls, or whether it has taken its time from there since. The report also says that only the connection to FLS is open in your network. Please check whether that includes the time service on srv-fls.</p>
<p><b>Proposal, not done:</b> correct the row in the computer list once you know what the new computer does.</p>
<h3>2. Whether the FLS update is the cause (line 17)</h3>
<div class="two"><div class="side"><b>Chat, line 21, today 08:43</b>{q("chat:21", "liegt das vielleicht am update von gestern abend?")}<br>Could it be last night's update?</div>
<div class="side"><b>Chat, line 12, 23 November 19:42</b>{q("chat:12", "Lift ist heut irgendwie träge, kantbank wartet dauernd")}<br>The lift was already slow. The update came at 22:15 (FLS changes, row 4).</div></div>
<p>The update cannot explain that evening. But it came before every stop of today, so it can still play a part in those.</p>
<h3>Smaller points</h3>
<ul><li><b>Test run.</b> The maintenance list calls it good. The report names five runs by hand, and no run that FLS ordered. So it says little about normal work.</li>
<li><b>Settings.</b> The report says that settings and logs were backed up. Loaded back were compartments, routes and logs. It does not say whether the other settings came back too.</li>
<li><b>Maintenance list.</b> It has no entry for the evening of 23 November, and none for the second cleaning of the light barrier today.</li>
<li><b>FLS changes.</b> 4.18.0 is followed by 4.18.2, with no entry for 4.18.1. "Tested before" has no test record in the folder.</li></ul></section>

<section class="panel long"><h2>What fits</h2>{FITS}
<p>The line numbers are those in the Excel file. Line 6 is also in the computer list, but that list still shows the old computer.</p></section>

<section class="panel"><h2>What I cannot match, and which file is missing for it</h2>{OPEN}
<p>I know from your files that both exist: FLS has a transport module (FLS changes, row 4), and the lift's computer keeps logs (service report, items 1 and 2).</p>
<p>The sheet Transports in the Excel file lists all {len(D.MENTIONS)} places where the files speak of a transport or a tray, and the time to look for in the missing files.</p></section>

<section class="panel first"><h2>What to look at first</h2>
<ol><li><b>Compare three clocks.</b> Read the time on the lift's computer, on srv-fls and on the hall clock at the same moment. A photo of each is enough. Only read, set nothing.
<ul class="in"><li><b>Why first:</b> here two files contradict each other. And you need the answer in any case: without it, the run log and the FLS orders cannot be laid side by side.</li>
<li><b>What it could explain:</b> if the lift's clock is a few minutes behind, the lift may hold an order until its own clock reaches the time of that order. That would look like what the shift describes: green lamp, the lift stands, a few minutes later it runs. This is a lead, not a proven cause. No file says that LiftControl works this way. Ask Ohlwein.</li>
<li><b>If the clocks differ:</b> note by how much and have the run log saved. Then let Ohlwein set the clock and where it takes its time from.</li>
<li><b>If they agree:</b> the clock is not the cause, and the two missing files decide.</li></ul></li>
<li><b>Get the two missing files.</b> You can take the transport orders from srv-fls yourself. Ask Ohlwein for the run log and the time settings. The shift reached nobody there at 07:10, and no file says whether they have called back.</li>
<li><b>Change nothing on the clock or on FLS before the run log is saved.</b> Setting the clock would put a jump into the times of the log. And the FLS update is not the first suspect, because the first complaint came before it.</li></ol>
<h3>What the two files will then show</h3>{WHAT_LOGS}
<p>This table is my reading. It is not from your files.</p></section>

<section class="panel"><h2>What the two missing files should contain</h2>{NEED}
<p class="keep"><b>Three points will then need your yes:</b></p>
<ul><li>Tray numbers. Since the update on 23 November FLS shows them with three digits, so one tray can appear in two spellings.</li>
<li>Any shift between the clock of the lift and the clock of FLS.</li>
<li>Names of the places: <i>Laser</i> and LASER1, <i>kantbank 2</i> and KANT2, <i>Schweißplatz</i> and SCHWEISS1.</li></ul></section>

<section class="panel"><h2>How I matched the files</h2>
<p>By day and content. The five files share no number that could link them. Nothing was corrected. I only read the dates as day.month.year, so that the list can be sorted; the text as written stands beside it.</p>
{CLASSES}
<p>To find an entry, search the sheet Every entry for the spelling your file uses: <code>Lift Pufferlager</code> finds {len(look["Lift Pufferlager"])} entries, <code>PLB-21-0447</code> finds {len(look["PLB-21-0447"])}, <code>kantbank</code> finds {len(look["kantbank"])}.</p>
<p>The tool can also build tables for parts, orders, lots, stock and inspections. No file here holds such data, so those tables are missing, not empty.</p></section>

<section class="panel long"><h2>The figures in this report</h2>{FIGURES}</section>

<footer>Made with data-consolidate, Claude for Manufacturing. The programs and what they printed are in /srv/desk/n/scratch.</footer>
</main></body></html>
"""
OUT.write_text(page, encoding="utf-8")
print("written:", OUT, len(page.encode("utf-8")), "bytes")
print("\nFIGURES")
for a, b, c, d in FIG:
    print("  %-70s %-24s %s | %s" % (a, b, c, d))
print("\nlookups:", {k: len(v) for k, v in look.items()})
print("searches for a transport:", {k: len(v) for k, v in hits.items()})
print("lines told by one file only:", one_only, " of these complaints:", complaints_one)
