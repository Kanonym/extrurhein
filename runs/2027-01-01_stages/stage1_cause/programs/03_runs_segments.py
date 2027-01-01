# Cuts the BAZ3 log into program runs and, inside each run, into spindle-speed segments (a tool change = speed 0).
import csv, datetime as dt, glob, statistics as s, collections, pickle
B="/srv/desk/a/Factory_files/IT/Machine data/"
f=lambda v: float(v.replace(",","."))
L=[]
for p in sorted(glob.glob(B+"BAZ3_LOG_2026_KW*.csv")):
    for x in csv.DictReader(open(p,encoding="iso-8859-1",newline=""),delimiter=";"):
        L.append(dict(t=dt.datetime.strptime(x["ZEIT"],"%d.%m.%Y %H:%M:%S"),prg=x["PRG"],st=int(x["ST"]),n=f(x["AI_016"]),load=f(x["AI_017"]),head=f(x["AI_018"]),inlet=f(x["AI_021"]),flow=f(x["AI_022"])))
runs=collections.OrderedDict()
for r in L:
    if r["prg"]: runs.setdefault(r["prg"],[]).append(r)
def segs(R):
    out=[];cur=[]
    for r in R:
        if r["n"]==0:
            if cur: out.append(cur);cur=[]
        else:
            # split as well when the speed jumps by more than 15 %
            if cur and abs(r["n"]-s.median(q["n"] for q in cur))>0.15*s.median(q["n"] for q in cur):
                out.append(cur);cur=[]
            cur.append(r)
    if cur: out.append(cur)
    return out
if __name__=="__main__":
    for k,R in runs.items():
        sg=segs(R)
        # pauses inside the run (other rows between)
        print("%-12s %s -> %s n=%3d st=%s flow %.1f head start %.1f end %.1f max %.1f"%(k,R[0]["t"].strftime("%d.%m. %H:%M"),R[-1]["t"].strftime("%d.%m. %H:%M"),len(R),dict(collections.Counter(r["st"] for r in R)),s.mean(r["flow"] for r in R),R[0]["head"],R[-1]["head"],max(r["head"] for r in R)))
        print("     "+" | ".join("%s %dmin n%d L%.0f H%.1f-%.1f"%(g[0]["t"].strftime("%H:%M"),len(g),round(s.median(q["n"] for q in g),-1),s.mean(q["load"] for q in g),g[0]["head"],g[-1]["head"]) for g in sg))
    pickle.dump((L,runs),open("/srv/desk/a/scratch/log.pkl","wb"))
