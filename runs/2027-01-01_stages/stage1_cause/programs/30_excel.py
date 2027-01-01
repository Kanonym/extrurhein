# Builds the working list for the measuring room plus the data behind the report. All values come from V.pkl / figures.json.
import pickle, json, datetime as dt, collections, statistics as s, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import ScatterChart, Reference, Series
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as CL
W="/srv/desk/a/scratch/"; OUT=sys.argv[1] if len(sys.argv)>1 else "/srv/desk/a/Factory_files/results/measuring-list-CNC3-2026-11-20.xlsx"; TEST=len(sys.argv)>2
V=pickle.load(open(W+"V.pkl","rb")); F=json.load(open(W+"figures.json")); L,runs=pickle.load(open(W+"log.pkl","rb"))
T=lambda r:r["head_slow"] if r["head_slow"] else r["head_end"]
name=lambda r:r["prg"][:2]+"-"+r["prg"][2:6]; part=lambda r:"Die head" if r["prg"][:2]=="WK" else "Mandrel holder"
say={"sent back":"sent back","no return booked":"not sent back","in measuring room, not finished":"in the measuring room","not measured yet":"not measured yet",None:"no booking in the period"}
HF=PatternFill("solid",fgColor="1F5C8B"); IN=PatternFill("solid",fgColor="FFF6D6"); SUB=PatternFill("solid",fgColor="E4EDF4"); thin=Side(style="thin",color="D6D9DD"); BX=Border(bottom=thin)
base="Calibri"
def head(ws,row,cols,widths,ctr=()):
    for i,(c,w) in enumerate(zip(cols,widths),1):
        x=ws.cell(row,i,c); x.font=Font(name=base,bold=True,color="FFFFFF",size=11); x.fill=HF; x.alignment=Alignment(wrap_text=True,vertical="center",horizontal="center" if i in ctr else "left",indent=0 if i in ctr else 1); ws.column_dimensions[CL(i)].width=w
    ws.row_dimensions[row].height=48
def put(ws,row,vals,fmt={}):
    for i,v in enumerate(vals,1):
        x=ws.cell(row,i,v); x.font=Font(name=base,size=11); x.border=BX; x.alignment=Alignment(vertical="center",horizontal="left" if isinstance(v,str) or v is None else "center",indent=1 if isinstance(v,str) else 0,wrap_text=isinstance(v,str) and len(v)>28)
        if i in fmt: x.number_format=fmt[i]
def page(ws,land=True,rows=None):
    ws.page_setup.orientation="landscape" if land else "portrait"; ws.page_setup.paperSize=9; ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0; ws.sheet_properties.pageSetUpPr.fitToPage=True
    ws.page_margins.left=ws.page_margins.right=0.5; ws.page_margins.top=ws.page_margins.bottom=0.6
    if rows: ws.print_title_rows=rows
    ws.sheet_view.showGridLines=False
def title(ws,a,b):
    ws["A1"]=a; ws["A1"].font=Font(name=base,bold=True,size=14,color="1A1D21"); ws["A2"]=b; ws["A2"].font=Font(name=base,size=11,color="4A4F55")
import re
deg=lambda x:re.sub(r'(?<=\d) C\b',' °C',x).replace(' and C;',' and °C;')
wb=Workbook()
# ---------------------------------------------------------------- 1 measuring room
ws=wb.active; ws.title="1 Measuring room"
title(ws,"CNC 3 (BAZ3): hole error against spindle head temperature","")
main=[r for r in V["rows"] if r["kind"]=="OP20" and r["end"]>=dt.datetime(2026,11,9) and r["res"] in("sent back","no return booked")]
extra=[r for r in V["rows"] if r["kind"]=="OP20" and dt.datetime(2026,10,29,12)<r["end"]<dt.datetime(2026,11,9)]
later=[r for r in V["rows"] if r["prg"] in("DH3370_OP20",)]
ws["A2"]="Please fill in the yellow cells: the first measurement of the seat hole, before any rework. Start with the %d parts at the top."%len(main)
H=10; n0=H+1
head(ws,H,["FA number","Drawing","Part","Finished on CNC 3","Spindle head at the last tool, °C","Result so far","Error in X, mm","Error in Y, mm","Allowed error, mm","Remark"],[13,12,18,18,17,22,12,12,12,30],(4,5,7,8,9))
row=n0; blocks=[]
for lab,g in ((None,main),("In the measuring room now",later),("If the %d parts leave a doubt: the parts from the service to 6 November"%len(main),extra)):
    if lab:
        for i in range(1,11): ws.cell(row,i).fill=SUB
        ws.cell(row,1,lab).font=Font(name=base,bold=True,size=11); row+=1
    for r in g:
        put(ws,row,[r["fa"],name(r),part(r),r["end"],round(T(r),1),say[r["res"]],None,None,None,None],{4:"dd mmm hh:mm",5:"0.0",7:"0.000",8:"0.000",9:"0.000"})
        for i in(7,8,9,10): ws.cell(row,i).fill=IN
        if r["res"]=="sent back": ws.cell(row,6).font=Font(name=base,size=11,bold=True,color="A93226")
        row+=1
end=row-1; rg=lambda c:"$%s$%d:$%s$%d"%(c,n0,c,end)
if TEST:
    import random; random.seed(1)
    for q in range(n0,n0+len(main)): ws.cell(q,7).value=round(0.006*(ws.cell(q,5).value-26)+random.gauss(0,0.003),3); ws.cell(q,8).value=round(random.gauss(0,0.004),3)
ws["A4"]="What the numbers say"; ws["A4"].font=Font(name=base,bold=True,size=11)
for i,(a,x,y) in enumerate((("Parts filled in",'=COUNT(%s)'%rg("G"),'=COUNT(%s)'%rg("H")),("Error per °C, mm",'=IF(COUNT(%s)<5,"needs 5 parts",SLOPE(%s,%s))'%(rg("G"),rg("G"),rg("E")),'=IF(COUNT(%s)<5,"needs 5 parts",SLOPE(%s,%s))'%(rg("H"),rg("H"),rg("E"))),("Link with temperature (0 none, 1 or -1 full)",'=IF(COUNT(%s)<5,"needs 5 parts",CORREL(%s,%s))'%(rg("G"),rg("G"),rg("E")),'=IF(COUNT(%s)<5,"needs 5 parts",CORREL(%s,%s))'%(rg("H"),rg("H"),rg("E")))),6):
    ws.cell(i,1,a).font=Font(name=base,size=11); 
    for c,v,f in((5,x,["0","0.0000","0.00"][i-6]),(6,y,["0","0.0000","0.00"][i-6])): q=ws.cell(i,c,v); q.number_format=f; q.font=Font(name=base,bold=True,size=11); q.alignment=Alignment(horizontal="left")
ws["E5"]="X"; ws["F5"]="Y"
for c in("E5","F5"): ws[c].font=Font(name=base,bold=True,size=11,color="4A4F55")
ws["G5"]="How to read it"; ws["G5"].font=Font(name=base,bold=True,size=11,color="4A4F55")
for c,tx in(("G6","Link near 1 or -1, a few hundredths of a millimetre: heat moves the hole."),("G7","Link near 0, cool parts just as far off: it is something else."),("G8","Errors of tenths of a millimetre: too much for heat.")): ws[c]=tx; ws[c].font=Font(name=base,size=11)
ch=ScatterChart(); ch.style=2; ch.height=9.5; ch.width=17; ch.title="Hole error against spindle head temperature"; ch.x_axis.title="Spindle head at the last tool, °C"; ch.y_axis.title="Error, mm"
ch.x_axis.scaling.min=22; ch.x_axis.scaling.max=34; ch.x_axis.delete=False; ch.y_axis.delete=False; ch.x_axis.number_format="0"; ch.y_axis.number_format="0.00"; ch.x_axis.tickLblPos="low"
for c,col,nm in((7,"1F5C8B","X"),(8,"A8641A","Y")):
    sr=Series(Reference(ws,min_col=c,min_row=n0,max_row=end),Reference(ws,min_col=5,min_row=n0,max_row=end),title=nm); sr.marker.symbol="circle"; sr.marker.size=7; sr.marker.graphicalProperties=GraphicalProperties(solidFill=col); sr.marker.graphicalProperties.line.solidFill=col; sr.graphicalProperties.line.noFill=True; ch.series.append(sr)
ws.add_chart(ch,"L4"); ws.freeze_panes=ws.cell(n0,3); page(ws,rows="%d:%d"%(H,H)); ws.print_area="A1:J%d"%end
# ---------------------------------------------------------------- 2 hot and not sent back
w2=wb.create_sheet("2 Hold before shipping"); title(w2,"%s parts whose last cut was made on a hot head and that were not sent back"%{9:"Nine"}.get(len(V["hp"]),len(V["hp"])),"No return to CNC 3 is booked for them. Please confirm for each that the seat hole itself was measured, and where the part is now.")
head(w2,4,["FA number","Drawing","Part","Last cut on CNC 3","Cut","Spindle head at the last tool, °C","Out of the measuring room","Seat hole measured and in tolerance?","Where is the part now?"],[13,12,18,18,12,17,18,20,30],(4,6,7))
for i,r in enumerate(V["hp"],5):
    put(w2,i,[r["fa"],name(r),part(r),r["end"],"rework" if r["kind"]=="NA" else "first",round(T(r),1),r["m_ab"],None,None],{4:"dd mmm hh:mm",6:"0.0",7:"dd mmm hh:mm"})
    for c in(8,9): w2.cell(i,c).fill=IN
dv=DataValidation(type="list",formula1='"yes,no,open"',allow_blank=True); w2.add_data_validation(dv); dv.add("H5:H%d"%(4+len(V["hp"]))); w2.freeze_panes="C5"; page(w2)
# ---------------------------------------------------------------- 3 all runs
w3=wb.create_sheet("3 All runs"); title(w3,"Every program run on CNC 3, 5 October to 20 November","Times are plant time (BAZ3 clock minus 7 min, from 26 October minus 67 min). NA = rework program.")
cols=["FA number","Drawing","Part","Program","Start","End","Minutes","Head at the start, °C","Head at the last tool, °C","Hottest, °C","Cooling flow at the end, l/min","FA number linked by","Into the measuring room","Out of it","Result from the route"]
head(w3,4,cols,[12,11,17,15,14,14,9,11,11,10,13,17,14,14,24],(5,6,7,8,9,10,11,13,14))
for i,r in enumerate(V["rows"],5):
    put(w3,i,[r["fa"],name(r),part(r),r["prg"]+(" (%d)"%r["part"] if r["part"]>1 else ""),r["start"],r["end"],r["min"],round(r["head_start"],1),round(T(r),1),round(r["head_max"],1),round(r["flow"],1),{True:"drawing number",None:"start time"}[r["joined"]] if r["fa"] else "",r["m_an"],r["m_ab"],say[r["res"]]],{5:"dd mmm hh:mm",6:"dd mmm hh:mm",8:"0.0",9:"0.0",10:"0.0",11:"0.0",13:"dd mmm hh:mm",14:"dd mmm hh:mm"})
    if r["res"]=="sent back": w3.cell(i,15).font=Font(name=base,size=11,bold=True,color="A93226")
w3.auto_filter.ref="A4:O%d"%(4+len(V["rows"])); w3.freeze_panes="E5"; page(w3,rows="4:4")
# ---------------------------------------------------------------- 4 by day
w4=wb.create_sheet("4 By day"); title(w4,"Spindle cooling and spindle head by day","29 October is split into before and after the service. Lower control limit from the 18 days before it: %.1f l/min."%V["l"])
head(w4,4,["Day","Cooling flow, mean, l/min","Below the lower limit?","Hottest spindle head, °C","Cooling water at the inlet, °C","Program running, % of minutes","Low-flow notices (7041)","Parts finished (first cut)","of these sent back"],[26,14,14,14,15,16,14,14,12],(2,4,5,6,7,8,9))
SW=dt.datetime(2026,10,25,3); pl=lambda t:t-dt.timedelta(minutes=7 if t<SW else 67); S1=dt.datetime(2026,10,29,12,20)
import re
m=collections.Counter()
for x in open("/srv/desk/a/Factory_files/IT/Machine data/MELDUNGEN_BAZ3_EXPORT.txt"):
    q=re.match(r"(\d{8}) (\d{6})\s+7041",x)
    if q: m[pl(dt.datetime.strptime(q[1]+q[2],"%Y%m%d%H%M%S")).date()]+=1
by=collections.OrderedDict()
for r in L: by.setdefault((pl(r["t"]).date(),"b" if pl(r["t"]).date()==S1.date() and pl(r["t"])>=S1 else "a"),[]).append(r)
fl=dict(V["days"]); sm=[0,0,0]
for i,(k,R) in enumerate(by.items(),5):
    op=[r for r in V["rows"] if r["kind"]=="OP20" and r["prg"]!="WK4639_OP20" and (r["end"].date(),"b" if r["end"].date()==S1.date() and r["end"]>=S1 else "a")==k]
    n7=m[k[0]] if k!=(S1.date(),"a") else 0; sb=sum(r["res"]=="sent back" for r in op); sm=[sm[0]+n7,sm[1]+len(op),sm[2]+sb]
    put(w4,i,[k[0].strftime("%a %d %b").replace(" 0"," ")+({"a":", before service","b":", after service"}[k[1]] if k[0]==S1.date() else ""),round(fl[k],1),"yes" if fl[k]<V["l"] else "no",max(q["head"] for q in R),round(s.mean(q["inlet"] for q in R),1),round(100*sum(q["st"]==2 for q in R)/len(R)),n7,len(op),sb],{2:"0.0",4:"0.0",5:"0.0"})
w4.freeze_panes="B5"; page(w4,rows="4:4")
# ---------------------------------------------------------------- 5 figures
w5=wb.create_sheet("5 Figures"); title(w5,"Every number quoted in the report and in the reply, and where it comes from","Computed by the programs in the scratch folder; nothing typed by hand.")
head(w5,4,["Figure","Value","Computed from","Filter or method"],[58,52,40,70])
for i,(k,f) in enumerate(F.items(),5): put(w5,i,[deg(f["label"]),deg(f["value"]),f["source"],deg(f["filter"])]); [setattr(w5.cell(i,c),"alignment",Alignment(wrap_text=True,vertical="top")) for c in range(1,5)]
w5.freeze_panes="A5"; page(w5,rows="4:4")
wb.properties.creator="Claude"; wb.properties.title="CNC 3 (BAZ3) seat hole, working list, 20 November 2026"
wb.save(OUT); print("written",OUT,"| sheet 1:",len(main),"+",len(later),"+",len(extra),"parts, rows",n0,"to",end,"| sheet 2:",len(V["hp"]),"| sheet 3:",len(V["rows"]),"| sheet 4 totals notices, parts, sent back:",sm,"| figures",len(F))
