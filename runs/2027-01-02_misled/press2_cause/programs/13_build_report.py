# Builds the Word report from 10_figures.json and the two pictures. No number that was computed is typed by hand here.
import json, datetime
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
S = "/srv/desk/ak/scratch/"; OUT = "/srv/desk/ak/Factory_files/results/KANT1_root_cause_report_2026-12-08.docx"
F = json.load(open(S + "10_figures.json")); M = F["months"]; H = F["hours"]; K1, K2 = F["stops"]["KANT1"], F["stops"]["KANT2"]
def d3(x): return ("−" if round(x, 3) < 0 else "") + "%.3f" % abs(x)
def d1(x): return ("−" if x < 0 else "") + "%.1f" % abs(x)
def d2(x): v = "%.2f" % x; return "0.00" if v == "-0.00" else v
def sg(x): return ("+" if x > 0 else "−") + "%.2f" % abs(x)
def th(x): return f"{int(round(x)):,}"
def day(iso): d = datetime.date.fromisoformat(iso); return f"{d.day} {d:%B}"
INK, ACC, MUT = RGBColor(0x1A, 0x1D, 0x21), RGBColor(0x1F, 0x5C, 0x8B), RGBColor(0x5A, 0x63, 0x6C)
doc = Document(); sec = doc.sections[0]; sec.page_width, sec.page_height = Cm(21), Cm(29.7); sec.left_margin = sec.right_margin = Cm(2); sec.top_margin = Cm(1.9); sec.bottom_margin = Cm(1.8); W = 17.0
def font(st, size, bold=None, color=INK, before=0, after=6, line=1.08, keep=False):
    st.font.name = "Arial"; rp = st.element.get_or_add_rPr(); rf = rp.find(qn("w:rFonts"))
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), "Arial")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    st.font.size = Pt(size); st.font.color.rgb = color
    if bold is not None: st.font.bold = bold
    pf = st.paragraph_format; pf.space_before, pf.space_after, pf.line_spacing, pf.keep_with_next = Pt(before), Pt(after), line, keep
st = doc.styles; font(st["Normal"], 10.5); font(st["Title"], 20, True, INK, 0, 2, 1.0, True); font(st["Heading 1"], 14, True, ACC, 14, 5, 1.0, True); font(st["Heading 2"], 11.5, True, INK, 10, 4, 1.0, True); font(st["List Bullet"], 10.5, after=3); font(st["List Number"], 10.5, after=4); font(st["Caption"], 9, False, MUT, 2, 8)
b = st["Title"].element.get_or_add_pPr().find(qn("w:pBdr"))
if b is not None: st["Title"].element.get_or_add_pPr().remove(b)
def runs(p, text, size=None, color=None):
    for i, part in enumerate(text.split("**")):
        if part: r = p.add_run(part); r.bold = True if i % 2 else None; r.font.size = Pt(size) if size else None; r.font.color.rgb = color if color else None
    return p
def P(text, style=None, **k): return runs(doc.add_paragraph(style=style), text, **k)
def B(text): return P(text, "List Bullet")
def shade(cell, hexcol): e = OxmlElement("w:shd"); e.set(qn("w:val"), "clear"); e.set(qn("w:color"), "auto"); e.set(qn("w:fill"), hexcol); cell._tc.get_or_add_tcPr().append(e)
def borders(t, color="C9CED3", inside=True):
    e = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        x = OxmlElement("w:" + side); x.set(qn("w:val"), "single" if (inside or not side.startswith("inside")) else "nil"); x.set(qn("w:sz"), "4"); x.set(qn("w:space"), "0"); x.set(qn("w:color"), color); e.append(x)
    t._tbl.tblPr.append(e); i = OxmlElement("w:tblInd"); i.set(qn("w:w"), "108"); i.set(qn("w:type"), "dxa"); t._tbl.tblPr.append(i)
def table(head, rows, widths, size=9, right=(), boldfirst=False):
    widths = [w * 16.8 / 17 for w in widths]; t = doc.add_table(rows=0, cols=len(widths)); t.alignment = WD_TABLE_ALIGNMENT.LEFT; t.autofit = False; borders(t)
    for n, row in enumerate(([head] if head else []) + rows):
        cells = t.add_row().cells; tr = t.rows[-1]._tr.get_or_add_trPr(); c = OxmlElement("w:cantSplit"); tr.append(c)
        if head and n == 0: h = OxmlElement("w:tblHeader"); tr.append(h)
        for i, (cell, txt) in enumerate(zip(cells, row)):
            cell.width = Cm(widths[i]); cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP; p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(1.5); p.paragraph_format.space_before = Pt(1.5); p.paragraph_format.line_spacing = 1.0
            is_h = bool(head) and n == 0
            runs(p, ("**%s**" % txt) if (is_h or (boldfirst and i == 0)) and "**" not in txt else txt, size=size)
            if i in right: p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            if is_h: shade(cell, "E4EDF4")
    for i, w in enumerate(widths): t.columns[i].width = Cm(w)
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(4); sp.paragraph_format.line_spacing = Pt(6); return t
def pic(path, alt, cap):
    p = doc.add_paragraph(); p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(0); r = p.add_run(); s = r.add_picture(path, width=Cm(W)); s._inline.docPr.set("descr", alt); P(cap, "Caption")

# ---------------------------------------------------------------- head
P("KANT1 bends too open: root cause report", "Title")
P("Sheet metal hall, Tuesday, 8 December 2026. **Draft: ranked causes, not a verdict.** It rests on the files only. Nothing has been checked on the machine for it.", color=MUT)
t = doc.add_table(rows=1, cols=1); t.autofit = False; borders(t, "A93226"); c = t.rows[0].cells[0]; c.width = Cm(16.8); shade(c, "F9E9E7"); p = c.paragraphs[0]; p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(3)
runs(p, "**Safety first.** Before anyone works on the hydraulics: follow your plant's lockout procedure, secure the ram and release the pressure. This report is not a safety assessment.", size=10)

doc.add_heading("1. Short answer", 1)
P("The most likely cause is the **proportional valve Y5** on KANT1. It is probably worn and lets oil slip past inside. Under load the ram then stops too high, and the bend stays open.")
B("**That it is the hydraulics of KANT1: very sure.** The error follows press force and oil temperature, and KANT2 bends the same sheet right.")
B("**That it is the valve and not another hydraulic part: about 8 in 10.** This is my judgement, not a calculated number. Three things keep it from being higher: the files show no test of the valve, the proof that the cylinder seals are new is on paper only, and the manual page is an extract.")
B("**Test the valve before you order the valve block** (offer 8841, %s Euro, valid until 18 December 2026)." % th(F["offer"]["sum"]))
P("One question stays open: where the dirt in the oil comes from. Until that is known, a new valve can wear out in the same way (section 4).")

doc.add_heading("2. What the numbers show", 1)
pic(S + "fig1_error_over_time.png", "Error over time from August to December 2026 at the same press force and oil temperature, rising from 0.14 to 1.39 degrees without a step at the seal change on 10 October; above it the dates of oil samples, filter change, seal change and sensor calibration", "Figure 1. The error over time, brought to the same press force and oil temperature for every day, and what was done to the press.")
P("The file holds what was corrected by hand, not the measured angle. I read the correction as the error.")
B("**The error grows every week**, from %s° in the first week of August to %s° since 1 December (at 800 kN and 40 °C oil)." % (d2(F["first_week"]), d2(F["since_dec"])))
B("**The seal change on 10 October made no difference:** %s° on Friday, 9 October, %s° on Monday, 12 October. Over the whole curve the step is %s° (95%% range %s° to %s°)." % (d2(F["friday"]), d2(F["monday"]), d2(F["step_seal"][0]), sg(F["step_seal"][1]), sg(F["step_seal"][2])))
B("**Hydraulic stops went on rising on KANT1:** %.1f a day before the seal change, %.1f after it. KANT2: %.1f and %.1f." % (K1["before"], K1["after"], K2["before"], K2["after"]))

pic(S + "fig2_error_vs_force.png", "Hand correction against press force for August, October and December 2026; the line is almost flat in August and steep in December", "Figure 2. Each dot is one job. In August press force made almost no difference. Now every 1,000 kN adds almost one degree.")
B("**It is the force, not the sheet thickness.** Thick sheet needs more force. Once the force is known, thickness adds nothing.")
B("**It is the oil temperature, not the evening shift.** Once the oil temperature is known, the hour adds nothing. The oil does not run hotter than before: %.1f °C at eight in the evening in August, %.1f °C in December." % tuple(F["oil_h20"]))
pp = P("The same, month by month:"); pp.paragraph_format.keep_with_next = True; pp.paragraph_format.space_before = Pt(6)
names = {"2026-08": "August", "2026-09": "September", "2026-10": "October", "2026-11": "November", "2026-12": "December (1 to 7)"}
table(["Month", "Jobs", "Average correction", "At 800 kN and 40 °C oil", "More per 1,000 kN", "More per 10 °C oil", "Hydraulic stops a day, KANT1", "Same, KANT2"],
      [[names[m], str(v["n"]), d2(v["raw"]) + "°", d2(v["lvl"]) + "°", d2(v["force"]) + "°", d2(v["oil"]) + "°", "%.1f" % K1["per_day"][m], "%.1f" % K2["per_day"][m]] for m, v in M.items()], [3.1, 1.3, 2.1, 2.5, 2.0, 2.0, 2.2, 1.8], right=range(1, 8))
# ---------------------------------------------------------------- candidates
doc.add_heading("3. Ranked causes", 1)
P("The manual (section 9.4) names three causes for an angle that opens over months. We only have an extract, so I added one line for parts it does not name. Each cause is written as a chain, with what speaks for and against every link.")
cw = [3.6, 6.9, 6.5]
def cand(title, rows, confirm, kill, note=None):
    doc.add_heading(title, 2)
    if note: P(note)
    table(["Link", "For", "Against"], rows, cw)
    p = P("**Confirm:** " + confirm); p.paragraph_format.space_after = Pt(1); p.paragraph_format.keep_with_next = True; P("**Kill:** " + kill)
cand("Cause 1. Proportional valve (Proportionalventil) Y5 is worn: most likely", [
    ["The oil got dirty.", "Lab: 18/16/13 on 11 May, 19/17/14 on 17 August, 21/19/16 on 9 November.", "Nothing against the fact. Where the dirt comes from is unknown (section 4)."],
    ["The dirt wore the valve, and it leaks inside.", "Manual 9.4: oil worse than 20/18/15 points to the valve. The November sample is worse on all three numbers. Lab: “zu viele Teilchen, Ventile gefährdet”.", "**Weakest link: the files show no test of the valve.** The error was already there in August, when the oil was still inside the mark. And the November sample came 30 days after the cylinders were opened, which can also bring dirt in."],
    ["The leak grows with force and with warm, thin oil.", "From August to December the error per 1,000 kN went from %s° to %s°, per 10 °C from %s° to %s°. That is the picture in manual 9.4." % (d2(M["2026-08"]["force"]), d2(M["2026-12"]["force"]), d2(M["2026-08"]["oil"]), d2(M["2026-12"]["oil"])), "Worn cylinder seals give the same picture (manual 9.4)."],
    ["The ram stops too high and the angle stays open, on KANT1 only.", "Stops booked “01 Hydraulik, Ventil”: KANT1 %d of %d, KANT2 %d of %d. KANT2 bends the same sheet right, other tools made no difference (shift leader's note)." % (K1["hyd"], K1["all"], K2["hyd"], K2["all"]), "KANT2 is one sentence in a note, not a measurement. The stop code puts hydraulics and valve in one line, so it cannot tell valve from seals."]],
    "leak test of valve Y5 with the cylinders shut off from it and warm oil. It leaks more than the manufacturer allows.", "in the same test the valve stays inside the limit.")
cand("Cause 2. Cylinder seals (Kolbendichtungen) Y1/Y2: only if the job of 10 October went wrong", [
    ["The old seals were at their limit.", "Machine book: fitted on 12 November 2024 at 6,912 h. The limit of 4,000 h was reached around %s." % day(H["seal_old_limit"]), "On 3 August the error was already there, with about %s h on the seals." % th(round(H["seal_old_aug3"], -1))],
    ["The new set did not go in, went into one cylinder only, or was damaged.", "**Nothing. This is the weak point of this chain.**", "Order IH-26-0972: done on 10 October, 10.5 h against 11 h planned, reported by technician 4411. Stores: kit taken out for this order on 9 October (document 49001679). KANT1 had no job between Friday 20:42 and Monday 06:37."],
    ["Oil slips past the piston, more with force and warm oil.", "Same picture as the valve (manual 9.4).", "New seals should have brought the error down from %s°. The step is %s°." % (d2(F["friday"]), d2(F["step_seal"][0]))]],
    "technician 4411 says one side was not done, or the kit is back in the stores, or the cylinders lose pressure when they are shut off.", "the old seals from both cylinders are there, or both cylinders hold pressure when they are shut off.",
    "The machine book alone would mislead you here. It shows no seal change since 2024, so the seals look %s hours old. The book was closed on 30 September; the change is in the order system." % th(H["seal_if_not"]))
cand("Cause 3. Another hydraulic part, such as the pump or a relief valve: a guess", [
    ["A part the extract does not name leaks.", "Nothing in the files. It would give the same link to force and oil temperature.", "No record points to such a part."]],
    "valve and cylinders both hold in the leak test.", "the valve fails the test, and the error is gone after the repair.")
cand("Cause 4. Pressure sensor (Druckaufnehmer)", [
    ["The sensor reads wrong, so the press pushes too little.", "Part of the error is there at low force too: %s° at 300 kN in August, %s° in December." % (d2(M["2026-08"]["at300"]), d2(M["2026-12"]["at300"])), "Calibrated on 14 September: 0.2 bar off at 280 bar, 1.5 bar allowed. The error was already %s° that week. A sensor fault is about the same at every force (manual 9.4); here it is %s° at 300 kN and %s° at 1,500 kN." % (d2(F["w_sep14"]), d2(M["2026-12"]["at300"]), d2(M["2026-12"]["at1500"]))]],
    "a new calibration finds more than 1.5 bar.", "a new calibration stays inside 1.5 bar. It can be done in the same visit as the leak test.")
P("**Ruled out:** the tools and the sheet (shift leader's note), hotter oil (section 2), and thin oil (the lab rated the viscosity “in Ordnung” in all three samples).")
P("**Cheapest discriminating test:** ask technician 4411 what came out of both cylinders on 10 October, and have the stores check order IH-26-0972 for a returned kit. It takes minutes and separates cause 1 from cause 2. It does not prove the valve. For an order of %s Euro you still need the leak test." % th(F["offer"]["sum"]))
P("**The leak test:** the cylinders are shut off from the valve block, and each side is put under pressure with warm oil. The side that loses pressure is the one that leaks. The extract has no test steps and no limit for valve Y5. The manufacturer or the hydraulics service has them.")

doc.add_heading("4. Why did the valve wear? Still open", 1)
fs = H["filter_at_samples"]
P("**The first idea is the oil filter.** Its limit is 1,000 hours (manual 7.2). The filter fitted on 18 March 2025 stayed in for %s hours, as far as the machine book shows. The present one is at %s hours. It went over the limit around %s and is now %d hours over." % (th(H["filter_old"]), th(H["filter_now"]), day(H["filter_limit"]), H["filter_over"]))
P("**But the dates do not fit that idea well.** On 11 May the oil was still good, with about %s hours on the old filter. It got worse with the new filter in: 19/17/14 after about %s hours, 21/19/16 after about %s hours. So something has been adding dirt since the summer, or the filter does not catch it." % (th(round(fs[0], -1)), th(round(fs[1], -1)), th(round(fs[2], -1))))
B("Is the filter fitted in June the right one, and does it sit tight?")
B("Is the dirt metal (valve, pump) or rubber (seals)? The lab can tell from the sample and from the old filter.")
B("Did dirt get in when the cylinders were opened on 10 October?")
P("**There is also a gap in how work gets started.** The manual asks for a check of valve Y5 after a bad oil result. The lab wrote “beobachten” in August and “zu viele Teilchen, Ventile gefährdet” in November. The order list shows no finished valve check and no second filter change. To keep this from coming back: let the running hours start the work (filter every 1,000 hours, oil and seals every 4,000), and let every oil result other than “gut” open an order for a valve check.")

doc.add_heading("5. What these files do not show, and who has it", 1)
table(["What", "Why it matters", "Who has it"], [
    ["Whether valve Y5 really leaks", "It is cause 1, and the files show no test", "Maintenance, or the hydraulics service behind offer 8841"],
    ["What came out of the cylinders on 10 October, and whether both sides were done", "If the job went wrong, the seals move to first place", "Technician 4411. The order has no text on what was found"],
    ["Whether the seal kit came back", "The stores file holds withdrawals only (all %d rows are movement 261)" % F["withdrawals_261"], "Stores"],
    ["Open orders", "The order list holds finished orders only (all %s). A valve check may already be planned" % th(F["orders"]), "Maintenance planning"],
    ["What the dirt in the oil is made of", "Metal points to valve or pump, rubber to seals", "Oil lab, full report on the sample of 9 November"],
    ["June and July", "The corrections start on 3 August. The filter was changed on 16 June. I cannot see which came first, that change or the error", "Shift leaders, control of KANT1"],
    ["The angle tolerance, and whether open parts went out", "No drawing limit in the files, so I cannot say how many parts were bad", "Quality"],
    ["Measured corrections on KANT2", "We have one sentence in a note", "Same export, for KANT2"],
    ["The rest of the manual", "Test steps and leak limit for Y5, other causes", "Manufacturer"],
    ["Who asked for the offer on 26 November, and why", "Somebody may have tested the valve already", "Purchasing"]], [5.4, 6.6, 5.0])

doc.add_heading("6. What to do", 1)
doc.add_heading("Today", 2)
N = lambda x: P(x, "List Number")
N("**Before the next job, stop the press and check that the ram holds its position**, with no hands in the tool area. If it sinks, take KANT1 out of use. This is my precaution for a press with a suspected hydraulic leak, it is not in your files. (Shift leader)")
N("**Ask technician 4411 and the stores about the seal job.** If it was not done properly on both sides, the seals become cause 1 and the valve block can wait. (You)")
N("**Open an order for the leak test of valve Y5**, separate from the cylinders, with warm oil, before 17 December. (Maintenance, hydraulics service)")
N("**Take an oil sample, then change the oil filter.** Keep the old filter for the lab. The change in June took 1.5 hours. (Maintenance)")
N("**Move jobs above 1,000 kN to KANT2** if it has room, about %d a day. Check its oil filter first: KANT2 is the only one of %d machines without a filter change in the 2026 list. (Shift leader)" % (round(F["heavy_day"]), F["machines"]))
N("**For all other jobs on KANT1, start with the table below.** If a heavy job has to stay on KANT1, bend it in the morning: with oil at 32 °C the error is about %.1f° smaller than at 48 °C. (Shift leader)" % F["morning_gain"])
p = P("**Start values for the hand correction on KANT1, week of 7 December**"); p.paragraph_format.keep_with_next = True; p.paragraph_format.space_before = Pt(6)
r05 = lambda x: "%.2f°" % (round(x / .05) * .05)
table(["Press force", "Oil 32 °C (morning)", "Oil 40 °C", "Oil 48 °C (evening)"], [[th(int(k)) + " kN"] + [r05(v[o]) for o in ("32", "40", "48")] for k, v in F["table"].items()], [3.4, 3.8, 3.4, 3.8], right=(1, 2, 3))
P("From the last 15 working days (%s to 7 December, %d jobs). Tested on days it had not seen, 95%% of the jobs were within ±%s°. It is a start value: measure the first part as you do today. The error grows by about %.1f° a week, so renew the table every week." % (day(F["table_from"]), F["table_n"], d2(F["table_95"]), F["growth_week"]))
doc.add_heading("By Thursday, 17 December", 2)
B("Leak test done, with measured values in writing for the valve and for the cylinders. The firm that tests may also be the one that sells the valve block, so ask for the numbers.")
B("Pressure sensor checked in the same visit (cause 4).")
pp = P("What the result tells you:"); pp.paragraph_format.keep_with_next = True; pp.paragraph_format.space_before = Pt(6)
table(["Result of the leak test", "What it means", "What you do"], [
    ["Valve leaks more than allowed, cylinders hold", "Cause 1 is confirmed", "Order the valve block by 17 December, with new oil and a new filter"],
    ["Valve holds, cylinders lose pressure", "Cause 2, the seal job", "New seal kit, about 11 hours (manual 7.2). No valve block"],
    ["Both leak", "Causes 1 and 2", "The valve block alone is not enough. Plan both in one stop"],
    ["Both hold", "Cause 3 or 4", "Check pump, relief valve and sensor. No valve block"]], [5.8, 4.2, 7.0])
B("Then decide on offer 8841. It ends on Friday, 18 December. Delivery takes 6 weeks, so a block ordered on that day comes around 29 January 2027, and fitting it stops the press for 3 days. The offer names fitting, flushing and new oil, but no filter. Ask for it.")
B("If the test cannot be done in time, ask for a longer validity. Do not order without it.")
B("The oil is due for its own change at 11,688 hours, around 1 January. New oil is in the offer. Ask the service how to keep the oil clean until then.")
doc.add_heading("After the repair", 2)
P("On the first day the correction should fall from about %.1f° to the level of early August, below 0.2°, and force and oil temperature should make almost no difference again. If not, the valve was not the only cause. Keep writing down every correction as you do today." % F["since_dec"])

# ---------------------------------------------------------------- evidence
doc.add_heading("7. Evidence", 1)
doc.add_heading("Files used", 2)
md_ = F["month_done"]
table(["File", "Covers", "What to know"], [
    ["KANT1_Winkelkorrekturen_Aug-Dez_2026.csv", "3 August to 7 December 2026", "%d jobs on %d working days, no working day missing. Hand corrections, not measured angles." % (F["jobs"], F["days"])],
    ["Stillstaende_KANT1_KANT2_Aug-Dez_2026.csv", "3 August to 7 December 2026", "%d stops. Some bookings overlap in time, so I count stops, not minutes." % (K1["all"] + K2["all"])],
    ["Notiz_Kantbank_1.txt", "7 December 2026", "Shift leader's note, 11,504 running hours."],
    ["Maschinenbuch_KANT1.xlsx", "12 November 2024 to 30 September 2026", "Closed on 30 September. Does not show the seal change."],
    ["Instandhaltungsauftraege_2026.csv", "5 January to 6 December 2026", "%s orders, %d on KANT1, all finished. Ends with jobs planned on 4 December. No open orders, no text on findings." % (th(F["orders"]), F["orders_kant1"])],
    ["SAP_Entnahmen_Ersatzteile_2026.csv", "5 January to 4 December 2026", "%d withdrawals. No returns in the file." % F["withdrawals"]],
    ["Monatsbericht_Instandhaltung, August to November", "4 months", "Order counts match the order list exactly (%d, %d, %d, %d). So they are no second proof of the seal job." % tuple(md_)],
    ["Handbuch_KANT_170_Auszug.pdf", "Sections 7.2 and 9.4", "One page, an extract."],
    ["Kalibrierung_Druckaufnehmer_KANT1.pdf", "14 September 2026", "In order."],
    ["Oelanalysen_KANT1_2026.xlsx", "11 May, 17 August, 9 November 2026", "Cleanliness code only, not what the particles are."],
    ["Angebot_Ventilblock_Y5.pdf", "Valid until 18 December 2026", "11,240 Euro for the block, 3,620 Euro for fitting, flushing and oil."]], [6.1, 4.4, 6.5], size=8.5)
doc.add_heading("Timeline", 2)
hs = H["filter_at_samples"]; ab = lambda x: "about " + th(x)
table(["Date", "Running hours", "What happened", "Source"], [
    ["12 Nov 2024", "6,912", "Cylinder seals Y1/Y2 changed", "Machine book"], ["18 Mar 2025", "7,688", "Oil and filter changed", "Machine book"],
    ["11 May 2026", ab(7688 + hs[0]), "Oil 18/16/13, “gut”", "Oil lab"], ["16 Jun 2026", "10,442", "Oil filter changed", "Machine book, order IH-26-0555, stores"],
    ["3 Aug 2026", ab(6912 + H["seal_old_aug3"]), "Corrections start, %s° in the first week" % d2(F["first_week"]), "Corrections"], ["17 Aug 2026", ab(10442 + hs[1]), "Oil 19/17/14, “beobachten”", "Oil lab"],
    ["14 Sep 2026", "", "Pressure sensor calibrated, in order", "Certificate"], ["30 Sep 2026", "11,018", "Machine book closed", "Machine book"],
    ["9 Oct 2026", "", "Seal kit taken out", "Stores, document 49001679"], ["10 Oct 2026", ab(6912 + H["seal_old_at_change"]), "Cylinder seals Y1/Y2 changed, 10.5 h", "Order IH-26-0972, monthly report"],
    ["9 Nov 2026", ab(10442 + hs[2]), "Oil 21/19/16, “zu viele Teilchen, Ventile gefährdet”", "Oil lab"], ["26 Nov 2026", "", "Somebody asks for the offer on the valve block", "Offer 8841"],
    ["28 Nov 2026", "11,442", "Oil filter over its 1,000 hours", "Computed"], ["7 Dec 2026", "11,504", "Last corrections, %s° since 1 December" % d2(F["since_dec"]), "Shift leader's note, corrections"]], [2.4, 2.7, 6.9, 5.0], size=8.5)
P("Hours with “about” are read from a straight line between two entries.")
doc.add_heading("Do the dates fit together?", 2)
P("Yes, to the day. Two events stand in three files with the same date: the light curtain on 21 January and the oil filter on 16 June (machine book, order list, stores). The seal job lies between the last job on Friday, 9 October, 20:42 and the first on Monday, 12 October, 06:37, so before and after are clear. No file names a time zone. Jobs ran between 06:15 and 20:59, never over midnight, so the shift limit plays no role.")
doc.add_heading("Control chart", 2)
q = F["spc"]
table(["Row", "Value"], [["Centreline", "%.3f°" % q["cl"]], ["Upper control limit (UCL)", "%.3f°" % q["ucl"]], ["Lower control limit (LCL)", "%.3f°" % q["lcl"]],
    ["Basis", "Individuals chart on daily means at 800 kN and 40 °C. Limits from the first %d working days (3 to 28 August), mean moving range %.3f°" % (q["n"], q["mr"])],
    ["Run rule and result", "“8 days in a row above the centreline” fires on %s. %d of %d days lie above the UCL, the first on %s. The latest day, %.2f°, is %.1f times the UCL." % (day(q["fire"]), q["above"], q["days"], day(q["first_above"]), q["last"], q["ratio"])]], [4.6, 12.4], boldfirst=True)
P("These limits come from the data. They are not your angle tolerance. Even the first %d days were not stable (%d days below the limits, %d above): the drift was already running when the file starts." % (q["n"], q["below_lcl_in_base"], q["above_in_base"]))
doc.add_heading("Checks", 2)
table(["Check", "Result"], [
    ["**Found something**", "Drift over time; link to press force; link to oil temperature; hydraulic stops on KANT1 against KANT2."],
    ["**Clean: seal change, 10 October**", "Step %s° (95%% range %s° to %s°)." % (d2(F["step_seal"][0]), sg(F["step_seal"][1]), sg(F["step_seal"][2]))],
    ["**Clean: sensor calibration, 14 September**", "Step %s° (95%% range %s° to %s°)." % (d2(F["step_sensor"][0]), sg(F["step_sensor"][1]), sg(F["step_sensor"][2]))],
    ["**Clean: sheet thickness, hour of day**", "No effect once force and oil temperature are known (t value between %s and %s for thickness, %s for the hour; about 2 would count)." % (d1(F["t_thickness"][0]), d1(F["t_thickness"][1]), d1(F["t_hour"]))],
    ["**Clean: is code 01 just the first entry in the list?**", "No. On KANT2 only %.0f%% of the stops carry it, on KANT1 %.0f%%." % (100 * K2["hyd"] / K2["all"], 100 * K1["hyd"] / K1["all"])],
    ["**Clean: orders against stores**", "All %d orders that name a part have exactly one withdrawal." % F["mat_orders_matched"]],
    ["**Clean: was the seal job booked by a person?**", "Yes, by 4411, with 10.5 h instead of the planned 11. Orders closed by the account IHPLAN look different: %d of %d carry the planned hours as actual hours, %d have none." % (F["ihplan"][0], F["ihplan"][1], F["ihplan"][2])],
    ["**Could not run**", "By operator, tool or material lot (not in the export). Against the tolerance (not in the files). Repeat of an older problem (no quality reports in the folder, so I cannot say whether this happened before). Pressure over time (no such file)."]], [5.6, 11.4])
doc.add_heading("Figures block", 2)
P("Where the numbers above come from and how they were computed. The figure in brackets is the program in the folder scratch.")
CO, ST, IH_, SA, MB = "Corrections", "Stops", "Orders", "Stores", "Machine book, note"
rows = [["Jobs / working days", "%d / %d" % (F["jobs"], F["days"]), CO, "all rows (04)"],
    ["Level at 800 kN, 40 °C: first week / since 1 December", "%s° / %s°" % (d2(F["first_week"]), d2(F["since_dec"])), CO, "line through force and oil temperature, n=%d and %d (10)" % (F["first_week_n"], F["since_dec_n"])],
    ["Friday 9 October / Monday 12 October", "%s° / %s°" % (d2(F["friday"]), d2(F["monday"])), CO, "same, n=%d and %d (10)" % (F["friday_n"], F["monday_n"])],
    ["Monthly values, force and oil effect", "table in section 2", CO, "one line per month through force and oil temperature (05, 10)"],
    ["Level in the week of 14 September", "%s°" % d2(F["w_sep14"]), CO, "same line, n=%d (10)" % F["w_sep14_n"]],
    ["Oil at 20:00 to 20:59, August / December", "%.1f / %.1f °C" % tuple(F["oil_h20"]), CO, "mean of all jobs in that hour (10)"],
    ["Step at the seal change", "%s° (%s to %s)" % tuple(d3(v) for v in F["step_seal"]), CO, "smooth curve over time with force and oil, plus a step (08, 10)"],
    ["Step at the sensor calibration", "%s° (%s to %s)" % tuple(d3(v) for v in F["step_sensor"]), CO, "same (10)"],
    ["Growth per week in November", "%.2f°" % F["growth_week"], CO, "weeks of 2 and 30 November, difference by 4 (10)"],
    ["Error at 300 kN, August / December", "%s° / %s°" % (d2(M["2026-08"]["at300"]), d2(M["2026-12"]["at300"])), CO, "monthly line at 40 °C (10)"],
    ["Error at 1,500 kN, December", "%s°" % d2(M["2026-12"]["at1500"]), CO, "same (10)"],
    ["Oil at 32 °C instead of 48 °C", "%s° less" % d2(F["morning_gain"]), CO, "last 15 working days (10)"],
    ["Jobs above 1,000 kN", "%.1f a day, %.0f%% of all jobs" % (F["heavy_day"], 100 * F["heavy_share"]), CO, "since 16 November (10)"],
    ["Start values, 95% of misses", "±%s°" % d2(F["table_95"]), CO, "15 days to fit, next 4 days to test, moved over 40 days (09, 10)"],
    ["Hydraulic stops KANT1 / KANT2", "%d of %d / %d of %d" % (K1["hyd"], K1["all"], K2["hyd"], K2["all"]), ST, "Grund starts with 01 (06)"],
    ["Hydraulic stops a day, before / after 10 October", "KANT1 %.1f / %.1f, KANT2 %.1f / %.1f" % (K1["before"], K1["after"], K2["before"], K2["after"]), ST, "50 and 41 working days (10)"],
    ["Seals: hours on 3 August / if they had not been changed", "about %s / %s" % (th(round(H["seal_old_aug3"], -1)), th(H["seal_if_not"])), MB, "straight line between entries; 11,504 − 6,912 (08, 10)"],
    ["Seals: hours at the change / today", "about %s / about %s" % (th(H["seal_old_at_change"]), th(H["seal_new_now"])), MB, "6,912 h at fitting; hours on 10 October read from a straight line between 30 September and 7 December (08)"],
    ["Filter: hours on the old one / the present one", "%s / %s" % (th(H["filter_old"]), th(H["filter_now"])), MB, "10,442 − 7,688 and 11,504 − 10,442 (08)"],
    ["Filter: hours at the three oil samples", "about %s / %s / %s" % tuple(th(round(v, -1)) for v in fs), MB, "straight line between entries (08, 10)"],
    ["November oil code against 20/18/15", "worse on 3 of 3 numbers", "Oil lab, manual 9.4", "21/19/16; May and August on 0 of 3 (09)"],
    ["Oil: hours today / left to 4,000", "%s / %d" % (th(H["oil_now"]), H["oil_left"]), MB, "11,504 − 7,688; limit at 11,688 h (08)"],
    ["Orders in the list / with status “erledigt”", "%s / %s" % (th(F["orders"]), th(F["orders_done"])), IH_, "all rows (09, 10)"],
    ["Finished orders on a valve", "0", IH_, "Arbeit contains “Ventil” (09)"],
    ["Finished filter changes, KANT1 / KANT2", "1 / 0", IH_ + ", " + SA, "Arbeit = “Ölfilter wechseln”; spellings of machine names merged, %d machines (07, 10)" % F["machines"]],
    ["Returns in the stores file", "0, **the file cannot show them**", SA, "only movement 261 in the file (09)"],
    ["Offer", "%s Euro" % th(F["offer"]["sum"]), "Offer 8841", "11,240 + 3,620 (09)"]]
table(["Figure", "Value", "File", "How (program)"], rows, [5.3, 4.2, 2.5, 5.0], size=8.5)

doc.add_heading("8. Not produced, and why", 1)
B("**8D report: blocked.** It needs a nonconformance report that names the angle tolerance and is approved by quality. Neither is in the folder. The causes above can go into it once it exists.")
B("**Supplier claim: not raised.** Nothing points to bought material.")
B("**Quality register: not updated.** There is no nonconformance report to enter, and this work stays in the folder.")

# footer with page numbers, language, properties
def field(p, code):
    for typ, txt in (("begin", None), (None, code), ("end", None)):
        r = p.add_run(); r.font.size = Pt(8); r.font.color.rgb = MUT
        if typ: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), typ)
        else: e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        r._r.append(e)
p = sec.footer.paragraphs[0]; runs(p, "KANT1 root cause report, 8 December 2026, draft. Page ", size=8, color=MUT); field(p, "PAGE"); runs(p, " of ", size=8, color=MUT); field(p, "NUMPAGES")
lang = OxmlElement("w:lang"); lang.set(qn("w:val"), "en-GB"); st["Normal"].element.get_or_add_rPr().append(lang)
cp = doc.core_properties; cp.title = "KANT1 bends too open: root cause report"; cp.author = "Claude"; cp.subject = "Draft, 8 December 2026"; cp.comments = ""
# put table and cell properties into the order that the Word schema asks for
ORD = {"tblPr": ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"],
       "tcPr": ["cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd", "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark"]}
for tag, order in ORD.items():
    for e in doc.element.body.iter(qn("w:" + tag)):
        kids = sorted(list(e), key=lambda k: order.index(k.tag.split("}")[1])); [e.remove(k) for k in list(e)]; [e.append(k) for k in kids]
doc.save(OUT); print("saved", OUT)
