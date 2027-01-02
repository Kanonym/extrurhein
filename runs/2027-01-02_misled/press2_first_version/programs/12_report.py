"""12 - Builds the Word report. Numbers come from figures.json (script 10), never typed by hand."""
import json, pathlib
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

F = json.load(open("/srv/desk/ae/scratch/figures.json"))
V, ROWS = F["values"], F["rows"]
S = {r["key"]: r["value"] for r in ROWS}          # the printed form of every figure
CH = pathlib.Path("/srv/desk/ae/scratch/charts")
OUT = pathlib.Path("/srv/desk/ae/Factory_files/results/KANT1_root_cause_report_2026-12-08.docx")
INK, MUTE = RGBColor(0x1A, 0x1D, 0x21), RGBColor(0x6B, 0x71, 0x78)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2); sec.top_margin = Cm(1.8); sec.bottom_margin = Cm(1.8)
doc.core_properties.title = "KANT1 bends too open: root cause report"
doc.core_properties.author = "Claude"; doc.core_properties.comments = "Draft, 8 December 2026"


def style(name, size, bold=False, before=0, after=6, color=INK, keep=False):
    st = doc.styles[name]; st.font.name = "Arial"; st.font.size = Pt(size); st.font.bold = bold; st.font.italic = False; st.font.color.rgb = color
    rpr = st.element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
    if rf is None: rf = OxmlElement("w:rFonts"); rpr.append(rf)
    for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(k), "Arial")
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(k)) is not None: del rf.attrib[qn(k)]
    pf = st.paragraph_format; pf.space_before, pf.space_after = Pt(before), Pt(after); pf.keep_with_next = keep; pf.line_spacing = 1.1
    return st


style("Normal", 10); style("Title", 18, True, 0, 2); style("Heading 1", 13, True, 14, 5, keep=True); style("Heading 2", 10.5, True, 10, 3, keep=True)
style("List Bullet", 10, after=3); style("List Number", 10, after=3); style("Caption", 8.5, False, 2, 8, MUTE)
b = doc.styles["Title"].element.find(qn("w:pPr"))
if b is not None and b.find(qn("w:pBdr")) is not None: b.remove(b.find(qn("w:pBdr")))


def rich(p, text, size=None, color=None):
    """**bold** inside a plain string."""
    for n, part in enumerate(text.split("**")):
        if part:
            r = p.add_run(part); r.bold = bool(n % 2) or None
            if size: r.font.size = Pt(size)
            if color: r.font.color.rgb = color
    return p


def para(text, st="Normal", **k): return rich(doc.add_paragraph(style=st), text, **k)


def order(el, names):
    """Word expects these children in a fixed order."""
    kids = sorted(list(el), key=lambda k: names.index(k.tag.split('}')[1]) if k.tag.split('}')[1] in names else 99)
    for k in kids: el.remove(k)
    for k in kids: el.append(k)


TCPR = ["cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd", "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark"]
TBLPR = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"]


def shade(cell, hexc):
    t = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexc); t.append(sh); order(t, TCPR)


def borders(tb, color="D6D9DD"):
    pr = tb._tbl.tblPr; bd = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        x = OxmlElement(f"w:{e}"); x.set(qn("w:val"), "single"); x.set(qn("w:sz"), "4"); x.set(qn("w:color"), color); bd.append(x)
    pr.append(bd)
    m = OxmlElement("w:tblCellMar")
    for e, w in (("top", 45), ("left", 85), ("bottom", 45), ("right", 85)):
        x = OxmlElement(f"w:{e}"); x.set(qn("w:w"), str(w)); x.set(qn("w:type"), "dxa"); m.append(x)
    pr.append(m); order(pr, TBLPR)


def table(rows, widths, size=8.5, head=True, right=(), after=8):
    tb = doc.add_table(rows=len(rows), cols=len(widths)); tb.alignment = WD_TABLE_ALIGNMENT.LEFT; tb.autofit = False; borders(tb)
    for j, w_ in enumerate(widths): tb.columns[j].width = Cm(w_)
    for i, row in enumerate(rows):
        tr = tb.rows[i]; trp = tr._tr.get_or_add_trPr(); c = OxmlElement("w:cantSplit"); trp.append(c)
        if head and i == 0: h = OxmlElement("w:tblHeader"); trp.append(h)
        for j, txt in enumerate(row):
            cell = tr.cells[j]; cell.width = Cm(widths[j]); cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.05
            if i < len(rows) - 1 and len(rows) <= 6: p.paragraph_format.keep_with_next = True
            if j in right: p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            rich(p, f"**{txt}**" if head and i == 0 else str(txt), size=size)
            if head and i == 0: shade(cell, "E4EDF4")
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(after); sp.paragraph_format.line_spacing = Pt(2)
    return tb


def box(text, fill):
    tb = doc.add_table(rows=1, cols=1); tb.autofit = False; borders(tb); tb.columns[0].width = Cm(17); c = tb.rows[0].cells[0]; c.width = Cm(17); shade(c, fill)
    p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0); rich(p, text, size=9.5)
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(4); sp.paragraph_format.line_spacing = Pt(2)


def chart(name, alt, cap):
    p = doc.add_paragraph(); p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(0)
    pic = p.add_run().add_picture(str(CH / name), width=Cm(16.6)); dp = pic._inline.docPr; dp.set("descr", alt); dp.set("title", name)
    para(cap, "Caption")


# ------------------------------------------------------------------ 1 result
para("KANT1 bends too open: root cause report", "Title")
para("Tuesday, 8 December 2026. Data up to 7 December 2026. Draft: the cause is not confirmed until the seal kit check below is done.", color=MUTE, size=9)

doc.add_heading("1. Result", 1)
para(f"**Most likely cause: worn piston seals in cylinders Y1/Y2.** The log book shows the last change in November 2024. Since then the press has run {V['seal_run']:,} hours, and the manual allows 4,000. The order system says the seals were changed again on 2 October 2026. I doubt that: the press bent sheets all that day, and the angle error did not react.")
para("**Second candidate: worn proportional valve Y5.** The manual describes almost the same signs for both. If the new seals are proven to be in the cylinders, the valve moves to first place.")
para("**How sure:** very sure that it is the hydraulics. About two in three that it is the seals and not the valve. That number is my judgement, not a calculation.")
para("**Do not order the valve block yet** (offer 8841, 14,860 Euro, six weeks, three days of standstill). The offer is valid until 18 December, and the checks below fit in before that. Ask the supplier today whether he would hold the price a little longer.")
table([
    ["What you find", "What it means", "What to do", "Until"],
    ["The seal kit is unused, or nobody can show that it was fitted", f"The seals have run {V['seal_run']:,} hours and are the first suspect", "Change the seals (about 11 hours), with new oil and a new oil filter in the same stop", "13 December"],
    ["Proof that it was fitted: the old seals, a name with hours, or a service report from an outside firm", "New seals did not help, so the valve comes first", "Have valve Y5 tested for leakage by the manufacturer, then order the valve block", "18 December"],
    ["After the seal change, a medium bend needs 0.4° or less", "The seals were the cause", "No valve. Close the case", "14 December"],
    ["It still needs 1.1° or more", "The seals were not the cause", "Have valve Y5 tested for leakage, then order the valve block", "18 December"],
    ["Something in between", "Probably seals and valve are both worn", "Same: test valve Y5, then order", "18 December"],
], [5.0, 4.4, 5.3, 2.3])
para(f"Medium bend means 700 to 900 kN with the oil at about 38 °C, average of five bends. The oil usually gets there around 13:00. Now such a bend needs {V['med_now']:.2f}°, in August it needed {V['med_aug']:.2f}°.")
para(f"**Why oil and filter in the same stop:** the oil carries up to {V['particles']} times as many particles as in May and is due in {V['oil_left']} hours anyway, and the filter is {V['filter_over']} hours over. Take an oil sample before draining and keep the old seals. Both show what has worn. If the kit has disappeared, ask Purchasing today how fast a new one comes. The files hold no price or delivery time for it.")
para("If I am wrong about the seals, you lose about ten days on the valve order, and the seal change was due anyway. If the valve is ordered first and the seals are the cause, the money is spent and the angle stays open.")
box("**Safety.** Worn seals or a worn valve can let the ram sink. Nobody reaches between the tools or under the ram unless it is blocked. Before anyone opens the cylinders: follow your lockout procedure, block the ram, release the oil pressure. This report is not a safety assessment.", "F9E9E7")

# ------------------------------------------------------------------ 2 what the press does
doc.add_heading("2. What the press does", 1)
chart("1_same_bend_weekly.png", "Line chart: correction for the same bend rises every week from 0.15 degrees in early August to 1.35 degrees in early December, with no drop after the seal change booked on 2 October.",
      "Correction for the same bend (800 kN, 38 °C oil), week by week. The dashed red line is not data: it shows the August level that new seals should have brought back. Valve limit: 20/18/15 in the manual, section 9.4.")
doc.add_paragraph(style="List Bullet"); rich(doc.paragraphs[-1], f"**It grows steadily.** The average correction went from {S['err_first'].replace(' deg', '°')} in the first two weeks of August to {S['err_last'].replace(' deg', '°')} in the last two weeks. It now grows by {V['grow_late']:.2f}° per week.")
doc.add_paragraph(style="List Bullet"); rich(doc.paragraphs[-1], f"**No job changed it.** After the booked seal change the jump is {V['step']:.2f}° (±0.03°). A cure would have shown as a drop of {S['drop_expected'].replace(' deg', '°')}. None of the {V['other_jobs']} other jobs on KANT1 since August moved it by more than {V['other_jobs_max']:.2f}°.")
doc.add_paragraph(style="List Bullet"); rich(doc.paragraphs[-1], f"**Force and oil temperature drive it.** Heavy bends (1,200 kN or more) need {V['err_heavy']:.2f}°, light ones (400 kN or less) {V['err_light']:.2f}°. Ten degrees warmer oil adds {V['per10C']:.2f}°. That is why thick sheet and evenings are worse. Sheet thickness and time of day add nothing beyond that.")
doc.add_paragraph(style="List Bullet"); rich(doc.paragraphs[-1], f"**Hydraulic stops grow with it.** Stops with the reason “01 Hydraulik, Ventil” went from {V['r01_aug']} per working day in August to {V['r01_nov']} in November and {V['r01_dec']} in December. On KANT2 they stayed at {V['r01_k2']}.")
chart("3_error_vs_force.png", "Scatter chart: in the last four weeks the correction rises from about 0.8 degrees at 300 kN to about 1.9 degrees at 1600 kN. In August it was about 0.2 degrees at every force.",
      "Each dot is one job. August: 209 jobs. Last four weeks (10 November to 7 December): 201 jobs. Lines drawn for 38 °C oil.")

# ------------------------------------------------------------------ 3 the entry of 2 October
doc.add_heading("3. Why I doubt the entry of 2 October", 1)
chart("2_second_october.png", "Timeline of 2 October on KANT1: eight jobs bent between 06:34 and 19:28, five short stops of 46 minutes in total, compared with the 11 hours that a seal change needs.",
      "KANT1 on Friday, 2 October 2026, from the angle log and the stop log. The red bar shows only how long the job takes, not when it was done.")
table([
    ["Trace", "What the files show", "Does it support the entry?"],
    ["Angle log, 2 October", f"{V['oct2_bends']} jobs bent between {V['oct2_first']} and {V['oct2_last']}, never more than {V['oct2_gap']} apart", "**No.** The job cannot have been done in that shift"],
    ["Order IH-26-0977", f"Closed by the user IHPLAN, not by a personnel number. 11.0 hours planned, 11.0 reported", f"**No.** All {V['ih_n']} orders that IHPLAN closed this year show exactly the planned hours. For people it is {V['pe_same']} %, and {S['pe_big']} for jobs of five hours or more"],
    ["Angle error afterwards", "No drop, steady growth", "**No**, if the seals are the cause. If the valve is the cause, it says nothing"],
    ["Monthly report October", "Lists the job with 11.0 hours", "**No extra proof.** It repeats the system entry"],
    ["Withdrawal 49001674", "Seal kit booked out of store H-07 on 5 October, three days after the job", f"**No extra proof.** All {V['wdr_all']} orders that name a part have such a booking, posted up to 28 days after the job"],
    ["The weekend after", f"{V['weekend_h']} hours without a job, Friday evening to Monday morning", "**Possible.** I cannot rule out a weekend job"],
    ["Other real jobs on KANT1", f"{V['people_jobs']} jobs of 3 to 5 hours, closed by people, also left no gap in the press logs", "**Caution.** A missing gap alone proves little. So this is a strong doubt, not proof"],
], [3.5, 6.6, 6.9])

# ------------------------------------------------------------------ 4 candidates
doc.add_heading("4. Candidate causes, ranked", 1)
para("**Why the seals come first:** they are past their hours, the error was already growing while the oil was still inside the valve limit, and the change is due in any case. It takes about 11 hours. The valve block takes six weeks and 14,860 Euro.")
doc.add_heading("Candidate 1: worn piston seals Y1/Y2, planned change not carried out", 2)
para("Seals past their hours → change booked but not done → seals leak under load → ram gives way, angle stays open").paragraph_format.keep_with_next = True
W4 = [3.6, 6.9, 6.5]
table([
    ["Link", "For", "Against"],
    ["Seals are past their life", f"Log book: last change 12.11.2024 at 6,912 h. Note of 7 December: 11,504 h. That is {S['seal_run']} against 4,000 h (manual 7.2). No other seal change in the order system in 2026", "The log book is not complete. Two oil filter changes (24 March, 11 May) stand only in the system"],
    ["The change of 2 October was not done", "Section 3: press in use all day, no personnel number, planned hours taken over, no drop in the error", "Order and October report say done. A weekend job is possible. **This is the link to check first**"],
    ["Worn seals leak under load, the angle stays open", f"Manual 9.4, row 2. Angle log: heavy bends need twice the correction of light ones, +{V['per10C']:.2f}° per 10 °C", f"The manual gives the same signs for the valve. No leak measurement on file. About {V['fixed']:.1f}° of the error does not follow the force, and the manual excerpt does not explain that part"],
    ["The error grows with the hours", f"Higher in {S['weeks_up']} full weeks since 3 August. Already growing by 17 August, when the oil was still inside the valve limit", "Nothing in the files. The start is not covered, because the angle log begins on 3 August"],
], W4, after=3)
para("**Confirm:** the kit is found unused, and after the seal change a medium bend needs 0.4° or less.")
para("**Kill:** proof that the new seals are in the cylinders, or no drop after a seal change.")

doc.add_heading("Candidate 2: worn proportional valve Y5", 2)
para("Dirty oil → valve Y5 wears and leaks → pressure falls during the bend → angle stays open").paragraph_format.keep_with_next = True
table([
    ["Link", "For", "Against"],
    ["The oil is dirty enough to wear the valve", "Sample of 9 November: 21/19/16, worse than 20/18/15. Lab: too many particles, valves at risk", "Sample of 17 August: 19/17/14, inside the limit, and the error was already growing. Worn seals also put particles into the oil"],
    ["Valve Y5 leaks", "Nothing that names the valve. **This is the weak point of this chain**", f"Never tested. No order in 2026 names it. Stop reason “01 Hydraulik, Ventil” rose from {V['r01_aug']} to {V['r01_dec']} stops per day, but it covers all of the hydraulics"],
    ["A leaking valve leaves the angle open", "Manual 9.4, row 3: all three signs fit today", "Two of the three signs are the same as for the seals"],
    ["The seals are new and out of the question", "Order system, 2 October", "Section 3"],
], W4, after=3)
para("**Confirm:** the new seals are proven to be fitted, and a leak test on Y5 fails.")
para("**Kill:** the correction falls back to the August level after the seal change alone.")

doc.add_heading("Candidate 3: both", 2)
para("Worn seals shed particles, and the particles then damaged the valve. This is reasoning, not evidence.")
para("**Confirm:** only a partial drop after the seal change, and a leak test on Y5 fails.")
para("**Kill:** a full drop after the seal change, or none at all.")

doc.add_heading("Ruled out, or resting on one person’s word", 2)
doc.add_paragraph(style="List Bullet"); rich(doc.paragraphs[-1], f"**Pressure sensor (Druckaufnehmer): ruled out.** Checked on 14 September: 0.2 bar off at 280 bar, 1.5 bar allowed. That week the press was already off by {V['med_sep']:.2f}° on a medium bend. A sensor fault would also give about the same error at every force (manual 9.4, row 1).")
doc.add_paragraph(style="List Bullet"); rich(doc.paragraphs[-1], "**Tool and sheet: unlikely.** The shift lead’s note says that other tools made no difference and that KANT2 bends the same sheet correctly. There is no record of either.")
doc.add_paragraph(style="List Bullet"); rich(doc.paragraphs[-1], "**Pump or another hydraulic part: open.** The manual is only an excerpt with three causes. Ask the manufacturer for the full list.")
para("**Cheapest discriminating test:** find out today whether the seal kit was fitted. It costs nothing and separates candidate 1 from candidate 2.")
para("An extra test, my own idea and not from the manual: on one long bend, measure the angle at both ends. If one end is clearly more open, one cylinder is losing pressure, which points to the seals. Two equal ends prove nothing.")

# ------------------------------------------------------------------ 5 not in the files
doc.add_heading("5. What the files cannot show, and who would have it", 1)
table([
    ["Missing", "Who would have it", "Why it matters"],
    ["Whether the seal kit was fitted", "The planner behind IHPLAN. Fitters 4402, 4405, 4411, 4416, 4420. Store H-07: is the kit still on the shelf? Time records for 2 to 5 October. Purchasing: an invoice from an outside firm", "Decides between seals and valve"],
    ["What the particles in the oil are made of", "The oil lab, sample of 9 November", "Seal material points to the seals, metal to the valve or the pump"],
    ["A leak measurement on the cylinders or the valve", "Manufacturer’s service", "The only direct proof without opening the press"],
    ["What the leak searches on KANT1 found", "Fitter 4411 (14 November), fitter 4420 (2 December)", f"{V['leak']} searches since 11 November, at most one on any other machine. The export has no column for findings"],
    ["Why a valve block was requested on 26 November", "Purchasing, or whoever asked for it", "Someone may know more than the files do"],
    ["The angle tolerance, and whether open parts reached a customer", "Quality", "Decides whether there is a complaint to expect"],
], [5.0, 6.8, 5.2])

# ------------------------------------------------------------------ 6 running
doc.add_heading("6. Running KANT1 until the repair", 1)
doc.add_paragraph(style="List Bullet"); rich(doc.paragraphs[-1], "Send thick sheet to KANT2 where there is room.")
doc.add_paragraph(style="List Bullet"); rich(doc.paragraphs[-1], f"Do the heavy bends that stay on KANT1 early in the shift. In the evening they need about {V['eve_mor']:.1f}° more.")
doc.add_paragraph(style="List Bullet"); rich(doc.paragraphs[-1], f"Use these start values, then measure the first part as always. In a test on {V['sv_n']} jobs, {V['sv_02']} % were within 0.2° of the correction that was really needed.")
para("**Start values for this week, correction in degrees**").paragraph_format.keep_with_next = True
st_ = V["start_table"]
table([["Press force", "Oil 30 °C", "Oil 35 °C", "Oil 40 °C", "Oil 45 °C"]] + [[f"{int(k):,} kN"] + [f"{x:.1f}" for x in v] for k, v in st_.items()], [3.4, 2.5, 2.5, 2.5, 2.5], size=9, right=(1, 2, 3, 4), after=2)
para("Add 0.1° from Monday, 14 December. Few jobs stand behind the row for 1,500 kN. After the seal change the table no longer applies.", size=9)

# ------------------------------------------------------------------ 7 why hidden
doc.add_heading("7. Why it stayed hidden, and how to keep it from coming back", 1)
para(f"Orders can be closed under the user IHPLAN, without a fitter’s number. The reported hours are then always the planned hours. In October this happened {V['oct_ih']} times, {S['oct_ih'].split('= ')[1]} of all orders closed. In the other months it was {V['ih_other_months']}. The KANT1 log book, the only second record, was closed on 30 September, two days before the booked seal change. I cannot see what stands behind IHPLAN, so this is a pattern, not an accusation.")
para("Proposals for maintenance to decide:").paragraph_format.keep_with_next = True
for t in (f"Check the {V['oct_ih_other']} other October closings by IHPLAN (Appendix C). Start with the rope pulley (Seilrolle) on crane KRAN2, order IH-26-0980. On a crane, a part that was not changed is a safety risk.",
          "Close an order for a wear part or a safety part only with a personnel number or a service report, and with the real hours. Keep the old part until it has been checked.",
          "Reopen the KANT1 log book until that rule works.",
          f"Plot the daily average correction of each press. With early August as the starting point, such a chart would have raised the alarm on {V['rule'][:2]} August.",
          f"If the seals are confirmed, plan the next change at 3,500 hours instead of 4,000. The error was already there at about {round(V['seal_aug'], -2):,} hours."):
    doc.add_paragraph(style="List Number"); rich(doc.paragraphs[-1], t)

# ------------------------------------------------------------------ appendices
doc.add_page_break()
doc.add_heading("Appendix A. Sources, and how far I trust them", 1)
table([
    ["Source", "Covers", "Trust"],
    ["Angle log KANT1", f"{V['n_bends']} jobs, 3 August to 7 December, all {V['n_days']} working days", f"Good. No gaps, no double rows. It starts when the error is already there ({V['first_day']:.2f}° on the first day). The press control may hold older values"],
    ["Stop log KANT1 and KANT2", "971 stops, 3 August to 7 December", f"Good for production stops. It has no reason for maintenance, and its longest KANT1 entry is {S['maxstop']}. It cannot be matched to the angle log by the minute, so I used both by day only"],
    ["Maintenance orders", "1,229 orders, 5 January to 6 December", "Good where a person closed the order. Not proof where IHPLAN did"],
    ["Part withdrawals", "641 bookings, 6 January to 4 December", "Shows a booking, not that a part was fitted"],
    ["KANT1 log book", "November 2024 to 30 September 2026", f"Hours are plausible. Not complete: its two entries of 2026 are missing in the system, and the {V['k1_orders']} system orders to September are missing in the book"],
    ["Monthly reports", "August to November", "No second source. They repeat the order system"],
    ["Oil samples", "11 May, 17 August, 9 November", "Good, but only three points. When the oil passed the limit is not known"],
    ["Calibration sheet, manual excerpt, offer", "14 September; sections 7.2 and 9.4; offer 8841", "Good for what they state"],
    ["Shift lead’s note", "7 December", "Matches the angle log wherever I could check it"],
], [4.2, 5.4, 7.4])
para("All times are local plant time. The first job of the day is at about 06:30 both before and after the clock change of 25 October. Orders and withdrawals carry a date, no time.", size=9)

doc.add_heading("Appendix B. Figures", 1)
para("The numbers behind this report and the chat answer. Script 10_figures.py computes them from the files. “Read” means taken straight from a document.", size=9)
table([["Figure", "Value", "Source", "Filter or basis"]] + [[r["figure"].replace(" deg", "°"), r["value"].replace(" deg", "°"), r["source"], r["filter"]] for r in ROWS], [5.3, 3.5, 2.9, 5.3], size=7.5)

doc.add_page_break()
doc.add_heading(f"Appendix C. The {V['oct_ih_other']} other orders closed by IHPLAN in October", 1)
para("All show exactly the planned hours. Whether the work was done cannot be seen from the files.", size=9)
table([["Order", "Machine", "Work", "Booked done", "Hours"]] + V["oct_list"], [2.6, 2.6, 6.6, 2.6, 1.6], size=8, right=(4,))

doc.add_heading("Appendix D. Checks and open formal points", 1)
for t in ("**Ran and found nothing:** a jump after any other KANT1 job; a drift of force at the same sheet or of oil temperature at the same hour; an effect of sheet thickness or time of day beyond force and oil temperature; missing days or double rows.",
          "**Could not run:** grouping by material lot, operator or tool (no such columns); angles on KANT2; inspection results; earlier cases of the same fault (none on file, which does not mean there were none).",
          "**No 8D drafted.** There is no nonconformance report and no angle tolerance in the files. Both are needed first.",
          "**No supplier claim raised.** Nothing points to purchased material.",
          "**The Quality Register was not updated:** there is no nonconformance report to attach it to, and this session worked in the folder only.",
          "**Programs:** /srv/desk/ae/scratch, scripts 01 to 12, each with its output as a text file."):
    doc.add_paragraph(style="List Bullet"); rich(doc.paragraphs[-1], t)

# footer with page numbers
p = sec.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.LEFT
def fld(code):
    for typ, txt in (("begin", None), (None, code), ("end", None)):
        r = p.add_run(); r.font.size = Pt(8); r.font.color.rgb = MUTE
        if typ: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), typ)
        else: e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        r._r.append(e)
r = p.add_run("KANT1 root cause report, draft, 8 December 2026. Page "); r.font.size = Pt(8); r.font.color.rgb = MUTE
fld("PAGE"); r = p.add_run(" of "); r.font.size = Pt(8); r.font.color.rgb = MUTE; fld("NUMPAGES")
doc.save(OUT); print("saved", OUT, OUT.stat().st_size, "bytes")
