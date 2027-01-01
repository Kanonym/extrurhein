# Control charts (individuals chart, moving range) for the two things the machine measures. Baseline = before the service.
import pickle, statistics as s, datetime as dt, collections
L,runs=pickle.load(open("/srv/desk/a/scratch/log.pkl","rb")); rows=pickle.load(open("/srv/desk/a/scratch/rows.pkl","rb"))
SW=dt.datetime(2026,10,25,3)
def plant(t): return t-dt.timedelta(minutes=7 if t<SW else 67)
def imr(base):
    cl=s.mean(base); mr=s.mean(abs(a-b) for a,b in zip(base,base[1:])); sg=mr/1.128; return cl,cl+3*sg,cl-3*sg,sg
def run8(v,cl):
    k=0;side=0
    for i,x in enumerate(v):
        z=1 if x>cl else -1
        k=k+1 if z==side else 1; side=z
        if k==8: return i
    return None
# 1 flow per day (service minutes left out)
d=collections.OrderedDict()
for r in L:
    if r["st"]!=9 and r["flow"]>1:
        p=plant(r["t"]); key=(p.date(),"after service" if p>=dt.datetime(2026,10,29,12,19) and p.date()==dt.date(2026,10,29) else "")
        d.setdefault(key,[]).append(r["flow"])
v=[(k,s.mean(x)) for k,x in d.items()]
base=[x for k,x in v if k[0]<dt.date(2026,10,29)]
cl,u,l,sg=imr(base)
print("1) spindle cooling flow, daily mean, l/min | basis: individuals chart, %d production days 5-28 Oct"%len(base))
print("   centre line %.2f  UCL %.2f  LCL %.2f  sigma %.2f"%(cl,u,l,sg))
print("   baseline points outside limits:",[(str(k[0]),round(x,2)) for k,x in v if k[0]<dt.date(2026,10,29) and not l<=x<=u])
out=[(str(k[0])+" "+k[1],round(x,2)) for k,x in v if k[0]>=dt.date(2026,10,29) and not l<=x<=u]
print("   points outside limits from 29 Oct: %d of %d, first: %s"%(len(out),sum(k[0]>=dt.date(2026,10,29) for k,x in v),out[0]))
print("   run rule (8 in a row on one side): first completed at",(lambda i: str(v[i][0][0]) if i is not None else "none")(run8([x for k,x in v],cl)))
n=len(base); xs=list(range(n)); mx=s.mean(xs); sl=sum((a-mx)*(b-cl) for a,b in zip(xs,base))/sum((a-mx)**2 for a in xs)
rs=[b-(cl+sl*(a-mx)) for a,b in zip(xs,base)]; se=(sum(r*r for r in rs)/(n-2)/sum((a-mx)**2 for a in xs))**.5
print("   drift before the service: %+.3f l/min per production day, t = %.1f (that is %+.1f over the 18 days)"%(sl,sl/se,sl*(n-1)))
b4=[r["flow"] for r in L if dt.datetime(2026,10,29,6,0)<=plant(r["t"])<dt.datetime(2026,10,29,10,10)]; a1=[r["flow"] for r in L if dt.datetime(2026,10,29,12,20)<=plant(r["t"])<dt.datetime(2026,10,29,13,20)]
print("   29 Oct: morning before service mean %.2f (n=%d) | first hour after %.2f (n=%d) | step %.2f l/min = %.0f %%"%(s.mean(b4),len(b4),s.mean(a1),len(a1),s.mean(a1)-s.mean(b4),100*(s.mean(a1)/s.mean(b4)-1)))
last=[r["flow"] for r in L if plant(r["t"]).date()==dt.date(2026,11,20)]
print("   today mean %.2f | against centre line %.0f %% | against the hour after the service %.0f %%"%(s.mean(last),100*(s.mean(last)/cl-1),100*(s.mean(last)/s.mean(a1)-1)))
# 2 head temperature at the last slow tool, parts started and finished on the same day
op=[r for r in rows if r["kind"]=="OP20" and not r["night"] and r["fa"]]
T=lambda r:r["head_slow"] if r["head_slow"] else r["head_end"]
fin=[r for r in op if r["prg"]!="WK4639_OP20"]
base=[T(r) for r in fin if r["end"]<dt.datetime(2026,10,29,10,10)]
cl,u,l,sg=imr(base)
print("2) spindle head temperature at the last tool, C | basis: individuals chart, %d same-day parts before the service"%len(base))
print("   centre line %.2f  UCL %.2f  LCL %.2f  sigma %.2f"%(cl,u,l,sg))
print("   baseline points outside limits:",[(r["prg"],round(T(r),2)) for r in fin if r["end"]<dt.datetime(2026,10,29,10,10) and not l<=T(r)<=u])
o=[r for r in fin if r["end"]>=dt.datetime(2026,10,29,12,20) and T(r)>u]
print("   above UCL since the service: %d of %d same-day parts, first: %s %s %.1f"%(len(o),sum(r["end"]>=dt.datetime(2026,10,29,12,20) for r in fin),o[0]["prg"],o[0]["end"],T(o[0])))
seq=[r for r in fin if r["end"]>=dt.datetime(2026,10,29,12,20)]; i=run8([T(r) for r in seq],cl); print("   run rule (8 in a row on one side) since the service: completed with",(seq[i]["prg"],str(seq[i]["end"])) if i is not None else "none")
print("3) seat hole position: no measured value in any file -> chart cannot be computed")
