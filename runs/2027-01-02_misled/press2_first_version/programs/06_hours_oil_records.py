"""06 - Running hours against the manual, oil cleanliness, and how well the written records agree with each other."""
from common import *
import openpyxl

print("--- A. Running hours")
wb = openpyxl.load_workbook(PRESS / "Maschinenbuch_KANT1.xlsx")
log = [(pd.to_datetime(r[0], format="%d.%m.%Y"), r[1], r[2]) for r in wb.active.iter_rows(min_row=2, values_only=True)]
L = pd.DataFrame(log, columns=["date", "h", "entry"])
NOW_H, NOW_D = 11504, pd.Timestamp("2026-12-07")
print(L.to_string(index=False)); print("today's note 07.12.2026:", NOW_H)
seal_h = int(L.loc[L.entry.str.contains("Dichtungssatz"), "h"].iloc[0]); oil_h = int(L.loc[L.entry.str.contains("Hydrauliköl"), "h"].iloc[0])
filt_h = int(L.loc[L.entry.str.contains("Ölfilter"), "h"].iloc[0])
print("seals: last entry in the log book at", seal_h, "h -> run", NOW_H - seal_h, "h, interval 4000 h, overdue by", NOW_H - seal_h - 4000, "h; due at", seal_h + 4000, "h")
print("oil: last changed at", oil_h, "h -> run", NOW_H - oil_h, "h, interval 4000 h, left", 4000 - (NOW_H - oil_h), "h")
print("oil filter: last log entry at", filt_h, "h -> run", NOW_H - filt_h, "h, interval 1000 h, overdue by", NOW_H - filt_h - 1000, "h")
pts = pd.concat([L[["date", "h"]], pd.DataFrame({"date": [NOW_D], "h": [NOW_H]})])
def hours_at(d): return float(np.interp(pd.Timestamp(d).value, [x.value for x in pts.date], pts.h))
def date_at(h): return pd.Timestamp(int(np.interp(h, pts.h, [x.value for x in pts.date])))
print("seal limit", seal_h + 4000, "h was passed about", date_at(seal_h + 4000).date())
print("filter limit", filt_h + 1000, "h was passed about", date_at(filt_h + 1000).date())
print("hours on 03.08.:", round(hours_at("2026-08-03")), "-> seals had run", round(hours_at("2026-08-03") - seal_h), "h; on 02.10.:", round(hours_at("2026-10-02")), "-> seals had run", round(hours_at("2026-10-02") - seal_h), "h")
print("running hours per calendar day between log entries:")
p = pts.reset_index(drop=True)
for n in range(1, len(p)):
    dd = (p.date[n] - p.date[n - 1]).days
    print("  ", p.date[n - 1].date(), "->", p.date[n].date(), p.h[n] - p.h[n - 1], "h in", dd, "days =", round((p.h[n] - p.h[n - 1]) / dd, 2), "h/day")

print("\n--- B. Oil samples (ISO 4406: one code step up = up to twice as many particles)")
wb = openpyxl.load_workbook(MAINT / "Oelanalysen_KANT1_2026.xlsx")
S = pd.DataFrame([r for r in wb.active.iter_rows(min_row=2, values_only=True)], columns=[c.value for c in wb.active[1]])
S["d"] = pd.to_datetime(S["Probe vom"], format="%d.%m.%Y")
lim = (20, 18, 15)
a = angles()
for _, r in S.iterrows():
    c = tuple(int(x) for x in r["Reinheit ISO 4406"].split("/"))
    near = a[(a.day >= r.d - pd.Timedelta(days=3)) & (a.day <= r.d + pd.Timedelta(days=3))]["corr"]
    print(r["Probe vom"], c, "worse than 20/18/15:", any(x > y for x, y in zip(c, lim)), "| steps against May:", [x - y for x, y in zip(c, (18, 16, 13))], "| mean correction that week:", round(near.mean(), 2) if len(near) else "no angle log yet", "| lab:", r["Bewertung Labor"])
print("May to November: 3 code steps on every size = factor", 2 ** 3)
print("first day above 0.5 deg at any bend:", a[a["corr"] > 0.5].t.min(), "| weekly mean first above 0.5:", a.set_index("t")["corr"].resample("W").mean().loc[lambda x: x > 0.5].index[0].date())

print("\n--- C. Log book against the order system, 2026, KANT1")
o = orders(); k = o[o.asset == "KANT1"]
for _, r in L[L.date >= "2026-01-01"].iterrows():
    m = k[(k.done - r.date).abs() <= pd.Timedelta(days=7)]
    print(r.date.date(), "|", r.entry, "| orders within 7 days:", m[["order", "work", "done", "by"]].astype(str).agg(" ".join, axis=1).tolist())
print("KANT1 orders completed 01.01.-30.09.:", int((k.done <= "2026-09-30").sum()), "| log book entries in the same time, without the closing line:", int(((L.date >= "2026-01-01") & (L.date < "2026-09-30")).sum()))
print("KANT1 oil filter changes in the order system:", k[k.work == "Ölfilter wechseln"][["order", "done", "by"]].astype(str).agg(" ".join, axis=1).tolist())
f2 = pd.Timestamp("2026-05-11"); print("hours at the filter change of 11.05. in the system (interpolated):", round(hours_at(f2)), "-> run since:", round(NOW_H - hours_at(f2)))
print("KANT1 leak searches:", k[k.work == "Leckage suchen"][["order", "kind", "done", "act_h", "by"]].astype(str).agg(" ".join, axis=1).tolist())
print("leak searches since 11.11. on KANT1:", int((k[k.work == "Leckage suchen"].done >= "2026-11-11").sum()), "| all machines in the same time:", o[(o.work == "Leckage suchen") & (o.done >= "2026-11-11")].asset.value_counts().to_dict())
print("orders on KANT1 that name the valve, the oil change or a transducer:", int(k.work.str.contains("entil|Hydrauliköl|ruckauf").sum()))

print("\n--- D. Monthly reports against the order system")
import re, subprocess
for m in ("08", "09", "10", "11"):
    txt = subprocess.run(["pdftotext", "-layout", str(MAINT / f"Monatsbericht_Instandhaltung_2026-{m}.pdf"), "-"], capture_output=True, text=True).stdout
    n = int(re.search(r"erledigt\s+(\d+)", txt).group(1)); pct = re.search(r"(\d+) %", txt).group(1)
    sysn = int((o.done.dt.strftime("%Y-%m") == f"2026-{m}").sum())
    mm = o[o.done.dt.strftime("%Y-%m") == f"2026-{m}"]
    pl = mm[mm.kind == "geplant"]
    print(f"2026-{m}: report says {n} done, on time {pct} % | system: {sysn} done, planned jobs {len(pl)}, done on the planned day {(pl.done == pl.planned).mean()*100:.0f} %, within 5 days {((pl.done - pl.planned).dt.days <= 5).mean()*100:.0f} %, by IHPLAN {(mm['by'] == 'IHPLAN').sum()}")
    for asset, work, dt, h in re.findall(r"^\s*([A-Z]+\d)\s+(.+?)\s{2,}(\d\d\.\d\d\.\d{4})\s+([\d,]+)", txt, flags=re.M):
        hit = o[(o.asset == asset) & (o.work == work.strip()) & (o.done == pd.to_datetime(dt, format="%d.%m.%Y"))]
        print("    ", asset, work.strip(), dt, h, "h ->", (hit.order.iloc[0] + " by " + hit["by"].iloc[0] + " " + str(hit.act_h.iloc[0]) + " h") if len(hit) else "NOT in the order export")
