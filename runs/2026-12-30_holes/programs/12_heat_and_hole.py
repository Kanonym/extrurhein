"""Links every hole to the state of CNC 3 at the end of its run: the last 10 minutes with the spindle turning.
No file says in which minute the seat hole is bored; the runs end with light end of the runs (10b_run_endings.txt).
The end of this printout repeats the main figures for the last 5, 20 and 30 minutes.
Machine clock put right by 7 minutes up to 25 Oct and 67 minutes from 26 Oct (11_clock_check.txt).
Run: python3 12_heat_and_hole.py | tee 12_heat_and_hole.txt    (needs 01 run before). Writes holes.csv."""
import csv, glob, re, datetime as dt, collections, statistics as st, math
import numpy as np
S = "/srv/cases/holes/scratch/"; B = "/srv/cases/holes/CNC3_holes/"
num = lambda s: float(s.replace(",", "."))
off = lambda t: dt.timedelta(minutes=7 if t < dt.datetime(2026, 10, 25, 3) else 67)
rows = []
for p in sorted(glob.glob(B + "IT/BAZ3_LOG_2026_KW*.csv")):
    for r in csv.DictReader(open(p, encoding="ascii", newline=""), delimiter=";"):
        t = dt.datetime.strptime(r["ZEIT"], "%d.%m.%Y %H:%M:%S")
        rows.append(dict(t=t - off(t), prg=r["PRG"], st=r["ST"], rpm=num(r["AI_016"]), load=num(r["AI_017"]), T=num(r["AI_018"]), Ts=num(r["AI_021"]), flow=num(r["AI_022"])))
SERVICE = dt.datetime(2026, 10, 29, 10, 10)
# ---- expected head temperature: one-body heat model, fitted ONLY on the weeks before the service, then run forward from the first value of each day
bef = [i for i in range(1, len(rows)) if rows[i]["t"] < SERVICE and rows[i]["t"] - rows[i-1]["t"] == dt.timedelta(minutes=1)]
def feats(r, T): run = 1.0 if r["rpm"] > 0 else 0.0; k = r["rpm"] / 1000; return [1.0, run, k, k * k, r["load"] / 100 * run, -(T - r["Ts"])]
# least squares on 15-minute blocks, because the sensor shows only 0.1 degree
A, y = [], []
W = 15; i = 0
while i + W < len(rows):
    blk = rows[i:i + W + 1]
    if blk[-1]["t"] < SERVICE and blk[-1]["t"] - blk[0]["t"] == dt.timedelta(minutes=W):
        A.append(np.sum([feats(r, r["T"]) for r in blk[:-1]], axis=0)); y.append(blk[-1]["T"] - blk[0]["T"])
    i += 5
A, y = np.array(A), np.array(y); c, *_ = np.linalg.lstsq(A, y, rcond=None)
print("heat model fitted on %d blocks of %d minutes before the service; time constant %.0f minutes" % (len(y), W, 1 / c[-1]))
day = None
for r in rows:
    if r["t"].date() != day: day = r["t"].date(); T = r["T"]
    r["Tx"] = T; T = T + float(np.dot(c, feats(r, T)))
def resid(rr): d = [r["T"] - r["Tx"] for r in rr]; return st.mean(d), st.pstdev(d), max(abs(x) for x in d)
print("   check before the service: measured minus expected, mean %+.2f, spread %.2f, largest %.2f degrees" % resid([r for r in rows if r["t"] < SERVICE]))
print("   after the service:        measured minus expected, mean %+.2f, spread %.2f, largest %.2f degrees" % resid([r for r in rows if r["t"] > SERVICE + dt.timedelta(hours=3)]))
# ---- the end of the run of every run
runs = []
for r in rows:
    if not r["prg"]: continue
    if runs and runs[-1][0]["prg"] == r["prg"] and (r["t"] - runs[-1][-1]["t"] < dt.timedelta(minutes=2) or (r["t"].date() - runs[-1][-1]["t"].date()).days in (1, 3) and r["t"].hour == 6 and r["t"].minute == 0) : runs[-1].append(r)
    elif runs and runs[-1][0]["prg"] == r["prg"] and r["t"].date() == dt.date(2026, 11, 5) and r["prg"] == "DH3361_OP20": runs[-1].append(r)
    else: runs.append([r])
print("runs:", len(runs), dict(collections.Counter(u[0]["prg"].split("_")[1] for u in runs)))
def finish(u, n=10): return [r for r in u if r["rpm"] > 0][-n:]
rep = list(csv.DictReader(open(S + "measurements.csv", encoding="utf-8"))); byn = collections.defaultdict(list)
for r in rep: byn[{"DH-3364": "DH-3346", "WK-4682": "WK-4628"}.get(r["part"], r["part"])].append(r)
for v in byn.values(): v.sort(key=lambda r: int(r["repair"]))
mb = [m for m in csv.DictReader(open(B + "Logistics/MB51_Materialbelege.csv", encoding="latin-1", newline=""), delimiter=";") if m["BwA"] == "261"]
co = {x["Zeichnung"]: x["Auftrag"] for x in csv.DictReader(open(B + "Planning/COOIS_FAUF_EXPORT.csv", encoding="latin-1", newline=""), delimiter=";")}
lot = {m["Auftrag/Kostenstelle"]: m["Charge"] for m in mb}
T14 = [dt.datetime(2026, 10, 6, 9, 0), dt.datetime(2026, 10, 9, 18, 20), dt.datetime(2026, 10, 15, 11, 1), dt.datetime(2026, 10, 22, 9, 16), dt.datetime(2026, 10, 28, 9, 43), dt.datetime(2026, 11, 5, 8, 27), dt.datetime(2026, 11, 12, 18, 49), dt.datetime(2026, 11, 20, 13, 23)]
out, k = [], collections.Counter()
for u in runs:
    prg = u[0]["prg"]; part = prg[:2] + "-" + prg[2:6]; kind = prg.split("_")[1]
    if prg == "WK4639_OP20": continue                          # still running
    f = finish(u); assert f, prg
    n = 0 if kind == "OP20" else k[part] + 1; k[part] += kind == "NA"
    m = [r for r in byn[part] if int(r["repair"]) == n]
    t = f[-1]["t"]; h = st.mean(r["T"] for r in f); x = st.mean(r["Tx"] for r in f)
    d0 = [r for r in rows if r["t"].date() == t.date() and r["t"] <= t]; run_today = sum(r["rpm"] > 0 for r in d0)
    tc = max([q for q in T14 if q < f[0]["t"]], default=None)
    out.append(dict(part=part, kind=kind, n=n, finish=t.strftime("%Y-%m-%d %H:%M"), shift="early" if t.hour < 14 else "late", head=round(h, 2), expected=round(x, 2), excess=round(h - x, 2), flow=round(st.mean(r["flow"] for r in f), 2), supply=round(st.mean(r["Ts"] for r in f), 2),
        min_running_today=run_today, lot=lot.get(co[part], ""), hours_since_T14=round((t - tc).total_seconds() / 3600, 1) if tc else "", T14_run_h=round(sum(r["rpm"] > 0 for r in rows if tc and tc <= r["t"] <= t) / 60, 1) if tc else "", finish_load=round(st.mean(r["load"] for r in f), 1), X=m[0]["X"] if m else "", Y=m[0]["Y"] if m else "", report=m[0]["file"] if m else ""))
with open(S + "holes.csv", "w", newline="", encoding="utf-8") as fh: w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print("holes with a end of the run in the log:", len(out), "| with a measuring report:", sum(bool(o["Y"]) for o in out))
def corr(a, b): a, b = np.array(a, float), np.array(b, float); return float(np.corrcoef(a, b)[0, 1])
M = [o for o in out if o["Y"]]; 
for o in M: o["y"] = num(o["Y"]); o["x"] = num(o["X"]); o["t"] = dt.datetime.strptime(o["finish"], "%Y-%m-%d %H:%M")
old = [o for o in M if o["t"] < SERVICE]; new = [o for o in M if o["t"] > SERVICE]
print("\nbefore the service: %d holes | after: %d holes (%d first, %d repairs)" % (len(old), len(new), sum(o["n"] == 0 for o in new), sum(o["n"] > 0 for o in new)))
for tag, g in (("before", old), ("after", new)):
    print("  %-6s head at the end of the run %.1f to %.1f | above expected %+.1f to %+.1f | r(Y, head) %.2f | r(Y, degrees above expected) %.2f | r(X, above expected) %.2f | r(Y, minutes running today) %.2f" % (tag, min(o["head"] for o in g), max(o["head"] for o in g), min(o["excess"] for o in g), max(o["excess"] for o in g), corr([o["head"] for o in g], [o["y"] for o in g]), corr([o["excess"] for o in g], [o["y"] for o in g]), corr([o["excess"] for o in g], [o["x"] for o in g]), corr([o["min_running_today"] for o in g], [o["y"] for o in g])))
b, a = np.polyfit([o["excess"] for o in new], [o["y"] for o in new], 1); res = [o["y"] - a - b * o["excess"] for o in new]
print("  after: Y = %+.4f %+.4f mm per degree above expected | spread around the line %.4f mm | spread of Y before the service %.4f mm" % (a, b, st.pstdev(res), st.pstdev([o["y"] for o in old])))
b0, a0 = np.polyfit([o["excess"] for o in old + new], [o["y"] for o in old + new], 1); print("  all holes: Y = %+.4f %+.4f mm per degree, r %.2f" % (a0, b0, corr([o["excess"] for o in old + new], [o["y"] for o in old + new])))
print("\nHoles after the service in time order")
for o in new: print("  %-8s %-4s %s %-5s run today %4d min  head %.1f  expected %.1f  above %+.1f  flow %.1f  %s  T14 run h %5s  load %4.1f  X %+.3f  Y %+.3f %s" % (o["part"], "" if not o["n"] else "NA%d" % o["n"], o["finish"], o["shift"], o["min_running_today"], o["head"], o["expected"], o["excess"], o["flow"], o["lot"], o["T14_run_h"], o["finish_load"], o["x"], o["y"], "OUT" if o["y"] > .0250001 else ""))

print("\nDoes the choice of 10 minutes matter? Holes after the service, Y against degrees above expected, and against flow")
for n in (5, 10, 20, 30):
    k2 = collections.Counter(); X_, Y_ = [], []
    for u in runs:
        prg = u[0]["prg"]; part = prg[:2] + "-" + prg[2:6]; kind = prg.split("_")[1]
        m = 0 if kind == "OP20" else k2[part] + 1; k2[part] += kind == "NA"
        r0 = [r for r in byn[part] if int(r["repair"]) == m]
        if not r0 or u[-1]["t"] < SERVICE: continue
        f = finish(u, n); X_.append(st.mean(r["T"] - r["Tx"] for r in f)); Y_.append(num(r0[0]["Y"]))
    b, a = np.polyfit(X_, Y_, 1); print("  last %2d minutes: %d holes, r %.3f, %.4f mm per degree" % (n, len(X_), corr(X_, Y_), b))
