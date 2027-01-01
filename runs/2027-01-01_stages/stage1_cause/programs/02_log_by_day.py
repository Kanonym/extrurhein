# Machine log by day and around the service window. BAZ3 clock as written in the file, nothing shifted.
import csv, datetime as dt, glob, statistics as s, collections
B="/srv/desk/a/Factory_files/IT/Machine data/"
f=lambda v: float(v.replace(",","."))
L=[]
for p in sorted(glob.glob(B+"BAZ3_LOG_2026_KW*.csv")):
    for x in csv.DictReader(open(p,encoding="iso-8859-1",newline=""),delimiter=";"):
        L.append((dt.datetime.strptime(x["ZEIT"],"%d.%m.%Y %H:%M:%S"),x["PRG"],int(x["ST"]),f(x["AI_016"]),f(x["AI_017"]),f(x["AI_018"]),f(x["AI_021"]),f(x["AI_022"])))
days=collections.OrderedDict()
for r in L: days.setdefault(r[0].date(),[]).append(r)
print("day        n    run%  flow_mean flow_min flow_max | head_first head_max head_mean_run | inlet_mean | speed_mean_run load_mean_run")
for d,R in days.items():
    run=[r for r in R if r[2]==2 and r[3]>0]
    fl=[r[7] for r in R]
    print(d,"%4d"%len(R),"%5.1f"%(100*sum(1 for r in R if r[2]==2)/len(R)),"%8.2f %8.1f %8.1f"%(s.mean(fl),min(fl),max(fl)),"| %6.1f %8.1f %8.2f"%(R[0][5],max(r[5] for r in R),s.mean(r[5] for r in run)),"| %6.2f"%s.mean(r[6] for r in R),"| %8.0f %6.1f"%(s.mean(r[3] for r in run),s.mean(r[4] for r in run)))
print("\nservice rows (ST=9)")
sv=[r for r in L if r[2]==9]
print("first",sv[0]); print("last",sv[-1]); print("n",len(sv))
i0=L.index(sv[0]); i1=L.index(sv[-1])
for r in L[i0-15:i0+25]: print("  ",r)
print("  ...")
for r in L[i1-25:i1+40]: print("  ",r)
