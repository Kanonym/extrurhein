# Is the hotter head explained by harder/longer work, or by the lower cooling flow?
# One-lump heat model per minute:  dT = [a*run + b*speed/1000 + c*load + d*running_program_heads]/1 - (T-20)/tau(flow)
# 1. fit on 5-28 Oct (flow about 21) -> 2. predict November with October cooling -> 3. compare with what was measured.
import pickle, numpy as np, datetime as dt, collections
from scipy.optimize import least_squares
L,runs=pickle.load(open("/srv/desk/a/scratch/log.pkl","rb"))
days=collections.OrderedDict()
for r in L: days.setdefault(r["t"].date(),[]).append(r)
def arr(R): 
    return dict(run=np.array([1.0 if (r["st"]==2) else 0.0 for r in R]),n=np.array([r["n"]/1000 for r in R]),load=np.array([r["load"] for r in R]),head=np.array([r["head"] for r in R]),flow=np.array([r["flow"] for r in R]),inl=np.array([r["inlet"] for r in R]),wk=np.array([1.0 if r["prg"].startswith("WK") else 0.0 for r in R]),t=[r["t"] for r in R])
D={d:arr(R) for d,R in days.items()}
def sim(x,A,flow=None):
    a,b,c,w,base,tau0,p=x
    f=A["flow"] if flow is None else np.full(len(A["run"]),flow)
    f=np.maximum(f,1.0)
    T=np.empty(len(f)); T[0]=A["head"][:3].mean()
    k=(1/tau0)*(f/20.83)**p
    q=a*A["run"]+b*A["n"]+c*A["load"]+w*A["wk"]
    for i in range(1,len(f)): 
        gap=(A["t"][i]-A["t"][i-1]).total_seconds()/60
        if gap>5: T[i]=A["head"][i]; continue
        T[i]=T[i-1]+q[i-1]-(T[i-1]-base)*k[i-1]
    return T
oct_=[d for d in D if d<dt.date(2026,10,29)]; nov=[d for d in D if d>=dt.date(2026,10,30)]
def res(x,ds,fixp=None):
    out=[]
    for d in ds:
        y=x if fixp is None else np.r_[x,fixp]
        out.append((sim(y,D[d])-D[d]["head"])[::3])
    return np.concatenate(out)
# October fit, flow exponent not identifiable there -> fixed at 0
r1=least_squares(lambda x:res(x,oct_,0.0),[0.03,0.002,0.0005,0.01,20.5,90.0],x_scale=[0.03,0.01,0.001,0.01,1,50])
x1=np.r_[r1.x,0.0]
print("October fit: run %.4f speed %.4f load %.5f head-type %.4f base %.2f tau %.0f min | RMSE %.2f K over %d points"%(*r1.x,np.sqrt(np.mean(r1.fun**2)),len(r1.fun)))
# November with October cooling
e=np.concatenate([D[d]["head"]-sim(x1,D[d]) for d in nov if d>=dt.date(2026,11,9)])
print("From 9 Nov: measured minus predicted with October cooling: mean %+.2f K, last 2 h of each day mean %+.2f K"%(e.mean(),np.mean([ (D[d]["head"]-sim(x1,D[d]))[-120:].mean() for d in nov if d>=dt.date(2026,11,9)])))
print("day          measured max   predicted max with October cooling   flow mean")
for d in D:
    if d>=dt.date(2026,10,26): print("  ",d,"%8.1f %14.1f %24.1f"%(D[d]["head"].max(),sim(x1,D[d]).max(),D[d]["flow"][D[d]["flow"]>1].mean()))
# full fit with flow-dependent cooling, all days except 29 Oct
alld=[d for d in D if d!=dt.date(2026,10,29)]
r2=least_squares(lambda x:res(x,alld),np.r_[r1.x,0.5],x_scale=[0.03,0.01,0.001,0.01,1,50,0.5])
print("Fit on all days, cooling ~ flow^p: p %.2f tau at 20.8 l/min %.0f min base %.2f | RMSE %.2f K (without flow term: see next line)"%(r2.x[6],r2.x[5],r2.x[4],np.sqrt(np.mean(r2.fun**2))))
r3=least_squares(lambda x:res(x,alld,0.0),r1.x,x_scale=[0.03,0.01,0.001,0.01,1,50])
print("Same fit without any flow term: RMSE %.2f K"%np.sqrt(np.mean(r3.fun**2)))
pickle.dump((x1,r2.x),open("/srv/desk/a/scratch/model.pkl","wb"))
# what would the head have been at the last slow tool with October flow?
rows=pickle.load(open("/srv/desk/a/scratch/rows.pkl","rb")); SW=dt.datetime(2026,10,25,3)
print("\nParts from 9 Nov: head at the last slow tool, measured / modelled with real flow / modelled with 20.8 l/min")
for r in rows:
    if r["kind"]!="OP20" or r["end"]<dt.datetime(2026,11,9) or r["head_slow"] is None: continue
    off=dt.timedelta(minutes=67); d=(r["end"]+off).date(); A=D[d]
    R=[q for q in runs[r["prg"]] if q["t"].date()==d]
    # slow tail
    idx=[i for i,t in enumerate(A["t"]) if R[0]["t"]<=t<=R[-1]["t"] and 1.0<=A["n"][i]<=1.08 and A["load"][i]<20]
    m=A["head"][idx].mean(); a=sim(r2.x,A)[idx].mean(); b=sim(np.r_[r2.x[:6],0.0],A)[idx].mean(); r["cf"]=b
    print("   %-12s %.1f  %.1f  %.1f  %s"%(r["prg"],m,a,b,r["res"]))
