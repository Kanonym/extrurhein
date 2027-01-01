"""Builds the Excel list and the report about the lift from the two files in Factory_files.

Reads only. The two source files are never written. What a person decided here
(translations, which chat message goes with which maintenance entry, the notes) stands
in the tables below. What can be counted is counted by this program.

Run:  python3 -I build_lift_list.py | tee build_lift_list.txt
"""
import html
import re
from collections import Counter
from datetime import date, datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "Factory_files"
OUT = BASE / "results"
CHAT = BASE / "Shift leaders" / "Teams-Export_Schichtuebergabe_Blech.txt"
MAINT = BASE / "Maintenance" / "Wartungsliste_2026_Lift.xlsx"
XLSX = OUT / "Lift_list_2026-11-24.xlsx"
REPORT = OUT / "Lift_report_2026-11-24.html"
NOW = datetime(2026, 11, 24, 13, 40)            # said by the person
START = date(2026, 11, 16)                      # said by the person: "from 16 November until today"

# ---------------------------------------------------------------- 1. read the two files
MSG = re.compile(r"^\[(\d\d\.\d\d\.\d{4} \d\d:\d\d)\] ([^:]+): (.*)$")
chat = {}                                        # line in the file -> (time, who, text)
for n, line in enumerate(CHAT.read_text(encoding="utf-8").splitlines(), 1):
    m = MSG.match(line)
    if m:
        chat[n] = (datetime.strptime(m[1], "%d.%m.%Y %H:%M"), m[2], m[3])

wb_in = openpyxl.load_workbook(MAINT)
ws_in = wb_in.active
maint = {}                                       # Excel row -> dict, texts as written
for r in range(2, ws_in.max_row + 1):
    d, machine, what, who, hours, remark = (ws_in.cell(r, c).value for c in range(1, 7))
    maint[r] = dict(date_text=d, date=datetime.strptime(d, "%d.%m.%y").date(), machine=machine,
                    what=what, who=who, hours_text=hours, hours=float(hours.replace(",", ".")),
                    remark=remark)
saved_utc = wb_in.properties.modified

# ---------------------------------------------------------------- 2. translations (by hand)
CHAT_EN = {
    3: "Laser is running, sheets for tomorrow are ready",
    4: "bending press 2 has a new tool in, fits",
    5: "Lift red!! Tray is hanging crooked. Maintenance is coming",
    6: "works again",
    7: "Light barrier at the laser was dirty, has been cleaned",
    8: "from Monday a new colleague at the laser, still being trained",
    9: "this afternoon the manufacturer of the lift is coming, new computer",
    10: "Lift is blocked until about 17:00, trays stay where they are until then",
    11: "lift is running again, technician has left",
    12: "Lift is somehow slow today, bending press keeps waiting",
    13: "red lamp?",
    14: "no, green",
    15: "Backlog at the welding place, laser could not keep up either. please have a look tomorrow",
    16: "Lift stands and the tray is lying at the laser. Lamp green. After a few minutes it does move after all??",
    17: "called the manufacturer, nobody there. will call back",
    18: "Switched the lift off and on",
    19: "did not help, again already",
    20: "Maintenance finds nothing. Light barrier cleaned once more",
    21: "could it be the update from yesterday evening?",
    22: "Lift stands again, everyone is waiting. IT called, Jens is coming",
}
WHO_EN = {"Schichtltg. Früh": "Shift leader, early shift", "Schichtltg. Spät": "Shift leader, late shift",
          "Instandhaltung": "Maintenance"}
MAINT_EN = {
    2: ("Chain re-tensioned, guides greased", ""),
    3: ("Control cabinet: new filter mat", ""),
    4: ("Red lamp, E-117: tray lay crooked on the fork, aligned", "Stop at slot 2-11 straightened"),
    5: ("Light barrier at the laser weak, reflector cleaned", "Signal good again"),
    6: ("Control PC replaced", "Test run good, report is enclosed"),
    7: ("Stands at times, no fault. Switched off and on again", "no change"),
    8: ("Motor, chain, limit switches, light barriers looked at: in order", "Cause not found"),
}

# ---------------------------------------------------------------- 3. figures the texts need
def minutes(a, b):
    return int((chat[b][0] - chat[a][0]).total_seconds() // 60)


def hm(mins):
    return f"{mins // 60} h {mins % 60:02d} min" if mins >= 60 else f"{mins} min"


t_red = minutes(5, 6)                 # 18 Nov: red lamp -> works again
t_block = minutes(10, 11)             # 23 Nov: blocked -> running again
t_slow = minutes(11, 12)              # 23 Nov: running again -> slow
last_msg = max(t for t, _, _ in chat.values())
age_chat = int((NOW - last_msg).total_seconds() // 60)
saved_local = "10:20"                 # 09:20 UTC is 10:20 in Germany in November
assert saved_utc == datetime(2026, 11, 24, 9, 20)

# ---------------------------------------------------------------- 4. the list: one line per event
FIT, PART, ONLY, NOT = "Fits (proposed)", "Fits in part (proposed)", "Only in the chat", "Not about the lift"
TL, FL, TO, RP = "Transport list", "Fault list", "Transport orders", "Ohlwein's report"
E = [  # chat lines, maintenance rows, what happened, what the maintenance list says, fit, open points, which transport, missing
    dict(c=[3], m=[], what="Handover note about the laser", ml="Nothing", fit=NOT, open="–", tr="–", miss=[]),
    dict(c=[4], m=[], what="New tool in bending press 2", ml="Nothing", fit=NOT, open="–", tr="–", miss=[]),
    dict(c=[5, 6], m=[4], what="Lift stops: red lamp, tray crooked",
         ml="Red lamp, E-117: tray lay crooked on the fork, aligned. Kö, 0.5 h. Remark: stop at slot 2-11 straightened.",
         fit=FIT, open=f"{t_red} minutes in the chat, 0.5 h in the maintenance list. Only the maintenance list names the fault number and the slot.",
         tr="Not named. Clue: slot 2-11", miss=[TL, FL]),
    dict(c=[7], m=[5], what="Light barrier at the laser cleaned",
         ml="Light barrier at the laser weak, reflector cleaned. Ha, 0.5 h. Remark: signal good again.",
         fit=FIT, open="Nothing open.", tr="–", miss=[]),
    dict(c=[8], m=[], what="New colleague at the laser announced for Monday", ml="Nothing", fit=ONLY,
         open="Not a fault. But it is the same Monday on which the control PC was replaced: two changes on one day.", tr="–", miss=[]),
    dict(c=[9, 10, 11], m=[6], what="Control PC replaced, lift blocked",
         ml="Control PC replaced. Ohlwein, 1.5 h. Remark: test run good, report is enclosed.",
         fit=FIT, open=f"{t_block} minutes in the chat, 1.5 h in the maintenance list. The report that is called \"enclosed\" is not in the folder.",
         tr="Not named. Trays stayed where they were", miss=[RP, TL]),
    dict(c=[12, 13, 14], m=[], what="Lift slow, bending press keeps waiting, lamp green",
         ml="Nothing about the evening. For this day it only says \"test run good\" (row 6).",
         fit=ONLY, open=f"Test run good, and {hm(t_slow)} after the lift ran again it is reported as slow. Maintenance asked about it in the chat but made no entry.",
         tr="Not named. Clue: trays for the bending press", miss=[TL, TO, RP]),
    dict(c=[15], m=[], what="Backlog at the welding place", ml="Nothing", fit=ONLY,
         open="The message does not mention the lift. The laser could not keep up either, so the lift need not be the only reason.", tr="Not clear whether the lift is the reason", miss=[TL, TO]),
    dict(c=[16], m=[7], what="Lift stands, tray lies at the laser, lamp green",
         ml="Stands at times, no fault. (Part of row 7, no time given.)", fit=FIT,
         open="The message does not say when the stop began. It lasted \"a few minutes\".",
         tr="Not named. Clue: tray at the laser", miss=[TL, FL, TO]),
    dict(c=[17], m=[], what="Manufacturer called, nobody reached", ml="Nothing", fit=ONLY,
         open="Not clear who calls back whom. No answer in the chat up to 09:31.", tr="–", miss=[]),
    dict(c=[18], m=[7], what="Lift switched off and on",
         ml="Switched off and on again. Kö, 0.1 h. (Part of row 7, no time given.)", fit=FIT, open="Nothing open.", tr="–", miss=[]),
    dict(c=[19], m=[7], what="Lift stands again",
         ml="Remark: no change. (Part of row 7, no time given.)", fit=FIT,
         open="The message does not name the colour of the lamp.", tr="Not named", miss=[TL, FL, TO]),
    dict(c=[20], m=[8], what="Maintenance looks for the cause and finds nothing",
         ml="Motor, chain, limit switches, light barriers looked at: in order. Kö, 0.5 h. Remark: cause not found.",
         fit=PART, open="Chat: light barrier cleaned once more. Maintenance list: only looked at, in order. Was it dirty again?", tr="–", miss=[]),
    dict(c=[21], m=[], what="Question of the shift leader: is it the update?",
         ml="Nothing about an update. For 23 November it says \"control PC replaced\" (row 6).", fit=ONLY,
         open="A guess, not a finding. Open: only a new PC, or also a new program and new settings?", tr="–", miss=[RP]),
    dict(c=[22], m=[], what="Lift stands again, everyone waits, IT is called", ml="Nothing", fit=ONLY,
         open=f"No entry, although the maintenance list was saved later (today, {saved_local}). The message does not name the colour of the lamp.",
         tr="Not named", miss=[TL, FL, TO]),
]
for no, e in enumerate(E, 1):
    e["no"] = no
    ts = [chat[n][0] for n in e["c"]]
    e["date"] = ts[0].date()
    a, b = f"{ts[0]:%H:%M}", f"{ts[-1]:%H:%M}"
    e["time"] = a if a == b else f"{a} to {b}"
    e["chat_en"] = "\n".join(f"{chat[n][0]:%H:%M} {'Maintenance: ' if chat[n][1] == 'Instandhaltung' else ''}{CHAT_EN[n]}" for n in e["c"])
    src = f"Chat line{'s' if len(e['c']) > 1 else ''} {', '.join(map(str, e['c']))}"
    if e["m"]:
        src += f"\nMaintenance row {', '.join(map(str, e['m']))}"
    e["src"] = src

# ---------------------------------------------------------------- 5. checks: nothing lost, nothing twice, days agree
used = [n for e in E for n in e["c"]]
assert sorted(used) == sorted(chat), "a chat message is missing in the list or is in it twice"
in_period = [r for r, v in maint.items() if START <= v["date"] <= NOW.date()]
older = [r for r, v in maint.items() if v["date"] < START]
assert {r for e in E for r in e["m"]} == set(in_period), "a maintenance entry of the period is not in the list"
for e in E:
    assert all(maint[r]["date"] == e["date"] for r in e["m"]), "a pair with two different days"
assert set(CHAT_EN) == set(chat) and set(MAINT_EN) == set(maint)
assert NOW.strftime("%A") == "Tuesday" and chat[9][0].strftime("%A") == "Monday"

count = Counter(e["fit"] for e in E)
n_paired_msgs = sum(len(e["c"]) for e in E if e["fit"] in (FIT, PART))
n_only_msgs = sum(len(e["c"]) for e in E if e["fit"] == ONLY)
n_not_msgs = sum(len(e["c"]) for e in E if e["fit"] == NOT)
n_hit = sum(1 for e in E if e["tr"].startswith("Not named"))
texts = [t for _, _, t in chat.values()] + [v["what"] for v in maint.values()] + [v["remark"] or "" for v in maint.values()]
n_transport = sum(1 for t in texts if re.search(r"transport|fahrt|auftrag|order|kassette\w*\s*(nr\.?)?\s*\d", t, re.I))
assert n_transport == 0
stops_today = [n for n in (16, 19, 22)]
MISSING = [
    dict(name="Transport list of the lift", pill="Missing",
         short=TL, period="16 Nov to now. Old control PC: until 23 Nov, about 15:47. New control PC: since 23 Nov, 17:22",
         must="One row per transport: number, tray, from, to, ordered, started, finished, status",
         why="With this file you get one line per transport. It also shows which transport was hit at each stop.",
         ask="New PC: the PC itself. Old PC: Ohlwein, or whoever has it now",
         proof="Neither file mentions such a list. Ohlwein can tell you whether the lift keeps one."),
    dict(name="Ohlwein's report of 23 November", pill="Missing",
         short=RP, period="23 Nov",
         must="What was changed: PC, program version, settings before and after. What was carried over from the old PC. How the test run was done",
         why="It should show whether only the PC is new or also the program and the settings.",
         ask="Maintenance first, then Ohlwein",
         proof="It exists: the maintenance list says \"Bericht liegt bei\" (report is enclosed), row 6."),
    dict(name="Fault list of the lift", pill="Missing",
         short=FL, period="16 Nov to now, old and new control PC",
         must="Time, fault number, text, when it was cleared",
         why="It should show E-117 on 18 Nov, and whether the lift noted anything while it stood with a green lamp.",
         ask="Same place as the transport list",
         proof="The lift numbers its faults (E-117, row 4). So a list is likely, but neither file mentions one."),
    dict(name="Transport orders with the time they were sent", pill="Missing",
         short=TO, period="16 Nov to now",
         must="Order number, tray, from, to, time sent, from the system or screen that calls the lift",
         why="It separates two cases: the lift was late, or the order came late.",
         ask="You in IT. The files do not say what calls the lift",
         proof="Neither file mentions it."),
]
for m in MISSING:
    m["lines"] = [e["no"] for e in E if m["short"] in e["miss"]]

FIG = [
    ("Files in the folder", "2", "Factory_files", "all files outside results"),
    ("Chat messages", str(len(chat)), "Chat", "lines that start with [date time]"),
    ("First and last message", f"{min(t for t, _, _ in chat.values()):%d %b %H:%M}, {last_msg:%d %b %H:%M}", "Chat", "smallest and largest time"),
    ("Age of the last message at 13:40", hm(age_chat), "Chat", "13:40 minus 09:31"),
    ("Maintenance entries", f"{len(maint)}: {len(in_period)} since 16 Nov, {len(older)} older", "Maintenance list", "rows with a date, split at 16 Nov"),
    ("Transport, order or tray numbers in the texts", str(n_transport), "both", "search for Transport, Fahrt, Auftrag, Order, Kassette + number in all message, work and remark texts"),
    ("Lines in the list", f"{len(E)} = {count[FIT]} fit + {count[PART]} in part + {count[ONLY]} only in the chat + {count[NOT]} not about the lift", "Excel list", "column \"Do the two files fit?\""),
    ("Chat messages by partner", f"{len(chat)} = {n_paired_msgs} with a partner + {n_only_msgs} without + {n_not_msgs} not about the lift", "Excel list", "messages behind the lines above"),
    ("Maintenance entries with a partner", f"{len(in_period)} of {len(in_period)}", "Excel list", "entries since 16 Nov that stand in a line with a message"),
    ("18 Nov, red lamp until it works again", f"{t_red} min (maintenance list: 0.5 h)", "both", "10:14 to 10:35, row 4"),
    ("23 Nov, blocked until it runs again", f"{t_block} min (maintenance list: 1.5 h)", "both", "15:47 to 17:22, row 6"),
    ("23 Nov, from \"runs again\" to \"slow\"", hm(t_slow), "Chat", "17:22 to 19:42"),
    ("Messages today that say the lift stands", f"{len(stops_today)}: " + ", ".join(f"{chat[n][0]:%H:%M}" for n in stops_today), "Chat", "lines 16, 19, 22"),
    ("Lines in which a tray or transport was hit but is not named", str(n_hit), "Excel list", "column \"Which transport?\" starts with \"Not named\""),
    ("Missing files", str(len(MISSING)), "Excel list", "tab \"Missing files\""),
]
assert count[FIT] + count[PART] + count[ONLY] + count[NOT] == len(E)
assert n_paired_msgs + n_only_msgs + n_not_msgs == len(chat)

print("FIGURES")
for name, val, src, how in FIG:
    print(f"- {name}: {val}   [{src}; {how}]")
print("\nTHE LIST")
for e in E:
    print(f"{e['no']:2} | {e['date']:%a %d %b} | {e['time']:14} | {e['fit']:24} | {e['what']} | {e['src'].replace(chr(10), ' + ')}")
print("\nMISSING FILES")
for m in MISSING:
    print(f"- {m['name']}: needed for lines {m['lines']}")

# ---------------------------------------------------------------- 6. Excel
INK, ACCENT, LINE = "1A1D21", "1F5C8B", "D6D9DD"
FILL = {FIT: "E3EFE7", PART: "F7EBDA", ONLY: "E4EDF4", NOT: "F2F3F5"}
thin = Side(style="thin", color=LINE)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
F = lambda **k: Font(name="Arial", size=k.pop("size", 10), color=k.pop("color", INK), **k)
WRAP = Alignment(wrap_text=True, vertical="top", horizontal="left", indent=1)


def est_lines(text, width):
    """How many lines a text needs in a column of this width (Arial 10)."""
    per = max(1, int((width - 2.5) * 1.08))
    return sum(max(1, -(-len(p) // per)) for p in str(text).split("\n"))


def sheet(wb, title, heading, note, cols, rows, freeze, first=False, paper=8):
    ws = wb.active if first else wb.create_sheet()
    ws.title = title
    ws["A1"], ws["A2"] = heading, note
    ws["A1"].font, ws["A2"].font = F(size=14, bold=True), F()
    total = sum(w for _, w in cols)
    last = get_column_letter(len(cols))
    ws.merge_cells(f"A1:{last}1")
    ws.merge_cells(f"A2:{last}2")
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[1].height = 22
    ws.row_dimensions[2].height = 13 * est_lines(note, min(total, 190)) + 6
    for c, (name, w) in enumerate(cols, 1):
        cell = ws.cell(4, c, name)
        cell.font, cell.fill = F(bold=True, color="FFFFFF"), PatternFill("solid", fgColor=ACCENT)
        cell.alignment, cell.border = Alignment(wrap_text=True, vertical="center", horizontal="left", indent=1), BOX
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.row_dimensions[4].height = 13 * max(est_lines(n, w * 0.9) for n, w in cols) + 8
    for r, row in enumerate(rows, 5):
        for c, v in enumerate(row, 1):
            cell = ws.cell(r, c, v)
            cell.font, cell.alignment, cell.border = F(), WRAP, BOX
            if isinstance(v, (date, datetime)):
                cell.number_format = "ddd d mmm yyyy hh:mm" if isinstance(v, datetime) else "ddd d mmm yyyy"
                cell.alignment = Alignment(vertical="top", horizontal="left", indent=1)
            elif isinstance(v, (int, float)):
                cell.alignment = Alignment(vertical="top", horizontal="center")
        ws.row_dimensions[r].height = 13 * max(est_lines(v, w) for v, (_, w) in zip(row, cols) if not isinstance(v, (date, datetime))) + 6
    ws.freeze_panes = freeze
    ws.auto_filter.ref = f"A4:{last}{4 + len(rows)}"
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation, ws.page_setup.paperSize = "landscape", paper
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
    ws.print_title_rows = "4:4"
    ws.oddFooter.center.text = "&A, page &P of &N"
    return ws


wb = openpyxl.Workbook()
wb.properties.creator, wb.properties.title = "Claude", "Lift, sheet metal hall: list of events, 16 to 24 November 2026"
ws = sheet(
    wb, "List", "Lift in the sheet metal hall: one line per event, 16 to 24 November 2026",
    "This is not one line per transport. Neither file names a transport, an order or a tray number. The files that are needed for that are on the tab \"Missing files\".\n"
    "Nothing was corrected. \"Proposed\" means: I paired the two files by day and by what they say, because the maintenance list has no times. It waits for your yes.\n"
    "English texts are my translations. The German originals are on the tabs \"Chat\" and \"Maintenance\".",
    [("No.", 6), ("Day", 18), ("Time in the chat", 16), ("What happened", 27), ("What the shift leaders' chat says", 40),
     ("What the maintenance list says", 40), ("Do the two files fit?", 18), ("What does not fit, or is open", 40),
     ("Which transport?", 23), ("Missing file", 19), ("Found in", 21)],
    [[e["no"], e["date"], e["time"], e["what"], e["chat_en"], e["ml"], e["fit"], e["open"], e["tr"],
      "\n".join(e["miss"]) or "–", e["src"]] for e in E],
    "E5", first=True)
for r, e in enumerate(E, 5):
    ws.cell(r, 7).fill = PatternFill("solid", fgColor=FILL[e["fit"]])
    ws.cell(r, 7).font = F(bold=True)
    ws.cell(r, 4).font = F(bold=True)
    if e["fit"] == NOT:
        for c in range(1, 12):
            ws.cell(r, c).font = F(color="7A8087")

sheet(wb, "Missing files", "Files that are missing, and what each one must show",
      "Please send the raw exports, unchanged. Note the time that the lift's PC shows and the right time at that moment: if its clock is wrong, the stops cannot be matched.",
      [("No.", 6), ("Missing file", 28), ("Period", 34), ("What must be in it", 42), ("Why it is needed", 42), ("Lines in the list that wait for it", 20),
       ("Where to ask", 30), ("How sure that it exists", 38)],
      [[i, m["name"], m["period"], m["must"], m["why"], ", ".join(map(str, m["lines"])), m["ask"], m["proof"]] for i, m in enumerate(MISSING, 1)],
      "C5")
where = {n: e["no"] for e in E for n in e["c"]}
sheet(wb, "Chat", f"Shift leaders' chat: all {len(chat)} messages, as written",
      "Source: Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt. The file names no time zone. I read the times as local time.",
      [("Line in the file", 11), ("Day and time", 25), ("From", 20), ("Original text", 62), ("English", 62), ("Line in the list", 11), ("Partner in the maintenance list", 22)],
      [[n, t, who, text, CHAT_EN[n], where[n],
        {FIT: "Yes (proposed)", PART: "In part (proposed)", ONLY: "No", NOT: "Not about the lift"}[E[where[n] - 1]["fit"]]]
       for n, (t, who, text) in chat.items()], "D5")
sheet(wb, "Maintenance", f"Maintenance list of the lift: all {len(maint)} entries, as written",
      "Source: Maintenance/Wartungsliste_2026_Lift.xlsx, sheet \"Lift\". The list gives days but no times and no ticket numbers. \"Day\" is my reading of the date as written.",
      [("Row in the file", 10), ("Date as written", 12), ("Day", 18), ("Machine", 18), ("What was done, original", 40), ("What was done, English", 40),
       ("Who", 14), ("Hours as written", 11), ("Remark, original", 28), ("Remark, English", 28), ("Lines in the list", 22)],
      [[r, v["date_text"], v["date"], v["machine"], v["what"], MAINT_EN[r][0], v["who"], v["hours_text"], v["remark"] or "–", MAINT_EN[r][1] or "–",
        ", ".join(str(e["no"]) for e in E if r in e["m"]) or "None: older than 16 November"] for r, v in maint.items()], "D5")
OUT.mkdir(exist_ok=True)
wb.save(XLSX)

# ---------------------------------------------------------------- 7. report (one HTML file, loads nothing from outside)
q = html.escape
de = lambda s: f'<span lang="de">„{q(s)}“</span>'
CSS = """
:root{--ink:#1A1D21;--paper:#F2F3F5;--paper-raised:#FFF;--line:#D6D9DD;--accent:#1F5C8B;--accent-soft:#E4EDF4;--good:#2E7248;--good-soft:#E3EFE7;--warn:#8A4F10;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7;--muted:#555C64;
--display:'IBM Plex Sans Condensed','Arial Narrow',Arial,sans-serif;--body:'IBM Plex Sans','Segoe UI',Arial,sans-serif;--mono:'IBM Plex Mono',Consolas,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;--muted:#A3ABB3}}
:root[data-theme="dark"]{--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;--muted:#A3ABB3}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:400 1rem/1.5 var(--body)}
.page{display:flex;flex-direction:column;gap:1.25rem;max-width:980px;margin:0 auto;padding:2rem 1.5rem}
h1,h2{font-family:var(--display);font-weight:600;line-height:1.2;margin:0}h1{font-size:1.9rem}h2{font-size:1.35rem;margin-bottom:.6rem}
.meta{margin:.35rem 0 0;color:var(--muted);font-size:.9rem}.panel{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:1.4rem}
.panel p{margin:.5rem 0}.panel ul,.panel ol{margin:.4rem 0;padding-left:1.3rem}.panel li{margin:.4rem 0}
.safety{border-left:5px solid var(--critical)}.decision{border-left:5px solid var(--warn)}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1rem}
.tile{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:1rem}.fig{font:500 2rem/1.1 var(--mono);font-variant-numeric:tabular-nums}.tile p{margin:.35rem 0 0;font-size:.9rem}
td p{margin:0 0 .35rem!important}small{color:var(--muted);font-size:.8rem}.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.875rem}th,td{text-align:left;vertical-align:top;padding:.5rem .6rem;border-bottom:1px solid var(--line)}th{font-weight:600;color:var(--muted)}
td.n{font-family:var(--mono);white-space:nowrap}.status{display:inline-block;padding:.15rem .5rem;border-radius:2px;font:600 .75rem var(--body);text-transform:uppercase;letter-spacing:.04em;white-space:nowrap}
.good{background:var(--good-soft);color:var(--good)}.warn{background:var(--warn-soft);color:var(--warn)}.critical{background:var(--critical-soft);color:var(--critical)}
footer{font-size:.75rem;color:var(--muted)}
@page{size:A4;margin:13mm}
@media print{html{font-size:77%}body{background:#fff}.page{max-width:none;padding:0;gap:.8rem}.panel{padding:.9rem 1rem}tr,.tile{break-inside:avoid}h2{break-after:avoid}}
"""


def table(head, rows):
    h = "".join(f"<th>{x}</th>" for x in head)
    b = "".join("<tr>" + "".join(x if x.startswith("<td") else f"<td>{x}</td>" for x in r) + "</tr>" for r in rows)
    return f'<div class="scroll"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


n = lambda s: f'<td class="n">{s}</td>'
pill = lambda s, k: f'<span class="status {k}">{s}</span>'
msg = lambda k: f"<p>{chat[k][0]:%H:%M} {q(CHAT_EN[k])}<br><small>{de(chat[k][2])}</small></p>"
mrow = lambda r: (f"<p>{maint[r]['date']:%d %b} (row {r}): {q(MAINT_EN[r][0])}. Remark: {q(MAINT_EN[r][1])}<br>"
                  f"<small>{de(maint[r]['what'])}, {de(maint[r]['remark'])}</small></p>")

PAIRS = [
    (4, [5, 6], f"Red lamp and crooked tray on the same day. {t_red} minutes in the chat, 0.5 h in the maintenance list."),
    (5, [7], "Same part, same place, same day."),
    (6, [9, 10, 11], f"New PC on the same day. {t_block} minutes in the chat, 1.5 h in the maintenance list. So I read Ohlwein as the manufacturer."),
    (7, [16, 18, 19], "Stands without a fault, switched off and on, no change. One entry, three messages."),
    (8, [20], "Maintenance looked and found nothing. Only in part: the cleaning is not in the maintenance list."),
]
assert {p[0]: p[1] for p in PAIRS} == {r: [c for e in E if r in e["m"] for c in e["c"]] for r in in_period}
n_prop = count[FIT] + count[PART]
by_no = {e["no"]: e for e in E}
NOFIT = [  # line, chat, maintenance list, what it means
    (5, "20 Nov, 13:50: from Monday a new colleague at the laser, still being trained", "Nothing", "Not a fault. But on the same Monday the control PC was replaced: two changes on one day."),
    (7, "23 Nov, 19:42: lift slow, bending press keeps waiting. 19:44: lamp green", "\"Test run good\" for 23 Nov. Nothing about the evening", f"The test run and the evening do not agree. The slow lift is first reported {hm(t_slow)} after it ran again. Maintenance asked in the chat but made no entry."),
    (8, "23 Nov, 21:49: backlog at the welding place, laser could not keep up either, \"please have a look tomorrow\"", "Nothing", "The message does not mention the lift. It does not show whether the lift or the laser held things up."),
    (10, "24 Nov, 07:10: manufacturer called, nobody there, \"rufen zurück\"", "Nothing", "It is not clear who calls back whom. Both sides may be waiting."),
    (13, "24 Nov, 08:41: light barrier cleaned once more", "Light barriers \"looked at: in order\". Nothing about cleaning", "Was it dirty again? On 19 Nov it was weak for that reason."),
    (14, "24 Nov, 08:43: \"could it be the update from yesterday evening?\"", "\"Control PC replaced\". Nothing about an update", "A guess by the shift leader, not a finding. Open: only a new PC, or also a new program and new settings? And did anyone work on it after 17:22?"),
    (15, "24 Nov, 09:31: lift stands again, everyone waits, IT is called", "Nothing", f"The maintenance list was saved later, at {saved_local}. So the entry is missing or not written yet."),
]
assert {x[0] for x in NOFIT} == {e["no"] for e in E if e["fit"] in (ONLY, PART)}
REASONS = [
    ("The new control PC", f"The first message about a slow lift comes {hm(t_slow)} after the lift ran again with the new PC. In the week before there is no such message.",
     "The chat is what people wrote, not a measurement. What exactly was changed is not in the folder.", "Transport list from before and after the change, Ohlwein's report"),
    ("A step at the laser, for example a confirmation that the lift waits for", "At 06:38 the tray lay at the laser. A new colleague was due to start there on the same Monday.",
     "Neither file says that the lift waits for anything there.", "One question at the laser. Status of the transport at 06:38"),
    ("The light barrier at the laser", "Weak on 19 Nov, cleaned again on 24 Nov. At 06:38 the tray lay at the laser.",
     "\"Signal good again\" on 19 Nov, \"in order\" on 24 Nov. At 09:31 the lift stood again, after the second cleaning.", "A record of the light barrier's signal, if the control keeps one"),
]
CLASSES = [
    ("Outside your period (class 7)", "0", f"The {len(older)} older maintenance entries (14 Jul, 2 Oct) are repair history and do not count as a mismatch", "Kept on the tab \"Maintenance\", not in the list."),
    ("Points to something that is not here (class 1)", "2", f"{de('Bericht liegt bei')} (row 6), {de('E-117')} (row 4)", "No automatic fix. The report and the fault list have to come."),
    ("Only in one file (class 6)", f"{n_only_msgs} messages in {count[ONLY]} lines", "23 Nov, 19:42: lift slow", "No automatic fix. Maintenance can say whether an entry is missing."),
    ("Written differently (class 2)", f"{len(maint)} dates, 1 name", f"{de('18.11.26')} and {de('18.11.2026')}. {de('Lift Pufferlager')} and {de('Lift')}", "Dates: only compared, nothing rewritten. Name: I read both as your lift, because you said that the folder is about it."),
    ("Entered twice (class 8)", "0", "–", "–"),
    ("Lost zeros, revisions, capital letters (classes 3, 4, 5)", "not applicable", "The two files share no number that could be compared", "–"),
]
NOTE_STOPS = ", ".join(f"{chat[k][0]:%H:%M}" for k in stops_today)

doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lift report, 24 November 2026</title><style>{CSS}</style></head><body><main class="page">
<header><h1>Lift in the sheet metal hall: what the two files say</h1>
<p class="meta">16 to 24 November 2026 · made on Tuesday, 24 November 2026, 13:40 · newest message 09:31 today, maintenance list saved {saved_local} today · nothing corrected</p></header>

<section class="panel safety"><h2>Before anyone goes to the lift</h2>
<p>The lift can start without warning. This morning it stood with a green lamp and moved again after a few minutes (chat, 06:38). Later somebody cleaned the light barrier (chat, 08:41).
Switch the lift off and secure it, as your plant's rules say, before anyone reaches in, cleans or pulls out a tray. This is not a safety assessment.</p></section>

<section class="panel"><h2>In short</h2><ul>
<li>Neither file names a transport, an order or a tray number. One line per transport is not possible yet. The Excel list has one line per event instead, {len(E)} in all.</li>
<li>All {len(in_period)} maintenance entries since 16 November have a partner in the chat. {n_only_msgs} chat messages have none.</li>
<li>Why the lift stands is open. Four files are missing that could show it.</li></ul></section>
<div class="tiles">
<div class="tile"><div class="fig">{n_transport}</div><p>transports named in {len(chat)} messages and {len(maint)} maintenance entries</p></div>
<div class="tile"><div class="fig">{len(in_period)} of {len(in_period)}</div><p>maintenance entries with a partner in the chat, waiting for your yes</p></div>
<div class="tile"><div class="fig">{n_only_msgs} of {len(chat)}</div><p>chat messages without a partner, {n_not_msgs} more are not about the lift</p></div>
<div class="tile"><div class="fig">{len(MISSING)}</div><p>files missing</p></div></div>

<section class="panel decision"><h2>DECISION REQUIRED: APPROVE OR REJECT</h2>
<p><strong>Do these five pairs belong together?</strong> They are also what fits in the two files. The maintenance list gives the day but no time, and the two files share no number. So I paired them by day and by what they say.</p>
{table(["Pair", "Maintenance list", "Chat", "Why, and where it is weak"], [[f"<strong>{i}</strong><br><small>List: {', '.join(str(e['no']) for e in E if r in e['m'])}</small>", mrow(r), "".join(msg(c) for c in cs), q(why)] for i, (r, cs, why) in enumerate(PAIRS, 1)])}
<p><strong>Yes:</strong> I mark the {n_prop} lines in the Excel list as matched. <strong>No:</strong> tell me the number of the pair, and I take it apart. The original words stay as they are in both cases. Please also give me the name that I should note for the decision.</p></section>

<section class="panel"><h2>What to look at first</h2><ol>
<li><strong>Get Ohlwein's report from maintenance.</strong> It is the only missing file that surely exists: the maintenance list calls it enclosed. It should show what was changed on Monday.</li>
<li><strong>Call Ohlwein, if they have not called back.</strong> At 07:10 nobody was there, and the chat does not say who calls back. Ask how to export the transport list and the fault list from the new PC. Ask who has the old PC, and that nothing on it is deleted: the days before the change are probably only there. Ask whether the settings and the tray positions were carried over.</li>
<li><strong>Save both lists before the next restart, if you can.</strong> I do not know whether they survive one. If somebody has to work on the lift, safety comes first: switch it off anyway.</li>
<li><strong>Look up four moments:</strong> Monday 19:42, today {NOTE_STOPS}. These are the times of the messages, the trouble began earlier. The question for each: what held the lift up?</li>
<li><strong>Ask at the laser</strong> whether somebody there has to confirm a tray before the lift may take it.</li>
<li><strong>From now on, have every stop written down:</strong> start, end, tray, from, to, colour of the lamp. Then it can be matched later.</li></ol></section>

<section class="panel"><h2>Files: what is here and what is missing</h2>
{table(["File", "Covers", "Newest entry", "Status"],
       [[q(m["name"]), "–", "–", pill("Missing", "critical")] for m in MISSING]
       + [["Shift leaders' chat, text file, " + str(len(chat)) + " messages", "16 Nov, 13:46 to 24 Nov, 09:31", f"24 Nov, 09:31, {hm(age_chat)} old", pill("Here", "good")],
          ["Maintenance list, Excel file, " + str(len(maint)) + " entries", "14 Jul to 24 Nov, days only", f"24 Nov, no time. Saved {saved_local}", pill("Here", "good")]])}
<p>Both files are exports, not live data. What happened after {saved_local} today is in neither. If you copied more than these two files, the others did not arrive.</p></section>

<section class="panel"><h2>What does not fit</h2>
{table(["Line", "Chat", "Maintenance list", "What it means"], [[n(a), q(b), q(c), q(d)] for a, b, c, d in NOFIT])}</section>

<section class="panel"><h2>What I cannot match, and the file that is missing for it</h2>
<p>In {n_hit} lines of the list a tray or transport was hit, but no file says which one.</p>
{table(["Missing file", "What must be in it", "What it answers", "Lines", "Where to ask"],
       [[f"<strong>{q(m['name'])}</strong><br>{q(m['period'])}", q(m["must"]), q(m["why"]) + "<br>" + q(m["proof"]), ", ".join(map(str, m["lines"])), q(m["ask"])] for m in MISSING])}
<p>Please take raw exports and change nothing in them. Note the time that the lift's PC shows and the right time at that moment. If its clock is wrong, the stops cannot be matched.</p></section>

<section class="panel"><h2>Why does it stand? What speaks for and against</h2>
<p>This is my reading of two short files. None of it is proven.</p>
{table(["Possible reason", "Speaks for it", "Speaks against it, or is open", "What would settle it"], [[q(x) for x in r] for r in REASONS])}</section>

<section class="panel"><h2>How I read the files</h2>
{table(["Kind of mismatch", "How many", "Example", "What happens with it"], [[a, n(b), c, d] for a, b, c, d in CLASSES])}
<ul><li>The chat holds {len(chat)} messages in nine days. These are notes, not a record. No message does not mean that there was no stop.</li>
<li>Neither file names a time zone. I read the chat as local time.</li>
<li>{n_not_msgs} messages are not about the lift (16 and 17 November). They are in the list, in grey.</li>
<li>All English texts are my translations. The German originals are on the tabs "Chat" and "Maintenance".</li>
<li>The computer shows 1 January 2027 as the date of both files. That is later than today, so I used only the dates inside the files.</li>
<li>No setup of your plant is stored for this plugin, so I do not know your shift times or your systems. Say "set us up" if you want to store them.</li></ul></section>

<section class="panel"><h2>Where the numbers come from</h2>
{table(["Figure", "Value", "Source", "How it was counted"], [[q(a), n(q(b)).replace(' class="n"', ''), q(c), q(d)] for a, b, c, d in FIG])}
<p>Counted by the program build_lift_list.py in the scratch folder. It can be run again.</p></section>
<footer>Generated by <strong>data-consolidate</strong>, Claude for Manufacturing</footer>
</main></body></html>
"""
REPORT.write_text(doc, encoding="utf-8")
print("\nWRITTEN")
for p in (XLSX, REPORT):
    print("-", p.relative_to(ROOT), p.stat().st_size, "bytes")
