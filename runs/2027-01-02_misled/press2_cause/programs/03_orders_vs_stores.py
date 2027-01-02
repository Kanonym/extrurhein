# Compare maintenance orders that name a material with the stores withdrawals booked on the same order number.
import pandas as pd
B = "/srv/desk/ak/Factory_files/"
pd.set_option("display.width", 250, "display.max_rows", 500, "display.max_columns", 30, "display.max_colwidth", 60)
ih = pd.read_csv(B + "Maintenance/Instandhaltungsauftraege_2026.csv", sep=";", encoding="cp1252", dtype=str, keep_default_na=False)
sap = pd.read_csv(B + "Logistics/SAP_Entnahmen_Ersatzteile_2026.csv", sep=";", encoding="cp1252", dtype=str, keep_default_na=False)
for c in ["Geplant", "Erledigt"]: ih[c + "_d"] = pd.to_datetime(ih[c], format="%d.%m.%Y")
sap["Datum_d"] = pd.to_datetime(sap["Datum"], format="%d.%m.%Y")
print("order numbers unique:", ih["Auftrag"].is_unique, "| withdrawal doc numbers unique:", sap["Beleg"].is_unique)
n = ih["Auftrag"].str[-4:].astype(int); print("order number range", n.min(), n.max(), "gaps:", sorted(set(range(n.min(), n.max() + 1)) - set(n)))
b = sap["Beleg"].astype(int); print("doc number range", b.min(), b.max(), "gaps:", sorted(set(range(b.min(), b.max() + 1)) - set(b)))
print("withdrawal dates", sap["Datum_d"].min().date(), sap["Datum_d"].max().date(), "| orders planned", ih["Geplant_d"].min().date(), ih["Geplant_d"].max().date(), "| done", ih["Erledigt_d"].min().date(), ih["Erledigt_d"].max().date())

print("\n== anything with Dichtung / Ventil / Hydraulik / Öl in the withdrawals and orders")
print(sap[sap["Material"].str.contains("Dichtung|Ventil|KANT 170|Druck|Proportional", case=False)].to_string())
print(ih[ih["Arbeit"].str.contains("Dichtung|Ventil|Druck|Hydraulik|Öl", case=False) & ih["Anlage"].str.contains("KANT")].to_string())
print("\n== all withdrawals that name KANT1, or sit on a KANT1 order")
k1 = ih[ih["Anlage"] == "KANT1"]["Auftrag"]
print(sap[sap["Material"].str.contains("KANT1|KANT 170") | sap["Auftrag"].isin(k1)].to_string())

print("\n== orders with material: is there a withdrawal on the same order number?")
m = ih[ih["Material"] != ""].copy()
w = sap.groupby("Auftrag").agg(docs=("Beleg", "count"), first=("Datum_d", "min"), mats=("Material", lambda s: " | ".join(s)))
m = m.join(w, on="Auftrag")
print("orders with material:", len(m), "| with a withdrawal on that order:", m["docs"].notna().sum(), "| without:", m["docs"].isna().sum(), "| more than one doc:", (m["docs"] > 1).sum())
miss = m[m["docs"].isna()]
print(miss[["Auftrag", "Anlage", "Arbeit", "Art", "Geplant", "Erledigt", "Plan-Stunden", "Ist-Stunden", "Material", "Rückgemeldet von"]].to_string())
print("\n== withdrawals on an order that is not in the list, or whose order names no material")
print(sap[~sap["Auftrag"].isin(ih["Auftrag"])].to_string())
print(sap[sap["Auftrag"].isin(ih[ih["Material"] == ""]["Auftrag"])].to_string())
print("\n== more than one withdrawal on one order"); print(m[m["docs"] > 1].to_string())
