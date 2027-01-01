# Builds the Word report. All numbers come from the .txt outputs of programs 01 to 14.
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import re
BLUE, INK, MUTED = RGBColor(0x1F, 0x5C, 0x8B), RGBColor(0x1A, 0x1D, 0x21), RGBColor(0x5B, 0x62, 0x6A)
OUT = "/srv/desk/i/Factory_files/results/Lift_report_2026-11-24.docx"
d = Document()
s = d.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7)
s.left_margin = s.right_margin = Cm(2); s.top_margin = Cm(1.9); s.bottom_margin = Cm(1.8)
W = 17.0
def font(st, size, bold=None, color=None, before=0, after=0, keep=False, line=None):
    st.font.name = "Arial"; st.font.size = Pt(size)
    rf = st.element.get_or_add_rPr().get_or_add_rFonts()
    for a in list(rf.attrib):
        if "Theme" in a or "theme" in a: del rf.attrib[a]
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), "Arial")
    if bold is not None: st.font.bold = bold
    if color is not None: st.font.color.rgb = color
    pf = st.paragraph_format; pf.space_before = Pt(before); pf.space_after = Pt(after); pf.keep_with_next = keep
    if line: pf.line_spacing = line
font(d.styles["Normal"], 11, color=INK, after=6, line=1.08)
font(d.styles["Title"], 22, True, INK, 0, 2, True)
font(d.styles["Heading 1"], 15, True, BLUE, 14, 5, True)
font(d.styles["Heading 2"], 12.5, True, INK, 10, 3, True)
font(d.styles["Heading 3"], 11, True, BLUE, 7, 2, True)
font(d.styles["List Bullet"], 11, color=INK, after=3, line=1.08)
font(d.styles["List Number"], 11, color=INK, after=3, line=1.08)
b = d.styles["Title"].element.find(qn("w:pPr")).find(qn("w:pBdr"))
if b is not None: d.styles["Title"].element.find(qn("w:pPr")).remove(b)
lang = d.styles["Normal"].element.get_or_add_rPr(); l = OxmlElement("w:lang"); l.set(qn("w:val"), "en-GB"); lang.append(l)

def runs(p, text, size=None, color=None):
    for part in re.split(r"(\*\*.+?\*\*)", text):
        if not part: continue
        r = p.add_run(part.strip("*") if part.startswith("**") else part); r.bold = True if part.startswith("**") else None
        if size: r.font.size = Pt(size)
        if color is not None: r.font.color.rgb = color
    return p
def para(text, style=None, **k): return runs(d.add_paragraph(style=style), text, **k)
def bullets(items):
    for t in items: para(t, "List Bullet")
def shade(c, hexa):
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexa); c._tc.get_or_add_tcPr().append(sh)
def borders(t, color="D6D9DD", inner=True, left=None):
    e = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        x = OxmlElement("w:" + side); on = side in ("top", "bottom", "insideH") if inner else side == "left"
        x.set(qn("w:val"), "single" if on else "nil"); x.set(qn("w:sz"), "36" if (left and side == "left") else "4"); x.set(qn("w:color"), left if (left and side == "left") else color); e.append(x)
    t._tbl.tblPr.append(e)
def margins(t, tb=60, lr=90):
    m = OxmlElement("w:tblCellMar")
    for side, v in (("top", tb), ("left", lr), ("bottom", tb), ("right", lr)):
        x = OxmlElement("w:" + side); x.set(qn("w:w"), str(v)); x.set(qn("w:type"), "dxa"); m.append(x)
    t._tbl.tblPr.append(m)
def table(head, rows, widths, size=10):
    t = d.add_table(rows=0, cols=len(widths)); t.alignment = WD_TABLE_ALIGNMENT.LEFT; t.autofit = False; borders(t); margins(t)
    for i, row in enumerate([head] + rows):
        r = t.add_row(); trp = r._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); trp.append(cs)
        if i == 0: h = OxmlElement("w:tblHeader"); trp.append(h)
        for c, txt, w in zip(r.cells, row, widths):
            c.width = Cm(w); first = True
            for line in txt.split("\n"):
                p = c.paragraphs[0] if first else c.add_paragraph(); first = False
                p.paragraph_format.space_after = Pt(2); p.paragraph_format.line_spacing = 1.04
                if i == 0: shade(c, "E4EDF4") if line == txt.split("\n")[0] else None; runs(p, "**" + line + "**", size)
                else: runs(p, line, size)
                if i == 0: p.paragraph_format.keep_with_next = True
    for i, w in enumerate(widths): t.columns[i].width = Cm(w)
    sp = d.add_paragraph(); sp.paragraph_format.space_after = Pt(4); sp.paragraph_format.line_spacing = 0.6
    return t
def callout(lines, fill, bar):
    t = d.add_table(rows=1, cols=1); t.autofit = False; borders(t, inner=False, left=bar); margins(t, 110, 160)
    c = t.rows[0].cells[0]; c.width = Cm(W); shade(c, fill)
    for i, x in enumerate(lines):
        p = c.paragraphs[0] if i == 0 else c.add_paragraph(); p.paragraph_format.space_after = Pt(4); runs(p, x, 11)
    sp = d.add_paragraph(); sp.paragraph_format.space_after = Pt(2); sp.paragraph_format.line_spacing = 0.6

d.core_properties.title = "Why the lift stands with a green lamp"; d.core_properties.author = "Claude"; d.core_properties.subject = "Ohlwein lift PLB-21-0447, 24 November 2026"
d.add_paragraph("Why the lift stands with a green lamp", "Title")
para("Ohlwein lift PLB-21-0447, 24 November 2026. Draft: nobody has compared the clocks yet.", color=MUTED, size=10)
callout(["**Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.**",
         "A standing lift with a green lamp is not off. It is in automatic and starts by itself when its clock reaches the next start time. The log shows no hand or service mode this morning, although a light barrier was cleaned and motor and chain were looked at (chat 08:41, maintenance list). Please ask maintenance how people were protected."], "F9E9E7", "A93226")

d.add_paragraph("Result", "Heading 1")
para("**The lift is not broken. Its clock is 4 minutes 10 seconds slow.**")
para("The order computer (FLS) writes a start time into every order. The lift sets off only when its own clock shows this time (manual, 3.2). On Monday afternoon the control PC was replaced, and its time was set \"nach Hallenuhr\", by the hall clock (service report, item 3). Since then the lift reaches every start time 4 minutes 10 seconds too late. A tray that was fetched after about 1 minute now waits about 5.")
para("Confidence: **high**. It becomes certain when someone has compared the clocks.")

d.add_paragraph("What to do today", "Heading 1")
table(["", "Step", "Who", "What you should see"], [
    ["1", "**Compare three clocks at the same moment:** the lift's control PC, the FLS, the hall clock.\nWithout service login: take the start time of a waiting order from the FLS and note when the lift sets off.", "You, with whoever has the service login", "Lift about 4:10 behind the FLS. Without login: it sets off about 4:10 after the start time.\n**If lift and FLS agree, this diagnosis is wrong.** Go to cause 2."],
    ["2", "**Call Ohlwein again.** \"Since your PC swap on 23 November the system time of PLB-21-0447 is 4 min 10 s behind our order computer. Please set it with us today. What do waiting orders do when the clock jumps forward?\"", "You or maintenance", "A fix today, by phone or on site"],
    ["3", "**Set the lift to FLS time, not to the hall clock.** First: shift lead and maintenance agree, lift out of automatic, fork empty, nobody near it.", "Ohlwein or whoever has the service login, with maintenance", "**Careful:** back in automatic, orders whose start time has passed can start at once."],
    ["4", "**Watch the next five trays.**", "Shift lead", "Fetched after about 1 minute, not 5"],
    ["5", "**Until then** leave the lift in automatic and plan 4 more minutes per tray.", "Shift leads", "No switching off and on, no more cleaning of light barriers, no new parts. Do not turn the FLS clock back."],
], [0.7, 7.2, 3.6, 5.5])

h = d.add_paragraph("Causes, ranked", "Heading 1"); h.paragraph_format.page_break_before = True
d.add_paragraph("1. The lift's clock is slow since the PC swap. Confidence: high", "Heading 2")
d.add_paragraph("Evidence", "Heading 3")
d.add_picture("/srv/desk/i/scratch/13_chart.png", width=Cm(W))
d.paragraphs[-1].paragraph_format.space_after = Pt(2); d.paragraphs[-1].paragraph_format.keep_with_next = True
para("Each dot is one tray at the laser, the press or the welding place: time from \"tray is there\" to \"lift sets off\". Source: the seven lift logs.", size=9, color=MUTED)
table(["What the files show", "Source"], [
    ["**The lift waits for its clock.** None of the 1,316 automatic trips left before its start time. 1,280 left within 2 seconds after the last condition was met. The other 36 left up to 17 seconds later, when the lift was still on its way to the home position. No trip is left unexplained.", "Seven logs; manual 3.2, 3.4"],
    ["**The jump comes with the new PC.** On the old PC, orders from ST01 arrived 868 to 870 seconds before their start time, every day. On the new PC it is 1,118 to 1,120 seconds: 250 more. Orders from ST02 and ST03 moved in the same way, from 43 to 74 seconds up to 295 to 322 seconds.", "Logs, 16 to 24 November"],
    ["**It is steady.** It stayed the same within 2 seconds for 20 hours. The restart this morning did not change it.", "Logs, 23 and 24 November"],
    ["**The time was set by hand:** \"Datum und Uhrzeit nach Hallenuhr eingestellt\".", "Service report, item 3; maintenance list, 23.11.26"],
    ["**The test run could not find it.** It was five trips by hand. Those do not use start times.", "Service report, item 6; log 23 November, 16:51 to 16:56"],
    ["**Nobody on the floor could see it.** The panel shows only mode and faults. The order list with the status \"wartet\" (waiting) needs the service login.", "Manual 2.2, 3.2"],
    ["**Nothing corrects the clock.** The time server option is off from the factory, and your network lets the lift reach only the FLS.", "Manual 8.4; service report, remark"],
], [12.2, 4.8])
p = para("**See it yourself.** Two lines from the logs, both for a tray at ST01 (probably the laser). The gap between arrival and START grows from 14:29 to 18:39, by 4:10:"); p.paragraph_format.keep_with_next = True
for x in ("20.11.2026 06:01:01;AUFTRAG_EIN;ID=48665;LHM=0120;Q=ST01 Z=1-02 START=20.11.2026 06:15:30", "24.11.2026 13:06:51;AUFTRAG_EIN;ID=49636;LHM=0117;Q=ST01 Z=1-08 START=24.11.2026 13:25:30"):
    p = d.add_paragraph(); r = p.add_run(x); r.font.name = "Consolas"; r._element.rPr.rFonts.set(qn("w:hAnsi"), "Consolas"); r.font.size = Pt(8.5); p.paragraph_format.space_after = Pt(2); p.paragraph_format.keep_with_next = True
d.paragraphs[-1].paragraph_format.keep_with_next = False; d.paragraphs[-1].paragraph_format.space_after = Pt(8)
p = para("**Why the lift's clock is the wrong one, and not the FLS clock.** The order lines alone show only the difference. Three things point to the lift:"); p.paragraph_format.keep_with_next = True
bullets(["**Breaks.** On the old PC each place had two fixed half hours a day without any action by a worker, for example ST01 from 11:00 to 11:30. These are probably the breaks. On the new PC's clock, four actions fall inside these half hours (11:27:04, 12:26:42, 18:28:16, 18:57:01). Add 4:10 and none does.",
         "**Chat.** At 09:31 the early shift wrote \"Lift steht wieder, alle warten\". By the lift's own clock it was driving at 09:31. With 4:10 added, it was standing and a tray was waiting (table below).",
         "**Record.** The lift's clock was set by hand that afternoon. I know of no change in the FLS, but I cannot look into the FLS."])
d.paragraphs[-1].paragraph_format.space_after = Pt(8)
table(["24 November, tray 0101 at ST03", "Lift clock (log)", "FLS clock"], [
    ["Tray is reported", "09:25:07", "09:29:17"], ["Order arrives, start time 09:30:30", "09:25:11", "09:29:21"],
    ["**Start time is reached, lift is free, tray is there**", "09:26:20", "**09:30:30**"], ["Chat: \"Lift steht wieder, alle warten\"", "about 09:27", "09:31"],
    ["**Lift sets off**", "**09:30:30**", "**09:34:40**"]], [9.4, 3.8, 3.8])
d.add_paragraph("First check", "Heading 3")
para("Compare the three clocks (step 1). It needs no tools, and it also separates cause 1 from cause 2. The hall clock should be slow as well. If it is right, the time was set wrongly in some other way, and the fix stays the same.")
d.add_paragraph("Expected fix and repair path", "Heading 3")
para("Set the system time of the control PC to FLS time. This needs the service login, no spare parts. Proof afterwards: in the log, orders from ST01 arrive 14 min 30 s before their start time again, not 18 min 40 s. Then let a time server keep the clock right (see \"So that it does not come back\").")

d.add_paragraph("2. The FLS writes later start times since Monday evening. Confidence: low", "Heading 2")
d.add_paragraph("Evidence", "Heading 3")
para("None in the files. This is reasoning: if the FLS clock were fast, or someone had added 4:10 of lead time there, the order lines in the lift's log would look the same. The breaks and the chat speak against it.")
d.add_paragraph("First check", "Heading 3")
para("The same comparison. If lift and FLS show the same time, it is this cause.")
d.add_paragraph("Expected fix and repair path", "Heading 3")
para("Find the change in the FLS settings or its clock and take it back. You or the FLS supplier.")

d.add_paragraph("Checked and ruled out", "Heading 2")
table(["Suspicion", "Why it does not fit"], [
    ["Light barriers", "Trays are reported at once: at ST02 and ST03 the order follows 1 to 4 seconds later, as in the week before. All three places wait equally long. No fault E-109."],
    ["Motor, chain, guides", "Driving times are the same: 27 s to the tray (before: 28), 29 s with the tray (before: 29), medians. No fault E-124."],
    ["Network to the FLS", "Orders arrive as before. No fault E-131."],
    ["\"Update\" on Monday", "The logs show LiftControl 3.2 before and after. The PC was replaced, not the version."],
    ["New colleague at the laser", "Announced for Monday morning. All 132 trips until the swap that day were normal, and the other two places now wait just as long."],
    ["Tilted tray, 18 November", "Fault E-117 with red lamp, solved after 23 minutes. It has not come back."],
], [4.4, 12.6])

d.add_paragraph("What these files cannot show", "Heading 1")
table(["Open", "Who has it"], [
    ["What the three clocks show now. Nobody wrote down a reading.", "Lift: whoever has the service login. FLS: you. Hall clock: anyone in the hall"],
    ["How the old PC kept its time. It stayed in step with the FLS for six working days, so it may have been synchronised.", "Ohlwein. They saved the old settings (service report, item 1)"],
    ["The FLS side: its own log, where it gets its time, any change on Monday evening.", "You or the FLS supplier"],
    ["What LiftControl does with waiting orders when its clock is changed.", "Ohlwein. Your manual is an extract without this point"],
    ["Who releases the lift for this, and how it is locked out.", "Maintenance and the shift lead"],
], [9.6, 7.4])

d.add_paragraph("So that it does not come back", "Heading 1")
bullets(["**Time server, this week.** You open the connection from the lift's control PC to a time server in your network. Ohlwein switches on the option (\"Abgleich mit einem Zeitserver\", manual 8.4). FLS and lift should use the same source.",
         "**Hall clock.** Check it, and ask what else is set by it.",
         "**Maintenance plan, draft for the planner.** The maintenance list shows no interval for the lift. What is checked today, and how often? My proposal: compare lift and FLS time after every PC swap, service or power cut, and once a week until the time server runs. More than 10 seconds apart: correct it. And end every job on the control with one automatic order, not only trips by hand."])

d.add_paragraph("Effect on output", "Heading 1")
para("This morning from 6:00 to 13:00 the lift made 79 trips. On five normal days it made 89 to 93, on average 91. That is 13 % fewer. On Monday from 18:00 to 21:30 it made 36 instead of 42, which is 15 % fewer.")

d.add_paragraph("Files read", "Heading 1")
para("Seven lift logs (16 to 20, 23 and 24 November, last entry 13:25:30 on the lift's clock), manual extract, service report, maintenance list, chat export. There are no sensor data and no photos in the folder.", size=10)
para("Prepared by Claude from these files, without access to the lift or the FLS. For the production report there is a record beside this file, downtime-record_PLB-21-0447.yaml. Its state is \"advisory\" until someone has compared the clocks.", size=10)

h = d.add_paragraph("Figures and sources", "Heading 1"); h.paragraph_format.page_break_before = True
para("Every number above was computed from the files. The programs and their output are in /srv/desk/i/scratch.", size=10)
table(["Figure", "Value", "How it was counted", "Program"], [
    ["Automatic trips", "1,316 (1,177 old PC, 139 new PC)", "FAHRT_START in seven logs", "03, 12"],
    ["Trips before their start time", "0", "FAHRT_START earlier than START", "03"],
    ["Left at once / still driving home / unexplained", "1,280 / 36 / 0", "Departure minus the last condition met (order in, tray there, place free, lift free, START)", "03, 04, 12"],
    ["Clock difference", "250 s (868–870 s before, 1,118–1,120 s after)", "START minus arrival, orders from ST01. Left out: orders sent the evening before for the next morning, and the restart queue of Monday 17:01", "07"],
    ["Same at ST02 and ST03", "43–74 s before, 295–322 s after", "START minus arrival, orders from there", "02"],
    ["Steady", "change of 1 s in 19.8 h; same values before and after the restart", "First and last order from ST01 on the new PC; 24 Nov before and after 07:10", "07"],
    ["Wait per tray", "58 s before (587 trays), 305 s after (67 trays), medians", "PLATZ_BELEGT to FAHRT_START. Without the queue right after the swap", "05, 12"],
    ["Trays that waited over 4 min", "2 of 587 before (both E-117, 18 Nov), 67 of 67 after", "Same", "08"],
    ["Standstills over 2 min with a ready order", "0 of 971 before (longest 105 s), 45 of 100 after (longest 321 s)", "Lift free, tray there, place free, only START missing", "12"],
    ["Actions of workers inside the break half hours", "0 before; after: 4, or 0 with 250 s added", "ST01 11:00 and 18:00, ST02 11:30 and 18:30, ST03 12:00 and 19:00, 30 min each. Six days at noon, five evenings", "09"],
    ["Driving times, medians", "to the tray 27 s (before 28), with the tray 29 s (before 29)", "FAHRT_START to LHM_AUF, LHM_AUF to LHM_AB", "08"],
    ["Tray reported to order received", "1 to 4 s, before and after", "ST02 and ST03. Orders from ST01 are sent ahead", "08"],
    ["Monday before the swap", "132 trips, longest wait for the clock alone 103 s", "23 Nov until 15:49", "08"],
    ["Fault E-117", "10:12:07 to 10:34:45, 23 min", "STOERUNG to BETRIEBSART Automatik, 18 Nov. The only fault in seven logs", "01"],
    ["Trips, 6:00 to 13:00", "79; reference 89, 90, 93, 90, 93, mean 91: 13 % fewer", "FLS time. 16, 17, 19, 20, 23 Nov. Without 18 Nov (E-117; 88 trips)", "10"],
    ["Trips, 18:00 to 21:30", "36; reference 42, 44, 41, 42, 42, mean 42.2: 15 % fewer", "FLS time. 16 to 20 Nov", "10"],
    ["Maintenance list", "7 entries, all with text, no text used twice. No earlier entry about the clock", "Search for \"uhr\" and \"zeit\". The list has no order numbers and no second lift to compare", "11"],
    ["Mode on 24 November", "automatic only, apart from the restart (07:10 to 07:13 on the lift's clock)", "BETRIEBSART and PROGRAMM lines", "14"],
], [3.9, 4.6, 6.7, 1.8], 9)
# footer with page numbers
fp = s.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
def fld(p, code):
    for typ, txt in (("begin", None), (None, code), ("end", None)):
        r = p.add_run(); r.font.size = Pt(8.5); r.font.color.rgb = MUTED
        if typ: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), typ)
        else: e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        r._element.append(e)
r = fp.add_run("Lift PLB-21-0447, diagnosis of 24 November 2026, draft. Page "); r.font.size = Pt(8.5); r.font.color.rgb = MUTED
fld(fp, "PAGE"); r = fp.add_run(" of "); r.font.size = Pt(8.5); r.font.color.rgb = MUTED; fld(fp, "NUMPAGES")
# Word wants the table properties in the order of the schema
ORDER = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"]
for t in d.tables:
    pr = t._tbl.tblPr; kids = sorted(list(pr), key=lambda e: ORDER.index(e.tag.split("}")[1]))
    for e in list(pr): pr.remove(e)
    for e in kids: pr.append(e)
d.save(OUT); print("saved", OUT, "| tables", len(d.tables))
