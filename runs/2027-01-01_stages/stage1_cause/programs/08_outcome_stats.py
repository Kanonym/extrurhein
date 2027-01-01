# Which condition separates the parts that were sent back from the parts that were not?
import pickle, statistics as s, itertools, math, collections, datetime as dt
from scipy.stats import fisher_exact, mannwhitneyu
rows=pickle.load(open("/srv/desk/a/scratch/rows.pkl","rb"))
SRV=dt.datetime(2026,10,29,10,10)
op=[r for r in rows if r["kind"]=="OP20"]
for r in op: r["T"]=r["head_slow"] if r["head_slow"] is not None else r["head_end"]
meas=[r for r in op if r["res"] in("sent back","no return booked")]
print("OP20 runs",len(op),"with a finished measurement",len(meas),"sent back",sum(r["res"]=="sent back" for r in meas))
print("no result:",[(r["prg"],r["fa"],r["res"]) for r in op if r not in meas])
pre=[r for r in meas if r["end"]<SRV]; mid=[r for r in meas if SRV<=r["end"]<dt.datetime(2026,11,9)]; post=[r for r in meas if r["end"]>=dt.datetime(2026,11,9)]
for n,g in (("before service 29 Oct",pre),("29 Oct to 6 Nov",mid),("from 9 Nov",post)):
    b=[r for r in g if r["res"]=="sent back"]
    print("%-24s n=%2d sent back=%2d | T at last tool: mean %.1f min %.1f max %.1f | heads %d/%d holders %d/%d"%(n,len(g),len(b),s.mean(r["T"] for r in g),min(r["T"] for r in g),max(r["T"] for r in g),
      sum(r["prg"][:2]=="WK" for r in b),sum(r["prg"][:2]=="WK" for r in g),sum(r["prg"][:2]=="DH" for r in b),sum(r["prg"][:2]=="DH" for r in g)))
print("\nAll parts finished from 9 Nov, sorted by head temperature at the last slow tool:")
for r in sorted(post,key=lambda r:r["T"]): print("   %.2f  %-12s %s %s end %s flow %.1f night-split %s"%(r["T"],r["prg"],r["fa"],r["res"],r["end"].strftime("%d.%m. %H:%M"),r["flow"],r["night"]))
print("\nHottest parts before 9 Nov:")
for r in sorted(pre+mid,key=lambda r:-r["T"])[:8]: print("   %.2f  %-12s %s %s end %s"%(r["T"],r["prg"],r["fa"],r["res"],r["end"].strftime("%d.%m. %H:%M")))
def table(g,f):
    a=sum(1 for r in g if f(r) and r["res"]=="sent back"); b=sum(1 for r in g if f(r) and r["res"]!="sent back")
    c=sum(1 for r in g if not f(r) and r["res"]=="sent back"); d=sum(1 for r in g if not f(r) and r["res"]!="sent back")
    return a,b,c,d,fisher_exact([[a,b],[c,d]],alternative="two-sided")[1]
def auc(g,key):
    x=[r[key] for r in g if r["res"]=="sent back"]; y=[r[key] for r in g if r["res"]!="sent back"]
    return sum((p>q)+0.5*(p==q) for p in x for q in y)/(len(x)*len(y))
for th in (29.5,29.9,29.95,30.0,30.1,30.5,31.0):
    print("threshold T>=%.2f  from 9 Nov: hot back/ok, cool back/ok, Fisher p ="%th,table(post,lambda r:r["T"]>=th)," | all parts:",table(meas,lambda r:r["T"]>=th)[:4])
print("\nOther splits, parts from 9 Nov (back/ok in group, back/ok outside, Fisher p):")
for r in post:
    r["h"]=r["end"].hour+r["end"].minute/60; r["hours_since_start"]=r["h"]-6; r["rise"]=r["T"]-r["head_start"]; r["day"]=(r["end"]-dt.datetime(2026,11,9)).total_seconds()/86400
print("  die head vs holder     ",table(post,lambda r:r["prg"][:2]=="WK"))
print("  finished in late shift ",table(post,lambda r:r["h"]>=14))
print("  finished before 09:00  ",table(post,lambda r:r["h"]<9))
print("  over-night job         ",table(post,lambda r:r["night"]))
print("  run longer than 250 min",table(post,lambda r:r["min"]>250))
for k,n in (("T","head temperature at last slow tool"),("h","clock time at the end"),("min","program minutes"),("flow","flow in last 30 min"),("speed","mean speed"),("load","mean load"),("rise","rise from start to last tool"),("day","calendar day")):
    a=auc(post,k); print("  AUC %-36s %.2f"%(n,a))
# within part type
for t in ("WK","DH"):
    g=[r for r in post if r["prg"][:2]==t]; print("  within",t,"n",len(g),"T of sent back",sorted(round(r["T"],1) for r in g if r["res"]=="sent back"),"T of ok",sorted(round(r["T"],1) for r in g if r["res"]!="sent back"))
pickle.dump((op,meas,pre,mid,post),open("/srv/desk/a/scratch/groups.pkl","wb"))
