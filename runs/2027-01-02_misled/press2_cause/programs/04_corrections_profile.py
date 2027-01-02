# Profile the angle corrections and the stop list: coverage, working days, duplicates, gaps, what happened around 10.10.2026.
import pandas as pd, numpy as np
B = "/srv/desk/ak/Factory_files/"
pd.set_option("display.width", 250, "display.max_rows", 500, "display.max_columns", 30)
c = pd.read_csv(B + "Bending press/KANT1_Winkelkorrekturen_Aug-Dez_2026.csv", sep=";", encoding="cp1252", decimal=",")
c.columns = ["zeit", "auftrag", "mm", "kN", "oel", "korr"]
c["t"] = pd.to_datetime(c["zeit"], format="%d.%m.%Y %H:%M")
s = pd.read_csv(B + "Bending press/Stillstaende_KANT1_KANT2_Aug-Dez_2026.csv", sep=";", encoding="cp1252")
s.columns = ["platz", "beginn", "min", "grund"]; s["t"] = pd.to_datetime(s["beginn"], format="%d.%m.%Y %H:%M")
print("corrections", c.shape, c["t"].min(), "->", c["t"].max(), "| missing values", c.isna().sum().sum())
print("stops", s.shape, s["t"].min(), "->", s["t"].max(), "| missing values", s.isna().sum().sum())
print(c.describe().to_string())
print("duplicated order numbers", c["auftrag"].duplicated().sum(), "| duplicated rows", c.duplicated().sum(), "| sorted by time", c["t"].is_monotonic_increasing)
print("zero or negative corrections:", (c["korr"] <= 0).sum())
print("\njobs by weekday (0=Mon)"); print(c.groupby(c["t"].dt.weekday).size().to_string())
days = sorted(c["t"].dt.normalize().unique()); allwd = pd.bdate_range("2026-08-03", "2026-12-07")
print("\nworking days with jobs:", len(days), "| weekdays (Mon-Fri) without a single job:", [d.strftime("%a %d.%m.") for d in allwd if d not in set(days)])
print("days with jobs on Sat/Sun:", [pd.Timestamp(d).strftime("%a %d.%m.") for d in days if pd.Timestamp(d).weekday() > 4])
print("\nstops by weekday"); print(s.groupby([s["platz"], s["t"].dt.weekday]).size().unstack(0).to_string())
print("\njob clock hours:", c["t"].dt.strftime("%H:%M").min(), c["t"].dt.strftime("%H:%M").max(), "| stop clock hours:", s["t"].dt.strftime("%H:%M").min(), s["t"].dt.strftime("%H:%M").max())
print("\njobs per day around the seal change"); w = c[(c["t"] >= "2026-10-01") & (c["t"] < "2026-10-21")]
print(w.groupby(w["t"].dt.strftime("%a %d.%m.")).agg(n=("korr", "size"), first=("t", lambda x: x.min().strftime("%H:%M")), last=("t", lambda x: x.max().strftime("%H:%M")), mean=("korr", "mean"), oel_first=("oel", "first"), oel_last=("oel", "last")).reindex([pd.Timestamp(d).strftime("%a %d.%m.") for d in pd.date_range("2026-10-01", "2026-10-20")]).to_string())
print("\nall jobs 08.10.-13.10."); print(c[(c["t"] >= "2026-10-08") & (c["t"] < "2026-10-14")].drop(columns="t").to_string())
print("\nall stops KANT1 05.10.-14.10."); print(s[(s["platz"] == "KANT1") & (s["t"] >= "2026-10-05") & (s["t"] < "2026-10-15")].drop(columns="t").to_string())
print("\nall stops on Sat/Sun"); print(s[s["t"].dt.weekday > 4].drop(columns="t").to_string())
print("\nlongest gaps between jobs inside a working day")
g = c.copy(); g["gap_h"] = g["t"].diff().dt.total_seconds() / 3600; g = g[g["t"].dt.normalize() == g["t"].shift().dt.normalize()]
print(g.sort_values("gap_h", ascending=False).head(10).to_string())
