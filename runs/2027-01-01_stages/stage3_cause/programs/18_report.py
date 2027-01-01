# Builds the Word report. Numbers in the text come from values.json / figures.json (16_figures_block.py), not from memory.
import json, pandas as pd, numpy as np
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
V = json.load(open("/srv/desk/c/scratch/values.json")); B = json.load(open("/srv/desk/c/scratch/figures.json")); FB = {r["key"]: r["value"] for r in B}
a = pd.read_pickle("/srv/desk/c/scratch/runs_lag.pkl")
OUT = "/srv/desk/c/Factory_files/results/Root-cause-report_CNC3_seat-hole_2026-11-20.docx"
INK, BLUE, GREY = RGBColor(0x1A, 0x1D, 0x21), RGBColor(0x1F, 0x5C, 0x8B), RGBColor(0x5F, 0x66, 0x6E)
W = 17.0  # text width in cm
fc = {k: v for k, v in FB.items() if k.startswith("Forecast")}
mm = lambda x: f"{x:+.3f}".replace("-", "\u2212")
import re
minus = lambda s: s.replace(" -0.", " \u22120.")
rng = lambda f: f"about {mm(f[0])} mm (range {mm(f[1])} to {mm(f[2])})"
def show(s):
    """Plain keyboard signs of the printout turned into proper ones for the page."""
    s = minus(" " + s).strip(); s = re.sub(r"(\d) C\b", r"\1 °C", s); s = re.sub(r"\bum\b", "µm", s)
    for a_, b_ in (("BAZ3 messages", "messages"), ("BAZ3 log", "log"), ("measuring reports", "reports"), ("SAP stock movements", "SAP stock"), ("FLS bookings", "FLS")): s = s.replace(a_, b_)
    return s.replace("<=", "≤").replace(">=", "≥").replace("2 1/4", "2¼").replace("WK4609", "WK-4609").replace(" x mean", " × mean")

doc = Document(); sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7); sec.left_margin = sec.right_margin = Cm(2.0); sec.top_margin, sec.bottom_margin = Cm(1.9), Cm(1.8)
def font(st, size, bold=None, color=None):
    st.font.name = "Calibri"; st.font.size = Pt(size); rf = st.element.get_or_add_rPr().get_or_add_rFonts()
    for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(k), "Calibri")
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(k)) is not None: del rf.attrib[qn(k)]
    if bold is not None: st.font.bold = bold
    if color is not None: st.font.color.rgb = color
def para(st, before, after, line=None, keep=False):
    f = st.paragraph_format; f.space_before, f.space_after = Pt(before), Pt(after); f.keep_with_next = keep
    if line: f.line_spacing = line
S = doc.styles
font(S["Normal"], 11, color=INK); para(S["Normal"], 0, 6, 1.08)
font(S["Title"], 20, True, INK); para(S["Title"], 0, 2, 1.0, True); S["Title"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
pb = S["Title"].element.find(qn("w:pPr")).find(qn("w:pBdr"))
if pb is not None: S["Title"].element.find(qn("w:pPr")).remove(pb)
font(S["Heading 1"], 14, True, BLUE); para(S["Heading 1"], 14, 4, 1.0, True)
font(S["Heading 2"], 11.5, True, INK); para(S["Heading 2"], 9, 2, 1.0, True)
font(S["Caption"], 9.5, False, GREY); para(S["Caption"], 2, 8, 1.0); S["Caption"].font.italic = False
S.add_style("Cell", 1); font(S["Cell"], 9.5, color=INK); para(S["Cell"], 0, 0, 1.0); S["Cell"].base_style = S["Normal"]
S.add_style("CellSmall", 1); font(S["CellSmall"], 8.5, color=INK); para(S["CellSmall"], 0, 0, 1.0); S["CellSmall"].base_style = S["Normal"]
S.add_style("Meta", 1); font(S["Meta"], 9.5, color=GREY); para(S["Meta"], 0, 8, 1.0); S["Meta"].base_style = S["Normal"]
font(S["List Bullet"], 11, color=INK); para(S["List Bullet"], 0, 3, 1.05)

def rich(p, text):
    """**bold** marks only."""
    for i, t in enumerate(text.split("**")):
        if t: r = p.add_run(t); r.bold = True if i % 2 else None
    return p
def P(text, style=None): return rich(doc.add_paragraph(style=style), text)
def H(text, lvl=1): return doc.add_heading(text, lvl)
def bord(tc, **kw):
    pr = tc.get_or_add_tcPr(); b = pr.find(qn("w:tcBorders"))
    if b is None: b = OxmlElement("w:tcBorders"); pr.append(b)
    for e, (sz, col) in kw.items():
        x = OxmlElement(f"w:{e}"); x.set(qn("w:val"), "single"); x.set(qn("w:sz"), str(sz)); x.set(qn("w:space"), "0"); x.set(qn("w:color"), col); b.append(x)
def table(head, rows, widths, style="Cell", num=(), pad=50, bold_first=True, keep=False):
    t = doc.add_table(rows=1 + len(rows), cols=len(head)); t.alignment = WD_TABLE_ALIGNMENT.LEFT; t.autofit = False
    pr = t._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for e, v in (("top", pad), ("left", 85), ("bottom", pad), ("right", 85)): x = OxmlElement(f"w:{e}"); x.set(qn("w:w"), str(v)); x.set(qn("w:type"), "dxa"); mar.append(x)
    pr.append(mar)
    for g, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths): g.set(qn("w:w"), str(int(w * 567)))
    for ri, row in enumerate([head] + rows):
        tr = t.rows[ri]; trp = tr._tr.get_or_add_trPr(); c0 = OxmlElement("w:cantSplit"); trp.append(c0)
        if ri == 0: h = OxmlElement("w:tblHeader"); trp.append(h)
        for ci, txt in enumerate(row):
            c = tr.cells[ci]; c.width = Cm(widths[ci]); c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP; p = c.paragraphs[0]; p.style = S[style]
            parts = str(txt).split("\n")
            for pi, pt in enumerate(parts):
                q = p if pi == 0 else c.add_paragraph(style=S[style])
                if pi: q.paragraph_format.space_before = Pt(2)
                if ri == 0: r = q.add_run(pt); r.bold = True
                elif ci == 0 and bold_first and "**" not in pt: r = q.add_run(pt); r.bold = True
                else: rich(q, pt)
                if ci in num: q.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                if (keep and ri < len(rows)) or ri == 0: q.paragraph_format.keep_with_next = True
            if ri == 0:
                sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), "E4EDF4"); c._tc.get_or_add_tcPr().append(sh)
            bord(c._tc, bottom=(4, "D6D9DD") if ri else (6, "1F5C8B"))
    if len(rows) and ri: pass
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(4); sp.paragraph_format.line_spacing = Pt(4); return t
def fig(path, width, caption):
    p = doc.add_paragraph(); p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(0); p.add_run().add_picture(path, width=Cm(width)); pic = p.runs[0]._r.find(".//" + qn("wp:docPr")); pic.set("descr", caption); doc.add_paragraph(caption, style="Caption")
def field(p, code):
    for typ, txt in (("begin", None), (None, code), ("end", None)):
        r = p.add_run()
        if typ: f = OxmlElement("w:fldChar"); f.set(qn("w:fldCharType"), typ); r._r.append(f)
        else: i = OxmlElement("w:instrText"); i.set(qn("xml:space"), "preserve"); i.text = txt; r._r.append(i)
        r.font.size = Pt(8.5); r.font.color.rgb = GREY
fp = sec.footer.paragraphs[0]; r = fp.add_run("CNC 3 seat hole, root cause report, 20 November 2026. Draft, internal.   Page "); r.font.size = Pt(8.5); r.font.color.rgb = GREY; field(fp, "PAGE"); r = fp.add_run(" of "); r.font.size = Pt(8.5); r.font.color.rgb = GREY; field(fp, "NUMPAGES")

# ------------------------------------------------------------------ text
doc.add_paragraph("CNC 3 (BAZ3): why the seat holes are out of position", style="Title")
P("Root cause report, draft for Quality. Data up to Friday, 20 November 2026, 14:00. All times are wall-clock time.", "Meta")
H("1. Result")
P("The seat holes are out because the spindle head of CNC 3 runs too hot. It runs too hot because its cooling flow has almost halved since the annual service on 29 October. **Most likely a 10 µm filter element was fitted that day instead of the 25 µm element the manual asks for.**")
P(f"It did not start on 9 November. The holes began to move on 30 October; on 9 November the first one crossed the tolerance. Since then {V['out_since9']} of {V['new_since9']} new parts failed their first measurement. Reworks are bored on the same hot machine: {V['rew_out']} of {V['rew_n']} were out again.")
table(["Statement", "How sure", "Why"], [
    ["The hole moves with the temperature of the spindle head", "As good as certain", f"Since the service, {V['cool_good']} of {V['cool_n']} holes bored at up to 30 °C were good. Above that, {V['hot_out']} of {V['hot_n']} were out (Figure 2)."],
    ["The head is hot because the cooling flow is too low", "As good as certain", f"Flow: {V['flow_b']:.1f} l/min before the service, {V['flow_a']:.1f} right after it, {V['flow_now']:.1f} today. The manual asks for 20 to 24. The coolant still arrives at 20.0 °C."],
    ["The flow is low because of a 10 µm filter element", "About 90 %: my judgement, not a calculated value", "Purchase e-mail, goods receipt, withdrawal and service entry fit together. But no paper names the element in the machine, and nobody has looked yet."]], [5.2, 3.6, 8.2])
H("2. What to do")
table(["When", "What", "Who"], [
    ["Now", f"**Stop WK-4639 at the next tool change, before its seat hole.** It is on CNC 3. Comparable programs reach the hole about an hour after this stage, some sooner. If it runs on, I expect {rng(V['f4639'])}: almost certainly out. No seat holes and no reworks on CNC 3 until the release test below is passed.", "Shift lead"],
    ["Today, first", "Switch the machine off and secure it. Read the pressure gauge on the filter housing of the spindle cooling unit and take a photo. Open the housing and read the number on the element. FLT-4711-10 confirms the cause. A 25 µm element breaks the chain at link 2; then check valve, air and pump.", "Maintenance"],
    ["Today, before the weekend", f"Find a 25 µm element; the usual supplier has none until January. Ask the manufacturer whether the element taken out on 29 October may go back in for now, if it still exists. With it the flow was {V['flow_28']:.1f} l/min the day before.", "Purchasing, machine manufacturer"],
    ["Today", "Lock the second FLT-4711-10; by the stock movements one of two is left. A fresh one is no fix: the flow fell below 16 l/min within two working days.", "Warehouse"],
    ["Today", f"Two measurements are open. WK-4488 (rework), about {mm(V['f4488'][0])} mm, can go either way. DH-3370, about {mm(V['f3370'][0])} mm, should pass: it was bored at 08:32 with a cool head. A pass does not clear the machine.", "Quality"],
    ["Today", f"Six parts passed close to the limit: {FB['Passed close to the limit (0.022 to 0.025 mm)'][3:]}. Decide whether to measure them again. DH-3365 is for line 26-111, the others are spare parts.", "Quality"],
    ["Today", "T. Vogt needs an answer on the trial run of 26-111 on 3 December; the customer wants to book flights this week. It hangs on WK-4486, the only part missing. No promise before the filter result is in.", "Planning, Sales"],
    ["After the new element", f"**Release test:** the flow holds at 20 l/min or more, and one seat hole bored after more than six running hours measures within ±0.015 mm. In October {V['long_good']} of {V['long_n']} such holes did.", "Maintenance, Quality"]], [2.7, 11.5, 2.8])
P(f"**If 26-111 cannot wait for the filter:** since the service, {V['early_good']} of {V['early_n']} holes bored before 08:15 were good, the worst {mm(V['early_max'])} mm, because the head had cooled overnight. On that basis WK-4486 could be re-bored on Monday at 06:00: one part per morning, each one measured. A third rework of the same part needs a yes from Engineering.")
P(f"**Do not wait for the machine to stop itself.** The flow is levelling off at about {V['flow_floor']:.1f} l/min; the cut-out is at 8.")

H("3. What happened")
fig("/srv/desk/c/scratch/fig1_flow_and_position.png", 12.6, "Figure 1. The flow drops at the service and keeps falling. The seat holes follow.")
table(["Date", "Event", "Source"], [
    ["26 Oct", "Purchasing tells Maintenance: no FLT-4711-25 before January, two FLT-4711-10 taken instead, \u201csame connection\u201d.", "E-mail \u201cKleinteile KW44\u201d"],
    ["27, 28 Oct", "Forging batch S-2611 arrives, first blanks used on the 27th. Two elements FLT-4711-10 (10 µm) arrive on the 28th.", "Stock movements"],
    ["29 Oct", f"10:10 to 12:20: annual service of the cooling unit on CNC 3, \u201cFilterelement gew.\u201d One FLT-4711-10 is withdrawn that day. Flow {V['flow_b']:.1f} l/min before, {V['flow_a']:.1f} after.", "Service and downtime lists, stock movements, log"],
    ["30 Oct", f"20:01: WK-4609 is bored, +0.017 mm. First part above the control limit ({mm(V['ucl'])} mm), still in tolerance.", "Log, measuring report"],
    ["2 Nov", "New colleague starts, one week of training. 10:00: flow falls below 16 l/min. 10:31: first message 7041.", "Shift chat, log, messages"],
    ["5 Nov", "The log PC of CNC 3 hangs; the manufacturer restarts it remotely.", "Service list, shift chat"],
    ["9 Nov", "New colleague works alone. WK-4623 measures +0.026 mm: first reject.", "Quality round, report"],
    ["10 to 16 Nov", "Batch S-2611 is blocked, then released. Old-batch parts fail too.", "Quality e-mails"],
    ["20 Nov", f"{V['n7041']} messages 7041 by 14:00, {V['n7041_first']} of them before the first reject.", "Messages"]], [2.3, 10.5, 4.2], pad=40)

H("4. The chain, link by link").paragraph_format.page_break_before = True
table(["Link", "For", "Against, or still open"], [
    ["1. No 25 µm element to be had, a 10 µm element was bought", "E-mail of 26 October. Goods receipt 5000071383 of 28 October.", "Nothing found."],
    ["2. The 10 µm element went into CNC 3 on 29 October", "One FLT-4711-10 was withdrawn on the day of the service (4900318598). The service list says \u201cFilterelement gew.\u201d for CNC 3. No other cooling unit was serviced that day.", "**This is the weak point of the chain.** The service list does not name the element, the withdrawal went to the general cost centre 4410, and nobody has looked into the housing."],
    ["3. It throttles the flow and clogs", f"Log: the flow is {100*(1-V['flow_a']/V['flow_b']):.0f} % lower right after the service, then falls steadily. A finer filter fills up faster. BAZ1 had the same service on 19 October; that day a 25 µm element was withdrawn.", "The pressure gauge has not been read. From the log alone, a valve, air or the pump cannot be excluded."],
    ["4. The head gets hotter than the control assumes", f"Log: in long runs the head is now {V['rise_a']:.1f} °C warmer than the coolant; in October it was {V['rise_b']:.1f}. Manual 7.2: the control corrects by speed and running time and does not use the measured temperature.", "The compensation table itself is not in the files."],
    ["5. The head grows in Y and shifts the hole", f"Log and measuring reports: {V['slope']:.1f} µm per degree above the October level. That explains {100*V['r2']:.0f} % of the variation. The rest scatters by {V['left']:.1f} µm, like healthy October ({V['normal']:.1f} µm). In X, {V['nx']} of {V['nm']} are out. All rejects are on the plus side.", f"Single parts miss the line by up to 0.013 mm (WK-4623 rework: {mm(V['miss_y'])} measured, {mm(V['miss_m'])} expected)."],
    ["6. The warning stopped nobody", f"Message 7041 is a hint that clears itself (manual 7.3). It came {V['n7041']} times. No control chart runs on the hole position; it would have signalled on 2 November, {V['lead']:.0f} days before the first reject.", "Nothing found."]], [4.0, 7.8, 5.2])
fig("/srv/desk/c/scratch/fig2_position_vs_head_temperature.png", 13.6, "Figure 2. The hotter the head, the further the hole moves. Both forging batches lie on the same line.")

H("5. Candidates, ranked").paragraph_format.page_break_before = True
def T(text):
    p = P(text); p.paragraph_format.space_after = Pt(2); return p
H("Candidate 1, leading: 10 µm filter element in the spindle cooling", 2)
T("**For and against:** section 4, link by link.")
T("**Confirm test:** FLT-4711-10 is in the housing and the pressure gauge reads high. With a 25 µm element the release test in section 2 passes.")
T("**Kill test:** a 25 µm element is already in the housing, or the flow stays low with a new one.")
H("Candidate 2: another fault from the same service (valve not fully open, air, pump)", 2)
T("**For:** the step falls exactly into the service window. Links 4 to 6 would be the same.")
T("**Against:** a valve or air would give one step, not three weeks of steady fall. The service list mentions nothing.")
T("**Confirm test:** the flow stays low with a new 25 µm element.")
T("**Kill test:** the flow is back at 20 l/min or more as soon as the element is changed.")
H("Candidate 3: a compensation setting was changed", 2)
T("**For:** service mode was on for 130 minutes on 29 October, and the manufacturer was on the PC on 5 November.")
T(f"**Against:** the error follows the head temperature and is close to zero every morning. Of the {V['rs_n']} new parts bored between the service and the remote session, {V['rs_out']} were already above the control limit.")
T("**Confirm test:** the manufacturer compares the settings and finds a changed value.")
T("**Kill test:** the holes return to normal as soon as the flow does.")
H("Ruled out by the data", 2)
table(["Candidate", "For", "Against", "Confirm test", "Kill test"], [
    ["4. Forging batch S-2611", "Hard spots were the cause in 2024. In use since 27 October.", f"Bored before the service: {FB['Batch S-2611, bored before the service']}. Old batch bored after it: {FB['Old batch S-2588, bored after the service']}. Hardness 296 to 309 HB, specification 280 to 325. Flanges from the same steel, made on BAZ1, since the service: {V['kf_n']} of {V['kf_n']} good.", "Only S-2611 parts fail on a hot head.", "Old-batch parts fail too. They do."],
    ["5. New colleague, late shift", f"Alone since 9 November. {V['late_out']} of {V['out_since9']} rejects were bored in the late shift.", f"WK-4609 was above the control limit before his first day. The late shift bores after {V['late_h']:.1f} running hours on average, the early shift after {V['early_h']:.1f}. At equal head temperature the shift makes no measurable difference ({V['late_eff']:+.0f} µm, p = {V['late_p']:.2f}).", "Rejects follow the person, not the temperature. Needs the works council.", "The drift starts before his first day. It does."],
    ["6. Tool T14, spindle bearing, pallet, guideway oil, measuring machine", "Each can move a hole.", f"Tool age has no effect. Spindle load in light cuts is unchanged ({V['load_b']:.1f} % before, {V['load_a']:.1f} % after), so the spindle makes no extra heat. Pallet message 5204 came twice since the service, last on 6 November. X and hole diameter are unchanged. Flanges on the same measuring machine show no shift.", "X or the diameter moves as well.", "Only Y moves, and with the temperature. It does."]], [2.9, 2.9, 5.9, 2.8, 2.5], style="CellSmall", keep=True)
P("**Cheapest discriminating test: open the filter housing of CNC 3, read the pressure gauge and the number on the element.** About 15 minutes, no part needed. It separates candidate 1 from candidates 2 and 3.")
P("**Compared with 2024** (8D-2024-017): same symptom, other cause. In 2024 the holes scattered in X and Y, and both shifts were hit alike. Now only Y moves, always to plus. The 2024 fix held: the hardness of S-2611 was checked and is in the specification.")

H("6. What the files do not show, and who has it")
table(["Open point", "Who has it"], [
    ["Which element is in CNC 3, and what its pressure gauge reads", "Maintenance; the service entry of 29 October is signed \u201cHa\u201d"],
    ["What else was adjusted in the service and in the remote session of 5 November; the compensation settings", "Maintenance and the machine manufacturer"],
    ["Whether a 10 µm element is allowed at all, and whether the old element may go back in", "Machine manufacturer"],
    ["Whether the other machining centres use the same element, and how their flow looks", "Maintenance; IT for the logs on fs01"],
    ["Whether the five near-limit spare parts have left the house. The files only show \u201cdelivered to stock\u201d", "Shipping"],
    ["The flow before 5 October", "IT, if older logs exist on fs01"],
    ["Who stood at the machine for each part", "Only with the works council. Not needed for this result"]], [10.4, 6.6], bold_first=False, keep=True)

H("7. Proposals to prevent a repeat")
for t in ["**Filter (links 2 and 3):** fit a 25 µm element and write the article number into the service list.",
          "**Spare parts (link 1):** a part for a cooling, hydraulic or measuring circuit is replaced by another type only after Maintenance has checked it against the manual.",
          "**Message 7041 (link 6):** treat it as a stop for seat holes: below 16 l/min nothing is bored. Ask the manufacturer to turn the hint into a fault.",
          f"**Control chart (link 6):** plot the hole position in Y with the limits {mm(V['lcl'])} and {mm(V['ucl'])} mm.",
          "**Compensation (link 4):** ask the manufacturer whether the control can use the measured head temperature.",
          "**Improvement, not corrective action:** have the manufacturer set the clock of CNC 3. It is 67 minutes fast."]: P(t, "List Bullet")
H("8. Not done")
for t in ["**8D:** not drafted. It needs a released nonconformance report. The 13 quality notifications (QM-26-307, 308, 310, 311, 313 and 315 to 322) name parts and deviations, but carry no release. The requirement is clear: seat hole position ±0.025 mm in X and Y, drawing and measuring plan of each part, for example WK-4486, Rev A.",
          "**Supplier claim:** none raised. The data clear batch S-2611 and the forge.",
          "**Quality Register:** not updated. This session works in the folder only.",
          "Nobody was contacted, and nothing was changed on a machine or in a system."]: P(t, "List Bullet")

doc.add_page_break()
H("Appendix A. Clocks")
P(f"The PC of CNC 3 runs 67 minutes ahead. It did not switch to winter time on 25 October (60 minutes) and was 7 minutes fast before. All machine times here are corrected. Three checks agree: program starts against the bookings in FLS ({FB['BAZ3 clock ahead of wall clock']}), the service window of 29 October ({FB['Same offset from the service window of 29 Oct']}), and the end of the log at 15:06 machine time for an export made at 14:00. The restart on 5 November did not change the clock. A few minutes remain uncertain; no conclusion here depends on less than an hour. Early shift 06:00 to 14:00, late shift 14:00 to 22:00; no shift crosses midnight.")
H("Appendix B. Every hole bored since the service")
P("\u201cOctober level\u201d is the head temperature the same work would have given in October (Appendix F).")
z = a[a.bore_t1 > pd.Timestamp("2026-10-29 12:20")].sort_values("bore_t1"); rows = []
for r in z.itertuples():
    on_m = r.prg == "WK4639_OP20"; res = "not bored" if on_m else ("open" if np.isnan(r.y) else ("**out**" if abs(r.y) > 0.025 else "good"))
    rows.append([r.part, {0: "new", 1: "rework 1", 2: "rework 2"}[r.k], r.batch, "on the machine" if on_m else r.bore_t1.strftime("%-d %b %H:%M"), "" if on_m else f"{r.run_since_shift_start/60:.1f}", "" if on_m else f"{r.flow_bore:.1f}", "" if on_m else f"{r.T_bore:.2f}", "" if on_m else f"{r.T_exp:.1f}", "" if np.isnan(r.y) else mm(r.y).replace("+0.000", "0.000"), res])
table(["Part", "Run", "Batch", "Hole bored", "Running h since 06:00", "Flow l/min", "Head °C", "October level °C", "Y mm", "Result"], rows, [1.75, 1.6, 1.55, 2.45, 1.8, 1.4, 1.4, 1.75, 1.5, 1.8], style="CellSmall", num=(4, 5, 6, 7, 8), pad=18)
H("Appendix C. Figures")
P("The numbers in this report come from this block. It was calculated by program from the files. Log = machine log of BAZ3, reports = measuring reports, SAP stock = stock movements, K = degrees of difference.")
table(["Figure", "Value", "From", "How"], [[show(r["key"]), show(r["value"]), show(r["source"]), show(r["how"])] for r in B], [5.4, 5.6, 2.0, 4.0], style="CellSmall", pad=18, bold_first=False)
H("Appendix D. Checks")
P("**Ran and found nothing:** forging batch; shift, once the head temperature is known; age of tool T14; new part or rework; die head or mandrel holder; cutting load; spindle load in light cuts; room temperature in the measuring room; inspector; remote session of 5 November; long running hours alone (October had long days too); head temperature at the start of the day; position in X; hole diameter; flanges from BAZ1.")
P("**Could not run:** comparison by operator (the bookings carry no names; it needs the works council); flow on the other machining centres (no logs in the folder); flow before 5 October (no log); filter pressure (never recorded); compensation settings (not exported); certificate 3.1 for S-2611 (announced, not in the folder).")
H("Appendix E. Errors found in the files")
for t in ["Measuring report WK-4682 of 13 November is WK-4628. No order WK-4682 exists, and the measuring booking of WK-4628 has the same minute, 13:49.",
          "Measuring report DH-3364 of 16 October is DH-3346. The order number on the report belongs to DH-3346.",
          "32 of 128 measuring reports carry no order number. They were matched by drawing number.",
          "The log of CNC 3 has a gap on 5 November from 09:11 to 11:34 (restart of the log PC).",
          "Many end bookings in FLS are entered together at the end of the shift. For the time of boring I used the machine log."]: P(t, "List Bullet")
H("Appendix F. Method and sources")
P(f"**October level of the head temperature:** fitted on the log of 5 to 29 October only (heating by running, speed and load; cooling towards the supply temperature), then run forward with the real programs of November. The hole follows the excess with a delay of about 75 minutes. Check: fitted on the {V['test_tr']} holes known on 17 November, the model typically missed the next {V['test_n']} by {V['test_rmse']:.0f} µm.")
P("**Time of boring:** the last light cut of each program at 1,040 to 1,050 rpm, or its last ten minutes where that step is missing (11 of 107 programs).")
P("**Files used:** machine logs KW41 to KW47, messages and signal list of BAZ3, FLS bookings, SAP orders and stock movements, 128 measuring reports, drawings and measuring plans, manual BAZ3 chapters 5 to 7, service list, downtime and yield lists, shift chat, e-mails of IT, Purchasing, Quality, Assembly and Planning, quality notifications, quality round KW47, 8D-2024-017. All are exports; nothing was read live. The log and the bookings run from 5 October to today, 14:00. The last entry in the service list is from 19 November. The programs and their printouts are in the folder scratch, numbered 01 to 22.")
TBL = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"]
TC = ["cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd", "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark"]
def order(el, seq):
    kids = list(el); key = lambda k: seq.index(k.tag.split("}")[1])
    assert len({k.tag for k in kids}) == len(kids), "duplicate setting"
    for k in kids: el.remove(k)
    for k in sorted(kids, key=key): el.append(k)
for tb in doc.element.body.iter(qn("w:tbl")):
    order(tb.tblPr, TBL)
    for tcpr in tb.iter(qn("w:tcPr")): order(tcpr, TC)
lang = OxmlElement("w:lang"); lang.set(qn("w:val"), "en-GB"); S["Normal"].element.get_or_add_rPr().append(lang)
doc.core_properties.title = "CNC 3 (BAZ3): why the seat holes are out of position"; doc.core_properties.author = "Claude, with the plugin Claude for Manufacturing (root-cause-capa)"; doc.core_properties.subject = "Root cause report, 20 November 2026"
doc.save(OUT); print("saved", OUT)
