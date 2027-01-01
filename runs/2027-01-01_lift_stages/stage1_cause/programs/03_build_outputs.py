"""Build the report (HTML) and the downtime record (YAML) from figures.json and the two source files.

Run again with:
    cd /srv/desk/s/scratch && python3 02_timeline_and_checks.py > 02_timeline_and_checks.txt \
        && python3 03_build_outputs.py | tee 03_build_outputs.txt
"""
import html
import json
import pathlib
import re

import openpyxl

HERE = pathlib.Path(__file__).parent
BASE = pathlib.Path("/srv/desk/s/Factory_files")
OUT = BASE / "results"
REPORT = OUT / "lift-diagnosis-2026-11-24.html"
RECORD = OUT / "lift-downtime-record-2026-11-24.yaml"

F = {k: v["value"] for k, v in json.load(open(HERE / "figures.json", encoding="utf-8")).items()}
HOW = {k: v["how"] for k, v in json.load(open(HERE / "figures.json", encoding="utf-8")).items()}

chat = {}
for n, line in enumerate((BASE / "Shift leaders" / "Teams-Export_Schichtuebergabe_Blech.txt").read_text("utf-8-sig").splitlines(), 1):
    m = re.match(r"\[(\d\d)\.(\d\d)\.\d{4} (\d\d:\d\d)\] ([^:]+): (.*)$", line)
    if m:
        chat[n] = {"day": int(m.group(1)), "time": m.group(3), "who": m.group(4), "text": m.group(5)}
ws = openpyxl.load_workbook(BASE / "Maintenance" / "Wartungsliste_2026_Lift.xlsx").active
rows = {r: [c.value for c in ws[r]] for r in range(2, ws.max_row + 1)}

e = html.escape
DAY = {18: "Wed 18 Nov", 19: "Thu 19 Nov", 20: "Fri 20 Nov", 23: "Mon 23 Nov", 24: "Tue 24 Nov"}


def c(n, english, mark=""):
    m = chat[n]
    return (DAY[m["day"]], m["time"], {"Schichtltg. Früh": "early shift", "Schichtltg. Spät": "late shift",
            "Instandhaltung": "maintenance"}[m["who"]], mark, english, m["text"])


def l(r, english, mark=""):
    v = rows[r]
    return (DAY[int(v[0][:2])], "", "list row %d, %s" % (r, v[3]), mark, english, v[2] + (" | " + v[5] if v[5] else ""))


TIMELINE = [
    c(5, "Lift red!! Tray hangs crooked. Maintenance is coming"),
    l(4, "Red lamp, E-117: tray lay crooked on the fork, straightened. Stop at compartment 2-11 straightened"),
    c(7, "Light barrier at the laser was dirty, has been cleaned"),
    l(5, "Light barrier at the laser weak, reflector cleaned. Signal good again"),
    c(8, "From Monday a new colleague at the laser, still being trained"),
    c(9, "This afternoon the maker of the lift comes, new computer", "swap"),
    c(10, "Lift is blocked until about 17:00, trays stay where they are until then", "swap"),
    c(11, "Lift runs again, technician has left", "swap"),
    l(6, "Control computer replaced. Test run good, report enclosed", "swap"),
    c(12, "Lift is somehow slow today, bending press is waiting all the time", "trouble"),
    c(13, "red lamp?"),
    c(14, "no, green", "trouble"),
    c(15, "Backlog at the welding place, laser did not keep up either. Please have a look tomorrow", "trouble"),
    c(16, "Lift stands and the tray is at the laser. Lamp green. After a few minutes it drives after all??", "trouble"),
    c(17, "Called the maker, nobody there. Will call back"),
    c(18, "Switched the lift off and on", "tried"),
    c(19, "Did not help, again", "trouble"),
    l(7, "Stands at times, no fault shown. Switched off and on again. No change", "tried"),
    c(20, "Maintenance finds nothing. Light barrier cleaned once more", "tried"),
    l(8, "Motor, chain, limit switches, light barriers looked at: in order. Cause not found", "tried"),
    c(21, "Could it be last night's update?"),
    c(22, "Lift stands again, everyone is waiting. IT called, Jens is coming", "trouble"),
]


def timeline_rows():
    out, last = [], None
    for day, time, who, mark, en, de in TIMELINE:
        cls = {"swap": "is-swap", "trouble": "is-trouble"}.get(mark, "")
        out.append('<tr class="%s"><td class="num">%s</td><td class="num">%s</td><td>%s</td><td>%s</td><td>%s <span class="orig" lang="de">%s</span></td></tr>'
                   % (cls, day if day != last else "", time, e(who), mark, e(en), e(de)))
        last = day
    return "\n".join(out)


def figure_rows():
    pick = [
        ("Messages in the chat", "chat_messages", "Lines with a time stamp"),
        ("Age of the last message", "gap_last_message_to_now", "From 09:31 to 13:40 today"),
        ("Rows in the maintenance list", "list_rows", "Rows below the heading"),
        ("Machines in the list", "list_machines", "Different names in the column 'Anlage'"),
        ("Rows with a remark", "rows_with_remark", "Column 'Bemerkung' is not empty"),
        ("Same note on more than one machine", "notes_on_more_than_one_machine", "Rows grouped by their exact text, to find standard phrases"),
        ("Length of the swap, chat", "swap_window_chat", "From 'gesperrt' to 'läuft wieder'"),
        ("Length of the swap, list", "swap_hours_list", "Row 6, column 'Std.'"),
        ("From giving back to the first complaint", "handback_to_first_complaint", "Monday, 17:22 to 19:42"),
        ("Messages before the swap", "messages_before_swap", "Before Monday, 15:47"),
        ("Of these, about a lift that stands or is slow", "hits_before_swap", "Searched for: steht, träge, wartet, warten, schon wieder"),
        ("Such messages after the swap", "hits_after_swap", "Same words: Monday 19:42, today 06:38, 07:52 and 09:31"),
        ("Stops written down today", "standstills_written_down_today", "06:38, 07:52 and 09:31"),
        ("Of these, with a place", "standstills_with_a_place", "06:38, at the laser"),
        ("Messages since the swap with a red lamp", "red_since_swap", "The question at 19:44 does not count"),
        ("Early shift's last message of the day", "handover_early_to_late", "On four days"),
        ("Late shift's last message of the day", "handover_late", "On two days"),
        ("Entries about a release by hand", "mentions_release_by_hand", "Searched for: quittieren, freigeben, Freigabe, Taste, Knopf"),
        ("Entries about network, clock or version", "mentions_IT_words", "Searched for: IP, Netz, Server, Firewall, Uhrzeit, Version"),
    ]
    out = []
    for label, key, how in pick:
        v = F[key]
        v = ", ".join(map(str, v)) if isinstance(v, list) else v
        out.append("<tr><td>%s</td><td class=\"num\">%s</td><td class=\"src\">%s</td></tr>" % (e(label), e(str(v)), e(how)))
    return "\n".join(out)


CSS = """
:root { --ink:#1A1D21; --paper:#F2F3F5; --paper-raised:#FFFFFF; --line:#D6D9DD; --accent:#1F5C8B; --accent-soft:#E4EDF4;
  --good:#2E7248; --good-soft:#E3EFE7; --warn:#A8641A; --warn-soft:#F7EBDA; --critical:#A93226; --critical-soft:#F9E9E7;
  --font-display:'IBM Plex Sans Condensed','Arial Narrow',Arial,sans-serif;
  --font-body:'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;
  --font-mono:'IBM Plex Mono','SF Mono',Consolas,'DejaVu Sans Mono',monospace;
  --text-xs:0.75rem; --text-sm:0.875rem; --text-base:1rem; --text-lg:1.125rem; --text-xl:1.375rem; --text-2xl:1.75rem; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --ink:#E8EAEC; --paper:#15181B; --paper-raised:#1D2126; --line:#2E343A;
  --accent:#6BA8D4; --accent-soft:#1B2C39; --good:#6FBF88; --good-soft:#1B2E22; --warn:#D9A15C; --warn-soft:#33271A; --critical:#DE8378; --critical-soft:#35201E; } }
:root[data-theme="dark"] { --ink:#E8EAEC; --paper:#15181B; --paper-raised:#1D2126; --line:#2E343A; --accent:#6BA8D4; --accent-soft:#1B2C39;
  --good:#6FBF88; --good-soft:#1B2E22; --warn:#D9A15C; --warn-soft:#33271A; --critical:#DE8378; --critical-soft:#35201E; }
* { box-sizing:border-box; }
body { margin:0; background:var(--paper); color:var(--ink); font:400 var(--text-base)/1.5 var(--font-body); }
.page { display:flex; flex-direction:column; gap:1.25rem; max-width:900px; margin:0 auto; padding:2rem 1.5rem; }
h1,h2,h3 { font-family:var(--font-display); font-weight:600; line-height:1.25; margin:0; text-wrap:balance; }
h1 { font-size:var(--text-2xl); } h2 { font-size:var(--text-xl); margin-bottom:0.6rem; } h3 { font-size:var(--text-lg); }
p { margin:0.5rem 0; max-width:72ch; } ul,ol { margin:0.35rem 0; padding-left:1.25rem; } li { margin:0.2rem 0; max-width:72ch; }
.meta,.src { font-size:var(--text-sm); opacity:0.8; } .meta { margin:0.35rem 0 0; }
.panel { background:var(--paper-raised); border:1px solid var(--line); border-radius:4px; padding:1.5rem; min-width:0; }
.panel--safety { border-color:var(--critical); background:var(--critical-soft); }
.panel--safety .lead { font-weight:600; }
.status { display:inline-block; padding:0.15rem 0.55rem; border-radius:2px; font:600 var(--text-xs) var(--font-body); text-transform:uppercase; letter-spacing:0.04em; }
.status--warn { background:var(--warn-soft); color:var(--warn); } .status--critical { background:var(--critical-soft); color:var(--critical); }
.panel--safety .status--critical { background:var(--critical); color:var(--paper-raised); margin-bottom:0.5rem; }
.table-scroll { overflow-x:auto; } table { border-collapse:collapse; width:100%; font-size:var(--text-sm); }
th,td { text-align:left; vertical-align:top; padding:0.45rem 0.7rem 0.45rem 0; border-bottom:1px solid var(--line); }
th { font-weight:600; } td.num { font-family:var(--font-mono); font-variant-numeric:tabular-nums; font-size:0.8125rem; }
.timeline td:nth-child(-n+4) { white-space:nowrap; } .timeline td:first-child,.timeline th:first-child { padding-left:0.5rem; }
.orig { opacity:0.72; font-style:italic; } .steps td:nth-child(2) { width:30%; } .steps td:first-child { padding-left:0.25rem; }
.is-swap { background:var(--accent-soft); } .is-trouble { background:var(--warn-soft); }
.cause { border-top:1px solid var(--line); padding-top:1rem; margin-top:1.1rem; }
.cause h4 { font:600 var(--text-sm) var(--font-body); margin:0.8rem 0 0.1rem; }
.cause .conf { font-size:var(--text-sm); margin:0.15rem 0 0; }
.de { border-left:3px solid var(--accent); padding:0.25rem 0 0.25rem 1rem; margin:0.6rem 0; }
.page-footer { font-size:var(--text-xs); opacity:0.8; }
@media (max-width:640px) { .table-scroll table { min-width:36rem; } .panel { padding:1rem; } .page { padding:1rem 0.75rem; } }
@media print { :root { --text-base:9.5pt; --text-sm:8.5pt; --text-xs:7.5pt; --text-lg:11pt; --text-xl:13pt; --text-2xl:18pt; }
  body { background:#fff; line-height:1.38; } .page { max-width:none; padding:0; gap:0.6rem; } .panel { padding:0.7rem 0.9rem; }
  p,li { max-width:none; } p { margin:0.3rem 0; } li { margin:0.1rem 0; } th,td { padding-top:0.22rem; padding-bottom:0.22rem; } td.num { font-size:8pt; }
  .cause { padding-top:0.55rem; margin-top:0.6rem; } .cause h4 { margin-top:0.4rem; } tr { break-inside:avoid; } h1,h2,h3,h4,.conf { break-after:avoid; }
  @page { size:A4; margin:14mm 14mm; } }
"""

BODY = (HERE / "report_body.html").read_text(encoding="utf-8")
for key in re.findall(r"\{\{(\w+)\}\}", BODY):
    value = {"TIMELINE": timeline_rows, "FIGURES": figure_rows, "RECORD": lambda: RECORD.name}.get(key, lambda: e(str(F[key])))()
    BODY = BODY.replace("{{%s}}" % key, value)
assert "{{" not in BODY

page = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>Why the lift stands still with a green lamp</title>\n<style>%s</style>\n</head>\n<body>%s</body>\n</html>\n" % (CSS, BODY))

record = f"""# Downtime record, contract version 3. Made by the skill breakdown-diagnosis on 2026-11-24.
# Draft: the cause is a proposal until a technician confirms it.
contract_version: 3
site: null  # required, but not named in the files. Fill in before the record is used.
asset_id: LIFT-PUFFERLAGER
asset_id_verbatim: "{rows[7][1]}"
started_at: 2026-11-23T19:42:00+01:00  # first complaint in the shift chat, not the start of the first stop. Local German time, inferred: the export names no zone.
ended_at: null  # not solved at the last entry (24 Nov, 09:31). The lift stands for minutes, runs, and stands again.
duration_minutes: null  # no stop has an end time in the files
reason_code: null  # green lamp, no code shown
reason_text: "{rows[7][2]}"  # maintenance list, row 7
production_wo: null
production_wo_verbatim: null
shift: "Spät"
production_day: 2026-11-23
source_system: breakdown_diagnosis
source_ref: "diagnosis/2026-11-24/LIFT-PUFFERLAGER"

diagnosis_ref: "{REPORT.name}"
leading_cause: "Something on the control computer that Ohlwein put in on 2026-11-23 is different from the old one. What is different is not known."
leading_cause_confidence: medium
cited_work_orders:  # the maintenance list has no job numbers, so rows are cited
  - "Wartungsliste_2026_Lift.xlsx, row 6 (23.11.26)"
  - "Wartungsliste_2026_Lift.xlsx, row 7 (24.11.26)"
  - "Wartungsliste_2026_Lift.xlsx, row 8 (24.11.26)"
safety_flagged: true
safety_reason: "A fault that was cleared by restarting rather than fixed, now repeating: switched off and on at 07:19 on 24 Nov (chat; list row 7), standing again at 07:52 (chat). The lift also drives on by itself after a few minutes with a green lamp (chat, 06:38)."
pm_adjustment_proposed: true
maintenance_wo: null
diagnosis_state: advisory
technician_step: pending
"""

OUT.mkdir(exist_ok=True)
REPORT.write_text(page, encoding="utf-8")
RECORD.write_text(record, encoding="utf-8")
text = re.sub(r"<[^>]+>", " ", BODY)
print("written", REPORT, REPORT.stat().st_size, "bytes,", len(text.split()), "words")
print("written", RECORD, RECORD.stat().st_size, "bytes")
