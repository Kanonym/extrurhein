"""Writes the Excel file with all orders on both clocks. The differences are live formulas,
so anybody can check them. LibreOffice then calculates the values (see the shell line in 10_excel.txt)."""
import sys
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from figures import *

OUT = sys.argv[1]
order = sorted(L, key=lambda i: (L[i]["ein"] > SWAP_OFF, L[i]["ein"], int(i)))
wb = Workbook()
ws = wb.active
ws.title = "Summary"
wo = wb.create_sheet("Orders")
A = "Arial"
head = Font(name=A, size=10, bold=True)
norm = Font(name=A, size=10)
grey = Font(name=A, size=9, color="565E67")

cols = [("Order", 11), ("Tray", 8), ("From", 12), ("To", 12), ("Control PC of the lift", 12),
        ("Planned start\nFLS “Start ab”", 20), ("Accepted\nFLS “Angenommen”", 20), ("Accepted\nlift log AUFTRAG_EIN", 20),
        ("Lift clock minus FLS clock, seconds", 14), ("Started\nlift log FAHRT_START", 20), ("Started\nin FLS time", 20),
        ("Started after planned start, min:s", 15), ("Finished\nFLS “Fertig gemeldet”", 20), ("Finished after planned start, min:s", 15), ("Mark in FLS", 13)]
for c, (h, w) in enumerate(cols, 1):
    x = wo.cell(1, c, h)
    x.font = head
    x.fill = PatternFill("solid", fgColor="E4EDF4")
    x.alignment = Alignment(wrap_text=True, vertical="top")
    wo.column_dimensions[get_column_letter(c)].width = w
wo.row_dimensions[1].height = 54
DT, MS = "dd.mm.yyyy hh:mm:ss", "[m]:ss"
for r, i in enumerate(order, 2):
    d, o = L[i], F[i]
    new = d["ein"] > SWAP_OFF
    row = ["TA-" + i, o["kass"], o["von"], o["nach"], "new" if new else "old", o["start"], o["acc"], d["ein"], "=ROUND((H%d-G%d)*86400,0)" % (r, r),
           d.get("fahrt"), '=IF(J%d="","",J%d+IF(E%d="new",Summary!$B$5/86400,0))' % (r, r, r), '=IF(J%d="","",K%d-F%d)' % (r, r, r),
           o["done"], '=IF(M%d="","",M%d-F%d)' % (r, r, r), o["msg"] or None]
    for c, v in enumerate(row, 1):
        x = wo.cell(r, c, v)
        x.font = norm
        if c in (6, 7, 8, 10, 11, 13):
            x.number_format = DT
        if c in (12, 14):
            x.number_format = MS
last = len(order) + 1
n_old = sum(L[i]["ein"] <= SWAP_OFF for i in order)
wo.freeze_panes = "B2"
wo.auto_filter.ref = "A1:O%d" % last
wo.conditional_formatting.add("A2:O%d" % last, FormulaRule(formula=['$E2="new"'], fill=PatternFill("solid", bgColor="F9E9E7")))

ws["A1"] = "Lift PLB-21-0447: all orders on both clocks, 16 to 24 November 2026"
ws["A1"].font = Font(name=A, size=13, bold=True)
ws["A2"] = "Sources: LiftControl_20261116.log to LiftControl_20261124.log, Transportauftraege_KW47.csv and _KW48.csv. Written on 24 November 2026, 13:40."
ws["A2"].font = grey
ws["A3"] = "Shelf = PUFFER, laser = LASER1, bending press = KANT2, welding place = SCHWEISS1."
ws["A3"].font = grey
ws["A5"], ws["B5"] = "Clock error of the new control PC, seconds", 250
ws["C5"] = "Measured at the machines (-250 to -249 s) and at the orders (see below). Added to the lift's times of the new PC in column K."
ws["B5"].font = Font(name=A, size=10, color="0000FF")
ws["A7"], ws["B7"], ws["C7"] = "", "Old control PC", "New control PC (since 23 Nov)"
o1, o2, n1, n2 = 2, n_old + 1, n_old + 2, last
rng = lambda c, a, b: "Orders!%s%d:%s%d" % (c, a, c, b)
lines = [
    ("Orders", '=COUNTIF(Orders!E2:E%d,"old")' % last, '=COUNTIF(Orders!E2:E%d,"new")' % last, "0"),
    ("Lift clock minus FLS clock, lowest, seconds", "=MIN(%s)" % rng("I", o1, o2), "=MIN(%s)" % rng("I", n1, n2), "0"),
    ("Lift clock minus FLS clock, highest, seconds", "=MAX(%s)" % rng("I", o1, o2), "=MAX(%s)" % rng("I", n1, n2), "0"),
    ("Started after planned start, shortest, min:s", "=MIN(%s)" % rng("L", o1, o2), "=MIN(%s)" % rng("L", n1, n2), MS),
    ("Started after planned start, median, min:s", "=MEDIAN(%s)" % rng("L", o1, o2), "=MEDIAN(%s)" % rng("L", n1, n2), MS),
    ("Started after planned start, longest, min:s", "=MAX(%s)" % rng("L", o1, o2), "=MAX(%s)" % rng("L", n1, n2), MS),
    ("Orders finished", "=COUNT(%s)" % rng("M", o1, o2), "=COUNT(%s)" % rng("M", n1, n2), "0"),
    ("Finished more than 4:00 after planned start", '=COUNTIF(%s,">"&TIME(0,4,0))' % rng("N", o1, o2), '=COUNTIF(%s,">"&TIME(0,4,0))' % rng("N", n1, n2), "0"),
    ("Marked “ueberfaellig” by FLS", '=COUNTIF(%s,"ueberfaellig")' % rng("O", o1, o2), '=COUNTIF(%s,"ueberfaellig")' % rng("O", n1, n2), "0")]
for r, (a, b, c, nf) in enumerate(lines, 8):
    ws.cell(r, 1, a), ws.cell(r, 2, b), ws.cell(r, 3, c)
    ws.cell(r, 2).number_format = ws.cell(r, 3).number_format = nf
notes = ["The longest delay on the old PC (23:25) and its five late orders belong to the real fault of 18 November: tray at an angle on the fork, E-117, red lamp.",
         "Check one line by hand: search for 49640 in LiftControl_20261124.log and in Transportauftraege_KW48.csv. FLS says accepted at 13:15:54, the lift says 13:11:43.",
         "The last two orders were not finished when the files were copied: TA-49636 and TA-49637.",
         "Rows of the new control PC have a light red background in the sheet Orders."]
for r, t in enumerate(notes, 18):
    ws.cell(r, 1, t).font = grey
for row in ws.iter_rows(min_row=5, max_row=16):
    for x in row:
        if x.value is not None and x.coordinate not in ("B5",):
            x.font = head if x.row == 7 else norm
ws["C5"].font = grey
for c, w in (("A", 46), ("B", 18), ("C", 30)):
    ws.column_dimensions[c].width = w
for r in range(5, 17):
    for c in (2, 3):
        if r != 5 or c == 2:
            ws.cell(r, c).alignment = Alignment(horizontal="right")
for w in (ws, wo):
    w.page_setup.orientation, w.page_setup.paperSize, w.page_setup.fitToWidth, w.page_setup.fitToHeight = "landscape", 9, 1, 0
    w.sheet_properties.pageSetUpPr.fitToPage = True
wo.print_title_rows = "1:1"
wb.save(OUT)
print("orders %d, old %d, new %d, saved %s" % (len(order), n_old, len(order) - n_old, OUT))
