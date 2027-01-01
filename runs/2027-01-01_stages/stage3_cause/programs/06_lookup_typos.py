# Two reports whose drawing number has no BAZ3 program: what do orders, bookings and dates say?
from common import *
pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
c = load_cmm(); co = load_cooi(); f = load_fls(); d = load_log(); mb = load_mb51()
co["FA"] = "FA-" + co["Auftrag"].str[-6:]
progs = set(d.PRG.str.replace(r"^([A-Z]{2})(\d{4})_.*$", r"\1-\2", regex=True))
first = c[(c.suffix == "") & (c.kind != "Kopfflansch")]
print("WK/DH reports with no program in the BAZ3 log:", sorted(set(first.part) - progs))
print("BAZ3 programs (OP20) with no report:", sorted(p for p in progs - set(first.part) if p))
for p in ["WK-4682", "WK-4628", "DH-3364", "DH-3346", "DH-3433"]:
    print("\n==", p)
    print(" reports:", c[c.part == p][["pdf", "fa", "tmeas", "y"]].to_dict("records"))
    o = co[co.Zeichnung == p]; print(" orders:", o[["FA", "Materialkurztext", "Zeichnung", "Kundenauftrag", "Eckstarttermin", "Eckendtermin", "Systemstatus"]].to_dict("records"))
    for fa in o.FA: print(f[f["FA-Nr"] == fa][["Buchung", "Platz", "Art"]].to_string(index=False, header=False))
print("\nFA-204590 in orders:", co[co.FA == "FA-204590"][["FA", "Zeichnung"]].to_dict("records"))
# does the FA number on every report belong to the drawing number on it?
m = c[c.fa.notna()].merge(co[["FA", "Zeichnung"]], left_on="fa", right_on="FA", how="left")
print("\nreports whose FA number belongs to another drawing:"); print(m[m.part != m.Zeichnung][["pdf", "fa", "Zeichnung"]].to_string(index=False))
# time check for reports without FA number: does the measuring booking (MESSR AB) of that order match the report time?
m2 = c.copy(); m2["zn"] = m2.part.replace({"WK-4682": "WK-4628", "DH-3364": "DH-3346"})
m2 = m2.merge(co[["FA", "Zeichnung"]], left_on="zn", right_on="Zeichnung", how="left")
ms = f[(f.Platz == "MESSR")]
def nearest(r):
    q = ms[(ms["FA-Nr"] == r.FA) & (ms.Art == "AB")]
    if q.empty: return None
    i = (q.t - r.tmeas).abs().idxmin(); return (q.t[i] - r.tmeas).total_seconds() / 60
m2["ab_minus_report"] = m2.apply(nearest, axis=1)
print("\nreport time against MESSR 'AB' booking of the same order, minutes:"); print(m2.ab_minus_report.describe().round(1).to_string())
print(m2[(m2.ab_minus_report.abs() > 5) | m2.ab_minus_report.isna()][["pdf", "FA", "tmeas", "ab_minus_report"]].to_string(index=False))
