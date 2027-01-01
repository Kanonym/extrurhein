"""BAZ3 (CNC 3) log: first and last row per day, gaps, and every program run in order.
Run: python3 03_runs_and_clock.py | tee 03_runs_and_clock.txt
Writes runs.csv beside this file. Times are the machine's own clock, not corrected."""
import csv, glob, os, datetime as dt, collections
BASE = "/srv/cases/holes/CNC3_holes/IT/"
num = lambda s: float(s.replace(",", "."))
rows = []
for p in sorted(glob.glob(BASE + "BAZ3_LOG_2026_KW*.csv")):
    with open(p, encoding="ascii", newline="") as f:
        for i, r in enumerate(csv.DictReader(f, delimiter=";"), start=2):
            r["t"] = dt.datetime.strptime(r["ZEIT"], "%d.%m.%Y %H:%M:%S"); r["src"] = "%s:%d" % (os.path.basename(p), i)
            rows.append(r)
print("rows:", len(rows), "| in time order:", all(a["t"] < b["t"] for a, b in zip(rows, rows[1:])))
print("\nDay | first row | last row | rows | gaps longer than 1 minute")
days = collections.OrderedDict()
for r in rows: days.setdefault(r["t"].date(), []).append(r)
for d, rr in days.items():
    gaps = [(a["t"].strftime("%H:%M"), b["t"].strftime("%H:%M"), int((b["t"] - a["t"]).total_seconds() // 60)) for a, b in zip(rr, rr[1:]) if b["t"] - a["t"] != dt.timedelta(minutes=1)]
    print(d.strftime("%a %d.%m."), rr[0]["t"].strftime("%H:%M"), rr[-1]["t"].strftime("%H:%M"), len(rr), gaps)

# runs: consecutive rows with the same program name
runs = []
for r in rows:
    if runs and runs[-1]["prg"] == r["PRG"] and runs[-1]["last"].date() == r["t"].date() or (runs and runs[-1]["prg"] == r["PRG"] and r["PRG"] not in ("", "-")):
        runs[-1]["last"] = r["t"]; runs[-1]["rows"].append(r)
    else:
        runs.append(dict(prg=r["PRG"], first=r["t"], last=r["t"], rows=[r]))
print("\ndifferent program names:", len({r["PRG"] for r in rows}))
print("ending of program names:", dict(collections.Counter(u["prg"].split("_", 1)[1] if "_" in u["prg"] else (u["prg"] or "(empty)") for u in runs)))
print("status values:", dict(collections.Counter(r["ST"] for r in rows)))
print("\nRuns in order (machine clock)")
with open("/srv/cases/holes/scratch/runs.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["prg", "first", "last", "minutes", "min_status2", "src_first", "src_last"])
    for u in runs:
        m2 = sum(r["ST"] == "2" for r in u["rows"])
        w.writerow([u["prg"], u["first"], u["last"], len(u["rows"]), m2, u["rows"][0]["src"], u["rows"][-1]["src"]])
        print("  %-14s %s -> %s  rows %4d  running %4d  status %s" % (u["prg"] or "(empty)", u["first"].strftime("%d.%m. %H:%M"), u["last"].strftime("%d.%m. %H:%M"), len(u["rows"]), m2, dict(collections.Counter(r["ST"] for r in u["rows"]))))
