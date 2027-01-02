# Every maintenance order and every stores withdrawal that touches the two bending presses, plus profile of both files.
import pandas as pd, re
B = "/srv/desk/ak/Factory_files/"
pd.set_option("display.width", 250, "display.max_rows", 500, "display.max_columns", 30, "display.max_colwidth", 60)
ih = pd.read_csv(B + "Maintenance/Instandhaltungsauftraege_2026.csv", sep=";", encoding="cp1252", dtype=str, keep_default_na=False)
sap = pd.read_csv(B + "Logistics/SAP_Entnahmen_Ersatzteile_2026.csv", sep=";", encoding="cp1252", dtype=str, keep_default_na=False)
print("orders", ih.shape, "| withdrawals", sap.shape)
print(ih.columns.tolist()); print(sap.columns.tolist())
print("\n-- Anlage values as written"); print(ih["Anlage"].value_counts().to_string())
print("\n-- Status"); print(ih["Status"].value_counts(dropna=False).to_string())
print("\n-- Art"); print(ih["Art"].value_counts(dropna=False).to_string())
print("\n-- Rückgemeldet von"); print(ih["Rückgemeldet von"].value_counts(dropna=False).to_string())
print("\n-- Arbeit"); print(ih["Arbeit"].value_counts(dropna=False).to_string())
print("\n-- Material"); print(ih["Material"].value_counts(dropna=False).to_string())
k = ih[ih["Anlage"].str.upper().str.replace(r"[\s\-_]", "", regex=True).str.contains("KANT")]
print("\n-- all orders on any bending press:", len(k)); print(k.to_string())
print("\n\n-- withdrawals: Bewegung"); print(sap["Bewegung"].value_counts().to_string())
print("\n-- withdrawals: Menge"); print(sap["Menge"].value_counts().to_string())
print("\n-- withdrawals: Lagerort"); print(sap["Lagerort"].value_counts().to_string())
print("\n-- withdrawals: Material"); print(sap["Material"].value_counts().to_string())
