# Is there a sign of a damaged spindle? Compare spindle load at the same speed before the service and since 9 Nov.
import pickle, statistics as s, datetime as dt, collections
L,runs=pickle.load(open("/srv/desk/a/scratch/log.pkl","rb"))
A=[r for r in L if r["st"]==2 and r["n"]>0 and r["t"]<dt.datetime(2026,10,29)]; B=[r for r in L if r["st"]==2 and r["n"]>0 and r["t"]>=dt.datetime(2026,11,9) and r["prg"].endswith("OP20")]
c=lambda r:(round(r["n"],-2))
ka=collections.defaultdict(list); kb=collections.defaultdict(list)
for r in A: ka[c(r)].append(r["load"])
for r in B: kb[c(r)].append(r["load"])
print("speed   load before (n)      load from 9 Nov (n)   difference")
for k in sorted(ka):
    if len(ka[k])>200 and len(kb[k])>100: print("%5d   %5.1f (%4d)        %5.1f (%4d)        %+.1f"%(k,s.mean(ka[k]),len(ka[k]),s.mean(kb[k]),len(kb[k]),s.mean(kb[k])-s.mean(ka[k])))
# flow right before and after the log gap on 5 Nov, and day by day after the service
g=[r for r in L if dt.datetime(2026,11,5,9,48)<=r["t"]<=dt.datetime(2026,11,5,10,18)]; h=[r for r in L if dt.datetime(2026,11,5,12,41)<=r["t"]<=dt.datetime(2026,11,5,13,11)]
print("log gap 5 Nov: flow 30 min before %.2f, 30 min after %.2f; head %.1f -> %.1f"%(s.mean(r["flow"] for r in g),s.mean(r["flow"] for r in h),g[-1]["head"],h[0]["head"]))
# how fast does the flow fall, per production day, in three stretches
d=collections.OrderedDict()
for r in L:
    if r["st"]!=9 and r["flow"]>1: d.setdefault(r["t"].date(),[]).append(r["flow"])
D=[(k,s.mean(v)) for k,v in d.items()]
def slope(a,b):
    x=[v for k,v in D if a<=k<=b]; n=len(x); m=(n-1)/2; y=s.mean(x); return sum((i-m)*(v-y) for i,v in enumerate(x))/sum((i-m)**2 for i in range(n)),n
for a,b in ((dt.date(2026,10,5),dt.date(2026,10,28)),(dt.date(2026,10,30),dt.date(2026,11,6)),(dt.date(2026,11,9),dt.date(2026,11,20))): print("flow slope %s to %s: %+.2f l/min per production day (n=%d)"%(a,b,*slope(a,b)))
