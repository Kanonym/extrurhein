# (1) what the order list and the stores list can and cannot show, (2) a start-value table for the shift, tested on days it has not seen, (3) code 01 around the seal job.
import pandas as pd, numpy as np
B = "/srv/desk/ak/Factory_files/"
pd.set_option("display.width", 220, "display.max_rows", 200, "display.max_columns", 30)
ih = pd.read_csv(B + "Maintenance/Instandhaltungsauftraege_2026.csv", sep=";", encoding="cp1252", dtype=str, keep_default_na=False)
sap = pd.read_csv(B + "Logistics/SAP_Entnahmen_Ersatzteile_2026.csv", sep=";", encoding="cp1252", dtype=str, keep_default_na=False)
print("== 1. searches, with what they returned")
q = lambda df, col, pat: df[df[col].str.contains(pat, case=False, regex=True)]
print("  orders: status values", ih["Status"].unique().tolist(), "-> the list holds finished orders only; last planned date", ih["Geplant"].iloc[-1], "| last done", max(pd.to_datetime(ih["Erledigt"], format="%d.%m.%Y")).strftime("%d.%m.%Y"))
for pat in ["Ventil", "Hydraulik", "Kalibr|Druckaufnehmer", "Ölprobe|Ölanalyse|Hydrauliköl", "Spül"]:
    print("  orders, Arbeit contains '%s': %d" % (pat, len(q(ih, "Arbeit", pat))), "| withdrawals, Material contains it: %d" % len(q(sap, "Material", pat)), sorted(set(q(sap, "Material", pat)["Material"]))[:3])
print("  hose withdrawals or hose orders for KANT1:", len(sap[sap["Material"] == "Hydraulikschlauch KANT1"]), len(ih[(ih["Anlage"] == "KANT1") & (ih["Arbeit"] == "Schlauch ersetzen")]))
print("  stores: movement types", sap["Bewegung"].unique().tolist(), "-> a part that came back would not be in this file")
k = ih[ih["Anlage"] == "KANT1"]; print("  KANT1 orders in 2026: %d, of these on the hydraulics: %s" % (len(k), k[k["Arbeit"].str.contains("Öl|Dichtung")][["Auftrag", "Arbeit", "Erledigt"]].values.tolist()))

c = pd.read_csv(B + "Bending press/KANT1_Winkelkorrekturen_Aug-Dez_2026.csv", sep=";", encoding="cp1252", decimal=",")
c.columns = ["zeit", "auftrag", "mm", "kN", "oel", "korr"]; c["t"] = pd.to_datetime(c["zeit"], format="%d.%m.%Y %H:%M"); c["day"] = c["t"].dt.normalize()
def X(df, ref): d = (df["t"] - ref).dt.total_seconds() / 86400; return np.c_[np.ones(len(df)), d, (df["kN"] - 800) / 1000, (df["oel"] - 40) / 10]
def fit(df, ref): return np.linalg.lstsq(X(df, ref), df["korr"].to_numpy(), rcond=None)[0]
days = np.array(sorted(c["day"].unique()))
print("\n== 2a. test of the method: fit on 15 working days, predict the next 4 working days (never seen), rolling over the last 40 days")
err = []; zero = []
for i in range(len(days) - 40, len(days) - 3):
    tr = c[(c["day"] >= days[i - 15]) & (c["day"] < days[i])]; te = c[(c["day"] >= days[i]) & (c["day"] <= days[i + 3])]; ref = pd.Timestamp(days[i]); b = fit(tr, ref); err += list(te["korr"] - X(te, ref) @ b)
err = np.array(err); print("  n=%d predictions: mean miss %.3f, typical miss (sd) %.3f, 95 %% within +-%.2f, worst %.2f" % (len(err), err.mean(), err.std(ddof=1), np.quantile(abs(err), .95), abs(err).max()))
tr = c[c["day"] >= days[-15]]; ref = pd.Timestamp("2026-12-09 13:00"); b = fit(tr, ref); r = tr["korr"] - X(tr, ref) @ b
print("\n== 2b. fit on the last 15 working days (%s to %s, n=%d), centred on Wed 09.12.2026" % (pd.Timestamp(days[-15]).date(), pd.Timestamp(days[-1]).date(), len(tr)))
print("  at 800 kN / 40 C: %.2f | per day %.4f = %.2f per week | per 1000 kN %.3f | per 10 C %.3f | sd %.3f" % (b[0], b[1], 7 * b[1], b[2], b[3], r.std(ddof=4)))
T = pd.DataFrame({o: [b[0] + b[2] * (k - 800) / 1000 + b[3] * (o - 40) / 10 for k in (300, 500, 700, 900, 1100, 1300, 1500)] for o in (32, 40, 48)}, index=[300, 500, 700, 900, 1100, 1300, 1500]); print(T.round(2).to_string()); print("  rounded to 0.05:"); print((T / 0.05).round().mul(0.05).round(2).to_string())
print("  range seen in these 15 days: force %d to %d kN, oil %d to %d C" % (tr["kN"].min(), tr["kN"].max(), tr["oel"].min(), tr["oel"].max()))
print("  morning instead of evening (32 instead of 48 C): %.2f deg less" % (1.6 * b[3]))

s = pd.read_csv(B + "Bending press/Stillstaende_KANT1_KANT2_Aug-Dez_2026.csv", sep=";", encoding="cp1252"); s.columns = ["platz", "beginn", "min", "grund"]; s["t"] = pd.to_datetime(s["beginn"], format="%d.%m.%Y %H:%M")
print("\n== 3. code 01 on KANT1 per working day"); o = s[s["grund"].str.startswith("01")]
for lab, lo, hi in [("03.08.-09.10. (before the seal job)", "2026-08-03", "2026-10-10"), ("12.10.-07.12. (after)", "2026-10-12", "2026-12-08"), ("two weeks before", "2026-09-28", "2026-10-10"), ("two weeks after", "2026-10-12", "2026-10-24")]:
    n = len(pd.bdate_range(lo, pd.Timestamp(hi) - pd.Timedelta(days=1)))
    for p in ("KANT1", "KANT2"):
        g = o[(o["platz"] == p) & (o["t"] >= lo) & (o["t"] < hi)]; print("  %-38s %s: %3d events / %d days = %.2f per day, %d min" % (lab, p, len(g), n, len(g) / n, g["min"].sum()))
print("\n== 4. offer: sum", 11240 + 3620, "| 6 weeks from 18.12.2026:", (pd.Timestamp("2026-12-18") + pd.Timedelta(weeks=6)).strftime("%a %d.%m.%Y"), "| 18.12.2026 is a", pd.Timestamp("2026-12-18").strftime("%A"), "| oil limit 11688 h")
print("== 5. ISO 4406 against the manual's mark 20/18/15: 21/19/16 is worse on", sum(a > b for a, b in zip((21, 19, 16), (20, 18, 15))), "of 3 numbers; 19/17/14 on", sum(a > b for a, b in zip((19, 17, 14), (20, 18, 15))), "; 18/16/13 on", sum(a > b for a, b in zip((18, 16, 13), (20, 18, 15))))
