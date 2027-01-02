# Computes every number that the reply and the report use, once, and writes them to 10_figures.json. The report is built from that file.
import pandas as pd, numpy as np, json
B = "/srv/desk/ak/Factory_files/"
c = pd.read_csv(B + "Bending press/KANT1_Winkelkorrekturen_Aug-Dez_2026.csv", sep=";", encoding="cp1252", decimal=","); c.columns = ["zeit", "auftrag", "mm", "kN", "oel", "korr"]
c["t"] = pd.to_datetime(c["zeit"], format="%d.%m.%Y %H:%M"); c["day"] = c["t"].dt.normalize(); c["m"] = c["t"].dt.strftime("%Y-%m"); c["d"] = (c["t"] - pd.Timestamp("2026-08-03")).dt.total_seconds() / 86400
s = pd.read_csv(B + "Bending press/Stillstaende_KANT1_KANT2_Aug-Dez_2026.csv", sep=";", encoding="cp1252"); s.columns = ["platz", "beginn", "min", "grund"]; s["t"] = pd.to_datetime(s["beginn"], format="%d.%m.%Y %H:%M"); s["m"] = s["t"].dt.strftime("%Y-%m"); s["hyd"] = s["grund"].str.startswith("01")
ih = pd.read_csv(B + "Maintenance/Instandhaltungsauftraege_2026.csv", sep=";", encoding="cp1252", dtype=str, keep_default_na=False); ih["M"] = ih["Anlage"].str.upper().str.replace(" ", "").replace({"SCHW1": "SCHWEISS1", "KOMPRESSOR2": "KOMPR2", "LACKIER1": "LACK1"})
sap = pd.read_csv(B + "Logistics/SAP_Entnahmen_Ersatzteile_2026.csv", sep=";", encoding="cp1252", dtype=str, keep_default_na=False)
F = {}
def ols(X, y):
    X = np.asarray(X, float); y = np.asarray(y, float); b, *_ = np.linalg.lstsq(X, y, rcond=None); r = y - X @ b; s2 = r @ r / (len(y) - X.shape[1]); return b, np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X))), np.sqrt(s2)
def level(g, kN=800, oil=40): b, se, sd = ols(np.c_[np.ones(len(g)), (g["kN"] - kN) / 1000, (g["oel"] - oil) / 10], g["korr"]); return b, se, sd
F["jobs"] = len(c); F["days"] = int(c["day"].nunique()); F["first_job"], F["last_job"] = c["zeit"].iloc[0], c["zeit"].iloc[-1]
F["months"] = {}
for m, g in c.groupby("m"):
    b, se, sd = level(g); F["months"][m] = dict(n=len(g), raw=g["korr"].mean(), lvl=b[0], force=b[1], force_se=se[1], oil=b[2], oil_se=se[2], at300=b[0] - .5 * b[1], at1500=b[0] + .7 * b[1])
rng = lambda lo, hi: c[(c["t"] >= lo) & (c["t"] < hi)]
for k, lo, hi in [("first_week", "2026-08-03", "2026-08-08"), ("since_dec", "2026-12-01", "2026-12-08"), ("friday", "2026-10-09", "2026-10-10"), ("monday", "2026-10-12", "2026-10-13"), ("w_before", "2026-10-05", "2026-10-10"), ("w_after", "2026-10-12", "2026-10-17"), ("w_nov2", "2026-11-02", "2026-11-07"), ("w_nov30", "2026-11-30", "2026-12-05"), ("w_sep14", "2026-09-14", "2026-09-19")]:
    b, se, sd = level(rng(lo, hi)); F[k] = b[0]; F[k + "_n"] = len(rng(lo, hi)); F[k + "_force"] = b[1]
F["growth_week"] = (F["w_nov30"] - F["w_nov2"]) / 4
K, O, D = (c["kN"] - 800) / 1000, (c["oel"] - 40) / 10, (c["d"] - 63) / 63
smooth = np.c_[np.ones(len(c)), D, D**2, D**3, K, K*D, K*D**2, O, O*D, K*O, K*O*D]
for k, date in [("seal", "2026-10-10"), ("sensor", "2026-09-14")]:
    b, se, sd = ols(np.c_[smooth, (c["t"] >= date).astype(float)], c["korr"]); F["step_" + k] = [b[-1], b[-1] - 1.96 * se[-1], b[-1] + 1.96 * se[-1]]
b0, se0, sd0 = ols(smooth, c["korr"])
t_mm = []
for m, g in c.groupby("m"): b, se, sd = ols(np.c_[np.ones(len(g)), g["kN"], g["oel"], g["mm"]], g["korr"]); t_mm.append(b[3] / se[3])
F["t_thickness"] = [min(t_mm), max(t_mm)]
b, se, sd = ols(np.c_[smooth, c["t"].dt.hour - 13], c["korr"]); F["t_hour"] = b[-1] / se[-1]
h = c["t"].dt.hour; F["oil_h6"] = [c[(h == 6) & (c["m"] == m)]["oel"].mean() for m in ("2026-08", "2026-12")]; F["oil_h20"] = [c[(h == 20) & (c["m"] == m)]["oel"].mean() for m in ("2026-08", "2026-12")]
# control chart
c["adj"] = c["korr"] - smooth @ b0 + np.c_[np.ones(len(c)), D, D**2, D**3] @ b0[:4]; day = c.groupby("day")["adj"].mean(); base = day.iloc[:20]; mr = base.diff().abs().dropna().mean(); cl = base.mean(); ucl, lcl = cl + 2.66 * mr, cl - 2.66 * mr
run = 0; fire = None
for dd, v in day.items():
    run = run + 1 if v > cl else 0
    if run == 8 and fire is None: fire = dd
F["spc"] = dict(cl=cl, ucl=ucl, lcl=lcl, mr=mr, n=20, b_from=str(base.index[0].date()), b_to=str(base.index[-1].date()), first_above=str((day > ucl).idxmax().date()), above=int((day > ucl).sum()), days=len(day), below_lcl_in_base=int((base < lcl).sum()), above_in_base=int((base > ucl).sum()), fire=str(fire.date()), last=day.iloc[-1], ratio=day.iloc[-1] / ucl)
day.to_csv("/srv/desk/ak/scratch/10_daily_level.csv", header=["level_800kN_40C"])
# start values, last 15 working days, centred on Wed 09.12.
days = np.array(sorted(c["day"].unique())); tr = c[c["day"] >= days[-15]]; ref = pd.Timestamp("2026-12-09 13:00"); Xf = lambda g, r: np.c_[np.ones(len(g)), (g["t"] - r).dt.total_seconds() / 86400, (g["kN"] - 800) / 1000, (g["oel"] - 40) / 10]
b, se, sd = ols(Xf(tr, ref), tr["korr"]); F["table"] = {str(k): {str(o): b[0] + b[2] * (k - 800) / 1000 + b[3] * (o - 40) / 10 for o in (32, 40, 48)} for k in (300, 500, 700, 900, 1100, 1300, 1500)}; F["table_from"] = str(pd.Timestamp(days[-15]).date()); F["table_n"] = len(tr); F["morning_gain"] = 1.6 * b[3]
err = []
for i in range(len(days) - 40, len(days) - 3):
    a = c[(c["day"] >= days[i - 15]) & (c["day"] < days[i])]; te = c[(c["day"] >= days[i]) & (c["day"] <= days[i + 3])]; r0 = pd.Timestamp(days[i]); bb = ols(Xf(a, r0), a["korr"])[0]; err += list(te["korr"] - Xf(te, r0) @ bb)
F["table_sd"] = float(np.std(err, ddof=1)); F["table_95"] = float(np.quantile(np.abs(err), .95))
g = c[c["t"] >= "2026-11-16"]; F["heavy_share"] = float((g["kN"] > 1000).mean()); F["heavy_day"] = float((g["kN"] > 1000).sum() / g["day"].nunique())
# stops
wd = {m: len(pd.bdate_range(max(pd.Timestamp(m + "-01"), pd.Timestamp("2026-08-03")), min(pd.Timestamp(m + "-01") + pd.offsets.MonthEnd(0), pd.Timestamp("2026-12-07")))) for m in sorted(s["m"].unique())}
F["stops"] = {p: dict(all=int((s["platz"] == p).sum()), hyd=int(((s["platz"] == p) & s["hyd"]).sum()), hyd_min=int(s[(s["platz"] == p) & s["hyd"]]["min"].sum()), per_day={m: float(((s["platz"] == p) & s["hyd"] & (s["m"] == m)).sum() / n) for m, n in wd.items()}, before=float(((s["platz"] == p) & s["hyd"] & (s["t"] < "2026-10-10")).sum() / 50), after=float(((s["platz"] == p) & s["hyd"] & (s["t"] >= "2026-10-10")).sum() / 41)) for p in ("KANT1", "KANT2")}; F["workdays"] = wd
# orders and stores
F["orders"] = len(ih); F["orders_done"] = int((ih["Status"] == "erledigt").sum()); F["orders_kant1"] = int((ih["M"] == "KANT1").sum()); F["withdrawals"] = len(sap); F["withdrawals_261"] = int(sap["Bewegung"].str.startswith("261").sum())
mat = ih[ih["Material"] != ""]; F["mat_orders"] = len(mat); F["mat_orders_matched"] = int(mat["Auftrag"].isin(sap["Auftrag"]).sum())
ip = ih[ih["Rückgemeldet von"] == "IHPLAN"]; pp = ih[ih["Rückgemeldet von"] != "IHPLAN"]; F["ihplan"] = [int((ip["Plan-Stunden"] == ip["Ist-Stunden"]).sum()), len(ip), int((ip["Ist-Stunden"] == "").sum())]; F["people"] = [int((pp["Plan-Stunden"] == pp["Ist-Stunden"]).sum()), len(pp)]
fil = ih[ih["Arbeit"] == "Ölfilter wechseln"].groupby("M").size().reindex(sorted(ih["M"].unique()), fill_value=0); F["machines"] = len(fil); F["no_oil_filter_2026"] = fil[fil == 0].index.tolist(); F["sap_oilfilter_kant2"] = int((sap["Material"] == "Ölfilter KANT2").sum())
jw = ih[ih["Arbeit"] == "Jahreswartung"].groupby("M").size().reindex(sorted(ih["M"].unique()), fill_value=0); F["no_annual_2026"] = jw[jw == 0].index.tolist()
ih["e"] = pd.to_datetime(ih["Erledigt"], format="%d.%m.%Y"); F["month_done"] = [int((ih["e"].dt.strftime("%Y-%m") == m).sum()) for m in ("2026-08", "2026-09", "2026-10", "2026-11")]
# hours
pts = [("2024-11-12", 6912), ("2025-03-18", 7688), ("2025-09-02", 8731), ("2026-01-21", 9560), ("2026-06-16", 10442), ("2026-09-30", 11018), ("2026-12-07", 11504)]; x = np.array([pd.Timestamp(p[0]).value for p in pts], float); y = np.array([p[1] for p in pts], float); H = lambda d: float(np.interp(pd.Timestamp(d).value, x, y)); inv = lambda v: str(pd.Timestamp(int(np.interp(v, y, x))).date())
F["hours"] = dict(now=11504, seal_old_at_change=H("2026-10-10") - 6912, seal_old_limit=inv(10912), seal_old_aug3=H("2026-08-03") - 6912, seal_new_now=11504 - H("2026-10-10"), seal_if_not=11504 - 6912, oil_now=11504 - 7688, oil_left=11688 - 11504, oil_due=str((pd.Timestamp("2026-12-07") + pd.Timedelta(days=184 / (486 / 68))).date()), filter_old=10442 - 7688, filter_now=11504 - 10442, filter_over=11504 - 11442, filter_limit=inv(11442), filter_at_samples=[H("2026-05-11") - 7688, H("2026-08-17") - 10442, H("2026-11-09") - 10442])
F["offer"] = dict(sum=11240 + 3620, delivery_if_18th=str((pd.Timestamp("2026-12-18") + pd.Timedelta(weeks=6)).date()))
json.dump(F, open("/srv/desk/ak/scratch/10_figures.json", "w"), indent=1, default=float); print(json.dumps(F, indent=1, default=float))
