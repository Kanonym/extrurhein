# Checks that could point somewhere else: measuring room, other machines, orders/revisions, messages, loads, morning start.
import csv, datetime as dt, pickle, statistics as s, collections, re
B="/srv/desk/a/Factory_files/IT/"
def rd(p):
    with open(p,encoding="iso-8859-1",newline="") as f: return list(csv.DictReader(f,delimiter=";"))
L,runs=pickle.load(open("/srv/desk/a/scratch/log.pkl","rb")); rows=pickle.load(open("/srv/desk/a/scratch/rows.pkl","rb"))
ap=rd(B+"MES (FLS)/FLS_Arbeitspakete.csv"); bu=rd(B+"MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv")
for x in bu: x["t"]=dt.datetime.strptime(x["Buchung"],"%d.%m.%Y %H:%M")
N9=dt.datetime(2026,11,9)
# 1. Loops after measuring, by the machine that made the part
by=collections.OrderedDict()
for x in bu: by.setdefault(x["FA-Nr"],[]).append(x)
cnt=collections.Counter(); loops=[]
for fa,v in by.items():
    last=None; seen=set()
    for x in v:
        if x["Art"]!="AN": continue
        if x["Platz"]=="MESSR":
            if last: cnt[(last,"before 9 Nov" if x["t"]<N9 else "from 9 Nov","measured")]+=1
            m=True; prev=last; seen.add("M")
        elif x["Platz"] in("BAZ1","BAZ3","DZ2","ROBSW"):
            mach="BAZ3" if x["Terminal"]=="T09" else x["Platz"]
            if "M" in seen and prev==mach:
                cnt[(mach,"before 9 Nov" if x["t"]<N9 else "from 9 Nov","returned to same machine")]+=1; loops.append((fa,mach,x["Buchung"]))
            last=mach
print("1) measured after machine / came back to the same machine after measuring")
for m in ("BAZ3","BAZ1","DZ2","ROBSW"):
    for p in ("before 9 Nov","from 9 Nov"): print("   %-6s %-13s measured %3d  returned %2d"%(m,p,cnt[(m,p,"measured")],cnt[(m,p,"returned to same machine")]))
print("   loops:",loops)
# 2. Work packages with BAZ3: order, drawing, run yet?
done={r["prg"].split("_")[0]:r for r in rows if r["kind"]=="OP20"}
print("2) BAZ3 work packages per order")
for o in sorted({x["Auftrag"] for x in ap}):
    d=[x["Zeichnung"] for x in ap if x["Auftrag"]==o and x["Platz"]=="BAZ3"]
    print("   ",o,[(z,(done[z.replace("-","")]["res"]) if z.replace("-","") in done else "not run") for z in d])
# 3. Messages per code before/after
for m in ("BAZ3","BAZ1"):
    c=collections.defaultdict(list)
    for l in open(B+"Machine data/MELDUNGEN_%s_EXPORT.txt"%m):
        g=re.match(r"(\d{8}) (\d{6})\s+(\d{4})\s+(.*)",l)
        if g: c[g[3]].append((dt.datetime.strptime(g[1]+g[2],"%Y%m%d%H%M%S"),re.sub(r"\s+"," ",g[4].strip())))
    print("3) messages",m)
    for k,v in sorted(c.items()):
        b=[q for q in v if q[0]<dt.datetime(2026,10,29)]; mi=[q for q in v if dt.datetime(2026,10,29)<=q[0]<N9]; a=[q for q in v if q[0]>=N9]
        print("   %s %-55s 5-28 Oct %3d | 29 Oct-8 Nov %3d | from 9 Nov %3d | first %s last %s"%(k,v[0][1][:55],len(b),len(mi),len(a),v[0][0],v[-1][0]))
    if m=="BAZ3": print("   7041 by day:",dict(collections.Counter(q[0].strftime("%d.%m.") for q in c["7041"])),"total",len(c["7041"])); print("   T14 dates",[q[0].strftime("%d.%m. %H:%M") for q in c["6002"]]); print("   5204 dates",[q[0].strftime("%d.%m.") for q in c["5204"]]); print("   3310 dates",[q[0].strftime("%d.%m.") for q in c["3310"]])
# 4. Flow at the moment of each 7041
t={r["t"].replace(second=0):r for r in L}
c=[]
for l in open(B+"Machine data/MELDUNGEN_BAZ3_EXPORT.txt"):
    g=re.match(r"(\d{8}) (\d{6})\s+7041",l)
    if g:
        q=dt.datetime.strptime(g[1]+g[2],"%Y%m%d%H%M%S").replace(second=0); c.append((q,t[q]["flow"] if q in t else None))
print("4) flow when 7041 fired: first",c[0],"highest",max(x[1] for x in c if x[1] is not None),"| lowest flow before first message",min(r["flow"] for r in L if r["t"]<c[0][0] and r["st"]!=9),"| first minute below 16.5:",next(r["t"] for r in L if r["st"]!=9 and r["flow"]<16.5),"| first minute below 16.0:",next(r["t"] for r in L if r["st"]!=9 and r["flow"]<16.0))
# 5. Morning start of the head, inlet temperature, speed and load
days=collections.OrderedDict()
for r in L: days.setdefault(r["t"].date(),[]).append(r)
g={"5-28 Oct":[d for d in days if d<dt.date(2026,10,29)],"30 Oct-6 Nov":[d for d in days if dt.date(2026,10,29)<d<dt.date(2026,11,9)],"from 9 Nov":[d for d in days if d>=dt.date(2026,11,9)]}
for k,ds in g.items():
    st=[s.mean(q["head"] for q in days[d][:3]) for d in ds]; run=[q for d in ds for q in days[d] if q["st"]==2 and q["n"]>0]
    print("5) %-13s first head temperature of the day mean %.1f (%.1f..%.1f) | inlet mean %.2f min %.1f max %.1f | speed %.0f load %.1f max load %.1f | running %.0f%% of minutes | flow mean %.2f"%(k,s.mean(st),min(st),max(st),s.mean(q["inlet"] for d in ds for q in days[d]),min(q["inlet"] for d in ds for q in days[d]),max(q["inlet"] for d in ds for q in days[d]),s.mean(q["n"] for q in run),s.mean(q["load"] for q in run),max(q["load"] for q in run),100*sum(1 for d in ds for q in days[d] if q["st"]==2)/sum(len(days[d]) for d in ds),s.mean(q["flow"] for d in ds for q in days[d])))
