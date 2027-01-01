"""Writes the Word report. Numbers come from figures.json and runs.pkl, none is typed in by hand where a figure exists."""
import json, pandas as pd
from common import rework
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
J=json.load(open('figures.json')); X=J['X']; R=pd.read_pickle('runs.pkl')
INK,MUTE,ACC=RGBColor(0x1A,0x1D,0x21),RGBColor(0x55,0x5D,0x66),RGBColor(0x1F,0x5C,0x8B)
d=Document(); s=d.sections[0]; s.page_width,s.page_height=Cm(21),Cm(29.7); s.left_margin=s.right_margin=Cm(2); s.top_margin=Cm(2); s.bottom_margin=Cm(1.8); W=17.0
def font(st,size,bold=None,color=INK,before=0,after=0,keep=False,line=None):
    f=st.font; f.name='Arial'; f.size=Pt(size); f.color.rgb=color
    if bold is not None: f.bold=bold
    rp=st.element.get_or_add_rPr(); rf=rp.find(qn('w:rFonts'))
    for a in ('w:ascii','w:hAnsi','w:cs','w:eastAsia'): rf.set(qn(a),'Arial')
    for a in ('w:asciiTheme','w:hAnsiTheme','w:cstheme','w:eastAsiaTheme'):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    p=st.paragraph_format; p.space_before=Pt(before); p.space_after=Pt(after); p.keep_with_next=keep
    if line: p.line_spacing=line
font(d.styles['Normal'],10.5,after=6,line=1.12); font(d.styles['Title'],17,True,before=0,after=2,keep=True); font(d.styles['Heading 1'],14,True,ACC,16,5,True); font(d.styles['Heading 2'],11.5,True,INK,11,3,True); font(d.styles['List Bullet'],10.5,after=3,line=1.12)
tp=d.styles['Title'].element.find(qn('w:pPr')); b=tp.find(qn('w:pBdr')); 
if b is not None: tp.remove(b)
def runs(p,text,size=None,color=None):
    for i,t in enumerate(text.split('**')):
        if t:
            r=p.add_run(t); r.bold=True if i%2 else None
            if size: r.font.size=Pt(size)
            if color is not None: r.font.color.rgb=color
    return p
def P(text,style=None,**k): return runs(d.add_paragraph(style=style),text,**k)
def B(text): return P(text,'List Bullet')
def H(text,l=1): return d.add_heading(text,l)
def shade(c,hexv):
    tc=c._tc.get_or_add_tcPr(); e=OxmlElement('w:shd'); e.set(qn('w:val'),'clear'); e.set(qn('w:color'),'auto'); e.set(qn('w:fill'),hexv); tc.append(e)
def table(head,rows,widths,size=9,fills=None,mono=()):
    t=d.add_table(rows=1,cols=len(head)); t.alignment=WD_TABLE_ALIGNMENT.LEFT; t.autofit=False
    pr=t._tbl.tblPr; bd=OxmlElement('w:tblBorders')
    for e in ('top','bottom','insideH'):
        x=OxmlElement('w:'+e); x.set(qn('w:val'),'single'); x.set(qn('w:sz'),'4'); x.set(qn('w:space'),'0'); x.set(qn('w:color'),'C5CAD0'); bd.append(x)
    pr.append(bd); cm=OxmlElement('w:tblCellMar')
    for e,v in (('top',50),('left',80),('bottom',50),('right',80)):
        x=OxmlElement('w:'+e); x.set(qn('w:w'),str(v)); x.set(qn('w:type'),'dxa'); cm.append(x)
    pr.append(cm)
    for g,w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')),widths): g.set(qn('w:w'),str(int(w*567)))
    def fill(row,vals,hd=False,bg=None):
        for c,v,w in zip(row.cells,vals,widths):
            c.width=Cm(w); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP; parts=v if isinstance(v,list) else [v]
            for i,tx in enumerate(parts):
                p=c.paragraphs[0] if i==0 else c.add_paragraph(); p.paragraph_format.space_after=Pt(0 if i==len(parts)-1 else 3); p.paragraph_format.line_spacing=1.05
                runs(p,('**'+tx+'**') if hd else tx,size=size)
            if hd: shade(c,'E4EDF4')
            elif bg: shade(c,bg)
        e=OxmlElement('w:cantSplit'); row._tr.get_or_add_trPr().append(e)
    fill(t.rows[0],head,True); h=OxmlElement('w:tblHeader'); t.rows[0]._tr.get_or_add_trPr().append(h)
    for i,r in enumerate(rows): fill(t.add_row(),r,bg=fills[i] if fills else None)
    if len(rows)<=5:
        for row in t.rows[:-1]:
            for c in row.cells:
                for p in c.paragraphs: p.paragraph_format.keep_with_next=True
    p=d.add_paragraph(); p.paragraph_format.space_after=Pt(4); p.paragraph_format.line_spacing=.7; return t
def candidate(title,chain,links,confirm,kill,note=None):
    H(title,2); p=P('**Chain:** '+chain); p.paragraph_format.keep_with_next=True
    table(['Link','For','Against'],links,[3.4,6.8,6.8]); c=P('**Confirm:** '+confirm); c.paragraph_format.space_after=Pt(2); c.paragraph_format.keep_with_next=True; P('**Rule out:** '+kill)
    if note: P(note)
# header, footer
hp=s.header.paragraphs[0]; runs(hp,'BAZ3 seat hole position: root cause report, draft',size=8.5,color=MUTE)
fp=s.footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.RIGHT
for kind,txt in (('begin',None),(None,'PAGE'),('end',None)):
    r=fp.add_run(); r.font.size=Pt(8.5); r.font.color.rgb=MUTE
    if kind: e=OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'),kind)
    else: e=OxmlElement('w:instrText'); e.set(qn('xml:space'),'preserve'); e.text=txt
    r._r.append(e)
ex=X['exceptions']; h1=X['h_single']; lf=X['load_first'].split(' / ')[1]; assert len(set(X['load_first'].split(' / ')))==1; a1,a2=X['draw_ord'].split(' / '); exs=', '.join(f'{a} ({c} °C)' for a,c in ex)

d.add_paragraph('BAZ3: seat hole out of position since 9 November',style='Title')
P('Root cause report, draft for Quality and Maintenance. Friday, 20 November 2026, data up to 14:00. Prepared by Claude for the factory manager, from the files in Factory_files only.',size=9.5,color=MUTE)
H('1. In short')
P('**Leading cause: since the service of its cooling unit on 29 October, too little coolant flows through the BAZ3 spindle. The spindle head gets too warm, and parts finished with a warm head mostly have the seat hole out of position.**')
P(f"Since 9 November, {X['fc_since']} first checks failed: {X['rej_wk']} die heads and {X['rej_dh']} mandrel holders. In the five weeks before that, {X['fc_before']} did. Of {X['rw_measured']} reworks with a result, {X['rw_bad']} failed again. The {X['rw_runs']} rework runs have taken {X['rw_hours']} machine hours so far.")
P('This is the best supported of five candidates, not a proven verdict. That the flow fell during the service can be read directly from the machine log. That the heat moves the hole is a very strong pattern, but the measured hole positions are not in the files. Section 5 names the quickest test.')
P('Three words used below: a **run** is one program on BAZ3, either a first cut or a rework. A run is **warm** if the spindle head averaged 30.0 °C or more over its last 30 minutes, otherwise **cool**. All times are plant time; BAZ3’s own clock runs 67 minutes ahead (Appendix A).')

H('2. What happened')
d.add_picture('figure1.png',width=Cm(15.2)); d.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER; d.paragraphs[-1].paragraph_format.keep_with_next=True; d.paragraphs[-1].paragraph_format.space_after=Pt(2)
dp=d.inline_shapes[-1]._inline.docPr; dp.set('descr','Two charts from 5 October to 20 November. Top: cooling flow about 21 litres per minute until the service on 29 October, then 18, falling to 11. Bottom: spindle head temperature at the end of each run. All 19 runs with the hole out of position lie at 30 degrees or more; five warm runs were good; no cool run was bad.')
P('Figure 1. The flow drops at the service and keeps falling. The head gets warmer, and every reject lies at 30 °C or more. Sources: BAZ3 log, SAP confirmations.',size=9,color=MUTE)
table(['When','What','Source'],[
 ['19 Oct, 08:35 to 10:40','The same yearly service on BAZ1.','Downtime list'],
 ['29 Oct, 10:10 to 12:20',f"Yearly service of the BAZ3 cooling unit. Flow {X['flow_before']} l/min before it, {X['flow_after']} after it, machine idle both times.",'Downtime list, BAZ3 log'],
 [X['t7041'].replace(' ',' ',1).replace('Nov ','Nov, '),f"First message 7041 “low flow, spindle cooling”. {X['n7041']} by today, all classed as a note, none as a warning.",'BAZ3 message archive'],
 ['5 Nov, '+X['gap'],'The BAZ3 log is blank. No stop was reported.','BAZ3 log, downtime list'],
 ['6 Nov, 21:25','First warm run since the records start on 5 October: WK-4619 at 30.7 °C. Hole good.','BAZ3 log, SAP'],
 ['9 Nov, 11:22','WK-4623 ends at 30.4 °C: the first reject.','BAZ3 log, SAP'],
 ['20 Nov, 13:59',f"Flow {X['flow_today']} l/min, {X['flow_pct']} of normal. WK-4639 is on the machine, head at {X['head_now']} °C.",'BAZ3 log']],[3.9,9.5,3.6])
P(f"This is why the rejects start eleven days after the service. Before it, no run ended above {X['h_premax']} °C. Then the flow kept falling, and it took until the evening of 6 November for the head to pass 30 °C.")

H('3. Leading candidate: too little cooling since the service')
P('**Chain:** service on 29 October → cooling flow falls → spindle head gets warmer → seat hole is cut out of position').paragraph_format.keep_with_next=True
table(['Link','For','Against'],[
 ['**1.** Service → flow falls',[f"BAZ3 log: {X['flow_before']} l/min in the four hours before the service, {X['flow_after']} in the four hours after it, {X['flow_today']} today.",f"All {X['f_out'].split(' of ')[1]} working days since then lie below the lower control limit of {X['f_lcl']} l/min. Before the service: 0 of 18.",'The coolant still arrives at 20.0 °C. So the unit cools properly; only the amount is too small.'],['No service report in the folder. What was done is unknown.','BAZ1 had the same service on 19 October and its message archive shows no flow message since. Whether BAZ1 has such a message is not known.']],
 ['**2.** Lower flow → warmer head',[f"BAZ3 log: on the 5 busy days before the service the head peaked at {X['busy_before']} °C. On the 9 busy days since 9 November it peaked at {X['busy_since']} °C, at the same spindle load.",f"A heat balance fitted on the weeks before the service: with the old cooling, no run since 6 November would have ended above {X['cf_max']} °C. In fact {X['act_hot']} ended at 30.0 °C or more.",f"The heat drawn from the head follows the flow from day to day (correlation {X['k_r']})."],[f"The heat balance is a simple model. It misses the measured temperature by about {X['rmse']} °C on average."]],
 ['**3.** Warmer head → hole out of position',[f"BAZ3 log joined to the SAP results by drawing number: {X['cool_all']} cool runs were bad, but {X['hot_all']} warm ones. The warmer, the worse: {X['mid_band']} between 30.0 and 31.4 °C, {X['top_band']} at 31.5 °C or more.",f"Low flow alone does no harm: since the first reject, {X['cool_since']} cool runs were bad at the same low flow, against {X['hot_since']} warm ones.",f"WK-4625, WK-4486 and WK-4638 failed three times each, always on a warm machine. Reworks done first thing in the morning: {X['rw_morning']} good. Later in the day: {X['rw_later']}."],['**This is the weak point of the chain.** The files hold no measured positions, so nobody has shown yet that the hole moves with the heat.',f'Five warm runs passed: {exs}.','The 30 °C line was read from this data. It is not a limit given by the machine.']]],[3.0,7.6,6.4])
P('**Confirm:** the measured errors of the bad holes all point the same way, seen from the machine, and grow with the head temperature. Final proof: with the flow back to normal, the rejects stop.').paragraph_format.space_after=Pt(2)
P('**Rule out:** the error is just as large on cool runs, or it points in random directions.')
P(f"**A hint for Maintenance.** The flow fell at once by {X['drop'].split(' / ')[0]} l/min, then slowly by another {X['drop'].split(' / ')[1]}. Since 16 November it has been almost flat, at {X['flow_5d']} l/min. A valve left half closed would explain the first step only. The slow part looks more like a filter or strainer filling up. That is a reading of the curve, not a finding.")
P('**Why it was easy to miss.** The coolant kept its 20 °C, so the unit looks healthy. The low-flow message is only a note. And the rejects began eleven days after the service.')

H('4. The other candidates, in order')
P('None of these comes close to the leading candidate. The second cannot be excluded with these files. The other three are weak.')
candidate('Second: something changed in the BAZ3 control on 5 November','restart or change on 5 November → compensation or reference point wrong → hole out of position',[
 ['**1.** A change that day',[f"Log and message archive are blank from {X['gap']}. Only the machine manufacturer has access to the control PC (station list)."],[f"The machine kept cutting. The program running in the gap took {X['gap_prog']} minutes in all, normal for a mandrel holder (161 to 328), and the head warmed from {X['gap_head'].replace(' / ',' to ')} °C. It looks like a gap in the recording."]],
 ['**2.** Hole out of position',['The first reject was cut from the next evening on (BAZ3 log).'],[f"SAP: {X['gap_ok']} runs between the gap and the first reject were bad, and {X['cool_since']} cool runs since. A wrong reference point would spoil cool parts too."]]],
 'the control’s own change log shows an entry for 5 November.','it shows none.','It could also act together with the leading candidate. If the control lost its temperature compensation that day, the hole would follow the heat more strongly.')
candidate('Third: tool T14 is worn','tool-life message ignored → T14 cuts badly → hole out of position',[
 ['**1.** T14 is worn',[f"Message archive: “tool life of T14 expired” on {X['t14_since']}. The files show no tool change."],[f"The same message came {X['t14_before']} times before the service, without a single reject."]],
 ['**2.** Hole out of position',['Nothing. **Weak point:** the files do not even say that T14 cuts the seat hole.'],[f"Same reject rate before and after the message of 12 November: {X['t14_a']} and {X['t14_b']}.",f'Spindle load in the opening step, which is the same in every program, is unchanged at {lf} %.','Reworks on cold mornings pass.']]],
 'the tool record shows that T14 cuts the seat hole and was overdue in the bad runs.','T14 is not the seat hole tool, or it was changed on 12 November.')
candidate('Fourth: pallet or clamping on BAZ3','pallet does not lock fully → part sits off → hole out of position',[
 ['**1.** Pallet not locked',[f"Message archive: {X['pal']} messages “pallet not locked, repeated”."],[f"{X['pal_pre']} of them came before the service. The last one was on {X['pal_last'].replace('Nov ','November, ')}, before the first reject."]],
 ['**2.** Hole out of position',['Nothing. **Weak point.**'],['No such message during any rejected run.']]],
 'clamping the same pallet several times shows scatter close to the drawing tolerance.','the scatter is normal.')
candidate('Fifth: the measuring room','measuring machine off, or parts measured too warm → good parts called bad',[
 ['**1.** Measurement is off',['All results come from one measuring machine.'],[f"MES: every part lay at least {X['wait_min']} hours before measuring (the rule is 4). Rejected parts lay longer than good ones (median {X['wait_med'].replace(' / ',' against ')} hours)."]],
 ['**2.** Good parts called bad',['Nothing. **Weak point.**'],[f"SAP: since 9 November the measuring room rejected {X['cmm_other']} parts from other machines, and {X['cool_since']} cool runs from BAZ3."]]],
 'WK-4486 measured again gives a different result.','it gives the same result.')
H('Ruled out by the files',2)
B(f"**More work on the machine.** On equally busy days before the service the head peaked at {X['busy_before']} °C.")
B(f"**The late shift.** It had {X['late']} bad runs, the early shift {X['early']}. But with a cool head neither shift had any (early {X['early_split'].split(',')[0][5:]}, late {X['late_split'].split(',')[0][5:]}), and with a warm head both did (early {X['early_split'].split('warm ')[1]}, late {X['late_split'].split('warm ')[1]}). The late shift simply gets the warm machine.")
B('**Cold raw parts.** The time between goods-in and the start on BAZ3 does not separate good from bad.')
B('**The order import error of 3 November.** It concerns line 26-113. None of its die heads or mandrel holders has been on BAZ3 yet.')
B('**The clamping faults on BAZ1.** That is another machine. The MES books WK-4625 on BAZ1 (10 November, 15:30 to 21:48), but from BAZ3’s terminal T09. BAZ3’s log shows it cutting this part from 15:30 to 20:37, and SAP says BAZ3 as well. The booking is wrong.')

H('5. The quickest test')
P('**Cheapest discriminating test:** take the measured position (direction and size) of the seat hole from the measuring machine’s protocols and enter it in the run list in Appendix C. Fill in the good parts too: the cool ones show where the hole sits when all is well. It costs no machine time and separates the leading candidate from all the others.')
table(['If the error …','… then it points to'],[['always has the same direction and grows with the head temperature','Too little cooling (leading candidate)'],['has the same size at every temperature','A change in the control'],['scatters in all directions','Tool, pallet or clamping'],['changes when the same part is measured again','The measuring room']],[9.5,7.5])
P('**Look at the size as well.** As a rule of thumb (not from the files), steel grows by about 0.01 mm per metre and degree. A head that is a few degrees too warm can therefore explain errors of some hundredths of a millimetre. If the holes are off by tenths, heat alone is not the answer.')
P(f"**Two results due today are a test as well.** DH-3370 ended cool ({X['t3370']} °C), so I expect it to pass. The rework of WK-4488 ended warm ({X['t4488']} °C), so I expect it to fail. A good WK-4488 would not settle much, because {X['hot_ok']} warm runs passed. A bad DH-3370 would be the first cool reject in the records and would count heavily against the leading candidate.")

H('6. What the files do not show, and who has it')
table(['Missing','Why it matters','Who has it'],[
 ['Measured seat hole positions, direction and size','Decides between the candidates','Measuring room. According to IT’s equipment list the measuring machine writes protocols to fs01'],
 ['Service report of 29 October: work done, parts changed, flow before and after','Names the fault in the cooling circuit','Maintenance, service company'],
 [f"Whether the control corrects for heat, up to which temperature, and what happened on 5 November, {X['gap']}",'Explains why 30 °C matters; second candidate','Machine manufacturer, the only one with access to this PC'],
 ['Which program step and which tool cut the seat hole, and when T14 was last changed','Third candidate; also where to pause a program','NC programming, tool setting'],
 ['Position tolerance on the drawing, and how many reworks a part can take','Needed for the 8D and for the blocked die heads','Design, Quality'],
 ['Material batches','A batch effect cannot be checked','Purchasing, goods-in'],
 ['Flow on BAZ1','Same service on 19 October; its data is only at the machine','Maintenance'],
 ['Earlier cases of this kind','No earlier reports in the folder, so I cannot say whether this has happened before','Quality']],[6.6,5.2,5.2])

H('7. What to do')
table(['What','Who','When','Purpose'],[
 [f"Pause BAZ3 before the seat hole on WK-4639 is cut. The head is at {X['head_now']} °C, and {X['top_band']} runs that ended at 31.5 °C or more were bad. The week plan (Feinplan) has nothing else on BAZ3 today.",'Shift lead','Now','Breaks link 3'],
 ['Find out what was done on 29 October and bring the flow back to about 21 l/min. Look at filter, strainer, valves, hoses and air in the circuit first. Judge by the flow, not by the coolant temperature. Ask the manufacturer whether the spindle may run at this flow at all.','Maintenance, service company','This afternoon','Breaks link 1'],
 ['Pull the measured positions and fill in Appendix C. Report the results for DH-3370 and WK-4488.','Measuring room','This afternoon','Test'],
 ['Decide whether WK-4486 can take a third rework. It is the last part missing for line 26-111.','Quality, Design','Today','Containment'],
 [f"If yes: rework WK-4486 as soon as the flow is back. If it is not back by Monday, make it the first job at 06:00 all the same. From a cold start the head took at least {X['warm_min']} minutes to reach 30 °C on every working day since 9 November. A rework takes {X['rw_len'].split(' ')[0]} (longest {X['rw_len'].split('longest ')[1][:-1]}). WK-4639 comes after it, on a cold machine or once the flow is back.",'Shift lead','Monday 06:00 at the latest','Breaks link 3'],
 ['No new first cuts on BAZ3 until the flow is back. They take too long for the cold morning hours. Next in line: DH-3520, DH-3524 and WK-4643, then WK-4492, DH-3372 and DH-3373 for line 26-113, due 24 November.','Planning','From now','Containment'],
 [f'Release the machine when the flow holds 20 l/min or more over a full day, the head stays below 29 °C (highest reading before the service: {h1}), and the first two parts are measured good.','Quality, Maintenance','After the repair','Check'],
 ['Read the flow on BAZ1.','Maintenance','Monday','Check'],
 ['Set the clock of BAZ3. It is 67 minutes ahead. IT asked for such reports on 26 October.','Machine manufacturer, IT','Next visit','Improvement']],[9.0,3.2,2.5,2.3])
P('If another machining centre can cut this seat hole, WK-4486 does not have to wait for BAZ3. The equipment list shows three more (Bearbeitungszentrum 1, 2 and 4). The files do not say whether they can do it.')
P('**To stop it from happening again, once the cause is confirmed:** write the flow before and after every cooling-unit service into the service report, and release the machine only at 20 l/min or more. Have the manufacturer turn message 7041 from a note into a warning that blocks the next program start.')

H('8. Where the parts are')
RW=rework(); st=RW['Stand 20.11., 14 Uhr']; o=lambda q:('line ' if q.startswith('26-') else '')+q
bl=RW[st.str.startswith('gesperrt')]; ok=RW[st.str.startswith('i.O.')]; wt=RW[~st.str.startswith('gesperrt')&~st.str.startswith('i.O.')]; assert list(wt.Zeichnung)==['WK-4488'] and len(bl)+len(ok)+len(wt)==len(RW)
table(['State','Parts'],[
 [f'Blocked after two failed reworks ({len(bl)})',', '.join(f'{z} ({o(a)})' for z,a in zip(bl.Zeichnung,bl.Auftrag))],
 ['Result due today (2)','DH-3370 (line 26-112, first cut), WK-4488 (line 26-112, after its first rework)'],
 ['On the machine (1)','WK-4639 (E-3458)'],
 [f'Good after one rework ({len(ok)})',', '.join(ok.Zeichnung)]],[6.0,11.0])
P(f'All {len(RW)} rejected parts are accounted for: {len(ok)} good after rework, {len(bl)} blocked, {len(wt)} waiting. Every other BAZ3 part measured since 5 October passed the first time. Shipping of single-part orders (E-…) is not in the files.')

H('9. Formal status')
B('**8D report: not written, blocked.** There is no nonconformance report in the folder, so there is neither a cited requirement (the position tolerance) nor an approval. Both are needed before an 8D.')
B('**Quality Register: not updated.** I worked in this folder only, and there is no report number to file the case under.')
B('**Supplier claim: none raised.** The leading candidate does not point to purchased material.')

H('Appendix A. Clocks')
P(f"BAZ3’s clock was about 7 minutes ahead until 23 October and has been about 67 minutes ahead since 26 October. It never changed to winter time. Three checks agree:")
B('The service: 11:17 to 13:26 in the log, 10:10 to 12:20 in the downtime list.')
B(f"Program starts in the log against the MES bookings: {X['clk_before']} minutes until 23 October, {X['clk_since']} since 26 October (median and range).")
B('The log day: 06:07 to 22:06 before the clock change, 07:07 to 23:06 after it. The shifts ran from 06:00 to 22:00 throughout.')
P('What remains is an uncertainty of about 3 minutes either way. Two key findings do not depend on it: the drop in flow lies inside one log, and temperature and result are joined by drawing number, not by time. A run counts for the shift in which it ended (early 06:00 to 14:00, late 14:00 to 22:00).')
H('Appendix B. Checks')
table(['Check','Result'],[
 ['Control chart of the cooling flow',f"Signal. Individuals chart, daily medians, 18 days before the service: centreline {X['f_cl']}, UCL {X['f_ucl']}, LCL {X['f_lcl']} l/min. Rule “point beyond a limit”: {X['f_out']} days since the service, 0 of 18 before."],
 ['Control chart of the head temperature',f"Signal. Individuals chart, 47 runs before the service: centreline {X['h_cl']}, UCL {X['h_ucl']}, LCL {X['h_lcl']} °C. Same rule: {X['h_out']} runs since the service, 0 of 47 before. The UCL was computed without any reject and lands at the same temperature where the rejects begin."],
 ['Link to a maintenance event','Signal. The flow changes inside the service window of 29 October.'],
 ['Groups by part type',f"Warm die heads failed more often ({X['wk_hot']}) than warm mandrel holders ({X['dh_hot']}). Cool ones never failed ({X['wk_cool']} and {X['dh_cool']}). Small numbers."],
 ['Groups by shift, tool message, pallet message, storage time','Ran, clean. None of them explains the rejects once the head temperature is known.'],
 ['Groups by drawing or order',f'Ran, clean. 13 rejected parts, {a1} different drawings, {a2} different orders.'],
 ['Control chart of the hole position','Could not run. No measured values in the files.'],
 ['Groups by material batch','Could not run. No batch data.'],
 ['Groups by operator','Not run. The booking export comes without personal data, and the head temperature explains the pattern without it.'],
 ['Earlier cases','Could not run. No searchable history. This does not mean it is the first time.']],[5.2,11.8])
H('Appendix C. Run list for the measuring room')
q=R[(R.b>=pd.Timestamp('2026-11-06 21:00'))].sort_values('h_last30'); res={'ok':'good','bad':'bad','open':'open'}; kind=lambda r:'first cut' if r.op=='OP20' else ('1st rework' if r.no==1 else '2nd rework')
P(f'The {len(q)} runs since the evening of 6 November, from the coolest to the warmest. If the leading cause is right, the errors in the last column grow down the list and all point the same way.')
table(['Part','Run','Order','Ended','Head °C','Flow l/min','Result','Measured error: direction and size'],[[r.Z,kind(r),r.kunde,('on machine' if r.Z=='WK-4639' else r.b.strftime('%-d Nov %H:%M')),f'{r.h_last30:.1f}',f'{r.flow_last:.1f}',res[r.res],''] for r in q.itertuples()],[1.9,2.0,1.7,2.3,1.5,1.7,1.4,4.5],size=8.5,fills=[{'bad':'F9E9E7','open':'F7EBDA','ok':None}[r.res] for r in q.itertuples()])
H('Appendix D. Figures')
P('Every computed number in this report comes from this list or from the run list, and all were computed by program. Dates and clock times are quoted from the source named beside them.')
table(['Figure','Value','Source','Filter'],[[a.strip() if not a.startswith('  ') else '– '+a.strip(),b_,c,e] for a,b_,c,e in J['rows']],[6.9,3.1,2.6,4.4],size=8)
H('Appendix E. Files used')
P('IT: BAZ3 log (weeks 41 to 47), message archives of BAZ1 and BAZ3, signal list, MES bookings and work packages, MES import logs, station and equipment list, mail on the clock change. Factory management: yield and rework list, downtime list, daily report, week plan (Feinplan) for week 47, shop floor sheet, planning mail of 20 November, SAP order list and confirmations. No plant profile was on file, so shifts and rules come from these files.')
P('The programs and their printed results are in the folder scratch, next to Factory_files. The main figures were computed a second time by separate code (verify.py) with the same result.')
d.core_properties.title='BAZ3: seat hole out of position since 9 November'; d.core_properties.author='Claude'; d.core_properties.comments='Draft'
out='/srv/desk/b/Factory_files/results/BAZ3_seat_hole_root_cause_report.docx'; d.save(out); print('written',out,'runs in appendix C:',len(q))
