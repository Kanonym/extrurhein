# a) Does the result depend on which tool bores the seat hole?  b) Shift or temperature?  c) Rework runs.
# d) What is on the machine right now and how long until its last tool?  e) How fast does the head cool when the spindle stands?
import pickle, statistics as s, datetime as dt, collections, numpy as np
L,runs=pickle.load(open("/srv/desk/a/scratch/log.pkl","rb")); rows=pickle.load(open("/srv/desk/a/scratch/rows.pkl","rb"))
SW=dt.datetime(2026,10,25,3); N9=dt.datetime(2026,11,9)
def plant(t): return t-dt.timedelta(minutes=7 if t<SW else 67)
op=[r for r in rows if r["kind"]=="OP20" and r["res"] in("sent back","no return booked")]
def auc(g,f):
    x=[f(r) for r in g if r["res"]=="sent back" and f(r) is not None]; y=[f(r) for r in g if r["res"]!="sent back" and f(r) is not None]
    return sum((p>q)+0.5*(p==q) for p in x for q in y)/(len(x)*len(y)),len(x),len(y)
def seg_mean(r,cond):
    R=runs[r["prg"]]; v=[q["head"] for q in R if cond(q)]; return s.mean(v) if v else None
post=[r for r in op if r["end"]>=N9]
defs={"last slow tool (about 1,040 rpm, load below 20 %)":lambda r:r["head_slow"] if r["head_slow"] else r["head_end"],
 "last 5 minutes of the program":lambda r:r["head_end"],
 "light finishing at 6,400 rpm and faster (load below 16 %)":lambda r:seg_mean(r,lambda q:q["n"]>6200 and 0<q["load"]<16),
 "semi-finishing 2,500 to 6,800 rpm (load 17 % and more)":lambda r:seg_mean(r,lambda q:2400<q["n"]<7000 and q["load"]>=17),
 "roughing (below 1,800 rpm, load above 35 %)":lambda r:seg_mean(r,lambda q:0<q["n"]<1800 and q["load"]>35),
 "highest value in the program":lambda r:r["head_max"]}
print("a) how well the head temperature separates sent back from not (1.0 = perfect, 0.5 = no better than chance), parts from 9 Nov")
for k,f in defs.items():
    a,n1,n2=auc(post,f); print("   %-62s %.2f  (%d back, %d ok)"%(k,a,n1,n2))
print("b) by shift, parts from 9 Nov, head at last tool >=30.0 vs below")
T=defs["last slow tool (about 1,040 rpm, load below 20 %)"]
for n,f in (("finished 06-14 h",lambda r:r["end"].hour<14),("finished 14-22 h",lambda r:r["end"].hour>=14)):
    g=[r for r in post if f(r)]
    print("   %s  hot: %d back of %d | cooler: %d back of %d"%(n,sum(T(r)>=30 and r["res"]=="sent back" for r in g),sum(T(r)>=30 for r in g),sum(T(r)<30 and r["res"]=="sent back" for r in g),sum(T(r)<30 for r in g)))
na=[r for r in rows if r["kind"]=="NA"]
print("c) rework runs",len(na),"minutes",sum(r["min"] for r in na),"= hours %.1f"%(sum(r["min"] for r in na)/60),"| parts",len({r["fa"] for r in na}))
for n,f in (("hot >=30.0",lambda r:T(r)>=30),("below 30.0",lambda r:T(r)<30)):
    g=[r for r in na if f(r)]; print("   ",n,"runs",len(g),collections.Counter(r["res"] for r in g),[(r["prg"],r["part"],round(T(r),1),r["res"]) for r in g])
tot=sum(1 for q in L if q["st"]==2 and plant(q["t"])>=dt.datetime(2026,11,10)); print("    share of BAZ3 running minutes since 10 Nov that were rework: %.0f%%"%(100*sum(r["min"] for r in na)/tot))
print("d) now: program",L[-1]["prg"],"since",plant(runs[L[-1]["prg"]][0]["t"]),"last row",plant(L[-1]["t"]),"head",L[-1]["head"],"flow",L[-1]["flow"])
def first_fast(R): return next(q["t"] for q in R if q["n"]>2400)
def first_slow(R):
    idx=[i for i,q in enumerate(R) if 1000<=q["n"]<=1080 and q["load"]<20]; 
    # start of the final block of slow rows
    if not idx: return None
    i=idx[-1]
    while i>0 and (R[i-1]["n"]==0 or (1000<=R[i-1]["n"]<=1080 and R[i-1]["load"]<20)): i-=1
    return R[i]["t"] if R[i]["n"] else R[i+1]["t"]
w=[]
for r in op:
    R=runs[r["prg"]]
    if r["prg"][:2]!="WK" or r["night"]: continue
    a,b=first_fast(R),first_slow(R)
    if b: w.append((b-a).total_seconds()/60)
R=runs["WK4639_OP20"]; a=plant(first_fast(R))
print("   heads in one day, n",len(w),": minutes from first fast tool to the last slow tool: min %.0f  quartiles %.0f %.0f %.0f  max %.0f"%(min(w),*np.percentile(w,[25,50,75]),max(w)))
print("   WK4639 first fast tool at",a,"-> last slow tool expected between",a+dt.timedelta(minutes=min(w)),"and",a+dt.timedelta(minutes=max(w)),"median",a+dt.timedelta(minutes=float(np.median(w))))
print("   has a light finishing tool (>6,200 rpm, load<16) started yet?",any(q["n"]>6200 and 0<q["load"]<16 for q in R[-60:]), [ (plant(q["t"]).strftime("%H:%M"),q["n"],q["load"]) for q in R[-5:]])
w2=[]
for r in op:
    Rr=runs[r["prg"]]
    if r["prg"][:2]!="WK" or r["night"]: continue
    f=[q["t"] for q in Rr if q["n"]>6200 and 0<q["load"]<16]
    f=[q["t"] for i,q in enumerate(Rr) if q["n"]>6200 and i+5<len(Rr) and s.mean(z["load"] for z in Rr[i:i+5])<15]
    if f: w2.append((f[0]-first_fast(Rr)).total_seconds()/60)
print("   minutes from first fast tool to first light finishing tool: min %.0f median %.0f max %.0f -> %s to %s"%(min(w2),np.median(w2),max(w2),a+dt.timedelta(minutes=min(w2)),a+dt.timedelta(minutes=max(w2))))
print("e) idle cooling, November (spindle stands, state 1): start, minutes, from -> to")
i=0; cool=[]
while i<len(L):
    if L[i]["st"]==1 and L[i]["t"]>=dt.datetime(2026,11,9):
        j=i
        while j+1<len(L) and L[j+1]["st"]==1 and (L[j+1]["t"]-L[j]["t"]).seconds<=60: j+=1
        m=(L[j]["t"]-L[i]["t"]).total_seconds()/60
        if m>=35 and L[i]["head"]>29: print("   ",plant(L[i]["t"]),"%3.0f min  %.1f -> %.1f"%(m,L[i]["head"],L[j]["head"])); cool.append([q["head"] for q in L[i:j+1]])
        i=j+1
    else: i+=1
x1,x2=pickle.load(open("/srv/desk/a/scratch/model.pkl","rb")); tau=x2[5]/((11.2/20.83)**x2[6]); base=x2[4]
print("   model: time constant at 11.2 l/min %.0f min; from 32.7 to 28.5 C: %.0f min"%(tau,tau*np.log((32.7-base)/(28.5-base))))
