# FA-205432 is booked on BAZ1, but at terminal T09. Where was it really machined?
import csv, datetime as dt, pickle
B="/srv/desk/a/Factory_files/IT/"
def rd(p):
    with open(p,encoding="iso-8859-1",newline="") as f: return list(csv.DictReader(f,delimiter=";"))
L,runs=pickle.load(open("/srv/desk/a/scratch/log.pkl","rb"))
bu=rd(B+"MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv")
for x in bu: x["t"]=dt.datetime.strptime(x["Buchung"],"%d.%m.%Y %H:%M")
print("All bookings on BAZ1 or at T09/T07, 9 to 11 Nov (MES time):")
for x in bu:
    if dt.datetime(2026,11,9)<=x["t"]<dt.datetime(2026,11,12) and (x["Platz"] in("BAZ1",) or x["Terminal"] in("T07","T09")):
        print("  ",x["Buchung"],x["FA-Nr"],x["Bezeichnung"],"Platz",x["Platz"],x["Art"],x["Terminal"])
R=runs["WK4625_OP20"]
print("WK4625_OP20 in the BAZ3 log:",R[0]["t"],"->",R[-1]["t"],"= plant time",R[0]["t"]-dt.timedelta(minutes=67),"->",R[-1]["t"]-dt.timedelta(minutes=67),"minutes",len(R))
print("What else ran on BAZ3 between 15:30 and 21:48 plant time on 10 Nov:",sorted({r["prg"] for r in L if dt.datetime(2026,11,10,15,30)<=r["t"]-dt.timedelta(minutes=67)<=dt.datetime(2026,11,10,21,48)}))
print("BAZ1 fault 4417 on 10 Nov: 14:31:02 to 16:06:20 (feed locked)")
bau=sorted({x["Bezeichnung"] for x in bu if x["Platz"]=="BAZ1"})
print("Part names ever booked on BAZ1:",bau,"| Werkzeugkopf on BAZ1:",[(x["Buchung"],x["FA-Nr"],x["Terminal"]) for x in bu if x["Platz"]=="BAZ1" and x["Bezeichnung"] in("Werkzeugkopf","Dornhalter")])
