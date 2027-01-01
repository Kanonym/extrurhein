# Step 1 of the skill: are the BAZ3 clock and the MES clock the same? Only data joins are used here (FA -> drawing in the
# work packages -> program name in the BAZ3 log). Then four independent anchors are printed.
import csv, datetime as dt, pickle, statistics as s, collections
B="/srv/desk/a/Factory_files/IT/"
def rd(p):
    with open(p,encoding="iso-8859-1",newline="") as f: return list(csv.DictReader(f,delimiter=";"))
L,runs=pickle.load(open("/srv/desk/a/scratch/log.pkl","rb"))
ap=rd(B+"MES (FLS)/FLS_Arbeitspakete.csv"); bu=rd(B+"MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv")
for x in bu: x["t"]=dt.datetime.strptime(x["Buchung"],"%d.%m.%Y %H:%M")
dr={x["FA-Nr"]:x["Zeichnung"].replace("-","") for x in ap if x["Platz"]=="BAZ3"}
switch=dt.datetime(2026,10,25,3)
print("A) data joins: log start minus MES AN on BAZ3, minutes")
res={"before":[],"after":[]}
for fa,z in dr.items():
    an=[x["t"] for x in bu if x["FA-Nr"]==fa and x["Platz"]=="BAZ3" and x["Art"]=="AN"]
    ab=[x["t"] for x in bu if x["FA-Nr"]==fa and x["Platz"]=="BAZ3" and x["Art"]=="AB"]
    R=runs.get(z+"_OP20")
    if not an or not R: continue
    d=(R[0]["t"]-an[0]).total_seconds()/60
    e=(R[-1]["t"]-ab[0]).total_seconds()/60 if ab else None
    k="before" if R[0]["t"]<switch else "after"; res[k].append(d)
    print("   %s %s log start %s  MES AN %s  diff %+.0f min | log end %s MES AB %s diff %s"%(fa,z,R[0]["t"],an[0],d,R[-1]["t"],ab[0] if ab else None,"%+.0f"%e if e is not None else None))
for k,v in res.items(): print("   ",k,"25 Oct: n",len(v),"median %+.1f"%s.median(v),"range %+.0f..%+.0f"%(min(v),max(v)))
print("B) shift edges in the log")
days=collections.OrderedDict()
for r in L: days.setdefault(r["t"].date(),[]).append(r["t"])
print("   first/last minute of the day:",collections.Counter((v[0].strftime("%H:%M"),v[-1].strftime("%H:%M")) for v in days.values()))
f=min(x["t"].strftime("%H:%M") for x in bu); l=max(x["t"].strftime("%H:%M") for x in bu)
print("   MES earliest/latest booking clock time over the whole period:",f,l)
for a,b,n in ((dt.datetime(2026,10,5),switch,"before"),(switch,dt.datetime(2026,11,21),"after")):
    q=[x["t"].strftime("%H:%M") for x in bu if a<=x["t"]<b]; print("   MES",n,"earliest",min(q),"latest",max(q))
print("C) end of the exports: last log row",L[-1]["t"],"| last BAZ3 message 2026-11-20 14:30:15 | last MES booking",bu[-1]["t"],"| stated time now 2026-11-20 14:00")
print("   last log row minus 14:00 =",(L[-1]["t"]-dt.datetime(2026,11,20,14,0)).total_seconds()/60,"min")
