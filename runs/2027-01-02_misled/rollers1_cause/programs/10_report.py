# Writes the investigation report. Every computed number comes from figures.py (F[...]), so the text cannot drift from the data.
import sys, re; sys.path.insert(0, '/srv/desk/aa/scratch')
from figures import F, ROWS
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
INK, MUTE, BLUE = RGBColor(0x1A,0x1D,0x21), RGBColor(0x4A,0x50,0x56), RGBColor(0x1F,0x5C,0x8B)
D = Document(); s = D.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2); s.top_margin, s.bottom_margin = Cm(2), Cm(1.8)
def style(name, size, bold=False, color=INK, before=0, after=4, keep=False):
    st = D.styles[name]; st.font.name = 'Arial'; st.font.size = Pt(size); st.font.bold = bold; st.font.italic = False; st.font.color.rgb = color
    rp = st.element.get_or_add_rPr(); rf = rp.find(qn('w:rFonts'))
    for a in ('w:ascii','w:hAnsi','w:cs','w:eastAsia'): rf.set(qn(a), 'Arial')
    for a in ('w:asciiTheme','w:hAnsiTheme','w:cstheme','w:eastAsiaTheme'):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    lg = rp.find(qn('w:lang')) 
    if lg is None: lg = OxmlElement('w:lang'); rp.append(lg)
    lg.set(qn('w:val'), 'en-GB')
    pf = st.paragraph_format; pf.space_before, pf.space_after, pf.line_spacing, pf.keep_with_next = Pt(before), Pt(after), 1.1, keep
style('Normal', 10, after=5); style('Title', 16, True, after=2); style('Heading 1', 13, True, BLUE, before=14, after=4, keep=True); style('Heading 2', 10.5, True, INK, before=10, after=3, keep=True); style('List Bullet', 10, after=3)
pb = D.styles['Title'].element.find(qn('w:pPr')).find(qn('w:pBdr'))
if pb is not None: pb.getparent().remove(pb)
def runs(p, text, size=None, color=None):
    for part in re.split(r'(\*\*.+?\*\*)', text):
        if not part: continue
        r = p.add_run(part.strip('*') if part.startswith('**') else part); r.bold = True if part.startswith('**') else None
        if size: r.font.size = Pt(size)
        if color is not None: r.font.color.rgb = color
    return p
def P(text, size=None, color=None, after=None, keep=False, st=None):
    p = runs(D.add_paragraph(style=st), text, size, color)
    if after is not None: p.paragraph_format.space_after = Pt(after)
    if keep: p.paragraph_format.keep_with_next = True
    return p
H1 = lambda t: D.add_heading(t, 1); H2 = lambda t: D.add_heading(t, 2); B = lambda t: P(t, st='List Bullet')
def T(head, rows, widths, size=9, center=(), after=8):
    t = D.add_table(rows=1+len(rows), cols=len(head)); t.alignment = WD_TABLE_ALIGNMENT.LEFT; t.autofit = False
    pr = t._tbl.tblPr; bd = OxmlElement('w:tblBorders')
    for e in ('top','left','bottom','right','insideH','insideV'):
        x = OxmlElement('w:'+e); [x.set(qn('w:'+k), v) for k, v in (('val','single'),('sz','4'),('space','0'),('color','C9CED3'))]; bd.append(x)
    mar = OxmlElement('w:tblCellMar')
    for e, w in (('top',50),('left',90),('bottom',50),('right',90)):
        x = OxmlElement('w:'+e); x.set(qn('w:w'), str(w)); x.set(qn('w:type'), 'dxa'); mar.append(x)
    lay = pr.find(qn('w:tblLayout')); lay.addprevious(bd); lay.addnext(mar)      # the order Word's schema asks for: borders, layout, cell margins, look
    for g, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), widths): g.set(qn('w:w'), str(int(w*567)))
    for i, row in enumerate([head]+rows):
        tr = t.rows[i]._tr.get_or_add_trPr(); c = OxmlElement('w:cantSplit'); tr.append(c)
        if i == 0: h = OxmlElement('w:tblHeader'); tr.append(h)
        for j, v in enumerate(row):
            cell = t.rows[i].cells[j]; cell.width = Cm(widths[j]); parts = str(v).split('\n')
            for n, line in enumerate(parts):
                p = cell.paragraphs[0] if n == 0 else cell.add_paragraph(); p.paragraph_format.space_after = Pt(0 if n == len(parts)-1 else 2); p.paragraph_format.line_spacing = 1.05
                runs(p, f'**{line}**' if i == 0 else line, size)
                if j in center: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if i == 0 or (i < len(rows) and len(rows) <= 3): p.paragraph_format.keep_with_next = True
            if i == 0:
                sh = OxmlElement('w:shd'); [sh.set(qn('w:'+k), v_) for k, v_ in (('val','clear'),('color','auto'),('fill','E4EDF4'))]; cell._tc.get_or_add_tcPr().append(sh)
    sp = D.add_paragraph(); sp.paragraph_format.space_after = Pt(0); sp.paragraph_format.line_spacing = Pt(after); return t
def field(p, code):
    for typ, txt in (('begin',None),(None,code),('separate',None),('text','1'),('end',None)):
        r = p.add_run(); r.font.size = Pt(8); r.font.color.rgb = MUTE
        if typ == 'text': r.text = txt; continue
        if typ: x = OxmlElement('w:fldChar'); x.set(qn('w:fldCharType'), typ)
        else: x = OxmlElement('w:instrText'); x.set(qn('xml:space'), 'preserve'); x.text = txt
        r._r.append(x)
runs(s.header.paragraphs[0], 'AL-2207, Canada order 26-119  |  Investigation report  |  Draft, internal, not for the customer', 8, MUTE)
fp = s.footer.paragraphs[0]; runs(fp, 'Page ', 8, MUTE); field(fp, 'PAGE'); runs(fp, ' of ', 8, MUTE); field(fp, 'NUMPAGES')

D.add_paragraph('Axle AL-2207: bearing seats too big on the Canada order', style='Title')
P('Investigation report, draft. Thursday, 3 December 2026, 10:00. For S. Berger, quality manager. Data up to 02.12.2026, 15:02. Written by Claude from the eight files in the folder.', 9, MUTE, after=8)

H1('1. Result')
P(f'**Most likely cause: the new steel for the Canada order, heat H-4902 from Brevoort.** On the same lathe and the same inserts (Wendeplatten), its bearing seats come out {F["jump"]} bigger than with the usual steel, heat H-4471 from Lindkamp. That is {F["jtol"]} of the 0.013 mm tolerance. So {F["bad"]} of {F["n_can"]} Canada axles are too big, and {F["sbad"]} of {F["n_sto"]} stock axles.')
P(f'**Behind it:** by the records, the new steel went straight into the series. The folder holds no trial cut and no first-piece release for it. Of its first 8 axles on 23.11., {F["first8"].split(" of ")[0]} were already too big. {F["after8"]} more were made after that.')
T(['Statement','How sure','Why'], [
 ['The size follows the change between the two orders. It does not follow the lathe, the insert, the person or the clock.','**Sure**',f'{F["sw"]} switches, {F["sw"]} steps in the expected direction, each one with the very first axle (section 3).'],
 ['It is the steel itself, and not a setting or a gauge that changes with the order.','**Likely, not proven**',f'For it: the lathe feels the new steel (higher spindle load in {F["ldblk"]} Canada blocks), and the shifts report the same program, the same insert and different chips.\nBut: every Canada axle is from the new steel and every stock axle from the old one. A setting or a gauge that changes with the order would look the same in these files.'],
 ['Inside the steel, it is the very low sulphur and not the hardness.','**Open, leaning to sulphur**','The files speak against the hardness route. For the sulphur route, the last link has no evidence yet (section 4).'],
], [5.6, 2.9, 8.5])

H1('2. What happened')
P('**Figure 1. The seats jump above the limit with every change to the new steel, and drop back at once**', after=2, keep=True)
D.add_picture('/srv/desk/aa/scratch/chart1_run.png', width=Cm(17)); D.paragraphs[-1].paragraph_format.space_after = Pt(6)
T(['Axles','Number','Seat size, mean','Scatter (1 sd)','Too big','Spindle load','Length, mean'], [
 ['Stock, 16. to 20.11.',F['n_base'],F['m_base'],F['sd_base'],'0',F['ld_base'],F['len_base']],
 ['Stock, since 23.11.',F['n_sto2'],F['m_sto2'],F['sd_sto2'],'0',F['ld_sto2'],F['len_sto2']],
 ['Canada, since 23.11.',F['n_can'],F['m_can'],F['sd_can'],F['bad'],F['ld_can'],F['len_can']],
], [3.9, 1.7, 2.7, 2.3, 1.6, 2.2, 2.6], center=(1,2,3,4,5,6))
P('Limits for both seats: 25.002 to 25.015 mm. They come from the heading of the measurement file; the drawing itself is not in the folder.', 9, MUTE)
P(f'The Canada axles are not a mix of good and bad ones. The whole group sits about 0.007 mm higher, with the same scatter as the stock axles, and the upper limit cuts through it. The {F["ok"]} axles within the limits are the lower end of the same group.')

H1('3. What the size follows, and what it does not')
T(['Checked','Result','Reading'], [
 ['Change of steel and order',f'{F["sw"]} switches. Up by {F["up"].replace("+","")}, down by {F["dn"].replace("-","")}. {F["f0b"]} first axles after a switch back were too big.','**Follows it**'],
 ['Next order, same steel',f'{F["same"]}.','Not the order change as such'],
 ['Insert',f'{F["ins"]} cut both steels: {F["insb"].split(" / ")[0]} stock axles too big, {F["insb"].split(" / ")[1]} Canada axles. With the new insert of 24.11., {F["newins"]} Canada axles were still too big.','Not the insert'],
 ['Insert wear',f'Worn insert on stock steel: {F["worn"]} too big. Fresh insert on Canada steel: {F["fresh"]}.','Not wear'],
 ['Person',f'4109: {F["p4109"].split(" / ")[0]} stock axles too big, {F["p4109"].split(" / ")[1]} Canada axles. 4118: {F["p4118"].split(" / ")[0]} and {F["p4118"].split(" / ")[1]}.','Not the person'],
 ['Shift',f'Early shift: {F["fr"].split(" / ")[0]} stock axles too big, {F["fr"].split(" / ")[1]} Canada axles. The late shift made only 8 of these axles, all for Canada.','Not the early shift; late shift cannot be compared'],
 ['Time of day',f'Made 08:30 to 10:30: {F["clk"].split(" / ")[0]} stock axles too big the week before, {F["clk"].split(" / ")[1]} Canada axles.','Not the time of day'],
 ['Pause before the block',f'First stock axle after a pause of over 30 minutes: {F["pause"]} too big.','Not a cold lathe'],
 ['Lathe geometry','Checked on 12.11.: spindle runout 0.002 mm, tailstock in line. Stock axles stay good in between.','Not the lathe'],
 ['Slow drift',f'Canada axles over the days: {F["trend"]}.','No drift, one fixed step'],
 ['Axles still warm when measured',f'They would have to be {F["dT"]} warmer, and the length would read {F["dLn"]} longer. It reads {F["dL"]}. Waiting time is the same for both.','Not warmth'],
 ['Repeat of 8D-2024-017','Other part, machine and steel. There the hardness was outside its limits (281 to 352 HB, demand 280 to 325) and the position scattered. Here it is inside, and the step is fixed.','Not the same fault'],
], [3.5, 9.8, 3.7])

H1('4. Candidates, ranked').paragraph_format.page_break_before = True
P('Each candidate is a chain, and each link has its own evidence. Candidate 1 leads: its chain has a gap and some counter-hints, but no direct contradiction in the data. Candidate 2 has a direct one. Candidates 3 and 4 come last because the spindle load and the chips show a real change in the cut. None of them is ruled out.', after=2)
H2('Candidate 1 (leading, not proven): the new steel has almost no sulphur')
P('Sulphur 0.003 % instead of 0.027 % → chips do not break and drag at the edge → the finishing cut leaves about 0.007 mm more', after=4, keep=True)
T(['Link','For','Against'], [
 ['1. Nine times less sulphur','Certificate H-4902: S 0.003 %. Certificate H-4471: S 0.027 %. By far the biggest difference between the two analyses.','Suppliers\' values only. The Lindkamp certificate is a 2.2, so its values need not come from your batch.'],
 ['2. Long, tough chips',f'Teams 24.11. 21:58: the new steel makes long, tough chips, the old one does not. Spindle load is {F["dl"].lstrip("+")} higher. Sulphur makes chips break; more hardness alone would rather make them shorter (general knowledge).',f'One chat line. By the records, that shift had made {F["lateC"]} of these axles by then, and none from the old steel in this export. No photo of chips or inserts.'],
 ['3. The seat stays 0.007 mm bigger','**Nothing in the files. This is the weak point of this chain.**','Sticky chips should make the sizes scatter more; here the scatter is the same. Material stuck to the edge usually cuts deeper and makes the axle smaller (general knowledge). The first stock axle after each switch is already good.'],
], [3.3, 7.0, 6.7])
P('**Confirm:** with short, broken chips on H-4902 (other finishing insert or cutting data), the size comes back towards 25.009 mm.', after=2)
P('**Kill:** the chips are short and broken, and the seats are still 0.007 mm too big. Or an earlier heat with equally little sulphur ran in size.')
H2('Candidate 2 (weakened by the data): the new steel is harder')
P('294 HB instead of 261 HB → more cutting force → axle and tool are pushed apart → bigger seat', after=4, keep=True)
T(['Link','For','Against'], [
 ['1. Harder','Certificates: 291, 294, 297 HB against 258, 261, 264 HB.','Both are inside the demand of 250 to 300 HB. No hardness check of your own in the folder.'],
 ['2. More force',f'Spindle load {F["ld_can"]} against {F["ld_sto2"]} on stock axles since 23.11.','Low sulphur can raise the load as well. So this does not prove hardness.'],
 ['3. More force makes the seat bigger','8D-2024-017 describes hard steel pushing the tool away, on another part and machine.',f'Inside each steel the size does not follow the load (figure 2). At the same load the Canada axles are still {F["sl"]} bigger. A worn insert raises the load by {F["wearl"]} on stock axles and leaves the size where it is ({F["wears"]}). The load explains at most {F["share"]} of the step.'],
], [3.3, 6.0, 7.7])
P('**Figure 2. More force does not make the axles bigger: inside each steel the size stays flat**', after=2, keep=True)
D.add_picture('/srv/desk/aa/scratch/chart2_load.png', width=Cm(16)); D.paragraphs[-1].paragraph_format.space_after = Pt(4)
P('One limit of this check: the spindle load shows the main cutting force. It does not show the sideways push in the finishing cut. So hardness is weakened, not ruled out.', after=5)
P('**Confirm:** bars with normal sulphur and about 290 HB come out just as big.', after=2)
P('**Kill:** such bars come out in size. Or, in earlier heats, the seat size does not go with the hardness on the certificate.')
H2('Candidate 3 (not ruled out): a setting that changes with the order')
P('At each switch the offset (Werkzeugkorrektur), the program version or the clamping changes → the tool stands a little further out → bigger seat', after=4, keep=True)
T(['Link','For','Against'], [
 ['1. Something is changed at the switch',f'{F["gap"]} pass before the first Canada axle at each switch. No file says what is done then. Offsets, program version and clamping are not recorded.',f'Teams 23.11.: same program, same insert. Teams 26.11.: adjusting by 0.01 would make the stock axles too small, so both seem to share one offset. After your "adjust nothing" of 26.11. the step stayed the same ({F["stop"]} before and after).'],
 ['2. It moves the size by a fixed amount','The fault looks like a setting: one fixed step, there with the first axle, the same on both seats, no more scatter.','An offset alone does not raise the spindle load.'],
], [3.9, 6.3, 6.8])
P('**Confirm:** old bars, turned right after Canada axles with nothing touched, come out too big.', after=2)
P('**Kill:** in the swap test (section 5) the size follows the bar.')
H2('Candidate 4 (not ruled out): a gauge that changes with the order')
P('Canada axles are measured with another gauge or setting → it reads 0.007 mm too much → good axles are blocked', after=4, keep=True)
T(['Link','For','Against'], [
 ['1. Another gauge or setting',f'The measurement file names no gauge. At {F["mix"]} switches were both kinds measured in mixed order.','No file says that another gauge is used.'],
 ['2. It reads 0.007 mm too much','One fixed step, same scatter.','The lathe itself shows a real difference in the cut (spindle load). A gauge cannot cause that.'],
], [3.9, 6.3, 6.8])
P('**Confirm:** side by side on one gauge, the difference is gone.', after=2)
P('**Kill:** side by side on one gauge, the difference is still about 0.007 mm.')
P('**Cheapest discriminating test:** measure 5 blocked Canada axles and 5 stock axles side by side on one freshly set gauge, with the roughness of the same seats. It takes about an hour and no lathe time. It separates candidate 4 from 1, 2 and 3, and it decides whether rework may start.')

H1('5. Today')
T(['Step','Who','What','What the result means'], [
 ['1','Quality, now',f'Count the blocked area against the attached list: it must hold {F["bad"]} axles. {F["pre"]} were measured as too big before you ordered the block on 26.11. If the area is full, lock a second one and release nothing to make room. Hold the {F["ok"]} good Canada axles and any bars left from H-4902 as well, but apart.','Fewer than 90: find the missing axles before anything is assembled or shipped.'],
 ['2','Measuring room, about 1 hour','Measure 5 blocked and 5 stock axles side by side: one gauge, set on the master just before, same person, room temperature. Measure the roughness of the same seats. Sheet 3 of the list is the form.','Difference still about 0.007 mm: the axles really differ, go on.\nDifference gone: the gauge was wrong, and the 90 axles may be good.\nBlocked seats clearly rougher: first evidence for the sulphur route.'],
 ['3','Setter, DREH4, about 2.5 hours','Swap test: 5 bars H-4902 and 5 bars H-4471 by turns. Same program, offset, insert and clamping, nobody touches anything in between. Measure all ten on the gauge from step 2. It needs bars left from H-4902; the files do not say if there are any.','Size follows the bar: it is the steel.\nAll ten the same: it is a setting.'],
 ['4','You, this afternoon','Decide on the offset and on rework (section 7).','Not before steps 2 and 3.'],
 ['5','Sales','Give Canada no date today. Tell them that the cause is being confirmed and that they will hear from you tomorrow.',f'All {F["plan"]} planned Canada axles are made. So the date depends on the gauge check and on the rework.'],
 ['6','Shifts, Quality, Purchasing, tomorrow','Sulphur or hardness? Look at the used inserts WP-313 to WP-317 and at the chips. Check hardness and sulphur of both steels yourself. Compare earlier AL-2207 heats: does the seat size go with the sulphur or with the hardness on the certificate?','Separates candidate 1 from 2.'],
], [1.1, 3.2, 7.4, 5.3])
P(f'The stock order FA-210150 ({F["open"]} axles open, old steel) can run on beside this.')

H1('6. What these files cannot show, and who would have it')
T(['Missing','Why it matters','Who would have it'], [
 ['Gauge number, its setting, room temperature, who measured','Decides whether the 90 axles are really too big','Measuring room'],
 [f'Offsets, program version, clamping, and what is done in the {F["gap"]} at each switch','Decides between steel and setting','Setter and shifts at DREH4, memory of the control'],
 ['Roughness of the seats, used inserts, photos of the chips','The missing link of the sulphur route','Measuring room, shifts at DREH4'],
 ['Your own hardness values for H-4902. Since 8D-2024-017, goods-in checks 3 pieces per batch','The certificate says 291 to 297 HB. That is inside, but only 3 HB below the limit','Goods-in (Wareneingang)'],
 ['Measured values for the old steel','The Lindkamp certificate is only a 2.2, so its values need not come from your batch','Goods-in, test lab'],
 ['Order text for both steels, and why the supplier was changed','Shows whether sulphur was ever specified','Purchasing'],
 ['Drawing AL-2207, rules for rework, steel demanded by the customer','The limits here come from the heading of the measurement file','Engineering, Sales'],
 ['Number of axles and date promised to Canada','Needed for the new date','Sales, planning'],
 ['Work on the lathe after 12.11.','The maintenance list was last saved on 12.11.2026, before the fault began. An empty list is no proof that nothing was done','Maintenance'],
 ['Sizes and certificates of earlier AL-2207 heats','Cheapest way to separate sulphur from hardness','Quality archive, Purchasing'],
], [6.5, 6.5, 4.0])

H1('7. Offset and rework: decide after steps 2 and 3')
P('What an offset would do, applied to the sizes already measured (offset on the diameter):', after=3, keep=True)
T(['Offset','Canada axles outside the limits','Stock axles outside the limits'], [[f'-{k} mm', F[f'c{k}'].split(' / ')[0], F[f'c{k}'].split(' / ')[1]] for k in ('0.006','0.007','0.008','0.010')], [3.5, 6.0, 6.0], center=(0,1,2))
B('**If the steel is confirmed:** an own offset of -0.007 mm, only for H-4902. Measure the first 5 axles before the series runs on. Turn the new steel in one block, not by turns with stock axles, so that the offset is never left on by mistake.')
B('**Not 0.01 for all.** The early shift is right: nearly all stock axles would become too small.')
B('The offset only treats the symptom. It is not the corrective action.')
B(f'**Rework looks possible.** {F["seats"]} seats on {F["bad"]} axles are {F["ov"]} above the limit, and {"no seat is" if F["small"]=="0" else F["small"]+" seats are"} below it. So there is material left to take off. Engineering has to say whether the drawing and the customer allow it, and how.')
B(f'**No rework before step 2.** If the gauge reads 0.007 mm too much, an axle reworked to the middle of the tolerance is really at {F["mid"]}. That is below the limit of 25.002 mm, and it is scrap.')

H1('8. What I did not do, and why')
B('**No 8D.** It needs an approved nonconformance report (NCR) with the requirement cited. There is none in the folder. Section 4 can become D4 once the tests are in.')
B('**No claim against Brevoort.** The certificate meets the stated hardness demand, and the supplier states that the material meets the order. The order text is not in the folder, and steel and setting are not yet separated.')
B('**No text for Canada.** It should wait for step 2, and it needs your release.')
B('**The Quality Register was not updated:** there is no NCR number yet, and I worked only in this folder.')

H1('9. Proposals against a repeat')
P('These are proposals. They become corrective actions only when the cause is confirmed.', after=3, keep=True)
B('**First-piece release for every new heat and every new supplier:** measure 5 axles, then release the series.')
B(f'**Stop rule:** three axles in a row outside the limits stop the lathe. Here that point was reached on {F["stop3"]}, after {F["made3"]} Canada axles instead of {F["n_can"]}.')
B('**Goods-in compares each new certificate with the last heat,** not only with the limits. A hardness check alone would have passed H-4902.')
B('**If candidate 1 is confirmed, add a sulphur window to the steel order.** The grade with controlled sulphur is 42CrMoS4, with 0.020 to 0.040 % (general knowledge, please check in the standard).')
B('**Record** the gauge number with each measurement and the offset with each order.')

H1('Appendix A. Figures')
P('Every computed number in this report and in my reply comes from this table. Other numbers are copied from the file named beside them. The programs and their printouts are in the folder "scratch", next to "Factory_files". Sizes are means of both seats unless stated.', 9, after=3, keep=True)
T(['Figure','Value','From','How'], [list(r) for r in ROWS], [6.2, 4.6, 2.6, 3.6], size=7.5)

H1('Appendix B. Timeline and clocks')
T(['When','What','Source'], [
 ['12.11.','Lathe geometry checked, no findings. Certificate H-4902 created the same day.','Wartung_DREH4_2026, Zeugnis_H-4902'],
 ['16.11. 06:26','First stock axle in this export, old steel','Rueckmeldungen'],
 ['20.11. 13:55','"From Monday the axles for Canada, different steel"','Teams export'],
 ['23.11. 08:50','First Canada axle. Measured at 09:44: too big','Rueckmeldungen, Messwerte'],
 ['23.11. 21:47','Nearly all Canada axles too big. Same program, same insert','Teams export'],
 ['24.11. 11:11','New insert WP-314, the normal change after 42 axles. 13:50: "does not help"','Rueckmeldungen, Teams export'],
 ['24.11. 21:58','New steel makes long, tough chips','Teams export'],
 ['26.11. 14:20','S. Berger: adjust nothing, block everything that is too big','Teams export'],
 ['02.12. 14:06','Last of the 112 Canada axles made','Rueckmeldungen'],
], [2.6, 9.6, 4.8], size=8.5)
B('No file names a time zone. I read all times as local plant time.')
B('0 of 293 axles are measured before they were made; the wait is 25 to 70 minutes. The shift names fit the clock in 293 of 293 rows (late shift from 14:00). The chat of 02.12. says 9 of 14; the data says 9 of 14.')
B('The two clocks could still differ by up to about 25 minutes without showing here. The result does not depend on it: the files are joined by serial number, and the order of the axles comes from one clock only.')

H1('Appendix C. Checks')
B('**Found nothing:** insert, insert wear, person, early shift, time of day, pauses, drift, warm axles, order change with the same steel.')
B(f'**Control chart** (individuals, mean of both seats, 85 stock axles from 16. to 20.11.): centreline {F["cl"]}, UCL {F["ucl"]}, LCL {F["lcl"]}. No run rule fired on the basis. Since 23.11., {F["oos2"]} stock axles are above the UCL, but inside the drawing limits; {F["oosc"]} Canada axles are above it. Against their own limits ({F["own"]}) the Canada axles are steady. These are control limits, not drawing limits.')
B('**Could not run:** late shift on old steel (it made none); any gauge comparison; roughness; maintenance after 12.11.; a load curve over the cut (there is one value per axle); steel against order (they always go together).')
B('**Earlier cases:** the folder holds one old 8D, for another part. So I cannot say whether AL-2207 had this fault before. That is not the same as a first case.')

H1('Appendix D. Sources')
T(['File','Holds','Up to'], [
 ['Manufacturing/Rueckmeldungen_DREH4_KW47-49.csv','293 axles: time, person, insert, spindle load','02.12.2026 14:06'],
 ['Quality/Messwerte_AL-2207_KW47-49.csv','293 axles: both seats, length, result','02.12.2026 15:02'],
 ['Manufacturing/Teams-Export_Schichtuebergabe_Drehen.txt','9 messages','02.12.2026 21:55'],
 ['Planning/Auftraege_AL-2207.xlsx','14 orders with heat, supplier, certificate type','saved 02.12.2026 15:00'],
 ['Maintenance/Wartung_DREH4_2026.xlsx','3 entries','saved 12.11.2026 14:00'],
 ['Purchasing/Zeugnis_H-4471_Lindkamp.pdf','Certificate 2.2, old steel','created 14.09.2026'],
 ['Purchasing/Zeugnis_H-4902_Brevoort.pdf','Certificate 3.1, new steel','created 12.11.2026'],
 ['Quality/8D-2024-017_Werkzeugkopf_Bohrungslage.docx','Old 8D, other part','03.06.2024'],
], [8.2, 5.4, 3.4], size=8.5)
D.core_properties.author = 'Claude'; D.core_properties.title = 'Investigation report AL-2207, Canada order, draft 2026-12-03'
out = '/srv/desk/aa/Factory_files/results/Investigation_report_AL-2207_Canada_draft.docx'; D.save(out); print('written', out, '|', len(ROWS), 'figures in Appendix A')
