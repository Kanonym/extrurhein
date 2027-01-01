"""How does each run on CNC 3 end? Speed, minutes and load of the last three steps.
Run: python3 10b_run_endings.py | tee 10b_run_endings.txt"""
import csv, glob, datetime as dt, statistics as st, collections
num = lambda s: float(s.replace(",", "."))
rows = []
for p in sorted(glob.glob("/srv/cases/holes/CNC3_holes/IT/BAZ3_LOG_2026_KW*.csv")):
    for r in csv.DictReader(open(p, encoding="ascii", newline=""), delimiter=";"): rows.append((dt.datetime.strptime(r["ZEIT"], "%d.%m.%Y %H:%M:%S"), r["PRG"], num(r["AI_016"]), num(r["AI_017"]), num(r["AI_018"])))
runs = []
for r in rows:
    if not r[1]: runs.append(None); continue
    if runs and runs[-1] and runs[-1][0][1] == r[1]: runs[-1].append(r)
    else: runs.append([r])
runs = [u for u in runs if u]
def steps(u):
    out = []
    for r in u:
        if r[2] == 0: out.append(None); continue
        if out and out[-1] and abs(out[-1][-1][2] - r[2]) < .06 * r[2]: out[-1].append(r)
        else: out.append([r])
    return [s for s in out if s]
c = collections.Counter()
for u in runs:
    s = steps(u); tail = s[-4:]
    txt = " | ".join("%d/min %d min load %.0f" % (round(st.mean(x[2] for x in q), -1), len(q), st.mean(x[3] for x in q)) for q in tail)
    last = round(st.mean(x[2] for x in s[-1]), -1); c[last] += 1
    print("%-12s %s  steps %2d  ... %s" % (u[0][1], u[-1][0].strftime("%d.%m. %H:%M"), len(s), txt))
print("speed of the last step:", dict(c))
