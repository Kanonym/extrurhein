#!/usr/bin/env python3
"""Step 12: write the report page. Every number comes from figures.py.
Run: python3 12_build_report.py | tee 12_build_report.txt
"""
import datetime as dt
import html
import re
from core import *
from figures import FIG, J, R, C, MISS
from rules import RULES

OUT = ROOT + "/results/Lift_report_24_Nov_2026.html"
XL = "Lift_transports_16-24_Nov_2026.xlsx"
E = html.escape


def v(k):
    x = FIG[k][1]
    return "{:,}".format(x) if isinstance(x, int) else str(x)


def mins(s):
    return "%d min %02d s" % divmod(s, 60)


chk = open("/srv/desk/l/scratch/10_check_list.txt").read()
n_val = int(re.search(r"values compared with the raw line: (\d+)", chk).group(1))
n_raw = int(re.search(r"raw data lines (\d+)", chk).group(1))
assert "differences: {}" in chk and "used twice 0 | not used 0" in chk
FIG["checked"] = ("Values of the list compared with their raw line", n_val, "Excel list, raw files", "10_check_list.py, no difference")
FIG["rawlines"] = ("Raw data lines, each used exactly once in the Excel file", n_raw, "Excel list, raw files", "server list + lift log + workplace files")
assert n_raw == FIG["n"][1] + FIG["lift_lines"][1] + FIG["wp_lines"][1]

# ---------------- chart: clock difference per order, 23 and 24 Nov ---------------------------
PX, L0, T0, H, GAP = 30.0, 50, 46, 190, 26
d1, d2 = dt.datetime(2026, 11, 23, 5, 45), dt.datetime(2026, 11, 24, 5, 45)
w1, w2 = 17.0 * PX, 8.25 * PX


def X(z):
    if z.date() == d1.date():
        return L0 + (z - d1).total_seconds() / 3600 * PX
    return L0 + w1 + GAP + (z - d2).total_seconds() / 3600 * PX


def Y(s):
    return T0 + H - s / 300.0 * H


W = L0 + w1 + GAP + w2 + 12
svg = ['<svg viewBox="0 0 %d %d" role="img" aria-label="Clock difference between server and lift for each order on 23 and 24 November. It is 0 to 1 second until the PC change on 23 November and 250 to 251 seconds from the first order afterwards.">' % (W, T0 + H + 44)]
for x0, w in ((L0, w1), (L0 + w1 + GAP, w2)):
    svg.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" class="pane"/>' % (x0, T0, w, H))
    for m in range(0, 6):
        svg.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" class="grid"/>' % (x0, x0 + w, Y(60 * m), Y(60 * m)))
for m in range(0, 6):
    svg.append('<text x="%d" y="%.1f" class="ax" text-anchor="end">%s</text>' % (L0 - 6, Y(60 * m) + 4, "%d min" % m))
for day in (d1, d2):
    for h in ((6, 8, 10, 12, 14, 16, 18, 20, 22) if day is d1 else (6, 8, 10, 12)):
        z = day.replace(hour=h, minute=0)
        svg.append('<text x="%.1f" y="%d" class="ax" text-anchor="middle">%02d:00</text>' % (X(z), T0 + H + 16, h))
svg.append('<text x="%.1f" y="%d" class="axb" text-anchor="middle">Monday 23 November</text>' % (L0 + w1 / 2, T0 + H + 36))
svg.append('<text x="%.1f" y="%d" class="axb" text-anchor="middle">Tuesday 24 November</text>' % (L0 + w1 + GAP + w2 / 2, T0 + H + 36))
a, b = X(dt.datetime(2026, 11, 23, 15, 50, 25)), X(dt.datetime(2026, 11, 23, 17, 5, 42))
svg.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" class="band"/>' % (a, T0, b - a, H))
svg.append('<text x="%.1f" y="%d" class="mk" text-anchor="middle">PC of the lift</text><text x="%.1f" y="%d" class="mk" text-anchor="middle">changed</text>' % ((a + b) / 2, T0 - 20, (a + b) / 2, T0 - 7))
z = X(dt.datetime(2026, 11, 23, 22, 31))
svg.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" class="ev"/><text x="%.1f" y="%d" class="mk" text-anchor="end">Server update,</text><text x="%.1f" y="%d" class="mk" text-anchor="end">restart 22:31</text>' % (z, z, T0, T0 + H, z + 7, T0 - 20, z + 7, T0 - 7))
z = X(dt.datetime(2026, 11, 24, 7, 15, 40))
svg.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" class="ev"/><text x="%.1f" y="%d" class="mk">Lift switched</text><text x="%.1f" y="%d" class="mk">off and on</text>' % (z, z, T0, T0 + H, z - 8, T0 - 20, z - 8, T0 - 7))
npt = 0
for r, c in C:
    z = t(r["o"]["Angenommen"])
    if z >= d1:
        npt += 1
        svg.append('<circle cx="%.1f" cy="%.1f" r="2.7" class="%s"/>' % (X(z), Y(c["accept"]), "late" if r["new"] else "ok"))
svg.append('<text x="%.1f" y="%.1f" class="lb">%s s</text>' % (X(dt.datetime(2026, 11, 23, 9, 30)), Y(0) - 9, v("accept_old")))
svg.append('<text x="%.1f" y="%.1f" class="lb">%s s</text>' % (X(dt.datetime(2026, 11, 23, 18, 30)), Y(250) + 20, v("accept_new")))
svg.append("</svg>")
CHART = "\n".join(svg)
FIG["chart"] = ("Orders drawn in the chart", npt, "server list, lift log", "accepted on 23 and 24 Nov")

# ---------------- helpers --------------------------------------------------------------------


def table(heads, rows, cls="", num=()):
    o = ['<div class="table-scroll"><table class="%s"><thead><tr>' % cls]
    o += ["<th>%s</th>" % h for h in heads]
    o.append("</tr></thead><tbody>")
    for r in rows:
        o.append("<tr>" + "".join('<td%s>%s</td>' % (' class="num"' if i in num else "", x) for i, x in enumerate(r)) + "</tr>")
    o.append("</tbody></table></div>")
    return "".join(o)


def pill(kind, text):
    return '<span class="status status--%s">%s</span>' % (kind, text)


def code(x):
    return "<code>%s</code>" % E(x)


x = next(r for r in R if r["o"]["Auftrag"] == "TA-49484")
plus = (x["L"]["FAHRT_START"]["t"] + dt.timedelta(seconds=250)).strftime("%H:%M:%S")
hm = lambda s: s[11:]
example = table(["What happens", "Server and laser clock", "Lift clock"], [
    ["The laser pushes tray 118 out", hm(x["w"]["out"]["zeit"]), hm(x["bel"]["zeit"])],
    ["Start time that the server has set", hm(x["o"]["Start ab"]), ""],
    ["The lift's clock reaches the start time, the trip begins", plus + " *", hm(x["L"]["FAHRT_START"]["zeit"])],
    ["The tray is taken away", hm(x["w"]["free"]["zeit"]), hm(x["frei"]["zeit"])],
    ["Trip finished", hm(x["o"]["Fertig gemeldet"]), hm(x["L"]["FERTIG"]["zeit"])]], num=(1, 2))

suspects = table(["Suspect", "What the files show", "Result"], [
    ["Server update FLS 4.18.2, 23 Nov 22:15, restart 22:31", "%s trips were already late before the restart. The server sends its orders with the same lead time as before, in %s directions." % (v("late_before_upd"), v("lead")), pill("good", "Not the cause")],
    ["Switching the lift off and on, 24 Nov", "Clock difference %s s before and %s s after." % (v("re_before"), v("re_after")), pill("good", "Changed nothing")],
    ["Motor, chain, guides", "One trip takes %s s on the old PC and %s s on the new PC (median). No fault E-124." % (v("trip_old"), v("trip_new")), pill("good", "No sign")],
    ["Light barriers", "No fault E-109 in any log.", pill("good", "No sign")],
    ["Connection between server and lift", "Every order is accepted within %s s. No fault E-131." % v("acc").split(" ")[-1], pill("good", "No sign")],
    ["New colleague at the laser", "The bending press and the welding place wait just as much longer as the laser.", pill("good", "Not the cause")]])

rules = table(["No.", "As the files write it", "Read as", "Touches", "Why I propose it", "Limit"],
              [[str(r[0]), E(r[2]), E(r[3]), E(r[4].replace("1317", "1,317").replace("3288", "3,288").replace("1969", "1,969")), E(r[5]), E(r[6])] for r in RULES])


def cover(rows, key="t"):
    return rows[0][key].strftime("%d.%m. %H:%M"), rows[-1][key].strftime("%d.%m. %H:%M")


srv = sorted(t(r[k]) for r in J["fls"] for k in ("Gesendet", "Angenommen", "Fertig gemeldet") if r[k])
src_rows = [["Lift log, %s files" % v("logs"), J["lift"][0]["t"].strftime("%d.%m. %H:%M"), J["lift"][-1]["t"].strftime("%d.%m. %H:%M") + " (lift clock)", "%s" % v("lift_lines"), pill("critical", "Clock 4:10 behind since 23 Nov")],
            ["Computer list", "", "as of 02.11.", v("pcs"), pill("warn", "Older than the PC change")],
            ["Chat of the shift leaders", "16.11. 13:46", "24.11. 09:31", v("chat"), pill("warn", "Ends at 09:31")],
            ["Maintenance list", "14.07.", "24.11. (no clock times)", v("maint"), pill("warn", "Dates only")],
            ["Server list (FLS), 2 files", srv[0].strftime("%d.%m. %H:%M"), srv[-1].strftime("%d.%m. %H:%M"), v("n"), pill("good", "Covers the period")]]
for p, nm in (("LASER1", "Laser, 2 files"), ("KANT2", "Bending press, 2 files"), ("SCHWEISS1", "Welding place, 2 files")):
    w = [r for r in J["wp"] if r["platz"] == p]
    src_rows.append([nm, w[0]["t"].strftime("%d.%m. %H:%M"), w[-1]["t"].strftime("%d.%m. %H:%M"), v("wp_" + p), pill("good", "Covers the period")])
src_rows += [["Service report Ohlwein", "23.11. 15:42", "23.11. 17:20", "1 page", pill("good", "Read in full")],
             ["Change list FLS", "06.10.", "23.11. 22:31", v("flschg"), pill("good", "Read in full")],
             ["Handbook LiftControl 3.2", "", "2021", "2 pages", pill("warn", "Extract only")]]
sources = table(["Source", "First entry", "Last entry", "Lines", "State"], src_rows, num=(1, 2, 3))

fits = table(["What", "Result"], [
    ["Order number, server list and lift log", "%s of %s. None is missing on either side, none is used twice." % (v("both"), v("n"))],
    ["Tray, from, to, start time", "The same in both files for all %s transports." % v("same_tray")],
    ["Shelf place", "All %s pick-ups happen where the lift had last put the tray down." % v("picks")],
    ["Laser, bending press, welding place", "All %s lines find their transport." % v("wp_used")],
    ["Clocks until the PC change", "Server, lift and workplaces agree within 2 s."],
    ["Fault E-117 on 18 Nov", "The same in lift log, server list, chat and maintenance list: tray 113 from shelf place 2-11. %s transports came late." % v("overdue_old")],
    ["PC change on 23 Nov", "Chat, service report, maintenance list and lift log agree. The five test trips are in the report and in the log."],
    ["Weekend 21 and 22 Nov", "No logs, and no orders either."]])

od = re.search(r"(\d+) to (\d+) s", FIG["overdue_old"][3])
nofit = table(["What", "What the files say", "What it means"], [
    ["<strong>Clock of the lift</strong>", "From the start of the new PC on 23 Nov (16:48:10 in the lift log) %s s behind the server and all three workplaces. It touches %s transports." % (v("offset"), v("new")), "See section 1."],
    ["<strong>Computer list</strong>", "It names a lift PC from 2021 that takes its time from srv-fls.", "Out of date since 23 Nov: new PC, clock set by hand."],
    ["<strong>Mark for late transports</strong>", "The server marked %s transports on 18 Nov as %s (%d to %d minutes late). It marked %s of the %s late ones since the PC change (%s minutes)." % (v("overdue_old"), code("ueberfaellig"), round(int(od.group(1)) / 60), round(int(od.group(2)) / 60), "none" if FIG["overdue_new"][1] == 0 else v("overdue_new"), v("new_done"), v("late_new_min")), "The server list gives no sign of this delay. The limit for the mark is not in the files."],
    ["<strong>Work at the lift on 24 Nov</strong>", "Chat and maintenance list: motor, chain, switches and light barriers checked, light barrier cleaned. Lift log: %s change to hand or service mode on that day." % ("no" if FIG["mode24"][1] == 0 else v("mode24")), "Please ask how the lift was secured."],
    ["<strong>\"Is it the update?\"</strong> (chat, 24 Nov 08:43)", "The delay began with the first order at 17:05 on 23 Nov, the server was restarted at 22:31.", "The files do not support it."],
    ["<strong>\"Test run without finding\"</strong> (service report)", "The five test trips ran in hand mode, without order and start time.", "The test could not show the delay."]])

miss_txt = "; ".join("%s %s tray %s (%s)" % (m[0]["zeit"][:16], {"LASER1": "laser", "KANT2": "bending press", "SCHWEISS1": "welding place"}[m[0]["platz"]], m[0]["k"], m[1]) for m in sorted(MISS, key=lambda m: m[0]["t"]))
cannot = table(["What", "How many", "Why", "Missing file, and who should have it"], [
    ["Production order of a transport", v("fa") + " transports", "No file names it. In the list it is derived by place, tray and sequence in time (rule 5).", "<strong>List of production orders per tray or transport</strong> from the FLS (IT)"],
    ["Parts and quantity on a tray", v("fa_distinct") + " production orders", "The workplace files hold only the number.", "<strong>Production order list</strong> from the FLS (IT)"],
    ["Where the old lift PC got its time, and what is set on the new one", "", "The settings are not in the folder.", "<strong>Settings backup of 23 Nov</strong>, time settings of the new PC and the full chapter 8 of the handbook (Ohlwein); open connections of the lift PC (IT)"],
    ["Error of the hall clock", "", "No file shows it.", "No file. Compare it with your server time."],
    ["Transports not finished: TA-49636, TA-49637", v("res:Lift clock 4:10 behind, still open"), "The files end before these trips do.", "<strong>New export</strong> of server list and lift log"],
    ["Workplace lines without a line in the lift log", v("miss"), "The lift's program was off. " + E(miss_txt) + ".", "None. It was not recorded."],
    ["Trips by hand", v("hand"), "The log names no order and no tray.", "None needed: the service report explains them."],
    ["Stock of the shelf on 16 Nov", v("firsts") + " trays", "For the first pick-up of each tray there is no earlier line.", "<strong>Stock list of the shelf</strong>, 16 Nov 06:00"],
    ["Order numbers that no file uses", v("gaps"), "Between 47011 and 49642. Server and lift leave out the same numbers, so nothing was lost between them.", "<strong>Full order list</strong> of the FLS: other areas, or deleted orders?"],
    ["Everything after 09:31 on 24 Nov", "", "No chat line, no ticket, no answer from Ohlwein.", "<strong>Newer chat export, IT ticket</strong>"]], num=(1,))

classes = table(["Type", "How many", "Example", "With your yes", "Meaning"], [
    ["Different periods (class 7), checked first", "0", "All machine files run from 16 Nov 06:03 to 24 Nov, 13:12 to 13:25.", "No fix needed.", "No transport is missing because of a file that ends early. %s are only not finished yet." % v("res:Lift clock 4:10 behind, still open")],
    ["Different spelling (class 2)", v("n") + " transports", code("TA-47011") + " and " + code("ID=47011") + "; " + code("K109") + " and " + code("109"), "All %s count as joined (rules 1 and 2)." % v("n"), "Two programs write the same number differently."],
    ["Leading zero (class 3)", "%s transports, %s trays" % (v("n"), v("trays")), code("LHM=0109") + " and " + code("109"), "All %s count as joined (rule 3)." % v("n"), "The lift writes tray numbers with four digits."],
    ["Record without a partner (class 1)", v("hand") + " trips by hand", code("23.11.2026 16:51:47;FAHRT_HAND;;;nach 1-01"), "No automatic fix. It is a question, not a spelling.", "Test trips of the technician."],
    ["One-sided, but another file shows that it happened (class 6)", v("miss") + " lines", E("23.11.2026 16:03:33;SCHWEISS1;117;Kassette ausgeschoben"), "No automatic fix.", "The lift log has holes while its program is off."],
    ["Revision suffix (4), spaces and capitals (5), double keys (8)", "0", "", "", "Checked in code, none found."],
    ["Outside these types: clock difference", v("new") + " transports", code(x["L"]["AUFTRAG_EIN"]["zeit"]) + " in the lift log, " + code(x["o"]["Angenommen"]) + " in the server list", "One more column with lift time + 250 s (rule 6).", "See section 1."]])

row_no = {r["o"]["Auftrag"]: i + 3 for i, r in enumerate(R)}
y = next(r for r in R if r["o"]["Auftrag"] == "TA-47954")
look = table(["You have", "From", "Search in column", "Hits", "First hit"], [
    [code("ID=47954"), "lift log", "Lift log, Order", v("look1"), "row %d, %s" % (row_no["TA-47954"], code("%s:%d" % (y["L"]["AUFTRAG_EIN"]["file"], y["L"]["AUFTRAG_EIN"]["line"])))],
    [code("LHM=0113"), "lift log", "Lift log, Tray", v("look2"), "row %d, %s" % next((row_no[r["o"]["Auftrag"]], code("%s:%d" % (r["L"]["AUFTRAG_EIN"]["file"], r["L"]["AUFTRAG_EIN"]["line"]))) for r in R if r["L"]["AUFTRAG_EIN"]["lhm"] == "LHM=0113")],
    [code("113"), "workplace file", "Workplace file, Tray", v("look3"), "row %d, %s" % next((row_no[r["o"]["Auftrag"]], code("%s:%d" % (b["file"], b["line"]))) for r in R for b in r["w"].values() if b["k"] == "113")],
    [code("K113"), "server list", "Server list, Tray", v("look4"), "row %d, %s" % next((row_no[r["o"]["Auftrag"]], code("%s:%d" % (r["o"]["file"], r["o"]["line"]))) for r in R if r["o"]["Kassette"] == "K113")]], num=(3,))

fig_rows = [[E(a), E("{:,}".format(b) if isinstance(b, int) else str(b)), E(c), E(d)] for a, b, c, d in FIG.values()]
figures = table(["Figure", "Value", "Computed from", "Filter"], fig_rows, num=(1,))

CSS = """
:root{--ink:#1A1D21;--muted:#5A636C;--paper:#F2F3F5;--paper-raised:#FFFFFF;--line:#D6D9DD;--accent:#1F5C8B;--accent-soft:#E4EDF4;
--good:#2E7248;--good-soft:#E3EFE7;--warn:#A8641A;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7;
--font-display:'IBM Plex Sans Condensed','Arial Narrow',sans-serif;--font-body:'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;--font-mono:'IBM Plex Mono','SF Mono',Consolas,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#E8EAEC;--muted:#A3ACB5;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E}}
:root[data-theme="dark"]{--ink:#E8EAEC;--muted:#A3ACB5;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:1rem/1.5 var(--font-body)}
.page{display:flex;flex-direction:column;gap:1.25rem;max-width:960px;margin:0 auto;padding:2rem 1.5rem}
.panel{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:1.5rem;min-width:0}
.panel.safety{border-left:4px solid var(--critical);background:var(--critical-soft)}
.panel.proposal{border-left:4px solid var(--warn)}
h1{font:600 1.75rem/1.2 var(--font-display);margin:0}
h2{font:600 1.375rem/1.25 var(--font-display);margin:0 0 .75rem}
h3{font:600 1.05rem/1.3 var(--font-body);margin:1.5rem 0 .5rem}
p{margin:0 0 .75rem;max-width:72ch}.meta{color:var(--muted);font-size:.875rem;margin:.35rem 0 0}
.lead{font-size:1.125rem}
ol,ul{margin:0 0 .75rem;padding-left:1.3rem;max-width:72ch}li{margin:.35rem 0}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem}
.stat-figure{font:500 1.75rem/1.1 var(--font-mono);font-variant-numeric:tabular-nums}
.stat-label{font-weight:600;margin-top:.35rem}.stat-context{color:var(--muted);font-size:.875rem;margin:.25rem 0 0}
.table-scroll{overflow-x:auto;margin:.25rem 0 .75rem}
table{border-collapse:collapse;width:100%;font-size:.875rem}
th{text-align:left;color:var(--muted);font-weight:600;padding:.4rem .6rem .4rem 0;border-bottom:1px solid var(--line);vertical-align:bottom}
td{padding:.5rem .6rem .5rem 0;border-bottom:1px solid var(--line);vertical-align:top;min-width:5rem}
td.num{font-family:var(--font-mono);font-variant-numeric:tabular-nums}
code{font-family:var(--font-mono);font-size:.92em}
.status{display:inline-block;padding:.15rem .55rem;border-radius:2px;font:600 .72rem var(--font-body);text-transform:uppercase;letter-spacing:.04em;white-space:nowrap}
.status--good{background:var(--good-soft);color:var(--good)}.status--warn{background:var(--warn-soft);color:var(--warn)}.status--critical{background:var(--critical-soft);color:var(--critical)}
figure{margin:0 0 1rem}figcaption{color:var(--muted);font-size:.875rem;margin-top:.35rem;max-width:80ch}
svg{width:100%;height:auto;min-width:640px;display:block}
.pane{fill:none;stroke:var(--line)}.grid{stroke:var(--line);stroke-width:1}.band{fill:var(--accent-soft)}
.ax{fill:var(--muted);font:11px var(--font-body)}.axb{fill:var(--ink);font:600 12px var(--font-body)}.mk{fill:var(--accent);font:600 11.5px var(--font-body)}
.lb{fill:var(--ink);font:600 13px var(--font-body)}.ev{stroke:var(--accent);stroke-width:1.5;stroke-dasharray:4 3}
.ok{fill:var(--good);opacity:.75}.late{fill:var(--critical);opacity:.75}
summary{cursor:pointer;font-weight:600}.page-footer{color:var(--muted);font-size:.75rem}
@media print{body{background:#fff}.panel{break-inside:avoid-page;border-color:#bbb}.page{max-width:none;padding:0}}
"""

page = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lift in the sheet metal hall: what the files say</title><style>%(css)s</style></head><body><div class="page">
<header><h1>Lift in the sheet metal hall: what the files say</h1>
<p class="meta">Transports from 16 to 24 November 2026 &middot; lift PLB-21-0447 &middot; generated 24 November 2026, 13:40 &middot; built from exported files, not live</p></header>

<section class="panel"><h2>In short</h2>
<p class="lead"><strong>Look first at the clock of the lift's new PC.</strong></p>
<p>The PC of the lift was changed on 23 November. Since then its clock runs %(offset)s seconds (4&nbsp;min&nbsp;10&nbsp;s) behind your server and the PCs at the laser, the bending press and the welding place. The lift begins a trip only when its own clock reaches the start time that the server sends (handbook 3.2). So it waits a good four minutes before every trip. The lamp stays green, because for the lift nothing is wrong.</p>
<p>The list with all %(n)s transports is in <code>%(xl)s</code>, in the same folder. Nothing was corrected.</p></section>

<section class="panel safety"><h2>Tell the hall now</h2>
<p>A lift that stands still with a green lamp is waiting for its clock. <strong>It starts again by itself.</strong> Nobody should reach in or clean anything there unless the lift is secured.</p>
<p>On 24 November, maintenance looked at motor, chain, limit switches and light barriers, and the light barrier was cleaned. The lift log shows no change to hand or service mode on that day. Between the restart and the chat line of 08:41 the lift made %(trips24)s trips, with no pause longer than %(pause24)s minutes. The files do not show how the lift was secured. Please ask.</p></section>

<section class="panel proposal"><h2>DECISION REQUIRED: APPROVE OR REJECT</h2>
<p>To put the files side by side, I had to read different spellings as the same thing. Each rule below waits for your yes. Until then the lines stand side by side in the list and are marked as proposed.</p>
%(rules)s
<p><strong>If you say yes</strong> to 1 to 5, the lines count as joined. Yes to 6 adds one more column with the lift time + 250 s. It changes only the list, not the clock of the lift. <strong>If you say no</strong>, everything stays as it is now. The original spelling and the original times stay in the list either way.</p>
<p><strong>Please answer</strong> yes or no for each number, and tell me which name to record.</p></section>

<section class="panel freshness"><h2>Sources</h2>%(sources)s
<p>The machine files cover the same period, so they can be compared. No file names a time zone.</p></section>

<section class="tiles">
<div class="panel"><div class="stat-figure">%(n)s</div><div class="stat-label">Transports, one line each</div><p class="stat-context">All %(both)s are in the server list and in the lift log.</p></div>
<div class="panel"><div class="stat-figure">4:10 min</div><div class="stat-label">Lift clock behind since 23 November</div><p class="stat-context">Before the PC change: at most 2 seconds apart.</p></div>
<div class="panel"><div class="stat-figure">%(late_new_250)s / %(new_done)s</div><div class="stat-label">Trips since then that came late</div><p class="stat-context">Finished %(late_new_min)s minutes after the start time. Before, the median was 1 minute.</p></div>
<div class="panel"><div class="stat-figure">%(miss)s</div><div class="stat-label">Workplace lines the lift log does not have</div><p class="stat-context">The lift's program was off at these moments.</p></div>
</section>

<section class="panel"><h2>1 What to look at first: the clock of the lift</h2>
<figure><div class="table-scroll">%(chart)s</div>
<figcaption>Server time minus lift time when the lift accepts an order, one point per order, %(chart_n)s orders. The gap of 4&nbsp;min&nbsp;10&nbsp;s opens with the PC change, hours before the server update. It stays the same after the lift was switched off and on.</figcaption></figure>
<h3>One trip as an example</h3>
<p>TA-49484 on 24 November. This is the trip behind the chat line of 06:38: "Lift steht und die Kassette liegt am Laser. Lampe grün. Nach paar Minuten fährt er dann doch??"</p>
%(example)s
<p class="meta">* Calculated: lift time + 250 s. All other times are as the files write them. On its own clock the lift began this trip to the second on time.</p>
<h3>What it costs</h3>
<p>A tray change (old tray out until next tray in) now takes %(cn1)s minutes at the laser, %(cn2)s at the bending press and %(cn3)s at the welding place. Before it was %(co1)s, %(co2)s and %(co3)s (medians). Since 17:04 on 23 November that makes %(chg_n)s tray changes, each %(offset)s s longer: about %(chg_h)s hours of extra waiting at the three places together.</p>
<h3>Other suspects</h3>
%(suspects)s
<h3>What to do, in this order</h3>
<ol>
<li><strong>Compare the hall clock with your server time and with a phone.</strong> It takes a minute and needs no access. The technician set the new PC by the hall clock (service report, step 3). If the hall clock is about four minutes slow, the source is found.</li>
<li><strong>Check whether the lift PC can get its time from srv-fls.</strong> Your computer list says the old PC did. In the handbook (8.4) this is an option that is off from the factory. The service report does not name it among the things loaded back. It also says that only the connection to the FLS is open in your network.</li>
<li><strong>Ask Ohlwein to set the clock and to switch on the time sync with srv-fls.</strong> Only Ohlwein has access to this PC. Nobody answered at 07:10 on 24 November. Nobody should be at the lift when the clock is set forward: trips that are waiting are then due and can start at once.</li>
<li><strong>Check the result.</strong> Export the server list and the lift log again. For the next orders, <code>Angenommen</code> and <code>AUFTRAG_EIN</code> must be 0 to 1 second apart, as they were until the PC change.</li>
<li><strong>Update the computer list:</strong> new PC, date, and where it gets its time.</li>
</ol>
<p>That the hall clock is wrong and that the time sync is off are my conclusions from the files. No file says so directly. Steps 1 to 3 settle it.</p></section>

<section class="panel"><h2>2 What fits together</h2>%(fits)s</section>
<section class="panel"><h2>3 What does not fit</h2>%(nofit)s</section>
<section class="panel"><h2>4 What I cannot match, and which file is missing</h2>%(cannot)s</section>
<section class="panel"><h2>5 Findings by type</h2>%(classes)s</section>
<section class="panel"><h2>6 Find a line by the number in your file</h2>
<p>The list keeps every number as its file writes it. So you can search with the spelling you have in front of you.</p>%(look)s</section>
<section class="panel"><h2>7 How this was made</h2>
<p>Nothing was changed: not in your files, not at the lift, not on the server. %(checked)s values of the list were compared with their raw line, with no difference. All %(rawlines)s data lines are in the Excel file exactly once: on a transport, or in the sheet with lift lines that belong to none.</p>
<p>The chat and the maintenance list name no transport numbers. Their lines stand beside a transport by time only. What people wrote is in the sheet "Notes by people", with what the machine files show at that time.</p>
<p>The programs and what they printed are in the folder <code>scratch</code>, so others can run them again. No plant setup was on file, so all names and spellings come from your files. The folder holds no ERP, stock, quality or planning files. The plugin's standard dataset was therefore not built, and the list has its own layout with one line per transport.</p>
<details><summary>All figures, with source and filter (%(nfig)s)</summary>%(figures)s</details></section>
<footer class="page-footer">Generated by <strong>data-consolidate</strong>, Claude for Manufacturing</footer>
</div></body></html>
"""
vals = dict(css=CSS, xl=XL, rules=rules, sources=sources, chart=CHART, example=example, suspects=suspects, fits=fits, nofit=nofit, cannot=cannot, classes=classes, look=look,
            figures=figures, nfig=len(FIG), chart_n=npt,
            cn1=v("chg_new_LASER1"), cn2=v("chg_new_KANT2"), cn3=v("chg_new_SCHWEISS1"), co1=v("chg_old_LASER1"), co2=v("chg_old_KANT2"), co3=v("chg_old_SCHWEISS1"))
for k in ("n", "both", "offset", "trips24", "pause24", "late_new_250", "new_done", "miss", "late_new_min", "chg_n", "chg_h", "checked", "rawlines"):
    vals[k] = v(k)
open(OUT, "w", encoding="utf-8").write(page % vals)
print("written", OUT, len(page % vals), "characters,", len(FIG), "figures, points in chart", npt)
