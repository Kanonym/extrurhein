# Builds results/KANT1_root_cause_report.docx. Every number in text and tables is read from 08_figures.json.
import json, re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
J = json.load(open("/srv/desk/aj/scratch/08_figures.json")); V = {r["key"]: r["value"] for r in J["rows"]}
OUT = "/srv/desk/aj/Factory_files/results/KANT1_root_cause_report.docx"
k = lambda v: f"{v:,}"; g2 = lambda v: f"{v:.2f}°"
INK, BLUE, SOFT = RGBColor(0x1A, 0x1D, 0x21), RGBColor(0x1F, 0x5C, 0x8B), RGBColor(0x4A, 0x50, 0x58)
def nb(s):   # keep number and unit on one line
    s = re.sub(r"(?<=\d) (?=(kN|h|hours|°C|percent|jobs|working days)\b)", "\u00a0", s)
    s = re.sub(r"(?<=\d) (?=(January|March|June|July|August|September|October|November|December|Nov|Mar|Jun|Jul|Aug|Sep|Dec)\b)", "\u00a0", s)
    return s.replace("Y1/Y2", "Y1/\u2060Y2")
doc = Document(); sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7); sec.left_margin = sec.right_margin = Cm(2); sec.top_margin, sec.bottom_margin = Cm(1.9), Cm(1.8)
def font(st, size, bold=None, color=INK, before=0, after=0, keep=False, line=None):
    f = st.font; f.name = "Arial"; f.size = Pt(size); f.color.rgb = color
    if bold is not None: f.bold = bold
    rf = st.element.get_or_add_rPr().get_or_add_rFonts()
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), "Arial")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    p = st.paragraph_format; p.space_before, p.space_after, p.keep_with_next = Pt(before), Pt(after), keep
    if line: p.line_spacing = line
S = doc.styles
font(S["Normal"], 10.5, after=6, line=1.12); font(S["Title"], 20, True, after=2); font(S["Heading 1"], 13.5, True, BLUE, 15, 5, True); font(S["Heading 2"], 11, True, INK, 10, 4, True)
font(S["List Bullet"], 10.5, after=4, line=1.12); font(S["Caption"], 9, False, SOFT, 2, 10)
pb = S["Title"].element.find(qn("w:pPr")).find(qn("w:pBdr"))
if pb is not None: S["Title"].element.find(qn("w:pPr")).remove(pb)
lang = OxmlElement("w:lang"); lang.set(qn("w:val"), "en-GB"); S["Normal"].element.get_or_add_rPr().append(lang)
def runs(p, text, size=None, color=None):
    for i, part in enumerate(re.split(r"\*\*", nb(text))):
        if part:
            r = p.add_run(part); r.bold = True if i % 2 else None
            if size: r.font.size = Pt(size)
            if color is not None: r.font.color.rgb = color
    return p
def para(text, style=None, **kw): return runs(doc.add_paragraph(style=style), text, **kw)
def bullet(text): return para(text, "List Bullet")
def h1(t): return doc.add_heading(t, 1)
def h2(t): return doc.add_heading(t, 2)
def el(parent, tag, **a):
    e = OxmlElement(tag)
    for n, v in a.items(): e.set(qn("w:"+n), str(v))
    parent.append(e); return e
def shade(cell, fill): el(cell._tc.get_or_add_tcPr(), "w:shd", val="clear", color="auto", fill=fill)
def table(head, rows, widths, size=9.5, num=(), gap=8):
    t = doc.add_table(rows=0, cols=len(widths)); t.alignment = WD_TABLE_ALIGNMENT.LEFT; t.autofit = False
    pr = t._tbl.tblPr; b = el(pr, "w:tblBorders")
    for side in ("top", "bottom", "insideH"): el(b, "w:"+side, val="single", sz=4, space=0, color="C9CED4")
    mar = el(pr, "w:tblCellMar")
    for side, w in (("top", 50), ("left", 80), ("bottom", 50), ("right", 80)): el(mar, "w:"+side, w=w, type="dxa")
    allrows = ([head] if head else []) + rows
    for i, row in enumerate(allrows):
        cells = t.add_row().cells; tr = t.rows[-1]._tr.get_or_add_trPr(); el(tr, "w:cantSplit")
        if head and i == 0: el(tr, "w:tblHeader")
        for j, (c, txt) in enumerate(zip(cells, row)):
            c.width = Cm(widths[j]); p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.05
            if head and i == 0: shade(c, "E4EDF4"); txt = f"**{txt}**"
            if i < len(allrows)-1 and (i == 0 or len(allrows) <= 9): p.paragraph_format.keep_with_next = True
            if j in num: p.alignment = 2
            runs(p, str(txt), size)
    for j, w in enumerate(widths): t.columns[j].width = Cm(w)
    s = doc.add_paragraph(); s.paragraph_format.space_after = Pt(0); s.paragraph_format.line_spacing = Pt(gap); return t
def box(text, fill="E4EDF4"):
    t = doc.add_table(rows=1, cols=1); t.autofit = False; c = t.cell(0, 0); c.width = Cm(17); shade(c, fill); pr = t._tbl.tblPr; el(pr, "w:tblInd", w=90, type="dxa"); mar = el(pr, "w:tblCellMar")
    for side, w in (("top", 130), ("left", 170), ("bottom", 130), ("right", 170)): el(mar, "w:"+side, w=w, type="dxa")
    p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0); runs(p, text, 11); s = doc.add_paragraph(); s.paragraph_format.space_after = Pt(0); s.paragraph_format.line_spacing = Pt(10)
def figure(path, alt, cap):
    p = doc.add_paragraph(); p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(2); p.add_run().add_picture(path, width=Cm(16.4))
    d = p._p.xpath(".//wp:docPr")[0]; d.set("descr", alt); d.set("title", cap.split(".")[0]); para(cap, "Caption")
def field(p, code):
    for typ, txt in (("begin", None), (None, code), ("separate", None), ("t", "1"), ("end", None)):
        r = p.add_run(); r.font.size = Pt(8.5); r.font.color.rgb = SOFT
        if typ in ("begin", "separate", "end"): el(r._r, "w:fldChar", fldCharType=typ)
        elif typ == "t": r.text = txt
        else: i = el(r._r, "w:instrText"); i.set(qn("xml:space"), "preserve"); i.text = txt
tb = S["Footer"].element.find(qn("w:pPr")).find(qn("w:tabs"))
if tb is not None: S["Footer"].element.find(qn("w:pPr")).remove(tb)
fp = sec.footer.paragraphs[0]; fp.paragraph_format.tab_stops.add_tab_stop(Cm(17), WD_TAB_ALIGNMENT.RIGHT)
runs(fp, "KANT1 root cause report, draft, 8 December 2026\tPage ", 8.5, SOFT); field(fp, "PAGE"); runs(fp, " of ", 8.5, SOFT); field(fp, "NUMPAGES")
cp = doc.core_properties; cp.title = "KANT1 bends too open: root cause report"; cp.author = "Claude"; cp.last_modified_by = "Claude"; cp.subject = "Draft, 8 December 2026"; cp.comments = ""; cp.language = "en-GB"

# ------------------------------------------------------------------ page 1
doc.add_paragraph("KANT1 bends too open: root cause report", style="Title")
para("Draft, 8 December 2026. Made from the four files in the folder Factory_files.", color=SOFT)
h1("1. Result")
box("**KANT1 has wear in its hydraulics. I am very sure of that.** Two parts fit: the cylinder seals (Kolbendichtungen Y1/Y2) or the proportional valve Y5 (Proportionalventil). Your files cannot show which one. Two answers from maintenance should settle it. Until then, do not open the cylinders and do not order a valve block.")
para(f"**Basis:** the correction list up to yesterday ({V['n']} jobs since 3 August 2026), the shift leader's note of 7 December, the manual excerpt (sections 7.2 and 9.4) and the machine book. **The machine book ends on 30 September 2026, {V['blind']} days ago.** Later work is only in the maintenance system.")
table(["Question", "Answer", "How sure", "Why"], [
    ["Is the error real, and does it grow?", "Yes", "Certain", f"{g2(V['m8'])} on average in August, {g2(V['m12'])} in the first days of December, from {V['n']} jobs"],
    ["Is it wear in the hydraulics?", "Yes", "Very sure", "The error grows with press force and with oil temperature. The manual (9.4) gives this sign for worn seals and for a worn valve"],
    ["Is it the pressure sensor (Druckaufnehmer)?", "No", "Very sure", f"Heavy jobs need {V['ratio4']} times the correction of light jobs. With a drifting sensor the error would be about the same at every force (manual 9.4)"],
    ["Is it the tools or the sheet?", "No", "Fairly sure", "Swapping the tools changed nothing and KANT2 bends the same sheet correctly. This is from the shift leader's note, without figures"],
    ["Seals or valve?", "**Open**", "About even", "Same sign in the manual, and it can be both. Only the oil reports or the work done since October can tell them apart"]], [4.3, 1.7, 2.3, 8.7])
# ------------------------------------------------------------------ what settles it
h1("2. What settles it")
para("**Cheapest discriminating test:** ask maintenance for all work on KANT1 since 1 October and for every oil report they have. This needs no work on the press and separates the seals from the valve. If there is no oil report, take an oil sample today. The manual's limit is 20/18/15. Higher numbers mean dirtier oil.")
table(["Seal kit changed since 1 October?", "Oil report", "Then it is", "What to do"], [
    ["No", "Worse than 20/18/15", "**The valve Y5**, by the manual", "Replace the valve block and the oil. Change the overdue seal kit and the filter in the same stop"],
    ["No", "20/18/15 or better", "**More likely the seals**", "Change the seal kit and the filter. If the correction does not fall back, check the valve"],
    ["Yes", "Worse than 20/18/15", "**The valve Y5**", "Replace the valve block, the oil and the filter"],
    ["Yes", "20/18/15 or better", "**Neither fits the manual**", "Check the valve and the sensor. Call the maker's service"]], [3.5, 3.1, 3.9, 6.5])
bullet(f"**A seal change since October did not help, if there was one.** No weekend since then shows a drop of more than {V['drop']:.2f}°. After last weekend there is only one day of jobs, with no clear change.")
bullet("**Old oil reports count too.** The filter was new on 16 June, so the oil may be clean again today although dirty oil wore the valve before that.")
# ------------------------------------------------------------------ today
h1("3. Today")
table(["", "What", "Who", "When"], [
    ["1", "Check that the ram (the upper beam) holds its position while the press stands still. Worn seals or a worn valve can let it sink. Before anyone opens the hydraulics: lock out the press and support the ram. This is general safety knowledge, not from your files", "Maintenance", "Before the next tool change"],
    ["2", "Look up all work on KANT1 since 1 October. Was the seal kit changed?", "Maintenance", "This morning"],
    ["3", "Find the oil reports, old ones too. If there are none, take a sample from the warm, running press before anyone changes the oil or the filter", "Maintenance", "Today"],
    ["4", "Reserve one stop of at least 11 hours for the seal kit, the filter and the oil. By the manual they are due now or within weeks, whatever the oil report says, unless done since October. Ask for the delivery time of the valve block, but do not order it yet", "You, maintenance, purchasing", "Today"],
    ["5", "Give jobs above 1,100 kN to KANT2 if it can take them. Otherwise run them early, while the oil is cool", "You, shift leader", "From today"],
    ["6", "Measure the first part of every job, and again after a few hours, because the oil keeps warming up. Section 4 has start values", "Operators", "From today"],
    ["7", "Check whether parts with open bends have left the house since summer", "Quality", "This week"]], [0.7, 10.2, 3.3, 2.8])
# ------------------------------------------------------------------ start values
h1("4. Start values for the correction until the repair")
para("For the first part of a job. Read the press force and the oil temperature at the press, set this correction, measure, then fine-tune as you do now.")
table(["Press force"]+[f"Oil {t} °C" for t in J["TT"]], [[f"{f:,} kN"]+[f"{x:.1f}°" for x in row] for f, row in zip(J["FF"], J["tab"])], [3.5]+[2.3]*5, num=(1, 2, 3, 4, 5))
bullet("The values are for this week. Add about 0.1° for each further week.")
bullet("**After any repair on the hydraulics this table is void.** Start again without a correction and measure.")
inb = re.search(r"(\d+) of (\d+) jobs", V["bt"]); bullet(f"Tested: built only on jobs up to 27 November, the same method came within 0.15° for {inb[1]} of the {inb[2]} jobs after that.")
# ------------------------------------------------------------------ evidence 1
h1("5. What the correction list shows")
para("The list holds the correction set by hand for each job. I read it as the size of the error.").paragraph_format.keep_with_next = True
figure("/srv/desk/aj/scratch/chart1_time.png", "Chart of all jobs from August to December 2026. The hand correction rises from about 0.15 degrees to about 1.0 degree on light jobs and 1.85 degrees on heavy jobs, with no drop.",
       "Figure 1. The error grows every month, fastest on heavy jobs. Each mark is one job, the lines are weekly averages. Grey: jobs between 500 and 1,100 kN.")
figure("/srv/desk/aj/scratch/chart2_force.png", "Chart of the hand correction against press force for the last four weeks. It rises from about 0.8 degrees at 300 kN to about 2.0 degrees at 1,650 kN. A flat dashed line shows how a drifting pressure sensor would look.",
       f"Figure 2. The last four weeks, {V['n4']} jobs: the more force, the bigger the error. The solid line is the trend at equal oil temperature.")
bullet(f"**It is the force, not the thickness.** The error grows by {V['b']} percent for each extra 100 kN. In the last four weeks jobs up to 500 kN needed {g2(V['lo4'])} and jobs above 1,100 kN needed {g2(V['hi4'])}. At equal force, thickness makes no measurable difference. Thick sheet is worse because it needs more force.")
bullet(f"**It is the warm oil, not the shift.** The error grows by {V['c']} percent for each extra 10 °C. The oil has {V['oil1']} °C at the first job of the day and {V['oil9']} °C at the last, so the same job needs about {V['warm']}° more in the evening. At equal oil temperature, the time of day makes no measurable difference.")
bullet(f"**It is speeding up.** At equal load the error grew by {V['s1']:.2f}° a week until mid-September and by {V['sw']:.2f}° a week over the last eight weeks. The change is gradual. Nothing jumps when the seal kit passes its limit, so that date proves nothing.")
bullet("**No repair has helped so far.** There is no day after which the error falls and stays down.")
bullet(f"**Yesterday was not better.** The average of {g2(V['last'])} looks low only because none of the ten jobs was heavy. At equal load it was {V['eq7'].split(' / ')[0]}°, against {V['eq7'].split(' / ')[1]}° the week before.")
# ------------------------------------------------------------------ evidence 2
h1("6. What the machine book shows")
over = "{} h over, unless changed since October"
table(["Part", "Last entry", "Hours since", "Limit (7.2)", "State on 7 December"], [
    ["Seal kit Y1/Y2", "12 Nov 2024 at 6,912 h", k(V["sealage"]), "4,000", over.format(V["sealover"])],
    ["Oil filter", "16 Jun 2026 at 10,442 h", k(V["fltage"]), "1,000", over.format(V["fltover"])],
    ["Hydraulic oil", "18 Mar 2025 at 7,688 h", k(V["oilage"]), "4,000", f"{V['oilleft']} h left, about {V['oilwd']} working days"],
    ["Valve Y5, check", "None", "", "By oil report", "Unknown"],
    ["Pressure sensor, calibration", "None", "", "Yearly", f"Unknown, no entry in {V['span']} days of the book"]], [3.7, 4.2, 2.1, 2.6, 4.4])
para(f"The biggest gap is the oil filter before the present one. It stayed in for **{k(V['fltold'])} hours**, from March 2025 to June 2026. The limit is 1,000. Dirty oil is therefore possible, but nothing in these files measures it.")
# ------------------------------------------------------------------ cause behind the cause
h2("The cause behind the cause")
para(f"Whichever part it is, it seems nothing warned anyone when the hours ran out. The machine book has columns for date, hours and entry, but none for the next due date. One filter ran {k(V['fltoldover'])} hours over its limit. The seal kit passed its limit in mid-September without an entry. The yearly sensor calibration never appears.")
para("Proposal for the maintenance planner, a draft:")
bullet("Track the hours of KANT1 in the system and warn 200 hours ahead: filter at 1,000, seal kit and oil at 4,000.")
bullet("Take an oil sample at every filter change. Check valve Y5 when the oil is worse than 20/18/15.")
bullet(f"Watch the daily average of the correction. An alarm at {V['ucl']:.2f}° would have gone off on 18 August, {V['alarm']} weeks ago.")
bullet("Check KANT2 for the same gaps.")
# ------------------------------------------------------------------ causes
h1("7. The causes, step by step")
para("The seals and the valve share first place. The pressure sensor comes third and is ruled out as the main cause.")
h2("Tied first: cylinder seals Y1/Y2 worn (Kolbendichtungen)")
W = [3.6, 7.0, 6.4]
table(["Step", "For", "Against"], [
    ["1. The seals are worn", f"Last changed on 12 November 2024 at 6,912 h (machine book). Limit 4,000 h (manual 7.2). {k(V['sealage'])} h today, if nobody changed them since October", f"The error was already there on 3 August, when the kit had {V['sealaug']} h and was inside its limit. **Weak point of this chain:** hours are not wear, and nobody has looked at the seals"],
    ["2. Worn seals let oil slip past, more under high force and with warm oil", "The error grows with press force and oil temperature (list). This is the manual's sign for worn seals (9.4)", "The manual gives valve Y5 the same sign"],
    ["3. The bend stays too open, more every month", f"{g2(V['m8'])} in August, {g2(V['m12'])} in December (list). KANT2 bends the same sheet correctly (note)", "None found. The list shows the correction, not the measured angle"]], W, 9)
para("**Would confirm it:** the oil is 20/18/15 or better and the kit was not changed since 1 October. Final proof is a new kit: the correction falls back and stays down.")
para("**Would rule it out:** the maintenance system shows a seal change after 1 October. The error kept rising, so it would most likely not be the seals.")
h2("Tied first: proportional valve Y5 worn (Proportionalventil)")
table(["Step", "For", "Against"], [
    ["1. The oil got dirty", f"One filter stayed in for {k(V['fltold'])} h, from 18 March 2025 to 16 June 2026 (machine book). Limit 1,000 h (manual 7.2)", "The filter was new on 16 June and the oil is still inside its 4,000 h. **Weak point of this chain:** no oil report in the files"],
    ["2. Dirty oil wore the valve", "The manual ties the valve check to the oil report (7.2) and valve wear to oil worse than 20/18/15 (9.4). Drawn back, the error starts in early July, weeks after the long filter run (estimate)", "No record of anyone checking the valve"],
    ["3. A worn valve lets oil slip past, more under high force and with warm oil", "The error grows with press force and oil temperature (list). This is the manual's sign for a worn valve (9.4)", "The manual gives the seals the same sign"],
    ["4. The bend stays too open, more every month", "As for the seals", "As for the seals"]], W, 9)
para("**Would confirm it:** an oil report worse than 20/18/15. Final proof is a new valve block and fresh oil: the correction falls back and stays down.")
para("**Would rule it out:** old and new oil reports are all 20/18/15 or better.")
h2("Third: pressure sensor drifted (Druckaufnehmer)")
table(["Step", "For", "Against"], [
    ["1. The sensor reads wrong", "Calibration is due yearly (manual 7.2). The machine book has no entry for it", f"At equal thickness the force readings have not moved since August ({V['kNdrift'].split(' (')[0].replace(' %', ' percent')}, inside the scatter), if the list takes them from this sensor"],
    ["2. The error is about the same at every force", "None. **This is where the chain breaks**", f"{g2(V['hi4'])} on heavy jobs against {g2(V['lo4'])} on light jobs (list)"]], W, 9)
para("**Would confirm it:** a calibration finds a deviation big enough to explain the error.")
para("**Would rule it out for good:** the calibration is clean. Do it in the same stop, because it is due anyway.")
# ------------------------------------------------------------------ gaps
h1("8. What the files do not show, and who would have it")
table(["Missing", "Why it matters", "Who would have it"], [
    ["Work on KANT1 since 1 October", "Shows whether seals, valve, filter or oil were already changed", "Maintenance, in the system the machine book points to"],
    ["Oil reports with the cleanliness code", "The manual's only sign that tells the valve from the seals", "Maintenance, or the lab that tested the oil"],
    ["Condition of the seals and the valve", "Final proof", "Maintenance, once the press is open"],
    ["Calibration of the pressure sensor", "Would close the third cause", "Maintenance or quality"],
    ["Measured angles, tolerances, what was shipped", "Whether bad parts left the house. The list shows only the correction", "Quality"],
    ["Corrections on KANT2", "Would turn the shift leader's sentence into a figure", "Shift leader"],
    ["Corrections before 3 August", "The true start of the error", "Shift leader, operators"],
    ["Left and right end of a bend", "If one end is more open, look first at the cylinder on that side. This is general experience, not from your manual", "Operators can tell you today"]
    ], [5.0, 7.2, 4.8])
# ------------------------------------------------------------------ appendix
h1("Appendix A. Control chart and checks")
para("The control chart uses the daily averages of the correction. Its limits come from the first ten working days, which already carry the start of the error. They are not tolerance limits. The angle tolerance is not in the files.")
table(["Control chart", "Value"], [["Centreline", f"{V['cl']:.3f}°"], ["Upper control limit (UCL)", f"{V['ucl']:.3f}°"], ["Lower control limit (LCL)", f"{V['lcl']:.3f}°"], ["Basis", V["basis"]], ["Run rule", V["rule"]], ["Days above the UCL", V["over"]]], [5.0, 12.0], 9)
h2("Checks that found nothing")
bullet(f"Time of day (the list has no shift column), once the oil temperature is known: no effect (p = {V['pH']}).")
bullet(f"Sheet thickness, once the press force is known: no effect (p = {V['pmm']}).")
bullet(f"Oil temperature at the same hour, August to December: no change ({V['oildrift'].replace(' C (range', ' °C, range').replace(')', '').replace('-', '\u2212')}).")
bullet("The list itself: no missing day, no double entry, no empty cell.")
h2("Checks that could not run")
bullet("Work since 1 October against the error, and KANT1 against KANT2: not in the files.")
bullet("Operator, tool, sheet batch, customer, left and right end of the bend: not in the list.")
bullet("Earlier cases: there are no fault reports in the files. That does not make this the first case. The machine book does not say why the seal kit was changed in November 2024.")
h2("What could still prove this report wrong")
bullet("The manual describes a sensor that is off by the same amount everywhere. A sensor can also go wrong in its scale. Then the error would grow with force too. The steady force readings speak against it, and the calibration would settle it.")
bullet("KANT2 shows the same growing correction. Then the cause would lie outside KANT1.")
bullet("The full manual names more causes than the three in this excerpt.")
h2("Formal documents")
bullet("No 8D report was drafted. It needs an approved nonconformance report that names the angle tolerance, and neither is in the files.")
bullet("No supplier flag was raised. Nothing points to bought material.")
bullet("The Quality Register was not updated: there is no report number, and this work stayed in your folder.")
h1("Appendix B. Timeline")
table(["Date", "What happened", "Source"], [
    ["12 Nov 2024", "Seal kit Y1/Y2 changed at 6,912 h", "Machine book"], ["18 Mar 2025", "Hydraulic oil and filter changed at 7,688 h", "Machine book"],
    ["16 Jun 2026", f"Oil filter changed at 10,442 h, after {k(V['fltold'])} h", "Machine book"], ["about 10 Jul 2026", f"Error starts, drawn back from the first four weeks{V['start'][V['start'].index(' (')+2:-1].replace('range', ' (range')})".replace("weeks (", "weeks ("), "Estimate"],
    ["3 Aug 2026", f"Correction list starts, {g2(V['w1'])} on average in the first week", "List"], ["18 Aug 2026", "First daily average above the control limit", "List"],
    ["10 to 15 Sep 2026", "Seal kit passes 4,000 h", "Machine book"], ["30 Sep 2026", "Machine book closed at 11,018 h", "Machine book"],
    ["7 Dec 2026", f"Last job in the list. {k(V['now'])} operating hours", "List, note"]], [3.4, 10.4, 3.2], 9)
para(f"The list runs on local time: the first job of the day stays at about 06:30 through the clock change of 25 October. The machine book has dates only, so the two sources match to the day and no finer. No event appears in both, so I could not test the match directly. No finding here needs more than the day.")
h1("Appendix C. Figures and where they come from")
def nice(r):
    v = r["value"]; v = (k(v) if isinstance(v, int) and v >= 1000 else v); return [r["name"].replace(" 10 C", " 10 °C").replace(" C)", " °C)").replace("38 C", "38 °C"), str(v).replace(" C (", " °C (").replace("-0.00", "0.00").replace("-", "\u2212") if not re.search(r"[A-Za-z]-[A-Za-z]", str(v)) else str(v), r["source"].capitalize(), r["filter"].replace(" C", " °C") if " C" in r["filter"] and "Cause" not in r["filter"] else r["filter"]]
skip = {"s2", "gap", "top", "sd", "slopeF", "cl", "ucl", "lcl", "basis", "rule", "over"}
short = {"Correction list": "List"}
rows = [nice(r) for r in J["rows"] if r["key"] not in skip]
table(["Figure", "Value", "Where it comes from"], [[a, b, f"{short.get(c, c)}: {d}"] for a, b, c, d in rows], [6.6, 3.9, 6.5], 8)
para("The control chart figures are in Appendix A. The programs and their printouts are in /srv/desk/aj/scratch, numbered in the order they ran.", size=9)
doc.save(OUT); print("saved", OUT)
