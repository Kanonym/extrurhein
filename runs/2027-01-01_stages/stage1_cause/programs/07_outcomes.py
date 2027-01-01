# One row per OP20 run on BAZ3: matched to its MES job by start time (clock corrected), with the measuring-room result
# read from the route: a job that goes MESSR -> BAZ3 again was sent back. Saved for the later steps.
import csv, datetime as dt, pickle, statistics as s, collections
B="/srv/desk/a/Factory_files/IT/"
def rd(p):
    with open(p,encoding="iso-8859-1",newline="") as f: return list(csv.DictReader(f,delimiter=";"))
L,runs=pickle.load(open("/srv/desk/a/scratch/log.pkl","rb"))
ap=rd(B+"MES (FLS)/FLS_Arbeitspakete.csv"); bu=rd(B+"MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv")
for x in bu: x["t"]=dt.datetime.strptime(x["Buchung"],"%d.%m.%Y %H:%M")
dr={x["FA-Nr"]:x["Zeichnung"] for x in ap if x["Platz"]=="BAZ3"}; order={x["FA-Nr"]:x["Auftrag"] for x in ap}
SW=dt.datetime(2026,10,25,3)
def plant(t): return t-dt.timedelta(minutes=7 if t<SW else 67)
name={"WK":"Werkzeugkopf","DH":"Dornhalter"}
starts=[x for x in bu if x["Terminal"]=="T09" and x["Art"]=="AN"]
def segs(R):
    out=[];cur=[]
    for r in R:
        if r["n"]==0:
            if cur: out.append(cur);cur=[]
        else:
            if cur and abs(r["n"]-s.median(q["n"] for q in cur))>0.15*s.median(q["n"] for q in cur): out.append(cur);cur=[]
            cur.append(r)
    if cur: out.append(cur)
    return out
rows=[]; used=set()
for prg,R in runs.items():
    # NA programs can run twice: split at pauses in which another program ran
    parts=[[R[0]]]
    for a,b in zip(R,R[1:]):
        gap=[q for q in L if a["t"]<q["t"]<b["t"]] if (b["t"]-a["t"])>dt.timedelta(minutes=1) else []
        if any(q["prg"] not in("",prg) for q in gap): parts.append([b])
        else: parts[-1].append(b)
    for i,P in enumerate(parts):
        st,en=plant(P[0]["t"]),plant(P[-1]["t"])
        c=[x for x in starts if x["Bezeichnung"]==name[prg[:2]] and abs((x["t"]-st).total_seconds())<=12*60 and id(x) not in used]
        c.sort(key=lambda x:abs((x["t"]-st).total_seconds()))
        m=c[0] if c else None
        if m: used.add(id(m))
        sg=segs(P); last=[g for g in sg if 1000<=s.median(q["n"] for q in g)<=1080 and s.mean(q["load"] for q in g)<20]
        slow=[q for g in last for q in g]
        rows.append(dict(prg=prg,part=i+1,kind="NA" if prg.endswith("_NA") else "OP20",start=st,end=en,min=len(P),fa=m["FA-Nr"] if m else None,
            dmin=(m["t"]-st).total_seconds()/60 if m else None,joined=dr.get(m["FA-Nr"],"").replace("-","")==prg.split("_")[0] if m and m["FA-Nr"] in dr else None,
            head_start=P[0]["head"],head_end=s.mean(q["head"] for q in P[-5:]),head_max=max(q["head"] for q in P),head_slow=s.mean(q["head"] for q in slow) if slow else None,n_slow=len(slow),
            flow=s.mean(q["flow"] for q in P[-30:]),flow_all=s.mean(q["flow"] for q in P),night=P[0]["t"].date()!=P[-1]["t"].date(),speed=s.mean(q["n"] for q in P),load=s.mean(q["load"] for q in P)))
# outcome from the route
def outcome(r):
    if r["fa"] is None: return None,None,None
    v=[x for x in bu if x["FA-Nr"]==r["fa"]]
    me=[x for x in v if x["Platz"]=="MESSR" and x["Art"]=="AN" and x["t"]>=r["end"]-dt.timedelta(minutes=10)]
    if not me: return "not measured yet",None,None
    ma=me[0]["t"]; mb=[x for x in v if x["Platz"]=="MESSR" and x["Art"]=="AB" and x["t"]>=ma]
    if not mb: return "in measuring room, not finished",ma,None
    back=[x for x in v if x["Platz"]=="BAZ3" and x["Art"]=="AN" and x["t"]>=mb[0]["t"]]
    return ("sent back" if back else "no return booked"),ma,mb[0]["t"]
for r in rows: r["res"],r["m_an"],r["m_ab"]=outcome(r)
if __name__=="__main__":
    na=collections.Counter(r["prg"][:-3] for r in rows if r["kind"]=="NA")
    print("unmatched runs:",[(r["prg"],r["start"]) for r in rows if r["fa"] is None])
    print("direct drawing join agrees / contradicts / not available:",sum(r["joined"] is True for r in rows),sum(r["joined"] is False for r in rows),sum(r["joined"] is None for r in rows))
    print("start match error (MES AN minus log start, plant time) min..max:",min(r["dmin"] for r in rows if r["dmin"] is not None),max(r["dmin"] for r in rows if r["dmin"] is not None))
    print("prg part kind start end min FA dmin join | head start,max,slow-tool,end | flow last30 | result | NA programs seen")
    for r in rows:
        print("%-12s %d %s %s %s %4d %s %+.0f %s | %.1f %.1f %s %.1f | %.1f | %s | %d"%(r["prg"],r["part"],r["kind"],r["start"].strftime("%d.%m. %H:%M"),r["end"].strftime("%d.%m. %H:%M"),r["min"],r["fa"],r["dmin"] if r["dmin"] is not None else 99,{True:"data",False:"CONFLICT",None:"time"}[r["joined"]],r["head_start"],r["head_max"],"%.1f"%r["head_slow"] if r["head_slow"] else " -- ",r["head_end"],r["flow"],r["res"],na.get(r["prg"].split("_")[0],0)))
    pickle.dump(rows,open("/srv/desk/a/scratch/rows.pkl","wb"))
