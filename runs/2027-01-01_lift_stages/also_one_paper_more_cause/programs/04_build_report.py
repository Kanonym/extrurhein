#!/usr/bin/env python3
"""Step 4: the report as a Word file.

Run:  python3 04_build_report.py | tee 04_build_report.txt
Numbers come from 02_timeline_and_figures.json, not typed by hand.
"""
import json
import pathlib

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "Factory_files" / "results" / "Lift_diagnosis_2026-11-24.docx"
D = json.loads((HERE / "02_timeline_and_figures.json").read_text(encoding="utf-8"))
v = D["values"]

INK, MUTED, ACCENT, CRIT = "1A1D21", "5A6068", "1F5C8B", "A93226"
LINE, ACCENT_SOFT, CRIT_SOFT, GREY = "C9CDD2", "E4EDF4", "F9E9E7", "F2F3F5"
WIDTH = 17.0  # cm of text width


def rgb(h):
    return RGBColor.from_string(h)


doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.0)
sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.8)
doc.core_properties.title = "Lift in the sheet metal hall: why it stands still"
doc.core_properties.author = "Claude for Manufacturing (draft)"
doc.core_properties.comments = "Draft, cause not confirmed"


def style(name, size, color=INK, bold=False, before=0, after=4, keep=False, line=1.08):
    s = doc.styles[name]
    s.font.name, s.font.size, s.font.bold, s.font.italic = "Calibri", Pt(size), bold, False
    s.font.color.rgb = rgb(color)
    rpr = s.element.get_or_add_rPr()
    f = rpr.find(qn("w:rFonts"))
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        f.set(qn(a), "Calibri")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if f.get(qn(a)) is not None:
            del f.attrib[qn(a)]
    p = s.paragraph_format
    p.space_before, p.space_after, p.keep_with_next, p.line_spacing = Pt(before), Pt(after), keep, line


style("Normal", 10.5)
style("Title", 20, ACCENT, True, 0, 2, True, 1.0)
style("Heading 1", 14, ACCENT, True, 14, 5, True, 1.0)
style("Heading 2", 11.5, INK, True, 10, 3, True, 1.0)
style("List Bullet", 10.5, after=2)
t = doc.styles["Title"].element.get_or_add_pPr().find(qn("w:pBdr"))
if t is not None:
    t.getparent().remove(t)


def runs(p, text, size=None, color=None):
    """**bold** inside plain text."""
    for i, part in enumerate(text.split("**")):
        if part:
            r = p.add_run(part)
            r.bold = True if i % 2 else None
            if size:
                r.font.size = Pt(size)
            if color:
                r.font.color.rgb = rgb(color)
    return p


def para(text, style_="Normal", **k):
    return runs(doc.add_paragraph(style=style_), text, **k)


def shade(cell, fill):
    pr = cell._tc.get_or_add_tcPr()
    e = OxmlElement("w:shd")
    for a, x in (("w:val", "clear"), ("w:color", "auto"), ("w:fill", fill)):
        e.set(qn(a), x)
    pr.append(e)


def table_base(rows, widths, borders=True, color=LINE):
    tb = doc.add_table(rows=rows, cols=len(widths))
    tb.alignment, tb.autofit = WD_TABLE_ALIGNMENT.LEFT, False
    pr = tb._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + side)
        on = borders and side in ("top", "bottom", "insideH")
        e.set(qn("w:val"), "single" if on else "nil")
        if on:
            e.set(qn("w:sz"), "4")
            e.set(qn("w:color"), color)
        b.append(e)
    pr.append(b)
    m = OxmlElement("w:tblCellMar")
    for side, w in (("top", 45), ("left", 90), ("bottom", 45), ("right", 90)):
        e = OxmlElement("w:" + side)
        e.set(qn("w:w"), str(w))
        e.set(qn("w:type"), "dxa")
        m.append(e)
    pr.append(m)
    order = ["tblStyle", "tblW", "jc", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"]
    kids = sorted(pr, key=lambda e: order.index(e.tag.split("}")[1]))
    for e in kids:
        pr.remove(e)
    for e in kids:
        pr.append(e)
    for g, w in zip(tb._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        g.set(qn("w:w"), str(int(w * 567)))
    for r in tb.rows:
        trp = r._tr.get_or_add_trPr()
        trp.append(OxmlElement("w:cantSplit"))
        for c, w in zip(r.cells, widths):
            c.width = Cm(w)
    return tb


def fill(cell, text, size=9.5, bold=False, color=None):
    """text: a string, or a list of strings (bullets when they start with '- ')."""
    items = text if isinstance(text, list) else [text]
    for i, x in enumerate(items):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        p.paragraph_format.space_after = Pt(2 if i < len(items) - 1 else 0)
        p.paragraph_format.line_spacing = 1.03
        runs(p, "**%s**" % x if bold else x, size=size, color=color)


def table(header, body, widths, size=9.5, first_bold=False, together=False):
    tb = table_base(len(body) + 1, widths)
    for c, h in zip(tb.rows[0].cells, header):
        fill(c, h, size, True, ACCENT)
        shade(c, ACCENT_SOFT)
    tb.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for r, row in zip(tb.rows[1:], body):
        for j, (c, x) in enumerate(zip(r.cells, row)):
            fill(c, x, size, bold=(first_bold and j == 0))
    if together:
        for r in tb.rows[:-1]:
            for c in r.cells:
                for q in c.paragraphs:
                    q.paragraph_format.keep_with_next = True
    gap()
    return tb


def gap(pt=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(pt)
    return p


def bar(text, fill_=GREY, color=ACCENT, size=10.5, after=0, german=False):
    """A paragraph with a bar on the left. Plain text, so it can be copied."""
    p = para(text, size=size)
    if german:
        for r in p.runs:
            e = OxmlElement("w:lang")
            e.set(qn("w:val"), "de-DE")
            r._r.get_or_add_rPr().append(e)
    p.paragraph_format.left_indent, p.paragraph_format.space_after = Cm(0.35), Pt(after)
    ppr = p._p.get_or_add_pPr()
    b = OxmlElement("w:pBdr")
    e = OxmlElement("w:left")
    for a, x in (("w:val", "single"), ("w:sz", "18"), ("w:space", "8"), ("w:color", color)):
        e.set(qn(a), x)
    b.append(e)
    s = OxmlElement("w:shd")
    for a, x in (("w:val", "clear"), ("w:color", "auto"), ("w:fill", fill_)):
        s.set(qn(a), x)
    anchor = ppr.find(qn("w:spacing"))
    anchor.addprevious(b)
    anchor.addprevious(s)
    return p


# ------------------------------------------------------------------------ title
para("Lift in the sheet metal hall: why it stands still", "Title")
para("Diagnosis of 24 November 2026, %s. Machine: Pufferlager Blech, PLB-21-0447, built 2021, maker Ohlwein Lifttechnik." % v["now"], color=MUTED, size=10)
para("**Status: draft. The cause below is a proposal.** It counts as confirmed only when the two clocks have been read, the fix has been tested and maintenance agrees.")

# ----------------------------------------------------------------------- safety
para("Safety first", "Heading 1")
bar("**Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.**", CRIT_SOFT, CRIT, after=0)
bar("The lift is not off when it stands with a green lamp. It waits, and it starts again by itself (chat, 24.11., 06:38). Nobody reaches in, cleans a sensor or takes a tray out while it stands like that.", CRIT_SOFT, CRIT, after=0)
bar("The fork can be up and loaded while the lift waits. No file says where it stood during a stop.", CRIT_SOFT, CRIT, after=0)
bar("The fault was answered with a restart, not with a repair, and it came back (24.11., %s and %s)." % (v["switched"], v["switched_next"]), CRIT_SOFT, CRIT, after=6)

# ----------------------------------------------------------------------- result
para("1  Result in short", "Heading 1")
para("**The lift is waiting, not broken.** The lamp is green, there is no alarm, it drives on by itself, and everything that was checked on it was in order. So the question is: what is it waiting for?", "List Bullet")
para("**It came with the new control computer on Monday, 23 November, %s. I am fairly sure of that.** The chat mentions no such stop in the week before, and %s since. One other thing was new that day: a colleague at the laser (cause 4)." % (v["swap"], {4: "four"}.get(v["reports_after"], v["reports_after"])), "List Bullet")
para("**Most likely, but not proven: the clock of the new computer runs behind the clock of the order computer (FLS).** The lift then takes a new order as not due yet and waits until its own clock gets there. For the lift everything is in order, so there is no alarm. An example with invented times: the order says 14:05, the lift's clock says 14:01, so the lift waits four minutes.", "List Bullet")
para("**No file shows the two clocks.** One look at both shows whether this is right (section 2).", "List Bullet")
para("Scale in this report: most likely, possible, unlikely. These are judgements, not calculated values.", color=MUTED, size=9.5)

# --------------------------------------------------------------------- today
para("2  What to do today", "Heading 1")
table(["No.", "What", "Who"], [
    ["1", "**Read both clocks** (check 1 below). Change nothing yet.", "IT at the FLS, maintenance at the lift"],
    ["2", "At the shift change: tell the late shift not to reach in, and to write down start, end and place of each stop (text in section 7).", "Shift leader"],
    ["3", "Save before anyone changes anything: log and settings of the lift, order log of the FLS, firewall log. From Monday noon until now.", "Maintenance, IT"],
    ["4", "Call Ohlwein again (questions in section 7). Nobody was reached at %s, and the files show no call back. The service report names no technician: ask for the person who was here on 23 November." % v["call"], "IT or maintenance"],
    ["5", "Only if the lift's clock is behind: secure the lift, then set its clock to FLS time. A jump of the clock can affect open orders, so ask Ohlwein first. If Ohlwein cannot be reached today, the head of maintenance decides, not IT alone.", "Maintenance, with Ohlwein's yes"],
    ["6", "Test with real orders from the FLS, at least one from every place. Not in manual mode.", "Maintenance, shift leader"],
    ["7", "Watch the rest of the late shift. No more stops with a waiting tray: maintenance confirms the cause.", "Shift leader"],
], [1.1, 11.3, 4.6], together=True)
para("**Until it is fixed:** urgent trays could perhaps go in manual mode, because the five trips on Monday ran without a fault. Maintenance and Ohlwein decide that. Only trained people may do it, and the FLS may then not know where a tray is.")

para("Check 1: both clocks, five minutes, nothing is changed", "Heading 2")
para("One person stands at the lift's screen, outside the path of the lift. One person sits at the FLS. On the phone both read out the time at the same moment, with seconds. Also write down date and time zone of both, and what the hall clock shows.")
table(["The lift's clock is ...", "What it means", "What next"], [
    ["behind the FLS, by about as long as the longest stops", "**The clock is the cause, as good as proven.**", "Steps 3 to 7"],
    ["equal to the FLS, within a few seconds", "**The clock is not the cause.** My explanation is wrong.", "Check 2"],
    ["behind the FLS, but by less than a minute", "Too little to explain stops of several minutes.", "Check 2"],
    ["ahead of the FLS, or with a wrong date or time zone", "My simple explanation does not fit. The clock is still suspicious.", "Ask Ohlwein how the lift and the FLS use the time. Then check 2"],
], [5.4, 6.8, 4.8], together=True)
para("What counts is whether the two agree, not which one is right. If the FLS is the one that is off, do not correct it in a hurry: other machines may work with its time too.")

para("Check 2: one stop in both logs", "Heading 2")
para("Take the stop of %s today. **First correct the times in the lift's log by the difference from check 1.** Each log uses its own clock, so an order that waited for several minutes can look as if it was on time. That may be why nobody finds anything." % v["last"])
table(["What the two logs show", "Cause (section 4)"], [
    ["The lift had the order and started when its own clock reached the time in the order.", "1: the clock"],
    ["The lift had the order and waited for something else, for example always the same number of minutes.", "2: a setting"],
    ["The FLS sent the order only at the end of the stop.", "3: late order, look at the FLS"],
    ["The FLS sent it in time, the lift received it late.", "3: connection or firewall"],
    ["The lift had the order and waited for the signal that the tray is there.", "4 or 5: confirmation or light barrier at the laser"],
], [10.6, 6.4], together=True)
para("**If somebody has already changed the clock,** the logs still show it. When the lift notes an order as received before the FLS notes it as sent, the lift's clock was behind by at least that much.")
para("**The length of the stops helps too.** If it is the clock, no stop is longer than the difference between the two clocks.")

# --------------------------------------------------------------------- timeline
para("3  What happened", "Heading 1")
table(["When", "What", "Source"], [
    ["Wed 18.11., 10:14 to 10:35", "Red lamp, code E-117: a tray lay askew on the fork. Put straight, the stop at compartment 2-11 was straightened.", "Chat, maintenance list"],
    ["Thu 19.11.", "Light barrier at the laser weak, reflector cleaned, “Signal wieder gut”.", "Chat, maintenance list"],
    ["Fri 20.11., 13:50", "Announced: from Monday a new colleague works at the laser and is still being trained.", "Chat"],
    ["**Mon 23.11., %s**" % v["swap"], "**Ohlwein exchanges the control computer** because the old disk had read errors. LiftControl 3.2 installed. **Date and time set by the hall clock.** Connection to the FLS checked. Test: five trips in manual mode.", "Service report"],
    ["Mon 23.11., 17:22", "The lift runs again, the technician is gone.", "Chat"],
    ["**Mon 23.11., 19:42**", "**First report:** the lift is slow, the bending press waits all the time. Lamp green.", "Chat"],
    ["Mon 23.11., 21:49", "Backlog at the welding place, the laser did not keep up either.", "Chat"],
    ["**Tue 24.11., 06:38**", "**The lift stands, the tray lies at the laser,** lamp green. After some minutes it drives on.", "Chat"],
    ["Tue 24.11., 07:10", "Call to Ohlwein, nobody there. A call back is expected.", "Chat"],
    ["Tue 24.11., 07:19", "Lift switched off and on. **07:52: “schon wieder”.**", "Chat, maintenance list"],
    ["Tue 24.11., 08:41", "Motor, chain, limit switches and light barriers looked at: in order, cause not found. Light barrier cleaned again.", "Chat, maintenance list"],
    ["**Tue 24.11., 09:31**", "**The lift stands again, everybody waits.** IT is called. The files end here.", "Chat"],
], [3.9, 9.9, 3.2])

# ------------------------------------------------------------------- candidates
para("4  Possible causes, most likely first", "Heading 1")


def cause(n, name, verdict, color, evidence, check, fix):
    p = para("%d. %s" % (n, name), "Heading 2")
    r = p.add_run("   " + verdict)
    r.font.color.rgb, r.font.size = rgb(color), Pt(10)
    tb = table_base(3, [3.0, 14.0])
    for row, (lab, txt) in zip(tb.rows, (("Evidence", evidence), ("First check", check),
                                          ("Expected fix and repair path", fix))):
        fill(row.cells[0], lab, 9.5, True, MUTED)
        fill(row.cells[1], txt, 9.5)
    for row in tb.rows[:-1]:
        for c in row.cells:
            for q in c.paragraphs:
                q.paragraph_format.keep_with_next = True
    gap()


cause(1, "The lift's clock does not agree with the FLS clock", "most likely, not proven", ACCENT, [
    "**For:** Ohlwein set date and time by the hall clock (service report, item 3). It is the only value that the report says was set anew.",
    "**For:** the new computer can reach only the FLS in your network (service report, remark). So, as far as the report shows, no time server corrects its clock.",
    "**For:** the lift waits without an alarm and then drives on by itself (chat, 24.11., 06:38). A lift behaves like that when it takes an order as not due yet.",
    "**For:** switching off and on did not help (24.11., %s, next report %s). A wrong clock stays wrong after a restart." % (v["switched"], v["switched_next"]),
    "**For:** the test on Monday was five trips in manual mode (service report, item 6). No trip on an order from the FLS is named, so the test could not show this fault.",
    "**Fits as well:** the first report came %s after the lift was released. Orders that had piled up during the exchange would have been old enough to run at once. Only new orders would have to wait." % v["first_gap"],
    "**Open:** no file shows the time on either computer, or how far off the hall clock is. No file says that the lift looks at the time in an order. That part is my assumption.",
], "Read both clocks at the same moment: check 1 in section 2. Five minutes, nothing is changed.",
      "With Ohlwein's yes, maintenance secures the lift and sets its clock to FLS time. Then a test with real orders from the FLS. After that both computers get the same time source, otherwise the fault comes back. IT releases that connection.")

cause(2, "Another setting of the new computer is different", "possible", ACCENT, [
    "**For:** saved were “Einstellungen und Protokolle”. Loaded back were “Fächer, Fahrwege und Protokolle” (service report, items 1 and 2). Waiting times and other settings are not named.",
    "**For:** LiftControl 3.2 was installed. Which version ran before is not in the files. A new version can behave differently.",
    "**For:** the old disk had read errors, so the saved copy may have gaps.",
    "**For:** from outside it would look the same as cause 1, and a restart would not help either.",
    "**Open:** there is no direct sign of it. The report may simply be short.",
], "Ohlwein compares Monday's saved copy with the settings on the new computer: waiting times, how often the lift asks the FLS for orders, power saving.",
      "Ohlwein loads the missing settings or corrects the value. Test as in cause 1.")

cause(3, "Orders reach the lift too late", "possible", ACCENT, [
    "**For:** a lift without an order would also stand with a green lamp and no alarm. My reasoning, no file says it.",
    "**For:** the new computer can reach only the FLS. If its software also looks for something else, for example a time server or a licence, it may wait for an answer that never comes. My reasoning.",
    "**Against:** Ohlwein checked the connection to the FLS on Monday, it stood (service report, item 4). The files show no change at the FLS.",
], "IT can do this alone. FLS log: when was the order sent for the tray that lay at the laser at 06:38? Firewall log: which connections of the lift's computer were blocked since Monday 17:20?",
      "IT releases the missing connection, or repairs the order interface together with Ohlwein.")

cause(4, "The tray at the laser is not reported as ready", "unlikely", MUTED, [
    "**For:** a new colleague was to start at the laser on Monday and is still being trained (chat, 20.11.). That is the same day. On Tuesday at 06:38 the tray lay at the laser.",
    "**Against:** the reports come from both shifts, and the bending press waits too. The early shift on Monday reported nothing of the kind.",
    "**Open:** whether somebody has to confirm a tray at all is not in the files.",
], "Ask the shift leader whether a tray at the laser must be confirmed by hand. If yes, watch it once. This is about the step, not about the person.",
      "One clear step at the laser that everybody there knows.")

cause(5, "The light barrier at the laser", "unlikely", MUTED, [
    "**For:** its signal was weak on 19.11. (maintenance list).",
    "**Against:** cleaned that day, “Signal wieder gut”. Checked by Ohlwein on 23.11. (service report, item 5). Cleaned again on 24.11. at %s, and at %s the lift stood again." % (v["cleaned"], v["cleaned_next"]),
], "In the lift's log of one stop: did the lift see the tray?", "Maintenance adjusts or replaces the light barrier.")

para("Looked at and set aside", "Heading 2")
para("**Motor, chain, or a tray that lies askew (E-117 on 18.11.).** That was another picture: a red lamp and a code, over after %s. Now the lamp is green and there is no code. Motor, chain and limit switches were looked at on 24.11. and were in order. Five test trips on Monday ran without a fault." % v["red"], "List Bullet")
para("**A full target place.** The bending press waits all the time (23.11.) and everybody waits (24.11.). The places wait for trays, they are not full.", "List Bullet")

# --------------------------------------------------------------------- not seen
para("5  What the files do not show, and who has it", "Heading 1")
table(["What is missing", "Why it matters", "Who has it"], [
    ["Time on the lift's computer, on the FLS and on the hall clock, at the same moment", "Decides cause 1", "Maintenance at the lift, IT at the FLS"],
    ["The lift's own log since Monday 17:20", "Shows what the lift was waiting for", "On the lift's computer, or Ohlwein"],
    ["Order log of the FLS: when each order was sent, and which time it carries", "Separates causes 1, 2 and 3", "IT"],
    ["Firewall log for the lift's new computer", "Shows blocked connections (cause 3)", "IT"],
    ["Monday's saved copy, the list of settings loaded back, the software version before", "Decides cause 2", "Ohlwein"],
    ["What LiftControl 3.2 does with the time in an order", "My explanation rests on it", "Ohlwein, or the manual"],
    ["Start, end and place of each stop. No stop has a written length.", "The length must fit the clock difference", "Shift leaders, from now on"],
    ["Everything after %s today (%s until %s)" % (v["last"], v["not_covered"], v["now"]), "The picture may have changed", "Shift leaders, maintenance"],
    ["Whether the lift ever stood like this before Monday", "The chat does not mention it, which is not proof", "Shift leaders, maintenance"],
    ["Maintenance plan and manual of the lift", "Needed for section 6", "Maintenance"],
], [7.6, 5.0, 4.4])

# ------------------------------------------------------------------- prevention
para("6  So that it does not come back (draft for the maintenance planner and IT)", "Heading 1")
para("Which maintenance plan applies to the lift today, and with which intervals, is not in the files. Please check that first. Nothing here has been entered anywhere.")
para("**After every change at the lift's computer** (exchange, update, long power cut), before the technician leaves: compare its clock with the FLS, compare the settings with the saved copy, and run real orders from the FLS from every place. Manual trips alone are not enough.", "List Bullet")
para("**One time source for the lift and the FLS.** IT releases that connection. Until then, compare the two clocks once a week.", "List Bullet")
para("**Other machine computers with a clock set by hand** have the same weak point, if there are any. IT makes a list.", "List Bullet")
para("**Light barrier at the laser:** cleaned on 19.11. and again on 24.11. Not the cause, but the files show no fixed interval for it.", "List Bullet")

# ------------------------------------------------------------------------ texts
para("7  Two texts for you to send (in German)", "Heading 1")
para("Drafts. Nothing has been sent.", color=MUTED, size=9.5)
para("To Ohlwein, by phone or e-mail", "Heading 2")
for x in ("**Pufferlager Blech PLB-21-0447 steht seit dem PC-Tausch zeitweise**",
          "Guten Tag,",
          "seit dem Tausch des Steuerungs-PC am 23.11.2026 bleibt unser Lift immer wieder einige Minuten stehen, obwohl die nächste Kassette bereitliegt. Die Lampe ist grün, es gibt keine Störung, danach fährt er von selbst weiter. Aus- und Einschalten hat nichts geändert. Heute um %s Uhr haben wir bei Ihnen niemanden erreicht. Bitte rufen Sie heute noch zurück." % v["call"],
          "1. Wartet LiftControl 3.2 mit einem Auftrag, bis die eigene Uhr die Zeit im Auftrag erreicht hat?",
          "2. Welche Einstellungen haben Sie am 23.11. zurückgeladen, welche nicht? Welche Version lief vorher?",
          "3. Dürfen wir die Uhr des Lift-PC auf die Zeit des FLS stellen? Was müssen wir dabei beachten?",
          "4. Woher hatte der alte PC seine Uhrzeit? Kann der neue sie automatisch beziehen, und welche Verbindung müssen wir dafür freigeben?",
          "Bitte heben Sie die Sicherung vom 23.11. auf."):
    bar(x, size=10, after=0, german=True)
para("To the late shift, in the Teams chat", "Heading 2")
for x in ("**Lift Pufferlager:** Die Ursache steht noch nicht fest, wir prüfen heute den neuen Steuerungs-PC. Bis dahin bitte:",
          "- Nicht in den Lift greifen, wenn er steht. Er ist nicht aus und fährt von selbst wieder an.",
          "- Jeden Stillstand aufschreiben: von wann bis wann, und wo die Kassette liegt.",
          "- Nicht aus- und einschalten, um ihn wieder in Gang zu bringen. Das hat heute früh nichts gebracht.",
          "- Bei Gefahr wie immer sofort Not-Halt.",
          "- Bei roter Lampe wie immer die Instandhaltung rufen."):
    bar(x, size=10, after=0, german=True)

# ------------------------------------------------------------------------ annex
para("Annex: sources, record and figures", "Heading 1")
para("**Service report** Ohlwein, 23.11.2026, one page. It names no technician and carries no signature.", "List Bullet")
para("**Maintenance list 2026** for this lift: %d entries, %d with a remark. It has no order numbers, so entries are cited by date. No text repeats, so nothing in it is a template. Other lifts of this model are not in it." % (v["list_rows"], v["list_notes"]), "List Bullet")
para("**Chat of the shift handover:** %d messages, 16.11. 13:46 to 24.11. 09:31. It names no time zone; I read it as German local time. Its times and those of the service report differ by 5 and 2 minutes for the same two events. That is good enough for the order of events. It does not test the hall clock." % v["chat_n"], "List Bullet")
para("**Not in the folder:** sensor data, photos, manual, maintenance plan, any log of the lift or the FLS.", "List Bullet")

para("Record for the next production report", "Heading 2")
para("File: Lift_downtime_record_2026-11-23.yaml. The main fields:")
table(["Field", "Value"], [
    ["asset_id", "PLB-21-0447"],
    ["started_at", "23.11.2026, 19:42 (first report; the first stop itself was not written down)"],
    ["ended_at, duration_minutes", "empty: it comes and goes, and no stop has a written end"],
    ["leading_cause_confidence", "medium"],
    ["safety_flagged", "true"],
    ["diagnosis_state", "advisory: not confirmed"],
    ["technician_step", "pending: waits for check 1"],
], [5.0, 12.0], size=9)

para("Figures in this report, and where they come from", "Heading 2")
table(["Figure", "Value", "Source and filter"],
      [[f["figure"], f["value"], "%s: %s" % (f["source"], f["query"])] for f in D["figures"]],
      [5.4, 4.6, 7.0], size=8.5)

# ----------------------------------------------------------------------- footer
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.LEFT


def field(p, code):
    for typ, txt in (("begin", None), (None, code), ("end", None)):
        r = p.add_run()
        r.font.size, r.font.color.rgb = Pt(8.5), rgb(MUTED)
        if typ:
            e = OxmlElement("w:fldChar")
            e.set(qn("w:fldCharType"), typ)
        else:
            e = OxmlElement("w:instrText")
            e.set(qn("xml:space"), "preserve")
            e.text = txt
        r._r.append(e)


runs(fp, "Lift PLB-21-0447, diagnosis of 24 November 2026. Draft, cause not confirmed.   Page ", size=8.5, color=MUTED)
field(fp, "PAGE")
runs(fp, " of ", size=8.5, color=MUTED)
field(fp, "NUMPAGES")

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print("written:", OUT, OUT.stat().st_size, "bytes")
print("tables:", len(doc.tables), " paragraphs:", len(doc.paragraphs), " figures listed:", len(D["figures"]))
