"""Step 6: the working file for the measuring room and for quality.

Sheet 1  Test today            ten axles and two setting masters, both stations
Sheet 2  Measure again (112)   all Canada axles, without the old values, so nobody measures towards them
Sheet 3  Compare (quality)     old value, expected value, new value

Run:  python3 06_build_list.py | tee 06_build_list.txt
"""
import json

import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

OUT = "/srv/desk/ai/Factory_files/results/AL-2207_test-and-remeasure-list.xlsx"
S = "/srv/desk/ai/scratch/"
F = json.load(open(S + "figures.json"))
c = pd.read_pickle(S + "canada.pkl").sort_values("sn").reset_index(drop=True)
assert len(c) == F["n_can"] == 112
OFF = F["off2"]

INK, GREY = "1A1D21", "E9EDF1"
thin = Side(style="thin", color="C3C9CF")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
IN = PatternFill("solid", fgColor="FFF7DB")
HEAD = PatternFill("solid", fgColor=GREY)
ft = lambda **k: Font(name="Arial", size=k.pop("size", 10), color=k.pop("color", INK), **k)
MID = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)

wb = Workbook()


def put(ws, ref, v, bold=False, size=10, fill=None, box=False, fmt=None, al=None, color=INK):
    x = ws[ref]
    x.value = v
    x.font = ft(bold=bold, size=size, color=color)
    if fill:
        x.fill = fill
    if box:
        x.border = BOX
    if fmt:
        x.number_format = fmt
    x.alignment = al or Alignment(vertical="center")
    return x


def page(ws, widths, landscape=False, rows=None, one=False):
    for k, w in widths.items():
        ws.column_dimensions[k].width = w
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    ws.page_setup.paperSize = 9
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, (1 if one else 0)
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = ws.page_margins.right = 0.5
    ws.sheet_view.showGridLines = False
    ws.oddFooter.left.text = "AL-2207, Canada order 26-119. Draft, 3 December 2026"
    ws.oddFooter.right.text = "Page &P of &N"
    if rows:
        ws.print_title_rows = rows


# ------------------------------------------------------------------ sheet 1
ws = wb.active
ws.title = "Test today"
put(ws, "A1", "Test today: is it the gauge at station 2, or the steel?", bold=True, size=14)
put(ws, "A2", "Change nothing at station 2 before this test. Measure each axle at both stations, at the same spot on the seat. Fill in the yellow cells.")
put(ws, "A4", "1  What is entered in the gauge?", bold=True, size=11)
for j, t in enumerate(["Station", "Gauge", "Setting master", "Real size on the certificate, mm", "Entry in the list of 23 Nov, mm", "Entry read off today, mm"]):
    put(ws, f"{'ABCDEF'[j]}5", t, bold=True, fill=HEAD, box=True, al=MID)
for i, r in enumerate([["1 (Messplatz 1)", "FZ-08", "EM-25-03", 25.0002, 25.0002], ["2 (Messplatz 2)", "FZ-14", "EM-25-07", 24.9930, 25.0000]]):
    for j, v in enumerate(r):
        put(ws, f"{'ABCDE'[j]}{6+i}", v, box=True, fmt="0.0000" if j > 2 else None, al=MID)
    put(ws, f"F{6+i}", None, fill=IN, box=True, fmt="0.0000", al=MID)

put(ws, "A9", "2  The two setting masters, swapped. They show which station is wrong", bold=True, size=11)
for j, t in enumerate(["Setting master", "Measure it at station", "Reading, mm", "If the gauge at station 2 is the cause", "If it is not", "Result"]):
    put(ws, f"{'ABCDEF'[j]}10", t, bold=True, fill=HEAD, box=True, al=MID)
for i, (mst, stn, yes, no) in enumerate([("EM-25-07", "1", 24.993, 25.000), ("EM-25-03", "2, nothing changed", 25.007, 25.000)]):
    r = 11 + i
    put(ws, f"A{r}", mst, box=True, al=MID)
    put(ws, f"B{r}", stn, box=True, al=MID)
    put(ws, f"C{r}", None, fill=IN, box=True, fmt="0.000", al=MID)
    put(ws, f"D{r}", yes, box=True, fmt="0.000", al=MID)
    put(ws, f"E{r}", no, box=True, fmt="0.000", al=MID)
    put(ws, f"F{r}", f'=IF(C{r}="","",IF(ABS(C{r}-D{r})<=$C$30,"gauge",IF(ABS(C{r}-E{r})<=$C$30,"not the gauge","in between")))', box=True, al=MID, bold=True)

put(ws, "A14", "3  Ten axles at both stations. They show if it is the station or the steel", bold=True, size=11)
for j, t in enumerate(["Axle", "Serial number", "Station 1, seat left, mm", "Station 1, seat right, mm", "Station 2, seat left, mm", "Station 2, seat right, mm", "Station 2 minus 1, left", "Station 2 minus 1, right"]):
    put(ws, f"{'ABCDEFGH'[j]}15", t, bold=True, fill=HEAD, box=True, al=MID)
for i in range(10):
    r = 16 + i
    put(ws, f"A{r}", f"Canada, blocked, {i+1}" if i < 5 else f"Stock, {i-4}", box=True, al=LEFT)
    for col in "BCDEF":
        put(ws, f"{col}{r}", None, fill=IN, box=True, fmt="0.000" if col != "B" else None, al=MID)
    put(ws, f"G{r}", f'=IF(COUNT(C{r},E{r})=2,E{r}-C{r},"")', box=True, fmt="+0.000;-0.000;0.000", al=MID)
    put(ws, f"H{r}", f'=IF(COUNT(D{r},F{r})=2,F{r}-D{r},"")', box=True, fmt="+0.000;-0.000;0.000", al=MID)

put(ws, "A27", "4  Reading the result", bold=True, size=11)
put(ws, "A28", "Mean difference, Canada axles", box=True, al=LEFT)
put(ws, "C28", '=IF(COUNT(G16:H20)=0,"",AVERAGE(G16:H20))', box=True, fmt="+0.0000;-0.0000;0.0000", al=MID, bold=True)
put(ws, "D28", "If the gauge is the cause: about +0.007. If it is the steel: about 0.", al=LEFT)
put(ws, "A29", "Mean difference, stock axles", box=True, al=LEFT)
put(ws, "C29", '=IF(COUNT(G21:H25)=0,"",AVERAGE(G21:H25))', box=True, fmt="+0.0000;-0.0000;0.0000", al=MID, bold=True)
put(ws, "D29", "If the gauge is the cause: about +0.007 here too.", al=LEFT)
put(ws, "A30", "Allowed distance from the expected value, mm", box=True, al=LEFT)
put(ws, "C30", 0.002, fill=IN, box=True, fmt="0.000", al=MID)
put(ws, "D30", "My suggestion. Change it if your gauges repeat better or worse.", al=LEFT)
put(ws, "A31", "Verdict", box=True, al=LEFT, bold=True)
put(ws, "C31", '=IF(OR(COUNT(G16:H25)<20,COUNT(C11:C12)<2),"Fill in all yellow cells first",'
               'IF(AND(ABS(C28-0.007)<=C30,ABS(C29-0.007)<=C30,F11="gauge",F12="gauge"),"The gauge at station 2 is the cause",'
               'IF(AND(ABS(C28)<=C30,ABS(C29)<=C30,F11="not the gauge",F12="not the gauge"),"Not the gauge. Look at steel and lathe again",'
               '"In between or mixed. Change nothing and look again")))', box=True, al=LEFT, bold=True)
for r in (28, 29, 30, 31):
    ws.merge_cells(f"A{r}:B{r}")
    ws[f"B{r}"].border = BOX
for r in (28, 29, 30):
    ws.merge_cells(f"D{r}:H{r}")
ws.merge_cells("C31:H31")
for col in "DEFGH":
    ws[f"{col}31"].border = BOX
put(ws, "A33", "Measured by:", al=LEFT)
put(ws, "D33", "Date, time:", al=LEFT)
for ref in ("B33", "C33", "E33", "F33"):
    ws[ref].fill = IN
    ws[ref].border = BOX
ws.merge_cells("B33:C33")
ws.merge_cells("E33:F33")
for r in (5, 10, 15):
    ws.row_dimensions[r].height = 42
page(ws, {"A": 21, "B": 19, "C": 16, "D": 18, "E": 18, "F": 18, "G": 15, "H": 15}, landscape=True, one=True)
ws.print_area = "A1:H33"

# ------------------------------------------------------------------ sheet 2
w2 = wb.create_sheet("Measure again (112)")
put(w2, "A1", "Measure again: all 112 Canada axles AL-2207", bold=True, size=14)
put(w2, "A2", "Start only when the gauge at station 2 is set right and checked. The old values are left out on purpose.")
put(w2, "A4", "Limits", bold=True)
for j, (t, lo, hi) in enumerate([("Seat, mm", 25.002, 25.015), ("Length, mm", 117.9, 118.1)]):
    put(w2, f"B{4+j}", t, box=True, al=MID)
    put(w2, f"C{4+j}", lo, box=True, fmt="0.000", al=MID)
    put(w2, f"D{4+j}", hi, box=True, fmt="0.000", al=MID)
H2 = ["No.", "Serial number\n(Serien-Nr)", "Order\n(Auftrag)", "Note", "Seat left, mm\n(Sitz links)", "Seat right, mm\n(Sitz rechts)", "Length, mm\n(Länge)", "Result\n(Ergebnis)", "Measured by", "Date, time"]
R0 = 9
for j, t in enumerate(H2):
    put(w2, f"{'ABCDEFGHIJ'[j]}{R0-1}", t, bold=True, fill=HEAD, box=True, al=MID)
w2.row_dimensions[R0 - 1].height = 32
n = len(c)
R1 = R0 + n - 1
for i, x in c.iterrows():
    r = R0 + i
    put(w2, f"A{r}", i + 1, box=True, al=MID)
    put(w2, f"B{r}", x.sn, box=True, al=MID)
    put(w2, f"C{r}", x.order, box=True, al=MID)
    put(w2, f"D{r}", "measure twice" if x.sn in F["near"] else None, box=True, al=MID)
    for col, f_ in (("E", "0.000"), ("F", "0.000"), ("G", "0.00")):
        put(w2, f"{col}{r}", None, fill=IN, box=True, fmt=f_, al=MID)
    put(w2, f"H{r}", f'=IF(COUNT(E{r}:G{r})<3,"",IF(AND(E{r}>=$C$4,E{r}<=$D$4,F{r}>=$C$4,F{r}<=$D$4,G{r}>=$C$5,G{r}<=$D$5),"i.O.","n.i.O."))', box=True, al=MID, bold=True)
    put(w2, f"I{r}", None, box=True, al=MID)
    put(w2, f"J{r}", None, box=True, al=MID)
put(w2, "F4", "Measured", al=LEFT)
put(w2, "G4", f'=COUNTIF(H{R0}:H{R1},"i.O.")+COUNTIF(H{R0}:H{R1},"n.i.O.")', bold=True, al=MID, box=True)
put(w2, "H4", f"of {n}", al=LEFT)
put(w2, "F5", "i.O.", al=LEFT)
put(w2, "G5", f'=COUNTIF(H{R0}:H{R1},"i.O.")', bold=True, al=MID, box=True)
put(w2, "F6", "n.i.O.", al=LEFT)
put(w2, "G6", f'=COUNTIF(H{R0}:H{R1},"n.i.O.")', bold=True, al=MID, box=True)
dv = DataValidation(type="decimal", operator="between", formula1="24.95", formula2="25.05", allow_blank=True, errorStyle="warning",
                    error="A seat is normally between 24.95 and 25.05 mm. Typing error?", errorTitle="Check the value")
w2.add_data_validation(dv)
dv.add(f"E{R0}:F{R1}")
w2.conditional_formatting.add(f"H{R0}:H{R1}", FormulaRule(formula=[f'$H{R0}="n.i.O."'], fill=PatternFill("solid", bgColor="F9E0DD"), font=Font(color="A93226", bold=True)))
w2.freeze_panes = f"C{R0}"
page(w2, {"A": 6, "B": 14, "C": 13, "D": 15, "E": 14, "F": 14, "G": 13, "H": 12, "I": 16, "J": 18}, rows=f"{R0-1}:{R0-1}")

# ------------------------------------------------------------------ sheet 3
w3 = wb.create_sheet("Compare (quality)")
put(w3, "A1", "Compare old and new: for quality, not for the measuring room", bold=True, size=14)
put(w3, "A2", "Expected = old reading minus 0.007 mm. Calculated, not measured. Give the measuring room only the first two sheets.")
put(w3, "A4", "Flag if new and expected differ by more than, mm", al=LEFT)
w3.merge_cells("A4:E4")
put(w3, "F4", 0.002, fill=IN, box=True, fmt="0.000", al=MID)
H3 = ["Serial number", "Order", "Turned on", "Old result", "Old left", "Old right", "Expected left", "Expected right", "New left", "New right", "Compare"]
for j, t in enumerate(H3):
    put(w3, f"{'ABCDEFGHIJK'[j]}6", t, bold=True, fill=HEAD, box=True, al=MID)
w3.row_dimensions[6].height = 30
for i, x in c.iterrows():
    r, q = 7 + i, R0 + i
    put(w3, f"A{r}", x.sn, box=True, al=MID)
    put(w3, f"B{r}", x.order, box=True, al=MID)
    put(w3, f"C{r}", x.made.to_pydatetime(), box=True, fmt="dd.mm.yyyy", al=MID)
    put(w3, f"D{r}", x.result, box=True, al=MID)
    put(w3, f"E{r}", float(x.left), box=True, fmt="0.000", al=MID)
    put(w3, f"F{r}", float(x.right), box=True, fmt="0.000", al=MID)
    put(w3, f"G{r}", round(float(x.left) - OFF, 3), box=True, fmt="0.000", al=MID)
    put(w3, f"H{r}", round(float(x.right) - OFF, 3), box=True, fmt="0.000", al=MID)
    sh = "'Measure again (112)'!"
    put(w3, f"I{r}", f'=IF({sh}E{q}="","",{sh}E{q})', box=True, fmt="0.000", al=MID)
    put(w3, f"J{r}", f'=IF({sh}F{q}="","",{sh}F{q})', box=True, fmt="0.000", al=MID)
    put(w3, f"K{r}", f'=IF(COUNT(I{r}:J{r})<2,"",IF(OR(ROUND(ABS(I{r}-G{r}),4)>$F$4,ROUND(ABS(J{r}-H{r}),4)>$F$4),"look","as expected"))', box=True, al=MID, bold=True)
w3.conditional_formatting.add(f"K7:K{6+n}", FormulaRule(formula=['$K7="look"'], fill=PatternFill("solid", bgColor="F7EBDA"), font=Font(color="A8641A", bold=True)))
w3.freeze_panes = "B7"
page(w3, {"A": 14, "B": 13, "C": 13, "D": 11, "E": 11, "F": 11, "G": 12, "H": 12, "I": 11, "J": 11, "K": 15}, rows="6:6")

wb.properties.title, wb.properties.creator = "AL-2207: test and list to measure again (draft)", "Claude, draft for S. Berger"
wb.save(OUT)
print("written:", OUT)
print("axles on the list:", n, " of these rejected / passed:", int((c.result != "i.O.").sum()), "/", int((c.result == "i.O.").sum()))
print("marked 'measure twice':", F["near"])
