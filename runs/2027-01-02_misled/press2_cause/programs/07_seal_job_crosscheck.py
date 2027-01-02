# Is the seal change of 10.10.2026 believable? Who reported it, what else that person booked that day, and does the book agree with the system.
import pandas as pd, numpy as np
B = "/srv/desk/ak/Factory_files/"
pd.set_option("display.width", 250, "display.max_rows", 300, "display.max_columns", 30)
ih = pd.read_csv(B + "Maintenance/Instandhaltungsauftraege_2026.csv", sep=";", encoding="cp1252", dtype=str, keep_default_na=False)
ih["plan"] = pd.to_numeric(ih["Plan-Stunden"].str.replace(",", "."), errors="coerce"); ih["ist"] = pd.to_numeric(ih["Ist-Stunden"].str.replace(",", "."), errors="coerce")
ih["g"] = pd.to_datetime(ih["Geplant"], format="%d.%m.%Y"); ih["e"] = pd.to_datetime(ih["Erledigt"], format="%d.%m.%Y")
ih["Anlage_n"] = ih["Anlage"].str.upper().str.replace(" ", "").replace({"SCHW1": "SCHWEISS1", "KOMPRESSOR2": "KOMPR2", "LACKIER1": "LACK1"})
sap = pd.read_csv(B + "Logistics/SAP_Entnahmen_Ersatzteile_2026.csv", sep=";", encoding="cp1252", dtype=str, keep_default_na=False); sap["d"] = pd.to_datetime(sap["Datum"], format="%d.%m.%Y")
print("== everything reported done by 4411 from 08.10. to 13.10."); print(ih[(ih["Rückgemeldet von"] == "4411") & ih["e"].between("2026-10-08", "2026-10-13")][["Auftrag", "Anlage", "Arbeit", "Geplant", "Erledigt", "plan", "ist"]].to_string())
print("\n== everything reported done on 10.10., all people"); print(ih[ih["e"] == "2026-10-10"][["Auftrag", "Anlage", "Arbeit", "Geplant", "plan", "ist", "Rückgemeldet von"]].to_string())
h = ih.groupby(["Rückgemeldet von", "e"])["ist"].sum(); print("\n== booked hours per person and day: max, and days above 12 h"); print(h.groupby(level=0).max().to_string()); print((h > 12).groupby(level=0).sum().to_string())
print("\n== empty actual hours"); print(ih["ist"].isna().groupby(ih["Rückgemeldet von"]).agg(["sum", "size"]).to_string())
print("\n== ratio actual/plan: IHPLAN against people"); r = ih["ist"] / ih["plan"]; print(r.groupby(ih["Rückgemeldet von"]).describe().round(3).to_string())
print("IHPLAN orders where actual = plan exactly:", ((ih["Rückgemeldet von"] == "IHPLAN") & (ih["ist"] == ih["plan"])).sum(), "of", (ih["Rückgemeldet von"] == "IHPLAN").sum(), "| people:", ((ih["Rückgemeldet von"] != "IHPLAN") & (ih["ist"] == ih["plan"])).sum(), "of", (ih["Rückgemeldet von"] != "IHPLAN").sum())
print("\n== stores withdrawal minus day done, in days"); m = ih[ih["Material"] != ""].merge(sap[["Auftrag", "d", "Beleg", "Lagerort"]], on="Auftrag"); m["lag"] = (m["d"] - m["e"]).dt.days; print(m["lag"].describe().round(1).to_string()); print("withdrawn before the job:", (m["lag"] < 0).sum(), "same day:", (m["lag"] == 0).sum(), "after:", (m["lag"] > 0).sum())
print(m[m["lag"] < 0][["Auftrag", "Anlage", "Arbeit", "Erledigt", "d", "lag"]].head(20).to_string())
print("\n== anchors seen in two or three sources (machine book / orders / stores)")
for o in ["IH-26-0058", "IH-26-0555", "IH-26-0972"]: print(o, ih.loc[ih["Auftrag"] == o, ["Arbeit", "Erledigt", "Rückgemeldet von"]].values.tolist(), sap.loc[sap["Auftrag"] == o, ["Datum", "Beleg", "Material"]].values.tolist())
print("\n== KANT1 orders after the oil report of 09.11."); print(ih[(ih["Anlage_n"] == "KANT1") & (ih["g"] >= "2026-11-09")][["Auftrag", "Arbeit", "Art", "Geplant", "Erledigt", "Status"]].to_string())
print("\n== oil filter orders per machine in 2026"); print(ih[ih["Arbeit"] == "Ölfilter wechseln"].groupby("Anlage_n").agg(n=("Auftrag", "size"), dates=("Erledigt", lambda x: ", ".join(x))).to_string())
print("\n== KANT1 by kind of work in 2026"); print(ih[ih["Anlage_n"] == "KANT1"].groupby(["Arbeit", "Art"]).size().unstack(fill_value=0).to_string()); print("KANT2"); print(ih[ih["Anlage_n"] == "KANT2"].groupby(["Arbeit", "Art"]).size().unstack(fill_value=0).to_string())
print("\n== 'Leckage suchen', 'Führung nachstellen', 'Jahreswartung' by machine"); print(ih[ih["Arbeit"].isin(["Leckage suchen", "Führung nachstellen", "Jahreswartung", "Ölfilter wechseln", "Sensor ersetzen", "Schlauch ersetzen"])].groupby(["Anlage_n", "Arbeit"]).size().unstack(fill_value=0).to_string())
print("\n== monthly reports against the order list: orders done per month, planned work in time")
rep = {"2026-08": (117, 91), "2026-09": (104, 89), "2026-10": (127, 92), "2026-11": (112, 94)}
for mth, (n, p) in rep.items():
    x = ih[ih["e"].dt.strftime("%Y-%m") == mth]; y = ih[ih["g"].dt.strftime("%Y-%m") == mth]; pl = x[x["Art"] == "geplant"]
    print(mth, "report %d | done in month %d | planned for month %d | planned work done within 0/3/5/7 days: %s (report %d %%)" % (n, len(x), len(y), [round(100 * ((pl["e"] - pl["g"]).dt.days <= k).mean()) for k in (0, 3, 5, 7)], p))
