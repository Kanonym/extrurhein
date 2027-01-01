# Profiles every source file: rows, window, gaps, duplicates, codes. Reads only, changes nothing.
import csv, collections, datetime as dt, glob, os, re
B="/srv/desk/a/Factory_files/IT"
def rd(p,enc="iso-8859-1"):
    with open(p,encoding=enc,newline="") as f: return list(csv.DictReader(f,delimiter=";"))
# ---- machine log
rows=[]
for p in sorted(glob.glob(B+"/Machine data/BAZ3_LOG_2026_KW*.csv")):
    r=rd(p); 
    t=[dt.datetime.strptime(x["ZEIT"],"%d.%m.%Y %H:%M:%S") for x in r]
    gaps=[(a,b,int((b-a).total_seconds()/60)) for a,b in zip(t,t[1:]) if (b-a)!=dt.timedelta(minutes=1)]
    print(os.path.basename(p),"rows",len(r),"first",t[0],"last",t[-1],"gaps",len(gaps))
    for g in gaps: print("    gap",g[0],"->",g[1],g[2],"min")
    for x,tt in zip(r,t):
        x["t"]=tt; rows.append(x)
print("total rows",len(rows))
print("ST values",collections.Counter(x["ST"] for x in rows))
print("blank cells by column",{k:sum(1 for x in rows if x[k]=="") for k in rows[0] if k!="t"})
print("programs, in order of first use:")
first=collections.OrderedDict()
for x in rows:
    k=x["PRG"]
    if k not in first: first[k]=[x["t"],x["t"],0]
    first[k][1]=x["t"]; first[k][2]+=1
for k,v in first.items(): print("   %-14s first %s last %s minutes %d"%(k or "(empty)",v[0],v[1],v[2]))
# ---- MES
ap=rd(B+"/MES (FLS)/FLS_Arbeitspakete.csv"); bu=rd(B+"/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv")
print("\nwork packages rows",len(ap),"orders",sorted(set(x["Auftrag"] for x in ap)),"FA",len(set(x["FA-Nr"] for x in ap)))
print("routing patterns", collections.Counter(tuple(y["Platz"] for y in ap if y["FA-Nr"]==fa) for fa in sorted(set(x["FA-Nr"] for x in ap))).most_common())
t=[dt.datetime.strptime(x["Buchung"],"%d.%m.%Y %H:%M") for x in bu]
print("bookings rows",len(bu),"first",min(t),"last",max(t),"sorted",t==sorted(t))
print("Platz",collections.Counter(x["Platz"] for x in bu)); print("Art",collections.Counter(x["Art"] for x in bu)); print("Terminal/Platz",collections.Counter((x["Terminal"],x["Platz"]) for x in bu))
print("Bezeichnung",collections.Counter(x["Bezeichnung"] for x in bu))
print("duplicate booking rows",[k for k,v in collections.Counter(tuple(x.values()) for x in bu).items() if v>1])
