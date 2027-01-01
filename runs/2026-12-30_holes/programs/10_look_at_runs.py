"""Second look at the CNC 3 log for the cause: the steps inside a run, and the daily picture of flow and head temperature.
Run: python3 10_look_at_runs.py | tee 10_look_at_runs.txt"""
import csv, glob, datetime as dt, statistics as st, collections
num = lambda s: float(s.replace(",", "."))
rows = []
for p in sorted(glob.glob("/srv/cases/holes/CNC3_holes/IT/BAZ3_LOG_2026_KW*.csv")):
    for r in csv.DictReader(open(p, encoding="ascii", newline=""), delimiter=";"):
        rows.append((dt.datetime.strptime(r["ZEIT"], "%d.%m.%Y %H:%M:%S"), r["PRG"], r["ST"], num(r["AI_016"]), num(r["AI_017"]), num(r["AI_018"]), num(r["AI_021"]), num(r["AI_022"])))
print("rows", len(rows), "| empty or odd values:", sum(any(v < 0 for v in r[3:]) for r in rows))
print("\nPer day (machine clock): flow, supply temperature, head temperature")
days = collections.OrderedDict()
for r in rows: days.setdefault(r[0].date(), []).append(r)
for d, rr in days.items():
    fl = [r[7] for r in rr]; su = [r[6] for r in rr]; he = [r[5] for r in rr]
    print("  %s  flow mean %.1f min %.1f max %.1f | supply %.1f to %.1f | head max %.1f | minutes running %d | service %d" % (d.strftime("%a %d.%m."), st.mean(fl), min(fl), max(fl), min(su), max(su), max(he), sum(r[2] == "2" for r in rr), sum(r[2] == "9" for r in rr)))
def steps(prg, day):
    rr = [r for r in rows if r[1] == prg and r[0].date() >= day][:700]
    out = []
    for r in rr:
        s = int(round(r[3], -1))
        if out and abs(out[-1][1] - s) <= max(60, .04 * s) and (s == 0) == (out[-1][1] == 0): out[-1][2].append(r)
        else: out.append([r[0], s, [r]])
    print("\nSteps of %s" % prg)
    for a, s, q in out: print("   %s  %5d 1/min  %3d min  load %5.1f  head %.1f -> %.1f  flow %.1f" % (a.strftime("%d.%m. %H:%M"), s, len(q), st.mean(x[4] for x in q), q[0][5], q[-1][5], st.mean(x[7] for x in q)))
steps("WK4569_OP20", dt.date(2026, 10, 5)); steps("DH3439_OP20", dt.date(2026, 10, 8)); steps("WK4631_OP20", dt.date(2026, 11, 16)); steps("WK4623_NA", dt.date(2026, 11, 10)); steps("DH3510_OP20", dt.date(2026, 11, 10))
