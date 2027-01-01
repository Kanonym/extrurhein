# MES: every booking of the head/holder jobs, one line per FA, plus the odd T09/BAZ1 pair and the drawing lookup.
import csv, datetime as dt, collections
B="/srv/desk/a/Factory_files/IT/MES (FLS)/"
def rd(p):
    with open(p,encoding="iso-8859-1",newline="") as f: return list(csv.DictReader(f,delimiter=";"))
ap=rd(B+"FLS_Arbeitspakete.csv"); bu=rd(B+"FLS_Buchungen_20261005_20261120_ohne_Personal.csv")
dr={x["FA-Nr"]:(x["Auftrag"],x["Zeichnung"]) for x in ap}
for x in bu: x["t"]=dt.datetime.strptime(x["Buchung"],"%d.%m.%Y %H:%M")
by=collections.OrderedDict()
for x in bu: by.setdefault(x["FA-Nr"],[]).append(x)
print("FA in bookings",len(by),"of which in work packages",sum(1 for k in by if k in dr))
print("\nT09 bookings that are not on BAZ3:"); 
for x in bu:
    if x["Terminal"]=="T09" and x["Platz"]!="BAZ3": print("  ",x["Buchung"],x["FA-Nr"],x["Bezeichnung"],x["Platz"],x["Art"],x["Terminal"],dr.get(x["FA-Nr"]))
print("\nFA that touch BAZ3, full route:")
for k,v in by.items():
    if any(x["Platz"]=="BAZ3" for x in v):
        print(k,v[0]["Bezeichnung"],dr.get(k,("-","-")),"  ".join("%s %s %s"%(x["t"].strftime("%d.%m. %H:%M"),x["Platz"],x["Art"]) for x in v))
