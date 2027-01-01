# Builds the Word report. Every number in the text is taken from V.pkl / figures.json (20_figures.py).
import pickle, json, datetime as dt
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
W="/srv/desk/a/scratch/"; OUT="/srv/desk/a/Factory_files/results/root-cause-CNC3-seat-hole-DRAFT-2026-11-20.docx"
V=pickle.load(open(W+"V.pkl","rb")); F=json.load(open(W+"figures.json"))
import re
deg=lambda x:re.sub(r"(?<=\d) C\b"," °C",x)
v=lambda k:deg(F[k]["value"])
T=lambda r:r["head_slow"] if r["head_slow"] else r["head_end"]
INK,BLUE,RED,MUTE=RGBColor(0x1A,0x1D,0x21),RGBColor(0x1F,0x5C,0x8B),RGBColor(0xA9,0x32,0x26),RGBColor(0x4A,0x4F,0x55)
d=Document(); sec=d.sections[0]; sec.page_width,sec.page_height=Cm(21),Cm(29.7); sec.left_margin=sec.right_margin=Cm(2); sec.top_margin=Cm(2); sec.bottom_margin=Cm(1.8)
st=d.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(10.5); st.font.color.rgb=INK; st.element.rPr.rFonts.set(qn("w:eastAsia"),"Calibri"); st.paragraph_format.space_after=Pt(6); st.paragraph_format.line_spacing=1.08
for n,s,b,a in(("Title",20,0,2),("Heading 1",14,14,4),("Heading 2",11.5,10,3)):
    h=d.styles[n]; h.font.name="Calibri"; h.font.size=Pt(s); h.font.bold=True; h.font.color.rgb=INK if n=="Title" else BLUE; h.paragraph_format.space_before=Pt(b); h.paragraph_format.space_after=Pt(a); h.paragraph_format.keep_with_next=True
    rf=h.element.get_or_add_rPr().get_or_add_rFonts(); [rf.attrib.pop(qn("w:"+x),None) for x in("asciiTheme","hAnsiTheme","eastAsiaTheme","cstheme")]; rf.set(qn("w:ascii"),"Calibri"); rf.set(qn("w:hAnsi"),"Calibri")
pb=d.styles["Title"].element.get_or_add_pPr().find(qn("w:pBdr")); 
if pb is not None: pb.getparent().remove(pb)
import re
def runs(p,text,size=None,color=None):
    text=re.sub(r"(?<![\w.\-])-(?=\d)","\u2212",text)
    # **bold** is the only markup used
    for i,x in enumerate(text.split("**")):
        if x: r=p.add_run(x); r.bold=True if i%2 else None; r.font.size=Pt(size) if size else None; 
        if x and color is not None: r.font.color.rgb=color
    return p
def para(t,size=None,color=None,after=None,keep=False,style=None):
    p=runs(d.add_paragraph(style=style),t,size,color)
    if after is not None: p.paragraph_format.space_after=Pt(after)
    if keep: p.paragraph_format.keep_with_next=True
    return p
def shade(c,hexa): q=OxmlElement("w:shd"); q.set(qn("w:val"),"clear"); q.set(qn("w:color"),"auto"); q.set(qn("w:fill"),hexa); c._tc.get_or_add_tcPr().append(q)
def table(head,rows,widths,size=9.5,first_bold=False,repeat=True,glue=False):
    t=d.add_table(rows=1,cols=len(head)); t.alignment=WD_TABLE_ALIGNMENT.LEFT; t.autofit=False
    pr=t._tbl.tblPr; bd=OxmlElement("w:tblBorders")
    for e in("top","bottom","insideH"): x=OxmlElement("w:"+e); x.set(qn("w:val"),"single"); x.set(qn("w:sz"),"4"); x.set(qn("w:color"),"C9CED3"); bd.append(x)
    pr.append(bd); mar=OxmlElement("w:tblCellMar")
    for e,wd in(("top",50),("left",80),("bottom",50),("right",80)): x=OxmlElement("w:"+e); x.set(qn("w:w"),str(wd)); x.set(qn("w:type"),"dxa"); mar.append(x)
    pr.append(mar)
    od=["tblStyle","tblW","jc","tblInd","tblBorders","shd","tblLayout","tblCellMar","tblLook"]; ks=sorted(list(pr),key=lambda e:od.index(e.tag.split("}")[1])); [pr.remove(e) for e in ks]; [pr.append(e) for e in ks]
    def fill(c,tx,hd=False,b=False):
        parts=tx.split("\n"); 
        for k,pp in enumerate(parts):
            p=c.paragraphs[0] if k==0 else c.add_paragraph(); p.paragraph_format.space_after=Pt(2 if k<len(parts)-1 else 0); p.paragraph_format.line_spacing=1.0
            runs(p,("**%s**"%pp if (hd or b) and "**" not in pp else pp),size,RGBColor(0xFF,0xFF,0xFF) if hd else None)
    for c,h in zip(t.rows[0].cells,head): fill(c,h,hd=True); shade(c,"1F5C8B")
    if repeat: x=OxmlElement("w:tblHeader"); x.set(qn("w:val"),"true"); t.rows[0]._tr.get_or_add_trPr().append(x)
    for r in rows:
        cs=t.add_row(); q=OxmlElement("w:cantSplit"); q.set(qn("w:val"),"true"); cs._tr.get_or_add_trPr().append(q)
        for j,(c,tx) in enumerate(zip(cs.cells,r)): fill(c,tx,b=first_bold and j==0)
    for row in t.rows:
        for c,w in zip(row.cells,widths): c.width=Cm(w)
    g=t._tbl.tblGrid
    for gc,w in zip(g.findall(qn("w:gridCol")),widths): gc.set(qn("w:w"),str(int(w*567)))
    sp=d.add_paragraph(); sp.paragraph_format.space_after=Pt(4); sp.paragraph_format.line_spacing=0.6
    if glue:
        for row in t.rows:
            for c in row.cells:
                for q in c.paragraphs: q.paragraph_format.keep_with_next=True
        sp.paragraph_format.keep_with_next=True
    return t
def numbered(items):
    for i,x in enumerate(items,1):
        p=runs(d.add_paragraph(),"%d.\t%s"%(i,x)); p.paragraph_format.left_indent=Cm(0.7); p.paragraph_format.first_line_indent=Cm(-0.7); p.paragraph_format.tab_stops.add_tab_stop(Cm(0.7)); p.paragraph_format.space_after=Pt(4)
def bullets(items):
    for x in items:
        p=runs(d.add_paragraph(),"•\t"+x); p.paragraph_format.left_indent=Cm(0.5); p.paragraph_format.first_line_indent=Cm(-0.5); p.paragraph_format.tab_stops.add_tab_stop(Cm(0.5)); p.paragraph_format.space_after=Pt(3)
def field(p,code):
    for ty,tx in(("begin",None),(None,code),("end",None)):
        r=p.add_run(); r.font.size=Pt(8.5); r.font.color.rgb=MUTE
        if ty: e=OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"),ty)
        else: e=OxmlElement("w:instrText"); e.set(qn("xml:space"),"preserve"); e.text=tx
        r._r.append(e)
hp=sec.header.paragraphs[0]; runs(hp,"CNC 3 (BAZ3), seat hole position. DRAFT, internal",8.5,MUTE)
fp=sec.footer.paragraphs[0]; runs(fp,"Page ",8.5,MUTE); field(fp,"PAGE"); runs(fp," of ",8.5,MUTE); field(fp,"NUMPAGES")
f1=lambda x:"%.1f"%x
hhmm=lambda t:t.strftime("%H:%M")
# ======================================================================= text
d.add_paragraph("CNC 3 (BAZ3): seat holes out of position",style="Title")
para("Root cause investigation, draft. Friday 20 November 2026, 14:00",11,MUTE,2)
para("Built only from the IT data in the folder: machine log, machine messages and MES bookings. All times are plant time. “Sent back” means that a part went from the measuring room back to CNC 3.",9.5,MUTE,6)
d.add_heading("1  Short answer",1)
para("The spindle cooling on CNC 3 lost flow at the service on 29 October and has kept losing it since. The spindle head now gets up to %s °C hotter than in October. Most parts that get their last cut on a hot head come back from the measuring room. None of the parts finished on a cool head did."%f1(V["hmax"][0]-V["hoct"][0]))
para("The files show when the cooling changed. They do not show what was done to it, and they hold no measured hole position. So this is a ranked finding with a clear leader, not a verdict.",keep=True)
table(["What I say","How sure","Why"],[
 ["The cooling lost flow at the service on 29 October and keeps losing it","Certain","%s l/min that morning, %s in the first hour after, %s today. All %d daily values since then are below October's lower limit of %s."%(f1(V["b4"]),f1(V["a1"]),f1(V["td"]),V["aft"],f1(V["l"]))],
 ["This makes the spindle head hot","Very sure","Hottest value %s °C before the service, %s °C since. Inlet water, speed and cutting load are the same as in October."%(f1(V["hoct"][0]),f1(V["hmax"][0]))],
 ["The heat moves the seat holes","About 85 %, my judgement","Finished below 30 °C: %d parts, none sent back. Finished at 30 °C or more: %d parts, %d sent back. But no measured hole position is in the folder."%(V["cool"],V["hot"],V["hotb"])],
 ["What takes the flow away","Open","A filter or strainer that is filling up fits the curve best. The service report has to show it."]],[5.4,3.1,8.5])
d.add_heading("2  What happened, in order",1)
table(["Plant time","What","Source"],[
 ["5 to 28 Oct","Flow %s l/min on average, head never above %s °C. %d parts measured, none sent back."%(f1(V["cl"]),f1(V["hoct"][0]),V["npre"]),"log, MES"],
 ["29 Oct, 10:10 to 12:20","CNC 3 in service mode. Spindle cooling at 0 l/min the whole time.","messages 9000 and 9001, log"],
 ["29 Oct, from 12:20","The flow comes back at %s instead of %s l/min (%.0f %%)."%(f1(V["a1"]),f1(V["b4"]),V["steppc"]),"log"],
 ["%s"%V["first7041"].strftime("%-d Nov, %H:%M"),"First notice “Durchfluss Spindelkühlung niedrig” (7041). %d so far. It does not stop the machine."%V["n7041"],"messages"],
 ["6 Nov, 21:25","First part finished above 30 °C: WK-4619 at %s °C. Not sent back."%f1([T(r) for r in V["mid"] if r["prg"]=="WK4619_OP20"][0]),"log, MES"],
 ["9 Nov, 11:22","WK-4623 finished at %s °C. It is the first part that is sent back."%f1(T(V["sb"][0])),"log, MES"],
 ["9 to 20 Nov","%d parts measured, %d sent back: %d of %d die heads, %d of %d mandrel holders. %d rework runs, %.0f machine hours, %.0f %% of the running time."%(V["npost"],V["nback"],V["wkb"],V["wkn"],V["dhb"],V["dhn"],V["na"],V["nah"],V["napc"]),"log, MES"],
 ["20 Nov, 13:59","Flow %s l/min, head %s °C. WK-4639 (FA-205492) has been on the machine since %s."%(f1(V["fnow"]),f1(V["hnow"]),hhmm(V["start39"])),"log, MES"]],[3.7,10.1,3.2])
para("**The flow drops at the service and keeps falling. The head gets hotter in step.**",10,None,2,True)
p=d.add_paragraph(); p.add_run().add_picture(W+"chart1.png",width=Cm(15.6)); p.paragraph_format.space_after=Pt(10)
para("**Every part that was sent back got its last cut at 30 °C or more.**",10,None,2,True)
p=d.add_paragraph(); p.add_run().add_picture(W+"chart2.png",width=Cm(15.6)); p.paragraph_format.space_after=Pt(4)
d.add_heading("3  Possible causes, ranked",1)
para("Each row is one step of the chain from cause to bad hole. A step with nothing under “For” is where the chain is weak.",keep=True)
d.add_heading("Candidate 1: cooling flow lost since the service. Clear leader",2)
three=[r for r in V["rows"] if r["prg"] in("WK4619_OP20","DH3512_OP20","DH3516_OP20")]
lab=lambda r:"%s-%s (%s °C)"%(r["prg"][:2],r["prg"][2:6],f1(T(r)))
table(["Step","For","Against"],[
 ["1. The service changed something in the cooling circuit","Flow %s l/min in the morning, %s in the first hour after (%.0f %%). [log KW44, messages 9000/9001]"%(f1(V["b4"]),f1(V["a1"]),V["steppc"]),"No record of the work. The flow had also drifted down a little before, by 0.04 l/min a day. **This is the weak point: I know when, not what.**"],
 ["2. The circuit keeps losing flow","All %d daily values since are below the lower limit of %s. The flow falls while the machine runs (%.1f l/min in total) and hardly over nights and weekends (%.1f). A filling filter behaves like that. A valve left half shut would have dropped once and stayed. [log]"%(V["aft"],f1(V["l"]),V["ins"],V["stand"]),"The filter is my reading of the curve. There is no pressure signal. A tired pump could look similar."],
 ["3. Less flow makes the head hotter","Inlet water (20.0 °C), speed (%s) and load are unchanged. A simple heat model follows the log to %s °C with the flow in it and only to %s °C without it. With October's flow the parts since 9 November would have been finished at %s to %s °C, not %s to %s. [log]"%("2,868 and 2,872 rpm",f1(V["e1"]),f1(V["e2"]),f1(V["cf0"]),f1(V["cf1"]),f1(V["cfm0"]),f1(V["cfm1"])),"CNC 3 is also busier: a program runs in %.0f %% of the minutes, %.0f %% in October. The model counts that in. It explains only a small part."%(V["busy1"],V["busy0"])],
 ["4. A hot head puts the hole in the wrong place","Below 30 °C: 0 of %d sent back. 30 to 31 °C: %d of %d. Above 31 °C: %d of %d. Only since 9 November: %d of %d cooler parts, %d of %d hot ones. Same picture in both shifts. Four parts were roughed hot in the evening and finished cool before 09:00: none came back. [log, MES]"%(V["cool"],V["b1b"],V["b1"],V["b2b"],V["b2"],V["cool9b"],V["cool9"],V["hot9b"],V["hot9"]),"Three parts were finished hot and not sent back: %s. Nor were %d of the %d hot reworks measured so far. No file holds a measured hole position. I read the 30 °C line from the same data."%(", ".join(lab(r) for r in three),V["nhotok"],V["nhotok"]+V["nhotb"])],
 ["5. Nothing stopped the machine","Message 7041 is a notice (HINWEIS). It came %d times, the first a week before the first bad part, and only below 16 l/min. [messages]"%V["n7041"],"The files do not show who saw it or what was done."]],[3.5,7.9,5.6],9)
para("**Confirm:** the hole error grows with the head temperature, always in the same direction, by a few hundredths of a millimetre.",after=2)
para("**Kill:** the parts finished cool are just as far off. Or the error is tenths of a millimetre, which is too much for heat. Or holes stay wrong with the flow back at 20 l/min.")
d.add_heading("Candidate 2: the service itself shifted the head, the zero point or the probe",2)
table(["Step","For","Against"],[
 ["1. The service changed the geometry","The date. [messages 9000/9001]","No record of the work."],
 ["2. Holes are off from then on","Nothing. **Weak point.**","None of the %d parts from 29 October to 6 November came back, and none of the %d cooler parts since. A fixed shift would have hit them too. [log, MES]"%(V["nmid"],V["cool9"])]],[3.5,5.0,8.5],9,glue=True)
para("**Confirm:** the service report shows work on the head, the axes or the probe, and cool and hot parts are off by the same amount.",after=2)
para("**Kill:** the hole error changes with the head temperature.")
d.add_heading("Candidate 3: a damaged spindle makes the heat",2)
table(["Step","For","Against"],[
 ["1. A worn bearing heats the head","The head is hotter. [log]","The lost flow alone explains the temperature to %s °C. Load at the same speed is unchanged (%s). [log]"%(f1(V["e1"]),v("load_same").split(" over")[0])],
 ["2. Heat or play moves the hole","Same pattern as candidate 1, step 4. [log, MES]","No fault message on CNC 3 in the whole period. [messages]"]],[3.5,5.0,8.5],9,glue=True)
para("**Confirm:** the head stays hot although the flow is back.",after=2)
para("**Kill:** the head stays below %s °C once the flow is back."%f1(V["hoct"][0]))
d.add_heading("Looked at and unlikely",2)
table(["Cause","For","Against","Confirm","Kill"],[
 ["Program, drawing revision, order data","Order 26-111 is the only one in revision C, and two of its three parts came back.","%s different drawings are affected. %s."%(v("p_draw"),v("orders").replace("with no order in the import logs","of them belong to no order in the import logs").replace("2 from","two come from").replace("1 from","one from")),"The hole position in the programs differs from the drawing.","Program and drawing agree on two or three of the bad parts."],
 ["Pallet, clamping","%s notices “Palette nicht verriegelt”."%v("pal").split(",")[0],"None since 6 November.","Bad parts all from one pallet.","Bad parts from several pallets."],
 ["Tool T14","Tool life warnings.","Same rhythm as before: 5 before the service, 3 since.","T14 bores the seat hole and was overdue on the bad parts.","T14 is not the seat hole tool."],
 ["Measuring room","Every finding comes from there.","%d parts from other machines measured since 9 November, none sent back."%V["other"],"A second device gives another value.","It gives the same value."],
 ["Shift","Late shift %d of %d sent back, early shift %d of %d."%(V["lb"],V["ln"],V["eb"],V["en"]),"In both shifts only hot parts came back. The head is hotter later in the day.","Cool parts from one shift come back.","None do. So far that holds."]],[2.7,3.5,4.6,3.3,2.9],8.5)
d.add_heading("4  The test that decides",1)
para("**Cheapest discriminating test:** put the measured error of the seat hole next to the head temperature for the %d parts measured since 9 November. It needs no machine time. The Excel list is ready: type in X and Y and it shows the result. This separates candidate 1 from candidate 2 and from the unlikely causes. Candidate 3 is settled by the repair: does the head stay cool once the flow is back?"%V["npost"])
para("How big the error should be, as a rule of thumb and not from your files: the parts that came back were finished %s °C hotter than October's parts. Half a metre of cast iron grows by about %.2f mm with that."%(f1(V["dT"]),V["dT"]*0.5*11e-3))
para("Two signs to watch today: DH-3370 has been in the measuring room since 13:03. It was finished at %s °C, so it should pass. WK-4488 was reworked this morning at %s °C, so it may come back again."%(f1(V["t3370"]),f1([T(r) for r in V["rows"] if r["prg"]=="WK4488_NA"][0])))
d.add_heading("5  What to do",1)
d.add_heading("Today",2)
numbered([
 "**Operator, now:** pause WK-4639 before its finishing tools. Going by %s earlier die heads, its last tool starts around %s, at the earliest right now."%(v("now_last") and F["now_last"]["filter"].split(" in ")[1].split(" ")[0],"15:00"),
 "**Maintenance:** lock the machine out by your own procedure, then open the spindle cooling circuit. Filter and strainer first, then every valve and hose touched on 29 October. Take photos and keep the old parts before you clean anything. Change one thing at a time and read the flow after each. Done when it is back at 20 l/min or more. Have the spindle bearings checked as well: they have run three weeks with too little cooling.",
 "**Operator:** finish WK-4639 with the head below 28.5 °C and have it measured straight away. With the spindle standing and the cooling running, that takes about an hour. On 18 November the head fell from 31.5 to 28.6 °C in 40 minutes.",
 "**Measuring room:** fill in sheet 1 of the Excel list. Then confirm the seat hole of the nine parts on sheet 2.",
 "**Shipping:** hold these nine parts until that is done. Their last cut was made at 30 °C or more, and nothing in the files says that the seat hole itself was measured.",
 "**You or maintenance:** get the service report of 29 October."])
d.add_heading("Until the flow is back",2)
para("Make finishing cuts on CNC 3 only with the head below 28.5 °C. That is October's level: the hottest part then was finished at %s °C and none came back. Good moments are the first hours of the morning or after a pause of about an hour. Roughing on a hot head did no harm in this data."%f1(V["maxoct"]))
d.add_heading("Afterwards (proposals for you to decide, not yet an 8D)",2)
table(["Proposal","Breaks which step of candidate 1"],[
 ["Clean or replace what blocks the circuit, flow back to 20 l/min or more","Step 2, the circuit keeps losing flow"],
 ["Read the cooling flow before and after every service and write it on the service sheet","Step 1, the service left less flow and nobody noticed"],
 ["Turn message 7041 into an alarm that reaches maintenance below 19 l/min. Today it is a notice that only comes below 16. IT's list says that only the machine maker gets at this PC","Step 5, nothing stopped the machine"],
 ["Let the program check the head temperature before the finishing tools, if the control can do that","Step 4, a hot head bores the hole"],
 ["IT reads the cooling flow from the log every day, also for Bearbeitungszentrum 1, 2 and 4, whose logs are on fs01 too","None. An improvement, not a corrective action"]],[10.6,6.4])
d.add_heading("6  What is missing, and who has it",1)
table(["Missing","Why it matters","Who has it"],[
 ["Service report of 29 October, 10:10 to 12:20: what was opened, changed or refitted, and which filter","Turns “when” into “what” (step 1)","Maintenance, or the machine maker if they did it"],
 ["Measured position of the seat holes in X and Y, and the tolerance","Proves or kills step 4","Measuring room. IT's list says the CMM writes its protocols to server fs01. Tolerance: drawing, design"],
 ["Which tool bores the seat hole, offsets typed in by hand, how the reworks were done","May explain the hot parts that passed","Operators of CNC 3, NC programmer"],
 ["Where the nine hot-finished parts are now","Stops a bad part from leaving","Shipping, assembly"],
 ["Earlier cases and what was done about them","Is this a repeat?","Quality"],
 ["Material lots, pallets used, who worked when, hall temperature","Could not be checked. Low priority","Purchasing, production"]],[7.0,4.6,5.4])
d.add_heading("7  What was checked",1)
d.add_heading("Checked, nothing found",2)
bullets(["**Other machines:** %d parts measured since 9 November, none sent back."%V["other"],
 "**Tool T14 and pallets:** no change in rhythm, see section 3.",
 "**Inlet water, speed, load:** same as in October.",
 "**Start of the day:** the head begins at %s in October and at %s now. So no sign of a warmer hall at night."%(v("morn_oct"),v("morn_nov")),
 "**Log gap on 5 November (%s):** same flow before and after it."%v("gap").split(" (")[0].replace("5 Nov ","")])
d.add_heading("Could not be checked",2)
bullets(["**Control chart of the hole position:** there is no measured value in the folder.","**Repeat case:** no searchable history. That does not mean it is the first time.","**Material lot, pallet number, person:** not in the files. The MES export comes without names.","**Maintenance history:** only the two service messages."])
d.add_heading("Control charts that could be computed",2)
table(["","Cooling flow, daily mean","Head temperature at the last tool"],[
 ["Centre line","%s l/min"%f1(V["cl"]),"%s °C"%f1(V["hcl"])],["Upper control limit","%s l/min"%f1(V["u"]),"%s °C"%f1(V["hu"])],["Lower control limit","%s l/min"%f1(V["l"]),"%s °C"%f1(V["hl"])],
 ["Basis","Individuals chart, %s, 5 to 28 October"%v("f_basis").split(", ")[1].replace(" before the service",""),"Individuals chart, %d parts started and finished on one day before the service"%V["hbn"]],
 ["Rule and result","One point beyond the limits: %d of %d since the service, first on 29 October"%(V["out"],V["aft"]),"One point beyond the limits: %d of %d since the service, first on 30 October"%(len(V["ho"]),len(V["ha"]))]],[3.6,6.7,6.7],first_bold=True)
para("These are control limits, not drawing tolerances. Both charts would have raised the alarm at least ten days before the first bad part.")
d.add_heading("8  Traps in the files",1)
bullets(["**The clock of CNC 3 is wrong.** It runs 67 minutes fast: 7 minutes as before, plus the winter time it missed. On the machine the service shows as 11:17 to 13:27. I corrected every time in this report. IT asked on 26 October for such cases. Only the machine maker can set it.",
 "**FA-205432 (WK-4625) is booked on BAZ1, but was made on CNC 3.** The booking came from CNC 3's terminal T09 at 15:30 on 10 November, the minute its program started on CNC 3. BAZ1 had another part on it. So there is no bad die head from BAZ1.",
 "**No file says “rejected”.** I read it from the route: measuring room, then back to CNC 3 with a rework program (_NA). That gives %d parts, %s of them twice. Please check this against your own count."%(V["nback"],v("twice").split(" ")[0]),
 "**FA number and drawing:** for %s program runs they are matched by start time, not by a number in the files. The %s that can be checked by number all agree."%(v("bytime"),v("joined").split(",")[0]),
 "**Order 26-113** was loaded by hand on 3 November after an import error (line 14, field 3). Its parts WK-4492, DH-3372 and DH-3373 have not run on CNC 3 yet. Have the data checked before they do."])
d.add_heading("9  NCR, 8D and register",1)
para("There is no nonconformance report (NCR) in the folder and no drawing tolerance for the seat hole. Without an approved NCR that names the requirement, I do not write the 8D or anything for a customer. Parts concerned: at least the %d that were sent back, plus the nine to be confirmed."%V["nback"])
para("No supplier is named as the cause. Nothing in these files points to purchased material. The Quality Register was not updated: there is no NCR number yet, and this session works in the folder only.")
d.add_page_break()
d.add_heading("Appendix A  Sources",1)
table(["File","Covers","Remark"],[
 ["BAZ3_LOG_2026_KW41 to KW47.csv [log]","5 Oct 06:00 to %s"%v("log_last"),"One row per minute, %s rows, shift hours only. Clock corrected. Gap: %s"%(v("log_rows"),v("gap"))],
 ["MELDUNGEN_BAZ3_EXPORT.txt [messages]","6 Oct to 20 Nov 13:23","Same clock as the log: the service starts in both at the same minute"],
 ["MELDUNGEN_BAZ1_EXPORT.txt","5 Oct to 19 Nov","Used only to check FA-205432"],
 ["FLS_Buchungen_20261005_20261120_ohne_Personal.csv [MES]","5 Oct 06:06 to 20 Nov 13:51","Plant time. Without names. Early shift until 14:00 is my assumption"],
 ["FLS_Arbeitspakete.csv","Orders 26-107 to 26-116","Links FA number and drawing for these orders only"],
 ["Import logs, 5 Oct to 20 Nov","9 files","Revision per order, one import error"],
 ["Signalliste_BAZ3.csv, Stationen_und_Anlagen_2026.xlsx, IT mail of 26 Oct","","Meaning of the signals, who can reach which PC, winter time"]],[6.6,4.2,6.2],9)
para("**Clock check:** %s. %s. What remains is a few minutes, far less than the length of a job."%(v("clock").replace("7 min","the CNC 3 clock is 7 min ahead",1).replace("67 min since","and 67 min since").capitalize().replace("cnc","CNC").replace("oct","Oct"),"Program runs matched to an MES start: "+v("match")),9.5)
d.add_heading("Appendix B  Every number and where it comes from",1)
para("“log”, “messages” and “MES” mean the files marked that way in Appendix A. The Excel file shows the same list on sheet 5, with the filter used. The programs and their printouts are in the folder scratch.",9.5,None,4,True)
table(["Figure","Value","Computed from"],[[deg(f["label"]),v(k),f["source"]] for k,f in F.items()],[7.2,6.0,3.8],8)
d.core_properties.author="Claude"; d.core_properties.title="CNC 3 (BAZ3): seat holes out of position, root cause investigation, draft"; d.core_properties.comments=""
d.save(OUT); print("written",OUT)
