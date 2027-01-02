"""Step 10: builds the Word report. Every number comes from figures.json (step 8) or is read from a source document."""
import json

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from common import OUT, SCRATCH

F = json.load(open(SCRATCH / "figures.json"))
INK, MUTED, ACCENT = RGBColor(0x1A, 0x1D, 0x21), RGBColor(0x5B, 0x63, 0x6B), RGBColor(0x1F, 0x5C, 0x8B)
W = 17.0  # usable width in cm

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.0); sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.8)
doc.core_properties.title = "KANT1 bends too open: root cause report"
doc.core_properties.author = "Claude"; doc.core_properties.comments = "Draft for internal use"

cmp_ = doc.settings.element.find(qn("w:compat"))
if cmp_ is None:
    cmp_ = OxmlElement("w:compat"); doc.settings.element.append(cmp_)
for x in list(cmp_.findall(qn("w:compatSetting"))):
    if x.get(qn("w:name")) == "compatibilityMode": cmp_.remove(x)
x = OxmlElement("w:compatSetting"); x.set(qn("w:name"), "compatibilityMode"); x.set(qn("w:uri"), "http://schemas.microsoft.com/office/word"); x.set(qn("w:val"), "15"); cmp_.append(x)
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5); st.font.color.rgb = INK
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.08
for name, size, before, after in [("Title", 21, 0, 2), ("Heading 1", 14, 15, 5), ("Heading 2", 11.5, 11, 3)]:
    h = doc.styles[name]; h.font.name = "Calibri"; h.font.size = Pt(size); h.font.bold = True
    h.font.color.rgb = ACCENT if name == "Heading 1" else INK
    rf = h.element.get_or_add_rPr().get_or_add_rFonts()
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia"): rf.set(qn(a), "Calibri")
    h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(before), Pt(after); h.paragraph_format.keep_with_next = True
bd = doc.styles["Title"].element.find(".//" + qn("w:pBdr"))
if bd is not None: bd.getparent().remove(bd)


def runs(p, text, size=None, color=None):
    """**bold** inside a text."""
    for i, part in enumerate(text.split("**")):
        if not part: continue
        r = p.add_run(part); r.bold = bool(i % 2)
        if size: r.font.size = Pt(size)
        if color is not None: r.font.color.rgb = color
    return p


def para(text, size=None, color=None, after=None, keep=False, style=None):
    p = runs(doc.add_paragraph(style=style), text, size, color)
    if after is not None: p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.keep_with_next = keep
    return p


def bullet(text, style="List Bullet"):
    p = runs(doc.add_paragraph(style=style), text); p.paragraph_format.space_after = Pt(3); return p


def shade(cell, hexcol):
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hexcol); cell._tc.get_or_add_tcPr().append(s)


def borders(tbl, inner="D6D9DD", outer=None):
    b = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        x = OxmlElement(f"w:{e}")
        on = e in ("top", "bottom", "insideH") or outer
        x.set(qn("w:val"), "single" if on and e != "insideV" else "nil"); x.set(qn("w:sz"), "4"); x.set(qn("w:color"), outer or inner); b.append(x)
    tbl._tbl.tblPr.append(b)


def margins(tbl, top=50, side=90):
    m = OxmlElement("w:tblCellMar")
    for e, v in (("top", top), ("left", side), ("bottom", top), ("right", side)):
        x = OxmlElement(f"w:{e}"); x.set(qn("w:w"), str(v)); x.set(qn("w:type"), "dxa"); m.append(x)
    tbl._tbl.tblPr.append(m)


def table(head, rows, widths, size=9.5, center=(), first_bold=False, together=True):
    t = doc.add_table(rows=1, cols=len(head)); t.alignment = WD_TABLE_ALIGNMENT.LEFT; t.autofit = False
    borders(t); margins(t)
    def fill(cell, text, bold=False, c=False):
        p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.03
        for j, line in enumerate(str(text).split("\n")):
            if j:
                p = cell.add_paragraph(); p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(3); p.paragraph_format.line_spacing = 1.03
            runs(p, f"**{line}**" if bold else line, size)
            if c: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, h in enumerate(head):
        fill(t.rows[0].cells[i], h, True, i in center); shade(t.rows[0].cells[i], "E4EDF4")
    hd = OxmlElement("w:tblHeader"); hd.set(qn("w:val"), "true"); t.rows[0]._tr.get_or_add_trPr().append(hd)
    for r in rows:
        cs = t.add_row().cells
        for i, x in enumerate(r): fill(cs[i], x, first_bold and i == 0, i in center)
    for row in t.rows:
        cant = OxmlElement("w:cantSplit"); cant.set(qn("w:val"), "true"); row._tr.get_or_add_trPr().append(cant)
        for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    for i, w in enumerate(widths): t.columns[i].width = Cm(w)
    for row in (t.rows[:-1] if together else t.rows[:2]):
        for c in row.cells:
            for q in c.paragraphs: q.paragraph_format.keep_with_next = True
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(4); sp.paragraph_format.line_spacing = 0.6
    return t


def box(paras, fill="E4EDF4", line="1F5C8B"):
    t = doc.add_table(rows=1, cols=1); t.autofit = False; borders(t, outer=line); margins(t, 110, 170)
    c = t.rows[0].cells[0]; c.width = Cm(W); shade(c, fill)
    for i, x in enumerate(paras):
        p = c.paragraphs[0] if i == 0 else c.add_paragraph()
        runs(p, x, 10.5); p.paragraph_format.space_after = Pt(5 if i < len(paras) - 1 else 0)
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(4); sp.paragraph_format.line_spacing = 0.6


def picture(name, alt, caption):
    p = para(caption, keep=True, after=3)
    q = doc.add_paragraph(); q.add_run().add_picture(str(SCRATCH / name), width=Cm(W)); q.paragraph_format.space_after = Pt(8)
    d = q._p.find(".//" + qn("wp:docPr")); d.set("descr", alt); d.set("title", name)


def field(p, code):
    for typ, txt in (("begin", None), (None, code), ("end", None)):
        r = p.add_run(); r.font.size = Pt(8.5); r.font.color.rgb = MUTED
        if typ: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), typ)
        else: e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        r._r.append(e)


fp = sec.footer.paragraphs[0]; runs(fp, "KANT1 root cause report, 8 December 2026. Draft for internal use. Page ", 8.5, MUTED); field(fp, "PAGE"); runs(fp, " of ", 8.5, MUTED); field(fp, "NUMPAGES")

# ------------------------------------------------------------------ text
doc.add_paragraph("KANT1 bends too open: root cause report", style="Title")
para("Sheet metal hall, bending press KANT1 (170 t). 8 December 2026. Draft for internal use: nothing in it has been tested on the press yet.", 10, MUTED, after=8)

doc.add_heading("1. Result", 1)
box([f"**Most likely cause: the piston seals in the cylinders Y1/Y2 of KANT1 are worn.** They let oil slip past the pistons. The press loses force, and the bend stays too open. The seals have run {F['seal_age']:,} hours. The manual says to change them at 4,000.",
     "**The cause behind it: a wrong record.** The seal change was closed in the system for KANT1 on 10 October (order IH-26-0972). The paper worksheet says the kit went into KANT2 and KANT1 is still open. The order list shows no new order for KANT1.",
     "**Second candidate: proportional valve Y5.** It gives the same signs, and the oil sample of 9 November fits it. The files show no test of the valve.",
     "**What to do:** change the seals on KANT1 first, on Saturday, 12 December, if a kit is there. Hold the valve offer (14,860 euros) until the result is known."])
table(["Statement", "How sure", "Why"], [
    ["The fault is in the hydraulics of KANT1", "Very sure", "The manual extract lists three causes for this fault. The pressure sensor is ruled out, so the seals and valve Y5 remain. New tools made no difference, and KANT2 bends the same sheet right (note of 7 December)."],
    ["KANT1 still has its old seals", "As good as certain", "The worksheet says so. Only one seal kit was withdrawn in 2026, and no second order exists. The error did not drop after 10 October, which fits."],
    ["The old seals cause the error", "Very likely, not proven", f"They are {F['seal_over']} hours over their interval. The error was already growing in August, when the oil was still within the valve limit. But the files show no test of the seals or the valve."]],
    [4.6, 3.0, 9.4], first_bold=True)
para("These ratings are judgements from the evidence, not calculated probabilities.", 9.5, MUTED)

doc.add_heading("2. Candidate causes, ranked", 1)
doc.add_heading("First: worn piston seals Y1/Y2", 2)
para("**Chain:** the kit goes into KANT2 → KANT1 keeps its seals from November 2024 → the seals leak inside → force is lost → the bend stays too open.", keep=True)
table(["Link", "For", "Against"], [
    ["1. The kit went into KANT2, not into KANT1", "Worksheet IH-26-0972: “Kantbank 2 gemacht, nicht die 1” and “Kantbank 1 fehlt noch”.\nOne kit withdrawn in 2026 (document 49001679, 9 Oct).\nKANT2 had one hydraulic stop that week, on Friday 9 Oct at 18:52. The worksheet names oil at its cylinder on that Friday.",
     f"The order list and the October report name KANT1.\nThe worksheet file is typed and has no signature.\nKANT2's hydraulic stops went from {F['KANT2_b']:.2f} to {F['KANT2_a']:.2f} a day after 10 Oct. That is too small a change to prove anything."],
    ["2. KANT1 still runs on the seals of 12 Nov 2024", f"Machine book: changed at 6,912 h. Reading on 7 Dec: {F['h_now']:,} h.\nNo second kit and no second order up to 4 Dec.", "Nothing found. The machine book ends on 30 Sep."],
    ["3. The seals leak inside, more with high force and warm oil", f"Manual 9.4 names these signs. In November the error grew by {F['eff_force'][3]:.2f} degrees per 1,000 kN and by {F['eff_oil'][3]:.2f} degrees per 10 °C.\nHydraulic stops rose from {F['hyd_month'][0]} a day in August to {F['hyd_month'][3]} in November. Since 3 Aug they have cost KANT1 {F['hyd_h']:.1f} hours.",
     "**Weak point of this chain:** nobody has measured the leak. A worn valve Y5 would give the same signs."],
    ["4. The bend stays too open, more every month", f"Mean correction {F['err_aug']:.2f} degrees in August, {F['err_nov']:.2f} in November. No drop on 10 Oct (jump {F['jump']:+.2f} degrees).", "None, but this link fits the valve just as well."]],
    [4.0, 7.3, 5.7], size=9.2, first_bold=True)
para("**Confirm test:** fit new seals to KANT1, then bend thick sheet in the morning and in the evening. The error stays below 0.2 degrees both times.", after=2)
para("**Kill test:** worker 4411 and the Meister say the kit did go into KANT1. Or both cylinders hold their pressure in a leak test.")

doc.add_heading("Second: proportional valve Y5 is worn", 2)
para("**Chain:** dirt in the oil → the valve wears → force is lost → the bend stays too open.", keep=True)
table(["Link", "For", "Against"], [
    ["1. The oil is dirty enough to harm the valve", "Sample of 9 Nov: 21/19/16. The manual's limit for the valve is 20/18/15. Lab: “Ventile gefährdet” (valves at risk).", f"Sample of 17 Aug: 19/17/14, within the limit. That week the error was already {F['err_oilaug']:.2f} degrees and growing."],
    ["2. The valve is worn", "Nothing. **This is the weak point of this chain.** The lab says “at risk”, not “worn”.", "No test, check or repair of Y5 in the order list or the machine book. The manual asks for a check before a replacement (7.2)."],
    ["3. Force is lost, and the bend stays too open", "Manual 9.4 names the same signs as for the seals.", "The jobs fit worn seals just as well."]],
    [4.0, 7.3, 5.7], size=9.2, first_bold=True)
para("**Confirm test:** in a leak test the cylinders hold their pressure with the valve shut off, and lose it through the valve. Or the error stays after the seal change.", after=2)
para("**Kill test:** the error is gone after the seal change.")

doc.add_heading("Third: both, the seals first and then the valve", 2)
para("**Chain:** the old seals wear → particles get into the oil → the dirty oil wears the valve → both lose force.", keep=True)
table(["Link", "For", "Against"], [
    ["1. Worn seals have dirtied the oil", f"From August to November the oil got two classes dirtier. That is about four times as many particles. The filter was still within its interval on 9 Nov (about {F['filt_nov']:,.0f} of 1,000 h).", "Nobody has checked what the particles are. They may come from another part."],
    ["2. The dirty oil has worn the valve", "Nothing. **This is the weak point of this chain.**", "No test of Y5 in the files."]],
    [4.0, 7.3, 5.7], size=9.2, first_bold=True)
para("**Confirm test:** after the seal change the error is smaller, but it still grows with force.", after=2)
para("**Kill test:** the error is gone after the seal change.")

doc.add_heading("Ruled out", 2)
bullet(f"**Pressure sensor.** Calibrated on 14 September: 0.2 bar off at 280 bar, 1.5 bar allowed. It would also give about the same error at every force. In November the error was {F['nov_lo']:.2f} degrees up to 500 kN and {F['nov_hi']:.2f} degrees over 1,100 kN.")
bullet("**Tools and sheet.** The tools were swapped without effect, and KANT2 bends the same sheet right. Both come from the shift leader's note; the files hold no measurement of it.")
bullet(f"**The late shift.** Evenings are worse because the oil is warmer. At the same force, date and oil temperature the late shift adds only {F['late']:.2f} degrees.")
box(["**Cheapest discriminating test:** ask worker 4411 and the Meister which press got the kit on 10 October. It takes two minutes. If it was KANT2, the seals stay in first place. If it was KANT1, the valve moves up. Next comes the leak test: it separates the seals from the valve before any part is changed."], fill="F2F3F5", line="D6D9DD")

doc.add_heading("3. How the search went the wrong way", 1)
table(["Date", "What happened", "Source"], [
    ["12 Nov 2024", "Seals on KANT1 changed at 6,912 h", "Machine book"],
    ["3 Aug 2026", f"First jobs in the file. Mean correction in the first week {F['err_first']:.2f} degrees. The seals are about {round(F['seal_aug'], -2):,.0f} h old", "Corrections, machine book"],
    ["17 Aug", f"Oil still within the valve limit. Error {F['err_oilaug']:.2f} degrees and growing", "Oil samples, corrections"],
    [f"about {F['seal_limit']}", "The seals reach 4,000 h", "Calculated from two readings"],
    ["30 Sep", "Machine book of KANT1 closed. From October all work is only in the system", "Machine book"],
    ["9 Oct, Friday", "One seal kit withdrawn for order IH-26-0972", "SAP withdrawals"],
    ["10 Oct, Saturday", "Paper: kit fitted to KANT2, KANT1 still open, order a new kit.\nSystem: order closed for KANT1", "Worksheet, order list"],
    ["October", "The monthly report lists the seal change on KANT1 as done", "Monthly report"],
    ["9 Nov", "Oil over the valve limit", "Oil samples"],
    ["26 Nov", "Enquiry for a new valve block", "Offer 8841"],
    ["18 Dec", "Offer 8841 ends", "Offer 8841"]],
    [3.2, 9.6, 4.2])
para(f"With the wrong record, the seals of KANT1 look about {F['seal_sys']:,.0f} hours old today. That leaves the valve as the only suspect. The stop reason “01 Hydraulik, Ventil” may have added to this, but it covers every hydraulic stop and does not point to the valve.")
para("This is a gap in the process, not one person's mistake. The worksheet is clear. What seems to be missing is the step that carries a remark from paper into the system.")

doc.add_heading(f"4. What the {F['jobs']} jobs show", 1)
para("The file holds the hand correction of every job on KANT1 from 3 August to 7 December. I read the correction as the size of the error.", after=4)
picture("chart1_error_over_time.png", "Hand correction per job on KANT1 from August to December 2026 with the weekly mean. It rises from about 0.1 to 1.3 degrees and does not drop on 10 October.", "**The error grew straight through 10 October.** If worn seals are the cause, new seals on KANT1 would show as a drop.")
m5 = ["August", "September", "October", "November", "1-7 Dec"]
table(["", *m5], [
    ["Jobs", *[str(F["n_" + x]) for x in ("aug", "sep", "oct", "nov", "dec")]],
    ["Mean correction (degrees)", *[f"{F['err_' + x]:.2f}" for x in ("aug", "sep", "oct", "nov", "dec")]],
    ["Extra error per 1,000 kN (degrees)", *[f"{x:.2f}" for x in F["eff_force"]]],
    ["Extra error per 10 °C oil (degrees)", *[f"{abs(x):.2f}" for x in F["eff_oil"]]],
    ["Hydraulic stops on KANT1 per working day", *[f"{x:.1f}" for x in F["hyd_month"]]]],
    [6.5, 2.1, 2.1, 2.1, 2.1, 2.1], center=(1, 2, 3, 4, 5))
picture("chart2_error_by_force.png", "Mean hand correction against press force for August to November 2026. The lines get higher and steeper every month.", "**The more force, the bigger the error, and the effect gets stronger every month.** This is the sign of a leak, not of a drifting sensor.")

doc.add_heading("5. Plan", 1)
box(["**Safety first.** Follow your lockout procedure before anyone works on the press. Block the beam and release the oil pressure. If the beam ever sinks by itself, stop the press at once. This report is not a safety assessment."], fill="F9E9E7", line="A93226")
table(["When", "What", "Who"], [
    ["Today", "Ask worker 4411 and the Meister which press got the kit on 10 October.", "You"],
    ["Today", f"Hold offer 8841: 14,860 euros, 6 weeks delivery, 3 days standstill. Ordered today, the valve would arrive about {F['valve_date']}.", "Purchasing"],
    ["Today", "Find a seal kit for the KANT 170. By the worksheet, the kit of 9 October is used up. If none is in stock, order one today.", "Warehouse, purchasing"],
    ["Today", "If the answer is KANT2, put the record right: correct order IH-26-0972 to KANT2 and open a new order for KANT1.", "Maintenance planning"],
    ["Today", f"Check the first part of every job, and check again when the oil is warm. Thick sheet can go to KANT2 if there is room. First ask what stopped KANT2 last night (hydraulics, {F['k2_last'][1]} minutes at {F['k2_last'][0]}).", "Sheet metal hall"],
    ["This week", "Leak test of both cylinders and of valve Y5, with a written result. Usual way: load the cylinder, shut off the valve, watch the pressure. If it falls with the valve shut off, the seals leak. This is general hydraulic practice; the manual extract holds no procedure.", "Maintenance or hydraulics service"],
    ["Saturday, 12 Dec", f"Change the seals on KANT1, about 11 hours. The change is due in any case. In the same stop, change the oil filter ({F['filt_over']} h overdue) and the oil (dirty, and only {F['oil_left']} h left), so that the new seals do not start in dirty oil. The 11 hours are for the seals only.", "Maintenance"],
    ["Monday, 14 Dec", "Start without a correction: the old values would bend the parts too far. Bend the same thick part in the morning and in the evening, and write down both errors.", "Sheet metal hall"],
    ["By Friday, 18 Dec", "Decide on offer 8841 with the table below.", "Maintenance, purchasing"]],
    [3.0, 10.6, 3.4], first_bold=True)
table(["Result on 14 December", "What it means", "Offer 8841"], [
    ["Error below 0.2 degrees, morning and evening", "It was the seals", "Let it end"],
    ["Error smaller, but still grows with force", "Seals and valve", "Test valve Y5, then order"],
    ["No change", "It was not the seals", "Order the valve, or ask for a longer offer"]],
    [6.4, 4.6, 6.0])
para("The limit of 0.2 degrees is the level of August. The files hold no value from the time before the fault. If no kit arrives by Friday, do the leak test first and ask the supplier to extend the offer.")

doc.add_heading("6. What these files cannot show", 1)
table(["Open question", "Who has the answer"], [
    ["Is a new seal kit in stock or on order? The SAP list holds withdrawals only.", "Warehouse, purchasing"],
    ["Do the cylinders or valve Y5 leak? There is no test in the files.", "Maintenance, hydraulics service"],
    ["Why was the order closed for KANT1? Is the worksheet's remark in the system? The export has no column for remarks.", "Worker 4411, the Meister, maintenance planning"],
    ["Were other orders closed for the wrong machine since 1 October? The folder holds one worksheet only.", "Maintenance planning"],
    ["Why was a valve block requested on 26 November? Did anyone check the valve?", "Purchasing, hydraulics service"],
    ["What are the particles in the oil: seal material or metal?", "Oil laboratory"],
    ["Which angle tolerance applies? Did parts outside it reach customers?", "Quality"],
    ["When exactly did it start? The file begins on 3 August, and the error was already there.", "Shift leader, control of KANT1"],
    ["How large is the angle error on KANT2? Only the note says it bends right.", "Shift leader"],
    ["Is it intended that KANT1 and KANT2 have no yearly service order in 2026? The list holds 68 of them for 18 other machines.", "Maintenance planning"]],
    [11.6, 5.4])

doc.add_heading("7. Start values for the hand correction this week", 1)
para(f"These are start values in degrees, calculated from the {F['n_start']} jobs since 2 November. Keep measuring the first part. On {F['n_test']} newer jobs the method missed by {F['miss']:.2f} degrees on average. Until the seals are changed, add about 0.1 degrees per week.", keep=True)
table(["Press force", *[f"Oil {o} °C, {n}" for o, n in zip(F["start_oil"], ("morning", "midday", "evening"))]], [[f"{int(f):,} kN", *v] for f, v in F["start"].items()],
      [4.1, 4.3, 4.3, 4.3], center=(1, 2, 3), first_bold=True)

doc.add_heading("8. So that it does not happen again", 1)
para("Proposals for maintenance planning:", after=3, keep=True)
for x in ["Close an order only for the machine where the work was done. If the machine changes, change the order or open a second one.",
          "Enter remarks from paper worksheets in the system on the same day.",
          "Compare all paper worksheets since 1 October with the system. Since the machine book closed, no second record shows such a mix-up.",
          f"Show the hours of seals, oil and filter for each press. The files show no warning when the seals passed 4,000 hours in September and the filter 1,000 hours about {F['filt_limit'].replace('Nov', 'November')}.",
          f"Use the hand correction as an alarm. With limits from the first ten days of August, it would have warned on {F['spc_first'].replace('Aug', 'August')}."]:
    bullet(x, "List Number")

doc.add_page_break()
doc.add_heading("Appendix A. Figures and where they come from", 1)
table(["Figure", "Value", "Source", "How"], F["rows"], [5.2, 4.3, 3.3, 4.2], size=8, together=False)

doc.add_heading("Appendix B. Checks", 1)
para(f"**Clocks.** No file names a time zone. Two events of KANT1 stand in the machine book and in the order list on the same day (21 January and 16 June). The worksheet's Friday and Saturday fit the calendar, the withdrawal and the KANT2 stop of 9 October. So the sources agree to the day. Agreement to the minute could not be checked, and no conclusion here needs it.")
para(f"**Checks that found something.** The control chart left its limits on {F['spc_first'].replace('Aug', 'August')} and never came back after {F['spc_last_in'].replace('Aug', 'August')}. These are control limits, not the angle tolerance. The error grows with force, with oil temperature and with time. Hydraulic stops on KANT1 more than doubled after 10 October.")
para("**Checks that came back clean.** No drop of the error on 10 October. No difference between weekdays. Almost no effect of the late shift. No missing order numbers. No withdrawal booked to another machine than its order. That last check cannot see the mix-up of 10 October, because the seal kit names no machine.")
para("**Checks that could not run.** Grouping by sheet lot, operator, tool, part number and left or right side of the press: the file has no such columns. The angle error of KANT2: no file. Earlier cases: the folder holds no nonconformance reports, so I cannot say whether this happened before.")

doc.add_heading("Appendix C. Sources", 1)
para("All sources are files from your folder. None is a live view of a system.", after=4, keep=True)
table(["File", "Covers", "Last entry"], [
    ["KANT1_Winkelkorrekturen_Aug-Dez_2026.csv", f"{F['jobs']} jobs on KANT1", "7 Dec 2026"],
    ["Stillstaende_KANT1_KANT2_Aug-Dez_2026.csv", "962 stops on both presses", "7 Dec 2026"],
    ["Instandhaltungsauftraege_2026.csv", "1,224 orders, all closed", "6 Dec 2026"],
    ["SAP_Entnahmen_Ersatzteile_2026.csv", "609 withdrawals", "4 Dec 2026"],
    ["Maschinenbuch_KANT1.xlsx", "6 entries since Nov 2024", "30 Sep 2026, closed"],
    ["Oelanalysen_KANT1_2026.xlsx", "3 samples", "9 Nov 2026"],
    ["Notiz_Kantbank_1.txt", "Note of the shift leader", "7 Dec 2026"],
    ["Arbeitsschein_IH-26-0972.pdf", "Paper worksheet of the seal change", "10 Oct 2026"],
    ["Handbuch_KANT_170_Auszug.pdf", "Manual, sections 7.2 and 9.4", "No date on the page"],
    ["Kalibrierung_Druckaufnehmer_KANT1.pdf", "Calibration of the pressure sensor", "14 Sep 2026"],
    ["Angebot_Ventilblock_Y5.pdf", "Offer 8841", "Valid until 18 Dec 2026"],
    ["Monatsbericht_Instandhaltung, 4 files", "August to November 2026", "November 2026"]],
    [8.2, 5.4, 3.4], size=9)
para("The programs and their printouts are in the folder “scratch”, numbered 01 to 11, so that others can run them again.")

doc.add_heading("Appendix D. Not produced", 1)
bullet("**8D report:** blocked. It needs an approved nonconformance report with the requirement that was violated. The folder holds no such report and no angle tolerance.")
bullet("**Supplier claim:** not raised. Nothing points to purchased material.")
bullet("**Quality register:** not updated. A row needs the number of a nonconformance report, and this work stays in your folder only.")
bullet("**Systems:** nothing was changed, ordered or sent.")

# Word expects the table properties in the order of the schema
ORDER = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing",
         "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"]
for t_ in doc.tables:
    pr_ = t_._tbl.tblPr
    for el in sorted(list(pr_), key=lambda e_: ORDER.index(e_.tag.split("}")[1])): pr_.append(el)
OUT.mkdir(exist_ok=True)
doc.save(OUT / "KANT1_root_cause_report.docx")
print("saved", OUT / "KANT1_root_cause_report.docx")
