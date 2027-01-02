"""Step 5: write the Word report. Every number comes from figures.json (script 04) or is quoted from a file.

Run:  python3 05_build_report.py | tee 05_build_report.txt
"""
import json

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

S = "/srv/desk/ai/scratch/"
OUT = "/srv/desk/ai/Factory_files/results/Root-cause-report_AL-2207_draft.docx"
XLS = "AL-2207_test-and-remeasure-list.xlsx"
F = json.load(open(S + "figures.json"))


def m3(v):
    return f"{v:.3f}"


def m4(v):
    return f"{abs(v) if round(v, 4) == 0 else v:.4f}"


def pct(a, b):
    return f"{100 * a / b:.0f} %"


def sg(v, n=4):
    return f"{v:+.{n}f}".replace("-", "\u2212")


GREY, INK, BLUE = "E9EDF1", RGBColor(0x1A, 0x1D, 0x21), RGBColor(0x1F, 0x5C, 0x8B)

# ================================================================= page and styles
d = Document()
sec = d.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2)
sec.top_margin, sec.bottom_margin = Cm(1.6), Cm(1.6)
st = d.styles["Normal"]
st.font.name, st.font.size = "Arial", Pt(10)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
st.paragraph_format.space_after, st.paragraph_format.line_spacing = Pt(5), 1.06
lang = OxmlElement("w:lang")
lang.set(qn("w:val"), "en-GB")
st.element.rPr.append(lang)
for name, size, before, after in (("Title", 17, 0, 2), ("Heading 1", 12.5, 11, 4), ("Heading 2", 10.5, 8, 3)):
    h = d.styles[name]
    h.font.name, h.font.size, h.font.bold = "Arial", Pt(size), True
    h.font.color.rgb = INK if name != "Heading 1" else BLUE
    rf = h.element.get_or_add_rPr().get_or_add_rFonts()
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), "Arial")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(before), Pt(after)
    h.paragraph_format.keep_with_next = True
bd = d.styles["Title"].element.pPr.find(qn("w:pBdr"))
if bd is not None:
    d.styles["Title"].element.pPr.remove(bd)


def rich(p, text, size=None, color=None):
    """**bold** inside a string"""
    for i, part in enumerate(text.split("**")):
        if part:
            r = p.add_run(part)
            r.bold = i % 2 == 1
            if size:
                r.font.size = Pt(size)
            if color:
                r.font.color.rgb = color
    return p


def para(text, size=None, after=None, color=None, keep=False):
    p = rich(d.add_paragraph(), text, size, color)
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.keep_with_next = keep
    return p


def bullets(items):
    for t in items:
        p = rich(d.add_paragraph(style="List Bullet"), t)
        p.paragraph_format.space_after = Pt(3)


def table(head, rows, widths, size=8.5, first_bold=False, after=6):
    t = d.add_table(rows=1, cols=len(head))
    t.style, t.alignment, t.autofit = "Table Grid", WD_TABLE_ALIGNMENT.LEFT, False
    pr = t._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        x = OxmlElement("w:" + e)
        for k, v in (("val", "single"), ("sz", "4"), ("space", "0"), ("color", "C3C9CF")):
            x.set(qn("w:" + k), v)
        b.append(x)
    pr.append(b)
    mar = OxmlElement("w:tblCellMar")
    for e, w in (("top", 35), ("left", 85), ("bottom", 35), ("right", 85)):
        x = OxmlElement("w:" + e)
        x.set(qn("w:w"), str(w))
        x.set(qn("w:type"), "dxa")
        mar.append(x)
    pr.append(mar)
    ind = OxmlElement("w:tblInd")
    ind.set(qn("w:w"), "85")
    ind.set(qn("w:type"), "dxa")
    pr.append(ind)
    # Word expects these children in a fixed order
    order = ["tblStyle", "tblW", "jc", "tblInd", "tblBorders", "tblLayout", "tblCellMar", "tblLook"]
    kids = sorted(pr, key=lambda e: order.index(e.tag.split("}")[1]))
    for e in kids:
        pr.remove(e)
    for e in kids:
        pr.append(e)
    for j, w in enumerate(widths):
        t.columns[j].width = Cm(w)
    for i, r in enumerate([head] + rows):
        cells = t.rows[0].cells if i == 0 else t.add_row().cells
        tr = t.rows[i]._tr.get_or_add_trPr()
        tr.append(OxmlElement("w:cantSplit"))
        if i == 0:
            tr.append(OxmlElement("w:tblHeader"))
        for j, txt in enumerate(r):
            c = cells[j]
            c.width = Cm(widths[j])
            for k, ln in enumerate(str(txt).split("\n")):
                p = c.paragraphs[0] if k == 0 else c.add_paragraph()
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.02
                if (i == 0 or (first_bold and j == 0)) and ln and "**" not in ln:
                    ln = f"**{ln}**"
                rich(p, ln, size)
                if i == 0:
                    p.paragraph_format.keep_with_next = True
            if i == 0:
                sh = OxmlElement("w:shd")
                for k, v in (("val", "clear"), ("color", "auto"), ("fill", GREY)):
                    sh.set(qn("w:" + k), v)
                c._tc.get_or_add_tcPr().append(sh)
    sp = d.add_paragraph()
    sp.paragraph_format.space_after = Pt(0)
    sp.paragraph_format.line_spacing = Pt(after)


def picture(path, caption, width):
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width))
    para(caption, size=8.5, after=6, color=RGBColor(0x3A, 0x40, 0x46))


fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
fp.add_run("Draft, internal, not released. Root cause report AL-2207, 3 December 2026. Page ").font.size = Pt(8)
for typ in ("begin", "instr", "separate", "text", "end"):
    r = fp.add_run()
    r.font.size = Pt(8)
    if typ == "text":
        r.text = "1"
    elif typ == "instr":
        e = OxmlElement("w:instrText")
        e.set(qn("xml:space"), "preserve")
        e.text = "PAGE"
        r._r.append(e)
    else:
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), typ)
        r._r.append(e)

g, gl, gr, off, adj = F["gap"], F["gap_left"], F["gap_right"], F["off2"], F["adj"]
N, NS = F["n_can"], F["n_st"]

# ================================================================= page 1: act
d.add_paragraph("Root cause report: axles AL-2207 read too big", style="Title")
para("Draft for S. Berger, Quality. Canada order 26-119. Thursday, 3 December 2026. Internal, not released.", size=9.5, after=2)
para("**Data as of:** turning and measuring files up to 2 December (last axle turned 14:06, last one measured 15:02). "
     "Gauge list last saved on 23 November, maintenance log on 12 November. Nothing from today is in the files.", size=9.5, after=2)

d.add_heading("1  Result", 1)
bullets([
    f"**Leading cause:** measuring station 2 (Messplatz 2) shows every diameter {m3(off)} mm too big. The nominal size 25.0000 mm is entered in "
    "its gauge. By its certificate, the setting master EM-25-07 (Einstelldorn) measures 24.9930 mm.",
    "**How sure:** very sure, not proven yet. Amount, direction, first day and affected orders all fit. But the steel and the station changed on the same day, "
    "and no axle was measured at both stations.",
    f"**The axles:** without the error, all {F['corr_ok']} Canada axles are inside 25.002 to 25.015 mm, from {m3(F['corr_min'])} to {m3(F['corr_max'])}. "
    f"That includes the {F['nok_can']} blocked ones. This is calculated. Only new readings can release them.",
    "**What decides:** the test in section 3. It needs ten axles, the two setting masters and both stations. No machining.",
])

d.add_heading("2  Today", 1)
table(["", "What", "Who"], [
    ["1", "Lathe 4 stays as it is. No rework, no scrap, no complaint to Brevoort. Tell both shifts.", "You, turning shop"],
    ["2", f"Station 2 releases nothing. The {F['ok_can']} passed Canada axles are held too.", "Measuring room, shipping"],
    ["3", "Write down what is entered in the gauge at station 2. Then run the test in section 3.", "Measuring room"],
    ["4", "If the test confirms the gauge: enter 24.9930, set it again with EM-25-07, check with EM-25-03 (must show 25.000). A second person signs.", "Measuring room"],
    ["5", f"Measure all {N} Canada axles again and write new reports. Withdraw the old ones. You release on the new readings.", "Measuring room, you"],
    ["6", "List every other part measured at station 2 since 23 November and measure it again. Here the danger is the other way round: parts up to 0.007 mm too small may have passed.", "Measuring room"],
    ["7", f"Ask if any of the {F['ok_can']} passed axles has left the house. If yes, the customer needs a corrected report.", "Shipping, you"],
    ["8", f"Canada: all {N} axles are turned, the final measuring is being repeated. Give a date only after the test. If it confirms the gauge, the date depends only on measuring again and new reports.", "You, sales"],
], [0.8, 12.2, 4.0])
para("If station 2 cannot be set right today, station 1 could do the work. But the inspection plan asks for station 2 when an order has certificate 3.1. That exception would be yours to give.", after=2)

d.add_heading("3  The test that decides", 1)
para("Change nothing before the test. Measure each axle at both stations, at the same spot on the seat. "
     f"The sheet “Test today” in {XLS} is ready to fill in.", keep=True)
table(["Measure", "You will see, if the gauge is the cause", "You will see, if it is not the gauge"], [
    ["Five blocked Canada axles, both stations", "Station 2 reads about 0.007 mm more. At station 1 the axles are inside the limits", "Both stations read the same. The axles are too big at both"],
    ["Five stock axles, both stations", "Station 2 reads about 0.007 mm more here too", "Both stations read the same"],
    ["Setting master EM-25-07 at station 1", "24.993", "25.000. Then the certificate is wrong, not the entry"],
    ["Setting master EM-25-03 at station 2", "25.007", "25.000"],
], [5.0, 6.2, 5.8], after=5)
para("The axles show if it is the station or the steel. The two masters show which station is wrong. If you see something in between, for example 0.003 mm, more than one thing plays a part. "
     "Then change nothing and look again.")

# ================================================================= proof
d.add_heading("4  What changed on 23 November", 1).paragraph_format.page_break_before = True
table(["", "Stock axles", "Canada axles", "Taken from"], [
    ["Turned", f"{NS} of {F['plan_st']} planned", f"{N} of {F['plan_can']} planned", "Turning file, order list"],
    ["Rejected", f"{F['nok_st']}", f"{F['nok_can']}, all because a seat is too big", "Measuring file"],
    ["Steel", "H-4471, Lindkamp", "H-4902, Brevoort", "Order list"],
    ["Steel certificate", "2.2", "3.1", "Order list"],
    ["Hardness (250 to 300 HB)", "258 / 261 / 264 HB", "291 / 294 / 297 HB", "Steel certificates"],
    ["Sulphur", "0.027 %", "0.003 %", "Steel certificates"],
    ["Measured at", "Station 1, at the lathe", "Station 2, measuring room", "Inspection plan Rev. D"],
    ["Station in use since", "11 February 2025", "**23 November 2026**", "Gauge list"],
    ["Setting master", "EM-25-03", "EM-25-07", "Gauge list"],
    ["Real size of the master", "25.0002 mm", "24.9930 mm", "Calibration certificates"],
    ["Size entered in the gauge", "25.0002 mm", "**25.0000 mm**", "Gauge list"],
    ["Error of every reading", f"{m4(F['off1'])} mm", f"**{sg(off)} mm**", "Entered size minus real size"],
    ["Lathe, program, inserts", "the same", "the same", "Turning file, shift chat 23 Nov"],
], [4.2, 3.9, 4.6, 4.3], first_bold=True, after=5)
para("Steel, station and inspection plan all changed on the same Monday. That is why the steel looked guilty.", after=3)
picture(S + "chart_sequence.png",
        "**Figure 1.** Left: the readings as they are. Right: the same readings, with the gauge error taken off the Canada axles. Blue band: allowed size. "
        "Dashed line: first Canada axle, 23 November, 08:50. Stations as given in the inspection plan.", 16)

d.add_heading("5  Causes, ranked", 1)
W3 = [3.9, 7.4, 5.7]
WEAK = "**This is the weak point of the chain"
d.add_heading("Cause 1, leading: wrong setting size in the gauge at station 2", 2)
table(["Link in the chain", "For", "Against"], [
    ["1. The nominal size is in the gauge, not the real size of the master",
     "Certificate EM-25-07, 17 November: 24.9930 mm, with the note to use this size for setting. Gauge list, station 2: 25.0000. "
     "At station 1, entry and certificate agree (25.0002).",
     "The list is from 23 November. Nobody has looked at the gauge for this report. The certificate could have a typing error. Why the nominal size went in is not in any file."],
    [f"2. So station 2 shows every diameter {m4(off)} mm too big",
     "Inspection plan: the gauge shows setting size plus deviation. 25.0000 minus 24.9930 is 0.0070.",
     "Nothing found. Not measured yet."],
    ["3. Only the Canada axles go to station 2",
     "Inspection plan Rev. D, valid from 23 November: orders with certificate 3.1 go to station 2, stock goes to station 1. Only the four Canada orders have 3.1.",
     f"The measuring file does not say at which station an axle was measured. {WEAK}:** it rests on the plan alone."],
    ["4. Good axles read too big and are blocked",
     f"Canada axles read {m4(g[0])} mm bigger than stock axles (95 % range {m4(g[1])} to {m4(g[2])}). Left seat {m4(gl[0])}, right seat {m4(gr[0])}, from the first day on. "
     f"The length, measured with a caliper, is not shifted. Read {m3(off)} mm too big, {pct(F['st_shifted_nok'], NS)} of the stock axles would be rejected too. In Canada it is {pct(F['nok_can'], N)}.",
     f"All {N} Canada axles also have the new steel. The files alone cannot separate steel and station."],
], W3, after=4)
para("**Confirms it:** station 2 reads about 0.007 mm more on the same axle, whatever the steel. And master EM-25-07 reads 24.993 at station 1.", after=1)
para("**Rules it out:** the blocked axles read too big at station 1 as well. Or master EM-25-07 reads 25.000 there.", after=4)

d.add_heading("Cause 2: the new steel makes the seats bigger", 2)
table(["Link in the chain", "For", "Against"], [
    ["1. The new steel is harder and has less sulphur", "Steel certificates, see section 4.", "Both are inside the ordered 250 to 300 HB."],
    ["2. It needs more force to cut", f"Spindle load {F['load_can']:.1f} % against {F['load_st']:.1f} %. Shift chat 24 November: long, tough chips.", "Nothing found. This effect is real."],
    ["3. The force pushes tool or axle away, the seat gets bigger", f"Nothing in the files. {WEAK}.**",
     f"Inside each steel, axles with more load are not bigger. At the same load ({F['same_load_window'][0]} to {F['same_load_window'][1]} %) the gap is still {m4(F['same_load'][0])} mm. "
     f"The readings do not scatter more (standard deviation {m4(F['sd_can'])} mm in both groups)."],
    ["4. Seats are 0.007 mm too big", f"{F['nok_can']} of {N} rejected.",
     f"The gauge error explains the whole gap. Left over for the steel: {m4(F['rest'])} mm, give or take {m4(F['rest_u'])}."],
], W3, after=4)
assert m4(F["sd_can"]) == m4(F["sd_st"])
para("**Confirms it:** the blocked axles read too big at station 1 as well.", after=1)
para("**Rules it out:** the blocked axles read inside the limits at station 1.", after=4)
picture(S + "chart_load.png",
        "**Figure 2.** More spindle load does not make the seats bigger, in neither steel. The two groups stay 0.007 mm apart, also at the same load.", 14)

d.add_heading("Cause 3: something on lathe 4 (insert, offset, clamping)", 2)
i24 = F["ins24"]
table(["Link in the chain", "For", "Against"], [
    ["1. Something on the lathe changed on 23 November", f"Nothing in the files. {WEAK}.**",
     f"Stock and Canada axles were turned alternately, on the same inserts. All {F['n_st23']} stock axles since 23 November are good. New insert on 24 November: "
     f"{i24['WP-313'][0]} of {i24['WP-313'][1]} rejected before, {i24['WP-314'][0]} of {i24['WP-314'][1]} after. Lathe check on 12 November: no findings."],
    ["2. It acts on Canada axles only", "Nothing in the files. A separate offset for these orders would do it. The offset log is not in the folder.",
     "Shift chat 23 November: same program, same insert."],
], W3, after=4)
para("**Confirms it:** the offset log shows an entry for the Canada orders, and the blocked axles read too big at station 1.", after=1)
para("**Rules it out:** the blocked axles read inside the limits at station 1.", after=5)
para(f"**Looked at and dropped.** Warm axles: they would have to be {F['kelvin']:.0f} °C warmer than the setting master, and both groups wait equally long before measuring "
     f"({F['wait'][0]:.0f} minutes on average). Shift, person and wear of the insert: no pattern, see section 9. The old 8D-2024-017 (hard spots in a forging): another part, another machine, "
     "hole positions that scattered, hardness outside its limits. Here the hardness is inside, and the readings are shifted as one block.")
para("**Cheapest discriminating test:** the ten axles at both stations, section 3. It separates cause 1 from causes 2 and 3.")

d.add_heading("6  What this means for the axles", 1).paragraph_format.page_break_before = True
table(["Canada axles", "Number", "Seats as read", "Without the error, calculated", "Until measured again"], [
    ["Blocked", f"{F['nok_can']}", f"{m3(F['blk_read'][0])} to {m3(F['blk_read'][1])}", f"{m3(F['blk_corr'][0])} to {m3(F['blk_corr'][1])}, all inside", "Stay blocked"],
    ["Passed", f"{F['ok_can']}", f"{m3(F['acc_read'][0])} to {m3(F['acc_read'][1])}", f"{m3(F['acc_min'])} to {m3(F['acc_max'])}, all inside", "Hold. Sizes in their reports are 0.007 mm too big"],
], [2.5, 1.6, 3.4, 4.8, 4.7], first_bold=True, after=5)
para(f"Four axles are only 0.001 mm away from a limit: {', '.join(F['near'])}. Measure these twice.")
assert len(F["near"]) == 4
para(f"**Leave the lathe alone.** The shift asked on 26 November whether to take off 0.01 mm. Turned 0.01 mm smaller, {adj['really_small']} of the {N} Canada axles would really be too small. "
     f"Station 2 would have passed {adj['small_and_passed']} of those {adj['really_small']}. Your stop on the same day prevented that.")

d.add_heading("7  What the files do not show", 1)
table(["Missing", "Why it matters", "Who has it"], [
    ["Station at which each axle was measured", "Cause 1 rests on the inspection plan here", "Measuring room"],
    ["What is entered in gauge FZ-14 (station 2) today", "The list is from 23 November", "Measuring room"],
    ["Other parts measured at station 2 since 23 November", "They may be too small and still have passed", "Measuring room"],
    [f"Where the {F['ok_can']} passed axles are, and if any were shipped", "Wrong reports may be with the customer", "Shipping"],
    ["How many axles really lie in the blocked area", f"{F['nok_can']} were rejected. The files do not count the area", "Quality"],
    ["Drawing AL-2207", "The limits here come from the header of the measuring file", "Design"],
    ["Promised date, and how many axles a day can be measured again", "Without both, no date for Canada", "Sales, measuring room"],
    ["Hardness check at goods receiving, three pieces per batch (8D of 2024)", "Would confirm the steel certificates", "Goods receiving"],
    ["Offset log of lathe 4", "Would rule out cause 3", "Turning shop"],
    ["Work on lathe 4 after 12 November", "The maintenance log ends there", "Maintenance"],
], [7.0, 6.4, 3.6], after=5)

d.add_heading("8  So that it does not come back", 1)
para("Proposals for the 8D. They hold only if the test confirms cause 1.", keep=True)
table(["Action", "What it breaks in cause 1"], [
    ["Enter 24.9930 at station 2 and set the gauge again.", "Link 2, the shifted readings"],
    ["Next revision of the inspection plan: name the setting master by its number, and ask for the size from its certificate. Today the plan only says “Einstellmaß 25 mm”.", "Link 1, the nominal size in the gauge"],
    ["No new or changed station goes into use before the same five axles were measured at the old and the new station, and a second person has compared entry and certificate. I see no such start check in the files.", "Link 1, and link 4, good axles blocked"],
    ["Add station and setting master to the measuring file.", "Improvement, not a corrective action. It would have shown the cause on the first day"],
    ["Do not change steel, station and plan on the same day.", "Improvement, not a corrective action"],
], [10.8, 6.2], after=5)

d.add_heading("9  Checks", 1)
s = F["spc"]


def spread(k):
    r = [100 * v[0] / v[1] for v in F[k].values()]
    return f"{min(r):.0f} to {max(r):.0f} %"


table(["Check", "Result"], [
    ["Data", f"{F['n_all']} axles, each one in both files, none twice, none missing. The result column fits the limits in every row."],
    ["Clocks", f"Every axle was measured {F['wait'][2]} to {F['wait'][3]} minutes after turning, none before. The chat says “{F['dec2'][0]} of {F['dec2'][1]}” for 2 December, the data say the same. "
               "No file names a time zone. The result does not depend on the clocks, because the groups go by order number."],
    ["Control chart", f"Basis: single axles, mean of both seats, {s['n']} stock axles from 16 to 20 November. Centre line {m4(s['cl'])}, upper control limit {m4(s['ucl'])}, lower control limit {m4(s['lcl'])}. "
                      "These are control limits, not the limits of the drawing.\n"
                      f"Rules: a point outside, or nine in a row on one side. Canada as read: {s['out_can']} of {N} outside, all {s['side_can']} on one side. "
                      f"Canada minus 0.007: {s['out_can_corr']} outside, longest run {s['side_can_corr']}. "
                      f"Stock since 23 November: {s['out_st23']} of {F['n_st23']} outside ({', '.join(s['out_st23_sn'])}, inside the drawing limits), longest run {s['side_st']}. The lathe did not drift."],
    ["Groups among the Canada axles", f"Rejected by insert {spread('by_insert')}, by person {spread('by_person')}, by shift {spread('by_shift')}. Differences like these come up by chance "
                                      f"(p = {F['p_insert']:.2f}, {F['p_person']:.2f}, {F['p_shift']:.2f}). Only {F['by_shift']['Spät'][1]} of the axles are from the late shift."],
    ["Adjusted after 26 November?", f"No jump in the data. Canada {sg(F['after26_can'][0])} mm, stock {sg(F['after26_st'][0])} mm."],
    ["Maintenance", "Last entry 12 November, 11 days before the start, no findings."],
    ["Has it happened before?", "Cannot be said. One old 8D is in the folder, and it is a different fault. The quality library is not here."],
    ["Could not be checked", "The same axle at both stations. Temperature at the stations. Hardness at goods receiving. Offsets on the lathe."],
], [3.9, 13.1], first_bold=True, size=8, after=5)

d.add_heading("10  Figures and where they come from", 1)
table(["Figure", "Value", "Source and how"], [
    ["Axles in the data", f"{F['n_all']} = {NS} stock + {N} Canada", "Turning and measuring file, joined by serial number"],
    ["Rejected", f"Canada {F['nok_can']} of {N}, stock {F['nok_st']} of {NS}", "Measuring file, result “n.i.O.”"],
    ["Reason", f"Seat too big {F['seat_hi']}, too small {F['seat_lo']}, length {F['len_bad']}", "Readings against the limits in the file header"],
    ["Mean seat as read", f"Canada {m4(F['mean_can'])}, stock {m4(F['mean_st'])} mm", "Mean of both seats"],
    ["Gap Canada to stock", f"{m4(g[0])} mm ({m4(g[1])} to {m4(g[2])})", "Difference of means, 95 % range, Welch"],
    ["Same, stock since 23 November only", f"{m4(F['gap23'][0])} mm ({m4(F['gap23'][1])} to {m4(F['gap23'][2])})", f"{N} against {F['n_st23']} axles"],
    ["Error of station 2", f"{sg(off)} mm, {100 * F['off_share']:.0f} % of the tolerance", f"Gauge list minus certificate. Tolerance {m3(F['tol'])} mm"],
    ["Error of station 1", f"{m4(F['off1'])} mm", "Gauge list minus certificate"],
    ["Left over for anything else", f"{m4(F['rest'])} ± {m4(F['rest_u'])} mm", "Gap minus error. Range: scatter and both certificates (0.0006 each)"],
    ["Gap in length", f"{sg(F['gap_len'][0])} mm ({sg(F['gap_len'][1])} to {sg(F['gap_len'][2])})", "Difference of means. Zero is inside the range"],
    ["Seat per point of spindle load", f"Stock {sg(F['slope_load_st'][0], 5)}, Canada {sg(F['slope_load_can'][0], 5)} mm", "Straight line inside each steel. Zero is inside both ranges"],
    ["Gap at the same spindle load", f"{m4(F['same_load'][0])} mm ({m4(F['same_load'][1])} to {m4(F['same_load'][2])})", f"{F['same_load_window'][0]} to {F['same_load_window'][1]} %, {F['same_load'][4]} Canada and {F['same_load'][5]} stock axles"],
    ["Stock rejected if read 0.007 too big", f"{F['st_shifted_nok']} of {NS}", "Stock readings plus 0.007 against the limits"],
    ["Canada inside without the error", f"{F['corr_ok']} of {N}", "Each seat minus 0.007 against the limits"],
    ["Lathe set 0.01 mm smaller", f"{adj['really_small']} too small, {adj['small_and_passed']} of them passed", "Each seat minus 0.017 (real) and minus 0.010 (as station 2 shows it)"],
], [4.9, 5.4, 6.7], size=8, after=4)
para("Computed by the scripts 01 to 04 in /srv/desk/ai/scratch, and the main figures checked again by script 08. Each script has its output in a text file beside it.", size=8.5)

d.add_heading("11  Formal steps, and files used", 1)
bullets([
    "**NCR and 8D:** there is no nonconformance report (NCR) in the folder. The 8D needs an approved one, so it is not drafted. The same goes for a report to the customer.",
    "**Supplier claim:** not raised. The leading cause is our own station, and both steels meet the ordered hardness.",
    "**Quality Register:** not updated. There is no NCR number yet, and this work stays in the folder.",
    "**Plant profile and 8D template:** not in the folder, so not used.",
])
table(["Called here", "File", "Covers or last saved"], [
    ["Turning file", "Rueckmeldungen_DREH4_KW47-49.csv", "16 November to 2 December"],
    ["Measuring file", "Messwerte_AL-2207_KW47-49.csv", "16 November to 2 December"],
    ["Shift chat", "Teams-Export_Schichtuebergabe_Drehen.txt", "18 November to 2 December"],
    ["Order list", "Auftraege_AL-2207.xlsx", "Saved 2 December"],
    ["Gauge list", "Messmittel_Messplaetze.xlsx", "Saved 23 November"],
    ["Inspection plan", "Pruefplan_AL-2207_Rev_D.pdf", "Valid from 23 November"],
    ["Calibration certificates", "Kalibrierschein_EM-25-03.pdf, Kalibrierschein_EM-25-07.pdf", "4 February, 17 November 2026"],
    ["Steel certificates", "Zeugnis_H-4471_Lindkamp.pdf, Zeugnis_H-4902_Brevoort.pdf", "No date printed"],
    ["Maintenance log", "Wartung_DREH4_2026.xlsx", "Saved 12 November"],
    ["Old 8D", "8D-2024-017_Werkzeugkopf_Bohrungslage.docx", "Closed 3 June 2024"],
], [3.6, 9.0, 4.4], size=8)

cp = d.core_properties
cp.title, cp.author, cp.subject, cp.comments = "Root cause report AL-2207 (draft)", "Claude, draft for S. Berger", "Canada order 26-119", ""
d.save(OUT)
print("written:", OUT)
print("paragraphs", len(d.paragraphs), "tables", len(d.tables))
