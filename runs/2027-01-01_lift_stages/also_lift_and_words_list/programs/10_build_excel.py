"""Writes results/Lift_transports_16-24_Nov_2026.xlsx: one line for each transport.

All times are the printed times. Differences are Excel formulas. Nothing is corrected.
After saving, LibreOffice calculates a copy and only the values are put into the file,
so that a preview without Excel shows them too.
"""
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.formula import ArrayFormula

from lift_findings import decisions, findings
from lift_model import NEW_PC_ON, NO_LINE, NOT, NOT_YET, build, figures
from lift_texts import others
from xlsx_values import fill_values

OUT = "/srv/desk/j/Factory_files/results/Lift_transports_16-24_Nov_2026.xlsx"
FONT = "Arial"
INK, BLUE, BLUE_SOFT, GREY, LINE = "1A1D21", "1F5C8B", "E4EDF4", "6B7178", "D6D9DD"
GOOD_SOFT, WARN_SOFT, RED_SOFT, GREY_SOFT = "E3EFE7", "F7EBDA", "F9E9E7", "F2F3F5"
fill = lambda c: PatternFill("solid", fgColor=c)
thin = Side(style="thin", color=LINE)
f = lambda **k: Font(name=FONT, size=k.pop("size", 10), **k)
WRAP = Alignment(horizontal="left", wrap_text=True, vertical="top", indent=1)
TOP = Alignment(vertical="top")
MID = Alignment(horizontal="center", vertical="center", wrap_text=True)
DT, DUR = "dd\\.mm\\. hh:mm:ss", "[h]:mm:ss"

M = build()
F = figures(M)
T = sorted(M["T"].values(), key=lambda t: t["id"])
OTH = others(M, F)
X = findings(M, F)
DEC = decisions(F)

wb = Workbook()


def put(ws, ref, v, **k):
    c = ws[ref]
    c.value = v
    c.font = k.get("font", f())
    c.alignment = k.get("al", TOP)
    if "fill" in k:
        c.fill = fill(k["fill"])
    if "nf" in k:
        c.number_format = k["nf"]
    if k.get("box"):
        c.border = Border(bottom=thin)
    return c


def lines(text, width):
    """rough number of lines a text needs in a column of this width"""
    return sum(max(1, -(-len(p) // max(1, int(width * 1.05)))) for p in str(text).split("\n"))


def table(ws, row, heads, rows, widths, fills=None, head_fill=BLUE):
    for k, h in enumerate(heads, 1):
        c = ws.cell(row, k, h)
        c.font, c.fill, c.alignment = f(bold=True, color="FFFFFF"), fill(head_fill), Alignment(horizontal="left", wrap_text=True, vertical="center", indent=1)
    for i, r in enumerate(rows, row + 1):
        for k, v in enumerate(r, 1):
            c = ws.cell(i, k, NOT if v == "-" else v)
            c.font, c.alignment, c.border = f(), WRAP, Border(bottom=thin)
        if fills:
            for k, col in fills(r).items():
                ws.cell(i, k).fill = fill(col)
        ws.row_dimensions[i].height = max(15, 13.2 * max(lines(v, widths[k] - 2) for k, v in enumerate(r)) + 3)
    return row + len(rows) + 1


# ------------------------------------------------------------------ Transports
ws = wb.active
ws.title = "Read first"
tr = wb.create_sheet("Transports")
BANDS = [("Transport", 5, INK), ("Lift log: times as printed, by the lift's clock", 9, BLUE),
         ("Calculated from the log", 4, "47525C"), ("What the other files say about it", 4, BLUE), ("Result", 2, INK), ("Source", 1, "47525C")]
COLS = [("Order no.\n(ID)", 10), ("Result", 27), ("Tray\n(LHM)", 7), ("From", 7), ("To", 7),
        ("Order arrived\n(AUFTRAG_EIN)", 16), ("Planned start, set by the order computer\n(START)", 16),
        ("Tray put on the station\n(PLATZ_BELEGT)", 16), ("Trip started\n(FAHRT_START)", 16), ("Picked up\n(LHM_AUF)", 16),
        ("Put down\n(LHM_AB)", 16), ("Finished\n(FERTIG)", 16), ("Station free again\n(PLATZ_FREI)", 16), ("Control PC", 9),
        ("Order arrives before planned start", 12), ("Trip starts after planned start", 12), ("Tray waits on the station until pick-up", 12), ("Time of the trip", 10),
        ("Manual 3.2: started when it should?", 34), ("Chat of the shift leaders", 50), ("Maintenance list", 50), ("Service report", 46),
        ("What does not fit", 54), ("Waiting for your yes", 30), ("Log lines (day of the log: line numbers)", 40)]
k = 1
for name, span, col in BANDS:
    tr.merge_cells(start_row=1, start_column=k, end_row=1, end_column=k + span - 1)
    for j in range(k, k + span):
        tr.cell(1, j).fill = fill(col)
    c = tr.cell(1, k, name)
    c.font, c.alignment = f(bold=True, color="FFFFFF"), Alignment(horizontal="left", vertical="center")
    k += span
assert k - 1 == len(COLS)
for j, (h, w) in enumerate(COLS, 1):
    c = tr.cell(2, j, h)
    c.font, c.fill, c.alignment, c.border = f(bold=True, color=INK), fill(BLUE_SOFT), MID, Border(bottom=Side(style="medium", color=BLUE))
    tr.column_dimensions[L(j)].width = w
tr.row_dimensions[1].height, tr.row_dimensions[2].height = 20, 58

RES = {"Fits": GOOD_SOFT, "Fits (red lamp 18 Nov)": RED_SOFT, "Does not fit: clock": WARN_SOFT, "Open, and clock does not fit": BLUE_SOFT}
R0 = 3
for i, t in enumerate(T, R0):
    day = {}
    for d, ln in t["lines"]:
        day.setdefault(d, []).append(ln)
    src = "; ".join("%s.%s.: %s" % (d[6:8], d[4:6], ", ".join(map(str, sorted(v)))) for d, v in sorted(day.items()))
    st_from, st_to = t["from"].startswith("ST"), t["to"].startswith("ST")
    put_v = t["put"] or (NOT if not st_from else (NO_LINE if t["up"] else NOT_YET))
    free_v = t["free"] or (NO_LINE if t["done"] else NOT_YET)
    mixed = t["put"] is not None and t["pc"] == "new" and t["put"] < NEW_PC_ON
    vals = [t["id"], t["result"], t["tray"], t["from"], t["to"], t["arrived"], t["planned"], put_v,
            t["started"] or NOT_YET, t["up"] or NOT_YET, t["down"] or NOT_YET, t["done"] or NOT_YET, free_v, t["pc"],
            "=G%d-F%d" % (i, i),
            "=I%d-G%d" % (i, i) if t["started"] else NOT_YET,
            ("two clocks" if mixed else "=J%d-H%d" % (i, i)) if (t["put"] and t["up"]) else (NOT if not st_from else (NO_LINE if t["up"] else NOT_YET)),
            "=L%d-I%d" % (i, i) if t["done"] else NOT_YET,
            t["rule"], " | ".join(t["chat"]) or NOT, " | ".join(t["mlist"]) or NOT, " | ".join(t["report"]) or NOT,
            "; ".join(t["misfit"]) or NOT, t["yes"], src]
    tall = False
    for j, v in enumerate(vals, 1):
        c = tr.cell(i, j, v)
        c.font, c.alignment, c.border = f(), Alignment(vertical="top"), Border(bottom=thin)
        if 6 <= j <= 13:
            c.number_format = DT
        if 15 <= j <= 18:
            c.number_format = DUR
        c.alignment = Alignment(horizontal="center", vertical="top") if j == 1 or 3 <= j <= 18 else Alignment(horizontal="left", vertical="top", indent=1)
        if v in (NOT, NO_LINE, NOT_YET, "two clocks"):
            c.font = f(color=GREY)
        if j in (20, 21, 23) and v != NOT and len(str(v)) > COLS[j - 1][1] * 1.9:
            tall = True
    tr.cell(i, 2).fill = fill(RES[t["result"]])
    if t["pc"] == "new":
        tr.cell(i, 15).fill = fill(WARN_SOFT)
    if t["red"] and t["id"] != 47954:
        tr.cell(i, 16).fill = fill(RED_SOFT)
    if tall or t["id"] in (47954, 49484, 49500, 49560, 49360, 49366, 49356):
        for j in (19, 20, 21, 22, 23, 24, 25):
            tr.cell(i, j).alignment = WRAP
        tr.row_dimensions[i].height = 13.2 * max(lines(vals[j - 1], COLS[j - 1][1] - 2) for j in range(19, 26)) + 3
R1 = R0 + len(T) - 1
tr.freeze_panes = "F3"
tr.auto_filter.ref = "A2:%s%d" % (L(len(COLS)), R1)
tr.sheet_view.zoomScale = 90
tr.page_setup.orientation, tr.page_setup.paperSize = "landscape", 8
tr.page_setup.fitToWidth, tr.page_setup.fitToHeight = 1, 0
tr.sheet_properties.pageSetUpPr.fitToPage = True
tr.print_title_rows = "1:2"

# ------------------------------------------------------------------ Other files
of = wb.create_sheet("Other files")
W = [22, 13, 20, 19, 54, 50, 24, 60, 24]
for j, w in enumerate(W, 1):
    of.column_dimensions[L(j)].width = w
put(of, "A1", "Every line of the chat, the maintenance list, the service report and the manual, and the transport it belongs to", font=f(bold=True, size=12))
SHORT = {"Teams-Export_Schichtuebergabe_Blech.txt": "Chat (Teams export)", "Wartungsliste_2026_Lift.xlsx": "Maintenance list",
         "Servicebericht_20261123.pdf": "Service report", "Handbuch_LiftControl_Auszug.pdf": "Manual (excerpt)"}
RC = {"fits": GOOD_SOFT, "fits better with 4:10 added": WARN_SOFT, "does not fit": WARN_SOFT}
table(of, 3, ["File", "Where", "When, as printed", "Who", "Text as written", "In English", "Belongs to order", "What the lift log shows (times of the lift)", "Result"],
      [[SHORT[o["file"]], o["where"], o["when"], o["who"], o["text"], o["en"], o["orders"] or NOT, o["log"] or NOT, o["result"]] for o in OTH], W,
      fills=lambda r: {9: RC[r[8]]} if r[8] in RC else {9: GREY_SOFT})
of.freeze_panes = "A4"
of.auto_filter.ref = "A3:I%d" % (3 + len(OTH))
OF1 = 3 + len(OTH)

# ------------------------------------------------------------------ Findings
fi = wb.create_sheet("Findings")
W = [19, 42, 72, 26, 24, 44, 46, 22, 10]
for j, w in enumerate(W, 1):
    fi.column_dimensions[L(j)].width = w
put(fi, "A1", "What fits together, what does not, and what cannot be matched", font=f(bold=True, size=12))
rows = [["Does not fit", a, b, c, ", ".join(s), fx, NOT, NOT, "yes" if "Needs your yes" in fx else "no"] for a, b, c, s, fx in X["notfit"]]
rows += [["Cannot be matched", a, NOT, tr_n, NOT, NOT, miss, who, "yes" if a.startswith("Which station") else "no"] for a, tr_n, miss, who in X["missing"]]
rows += [["Fits", a, b, c, ", ".join(s), NOT, NOT, NOT, "no"] for a, b, c, s in X["fits"]]
table(fi, 3, ["Kind", "What", "Details", "Transports", "Seen in", "Proposed fix", "File that is missing", "Who may have it", "Needs your yes"], rows, W,
      fills=lambda r: {1: {"Fits": GOOD_SOFT, "Does not fit": WARN_SOFT, "Cannot be matched": GREY_SOFT}[r[0]]})
fi.freeze_panes = "A4"
fi.auto_filter.ref = "A3:I%d" % (3 + len(rows))

# ------------------------------------------------------------------ Figures
fg = wb.create_sheet("Figures")
W = [62, 14, 66, 34]
for j, w in enumerate(W, 1):
    fg.column_dimensions[L(j)].width = w
put(fg, "A1", "The numbers, and how each one is counted", font=f(bold=True, size=12))
put(fg, "A2", "The values are formulas on the tab Transports, except where \"program\" is written. Times of the lift, as printed.", font=f(color=GREY))
rng = lambda col: "Transports!$%s$%d:$%s$%d" % (col, R0, col, R1)
new, old = '(%s="new")' % rng("N"), '(%s="old")' % rng("N")


def med(col, *conds):
    return ("A", "=MEDIAN(IF(%s*ISNUMBER(%s),%s))" % ("*".join(conds), rng(col), rng(col)))


same = "(INT(%s)=INT(%s))" % (rng("F"), rng("G"))
frm = lambda s: '(%s="%s")' % (rng("D"), s)
FIG = [
    ("h", "How many transports"),
    ("Transports in the list", "=COUNT(%s)" % rng("A"), "one for each order number in the seven logs", ""),
    ("   finished", "=COUNT(%s)" % rng("L"), "has a line FERTIG", ""),
    ("   under way when the log was copied", "=COUNT(%s)-COUNT(%s)" % (rng("I"), rng("L")), "trip started, not finished (49636)", ""),
    ("   waiting when the log was copied", "=COUNT(%s)-COUNT(%s)" % (rng("A"), rng("I")), "trip not started (49637)", "the three add up to: |=B{r-2}+B{r-1}+B{r}"),
    ("   before the PC swap", '=COUNTIF(%s,"old")' % rng("N"), "order arrived before 23.11. 15:50:25", ""),
    ("   since the PC swap", '=COUNTIF(%s,"new")' % rng("N"), "order arrived after 23.11. 16:48:10", "the two add up to: |=B{r-1}+B{r}"),
    ("   picked up at a station", '=COUNTIF(%s,"ST*")' % rng("D"), "From is ST01, ST02 or ST03", ""),
    ("   brought to a station", '=COUNTIF(%s,"ST*")' % rng("E"), "To is ST01, ST02 or ST03", "the two add up to: |=B{r-1}+B{r}"),
    ("h", "What fits"),
    ("Result \"Fits\"", '=COUNTIF(%s,"Fits")' % rng("B"), "column Result", ""),
    ("Result \"Fits (red lamp 18 Nov)\"", '=COUNTIF(%s,"Fits (red lamp 18 Nov)")' % rng("B"), "column Result", ""),
    ("Result \"Does not fit: clock\"", '=COUNTIF(%s,"Does not fit: clock")' % rng("B"), "column Result", ""),
    ("Result \"Open, and clock does not fit\"", '=COUNTIF(%s,"Open, and clock does not fit")' % rng("B"), "column Result", "the four add up to: |=SUM(B{r-3}:B{r})"),
    ("h", "The clock: how long before its planned start does an order arrive? (median)"),
    ("Pick-up at ST01, before the swap", med("O", frm("ST01"), old, same), "planned start on the same day", "d"),
    ("Pick-up at ST01, since the swap", med("O", frm("ST01"), new, same), "planned start on the same day", "d"),
    ("   difference", "=B{r-1}-B{r-2}", "the step at the PC swap", "d"),
    ("Pick-up at ST02 or ST03, before the swap", med("O", '((%s="ST02")+(%s="ST03"))' % (rng("D"), rng("D")), old, same), "planned start on the same day", "d"),
    ("Pick-up at ST02 or ST03, since the swap", med("O", '((%s="ST02")+(%s="ST03"))' % (rng("D"), rng("D")), new, same), "planned start on the same day", "d"),
    ("   difference", "=B{r-1}-B{r-2}", "the step at the PC swap", "d"),
    ("h", "How long does a tray wait on a station until the lift picks it up? (median)"),
]
for s in ("ST01", "ST02", "ST03"):
    FIG += [("%s, before the swap" % s, med("Q", frm(s), old), "from PLATZ_BELEGT to LHM_AUF", "d"),
            ("%s, since the swap" % s, med("Q", frm(s), new), "from PLATZ_BELEGT to LHM_AUF", "d")]
FIG += [
    ("h", "The lift itself"),
    ("Time of one trip, before the swap (median, seconds)", ("A", med("R", old)[1] + "*86400"), "from FAHRT_START to FERTIG", "s"),
    ("Time of one trip, since the swap (median, seconds)", ("A", med("R", new)[1] + "*86400"), "from FAHRT_START to FERTIG", "s"),
    ("Trips started", "=COUNT(%s)" % rng("I"), "has a line FAHRT_START", ""),
    ("   at the planned start", '=COUNTIF(%s,"yes, at the planned start")' % rng("S"), "column Manual 3.2", ""),
    ("   right after the trip before", '=COUNTIF(%s,"yes, right after the trip before")' % rng("S"), "column Manual 3.2", ""),
    ("   1 to 17 s later, lift was on its way to its base position", '=COUNTIF(%s,"*on its way to base")' % rng("S"), "column Manual 3.2", ""),
    ("   after the red lamp was cleared", '=COUNTIF(%s,"*red lamp*")' % rng("S"), "column Manual 3.2", "the four add up to: |=SUM(B{r-3}:B{r})"),
    ("h", "The files"),
    ("Log lines read", F["log lines read"], "program lift_model.py; 7 files, header lines not counted", ""),
    ("Log lines that could not be read", F["log lines that could not be read"], "program lift_model.py", ""),
    ("Light barrier lines in the logs", F["light barrier lines"], "program lift_model.py; PLATZ_BELEGT and PLATZ_FREI", ""),
    ("Light barrier lines that belong to a transport", "=COUNT(%s)+COUNT(%s)" % (rng("H"), rng("M")), "columns H and M of the list", ""),
    ("Order numbers between the lowest and the highest that are not in the logs", "=MAX(%s)-MIN(%s)+1-COUNT(%s)" % (rng("A"), rng("A"), rng("A")), "nobody can say from these files what they are", ""),
    ("Lines of the other files", "=COUNTA('Other files'!$A$4:$A$%d)" % OF1, "chat 20, maintenance list 7, service report 10, manual 9", ""),
    ("h", "What your yes to the clock would touch"),
    ("Transports", '=COUNTIF(%s,"add 4:10*")' % rng("X"), "column Waiting for your yes", ""),
    ("Times", "=" + "+".join('SUMPRODUCT(%s*ISNUMBER(%s))' % (new, rng(c)) for c in "FHIJKLM") + "-1", "all times of the new PC without the planned start; minus 1: tray 0105 was put on ST02 by the old clock (49356)", ""),
]
for j, h in enumerate(["Figure", "Value", "How it is counted", "Does it add up?"], 1):
    c = fg.cell(4, j, h)
    c.font, c.fill, c.alignment = f(bold=True, color="FFFFFF"), fill(BLUE), Alignment(vertical="center")
import re
r = 5
for row in FIG:
    if row[0] == "h":
        c = fg.cell(r, 1, row[1])
        c.font = f(bold=True)
        for j in range(1, 5):
            fg.cell(r, j).fill = fill(BLUE_SOFT)
        r += 1
        continue
    name, val, how, extra = row
    sub = lambda s: re.sub(r"\{r(?:([-+])(\d+))?\}", lambda m: str(r + (int(m.group(1) + m.group(2)) if m.group(1) else 0)), s)
    put(fg, "A%d" % r, name, box=True, al=WRAP)
    ref = "B%d" % r
    if isinstance(val, tuple):
        fg[ref] = ArrayFormula(ref, val[1])
    else:
        fg[ref] = sub(val) if isinstance(val, str) else val
    fg[ref].font, fg[ref].border, fg[ref].alignment = f(bold=True), Border(bottom=thin), Alignment(horizontal="right", vertical="top", indent=1)
    fg[ref].number_format = {"d": DUR, "s": "0.0"}.get(extra, "#,##0")
    put(fg, "C%d" % r, how, box=True, al=WRAP)
    fg.row_dimensions[r].height = 13.2 * max(lines(name, 62), lines(how, 66)) + 3
    if "|" in extra:
        text, form = extra.split("|")
        form = sub(form)
        put(fg, "D%d" % r, '="%s"&(%s)' % (text, form.lstrip("=")), box=True, font=f(color=GREY))   # no TEXT(): its format string depends on the language of Excel
    else:
        put(fg, "D%d" % r, None, box=True)
    r += 1
fg.freeze_panes = "A5"

# ------------------------------------------------------------------ Read first
W = [34, 48, 52, 42, 26]
for j, w in enumerate(W, 1):
    ws.column_dimensions[L(j)].width = w
put(ws, "A1", "Lift in the sheet metal hall: one list of all transports", font=f(bold=True, size=14))
put(ws, "A2", "16 to 24 November 2026, device PLB-21-0447. Made on 24 November 2026 from the files in the folder Factory_files.", font=f(color=GREY))
put(ws, "A3", "Nothing is corrected. All times are the times printed in the files.", font=f(bold=True))


def para(row, head, text, col):
    put(ws, "A%d" % row, head, font=f(bold=True), al=WRAP, fill=col)
    ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=5)
    put(ws, "B%d" % row, text, al=WRAP, fill=col)
    for j in range(2, 6):
        ws.cell(row, j).fill = fill(col)
    ws.row_dimensions[row].height = 13.2 * lines(text, sum(W[1:])) + 6


para(5, "Look at this first", "The clock of the lift's control PC. Since the PC was swapped on 23 November it seems to be 4 min 10 s behind the order computer (FLS). "
     "The lift starts a trip only when its own clock reaches the planned start (manual 3.2). So each of the %d transports since then starts about 4 minutes too late, with a green lamp. "
     "Read both clocks at the same moment." % F["since the swap"], WARN_SOFT)
para(6, "Safety", "A lift that stands still with a green lamp is waiting, not switched off. It can start by itself at any moment. Before anyone reaches in: switch it off and lock it, as your safety rules say.", RED_SOFT)

rr = 8
put(ws, "A%d" % rr, "I need your yes or no", font=f(bold=True, size=12))
rr = table(ws, rr + 1, ["What", "Question", "If yes", "If no", "State"],
           [["%d. %s" % (d["no"], d["title"]), d["q"], d["yes"], d["no_text"], "open, nothing done"] for d in
            [dict(d, no=i, no_text=d["no"]) for i, d in enumerate(DEC, 1)]], W)
rr += 1
put(ws, "A%d" % rr, "The tabs", font=f(bold=True, size=12))
rr = table(ws, rr + 1, ["Tab", "What is in it", "How many lines", "", ""], [
    ["Transports", "The list you asked for: one line for each transport, with what each file says about it", "%s transports" % format(F["transports"], ","), "", ""],
    ["Other files", "Each line of the chat, the maintenance list, the service report and the manual: German text, English, and the transport it belongs to", "%d lines" % len(OTH), "", ""],
    ["Findings", "What does not fit, what cannot be matched and which file is missing, what fits", "%d lines" % (len(X["fits"]) + len(X["notfit"]) + len(X["missing"])), "", ""],
    ["Figures", "The numbers, as formulas on the list", "", "", ""]], W)
rr += 1
put(ws, "A%d" % rr, "The files, and how fresh they are", font=f(bold=True, size=12))
SRC = [
    ["7 logs of the lift, LiftControl_20261116.log to LiftControl_20261124.log", "Every step of every transport, and the light barriers at the stations", "16.11. 06:03:14 to 24.11. 13:25:30. No file for 21 and 22 November (weekend); the order numbers go on without a jump", "Control PC of the lift. Old PC until 23.11. 15:50:25, new PC from 16:48:10. No time zone given", "newest line 24.11. 13:25:30"],
    ["Teams-Export_Schichtuebergabe_Blech.txt", "Chat of the shift leaders, 20 messages", "16.11. 13:46 to 24.11. 09:31", "Chat time, without seconds", "nothing after 09:31"],
    ["Wartungsliste_2026_Lift.xlsx", "Maintenance list, 7 entries", "14.07. to 24.11.2026", "Only dates, no times", "saved on 24.11. at 10:20"],
    ["Servicebericht_20261123.pdf", "Report of Ohlwein on the PC swap", "23.11., 15:42 to 17:20", "Clock of the technician, not known", "one visit"],
    ["Handbuch_LiftControl_Auszug.pdf", "Excerpt of the manual, LiftControl 3.2", "Parts of chapters 2, 3, 6 and 8 only", "-", "other chapters are missing"],
    ["Not in the folder: order list of the order computer (FLS)", "When each order was sent, and for which job", "-", "-", "missing, see tab Findings"],
]
rr = table(ws, rr + 1, ["File", "What it is", "Covers", "Which clock", "How fresh"], SRC, W, fills=lambda r: {1: WARN_SOFT} if r[0].startswith("Not in") else {})
rr += 1
put(ws, "A%d" % rr, "How to read the list", font=f(bold=True, size=12))
rr = table(ws, rr + 1, ["Word or mark", "Meaning", "", "", ""], [
    ["Tray", "Kassette, Ladungsträger (LHM) in the files", "", "", ""],
    ["ST01, ST02, ST03", "The three stations. No file says which one is the laser, the bending press or the welding place", "", "", ""],
    ["1-01 to 4-12", "Places in the shelf (Fach)", "", "", ""],
    ["Fits", "All steps are there, tray and places are as ordered, the start rule is kept", "", "", ""],
    ["Fits (red lamp 18 Nov)", "As above, but stuck or held up by fault E-117", "", "", ""],
    ["Does not fit: clock", "All steps are there, but the planned start is 4:10 further away than before the PC swap", "", "", ""],
    ["Open, and clock does not fit", "Not finished when the log was copied", "", "", ""],
    ["–", "This file says nothing about this transport, or the column does not apply", "", "", ""],
    ["no line", "The log should have this line but does not have it", "", "", ""],
    ["not yet", "After the end of the log copy", "", "", ""],
], W, fills=lambda r: {1: RES[r[0]]} if r[0] in RES else {})

for s in (ws, of, fi, fg):
    s.page_setup.orientation, s.page_setup.paperSize = "landscape", 9
    s.page_setup.fitToWidth, s.page_setup.fitToHeight = 1, 0
    s.sheet_properties.pageSetUpPr.fitToPage = True
    s.sheet_view.showGridLines = False
of.print_title_rows = fi.print_title_rows = "3:3"
wb.properties.creator = "Claude"
wb.properties.title = "Lift in the sheet metal hall: one list of all transports"
os.makedirs(os.path.dirname(OUT), exist_ok=True)
wb.save(OUT)
rep = fill_values(OUT, "/srv/desk/j/scratch/lo", text_numbers={"Transports": "C%d:C%d" % (R0, R1)})
print("written:", OUT)
print("lines on the tab Transports:", len(T), "| first data row", R0, "| last", R1)
print("formulas calculated:", rep)
