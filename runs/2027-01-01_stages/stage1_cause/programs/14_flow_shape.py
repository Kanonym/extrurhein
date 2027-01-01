# Does the flow fall while the machine runs, or also while it stands (nights, weekends)? Is there a jump at any other moment?
import pickle, statistics as s, datetime as dt, collections
L,runs=pickle.load(open("/srv/desk/a/scratch/log.pkl","rb"))
d=collections.OrderedDict()
for r in L:
    if r["t"]>=dt.datetime(2026,10,29,13,27): d.setdefault(r["t"].date(),[]).append(r)
K=list(d); within=[]; across=[]; we=[]
for i,k in enumerate(K):
    v=[r["flow"] for r in d[k]]; a,b=s.mean(v[:60]),s.mean(v[-60:]); within.append(b-a)
    if i:
        p=[r["flow"] for r in d[K[i-1]]]; j=a-s.mean(p[-60:]); (we if (k-K[i-1]).days>1 else across).append(j)
    print(k,"first hour %.2f last hour %.2f change in the day %+.2f"%(a,b,b-a),"" if not i else "jump from the evening before %+.2f"%j)
print("sum of changes inside the days %.1f | over nights %.1f (%d) | over weekends %.1f (%d)"%(sum(within),sum(across),len(across),sum(we),len(we)))
# flow while cutting and while standing: is the sensor reading tied to the spindle?
a=[r["flow"] for r in L if r["t"]>=dt.datetime(2026,11,9) and r["st"]==2]; b=[r["flow"] for r in L if r["t"]>=dt.datetime(2026,11,9) and r["st"]==1]
print("from 9 Nov: flow with program running %.2f (n=%d), standing %.2f (n=%d)"%(s.mean(a),len(a),s.mean(b),len(b)))
