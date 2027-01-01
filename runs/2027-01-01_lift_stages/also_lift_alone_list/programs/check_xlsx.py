#!/usr/bin/env python3
"""Checks the finished Excel list: (1) recalculated by LibreOffice, (2) against a second reading of the logs
that shares no code with lift_read/lift_model.   python3 check_xlsx.py | tee check_xlsx.txt"""
import collections
import datetime as dt
import glob
import os
import re
import shutil
import subprocess

import openpyxl

X = glob.glob("/srv/desk/h/Factory_files/results/Lift_transports_*.xlsx")[0]
TMP = "/srv/desk/h/scratch/tmp"
shutil.rmtree(TMP, ignore_errors=True)
os.makedirs(TMP + "/out")
wb = openpyxl.load_workbook(X)                     # formulas, no stored values
wb.save(TMP + "/nocache.xlsx")
env = dict(os.environ, HOME=TMP)
subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", TMP + "/out", TMP + "/nocache.xlsx"], check=True, env=env, capture_output=True, timeout=170)
calc = openpyxl.load_workbook(TMP + "/out/nocache.xlsx", data_only=True)
mine = openpyxl.load_workbook(X, data_only=True)
form = openpyxl.load_workbook(X)
nf = bad = err = 0


def val(v):
    if isinstance(v, dt.timedelta):
        return v.total_seconds() / 86400
    if isinstance(v, dt.time):
        return (v.hour * 3600 + v.minute * 60 + v.second) / 86400
    if isinstance(v, dt.datetime):
        return (v - dt.datetime(1899, 12, 30)).total_seconds() / 86400
    return v


for s in form.sheetnames:
    for row in form[s].iter_rows():
        for c in row:
            v = c.value
            if (isinstance(v, str) and v.startswith("=")) or type(v).__name__ == "ArrayFormula":
                nf += 1
                a, b = val(calc[s][c.coordinate].value), val(mine[s][c.coordinate].value)
                if isinstance(a, str) and a.startswith("#"):
                    err += 1
                same = abs(a - b) < 1e-6 if isinstance(a, (int, float)) and isinstance(b, (int, float)) else a == b
                if not same:
                    bad += 1
                    if bad < 15:
                        print("  differs:", s, c.coordinate, "LibreOffice", a, "stored", b, "|", v if isinstance(v, str) else v.text)
print("1. formulas:", nf, "| errors:", err, "| different from the stored value:", bad)

# --- second reading of the logs, regex only ---------------------------------------------------
pat = re.compile(r"^(\d\d)\.(\d\d)\.(\d{4}) (\d\d):(\d\d):(\d\d);([A-Z_]+);(?:ID=(\d+))?;(?:LHM=(\d+))?;(.*)$")
got = collections.defaultdict(dict)
n = 0
for p in sorted(glob.glob("/srv/desk/h/Factory_files/The lift/LiftControl_*.log")):
    for ln, line in enumerate(open(p, newline="").read().split("\r\n"), 1):
        mm = pat.match(line)
        if not mm:
            continue
        n += 1
        d, mo, y, h, mi, s, kind, oid, lhm, info = mm.groups()
        when = dt.datetime(int(y), int(mo), int(d), int(h), int(mi), int(s))
        if oid:
            got[int(oid)][kind] = (when, lhm, info, os.path.basename(p), ln)
ws = mine["Transports"]
diff = 0
seen = set()
cnt = collections.Counter()
for r in ws.iter_rows(min_row=5, values_only=True):
    i = r[0]
    seen.add(i)
    g = got[i]
    t, lhm, info, fn, ln = g["AUFTRAG_EIN"]
    q, z, st = re.match(r"Q=(\S+) Z=(\S+) START=(.+)$", info).groups()
    exp = [lhm, q, z, dt.datetime.strptime(st, "%d.%m.%Y %H:%M:%S"), t]
    near = lambda a, b: a == b or (isinstance(a, dt.datetime) and isinstance(b, dt.datetime) and abs((a - b).total_seconds()) < 0.5)
    if not all(near(a, b) for a, b in zip(r[1:6], exp)) or r[22] != f"{fn}:{ln}":
        diff += 1; print("  row differs", i, r[1:6], exp, r[22])
    for c, k in ((7, "FAHRT_START"), (8, "LHM_AUF"), (9, "LHM_AB"), (10, "FERTIG")):
        e = g.get(k)
        if (e is None) != (r[c] is None) or (e and not near(e[0], r[c])) or (e and e[1] != r[1]):
            diff += 1; print("  time differs", i, k, r[c], e)
    if g.get("LHM_AUF") and (g["LHM_AUF"][2] != r[2] or g["LHM_AB"][2] != r[3]):
        diff += 1; print("  place differs", i)
    cnt[(r[17], r[18], r[19], r[20])] += 1
print("2. log lines read a second time:", n, "| order numbers in the logs:", len(got), "| in the list:", len(seen), "| in one but not the other:", len(set(got) ^ seen), "| cells that differ:", diff)
for k, v in cnt.items():
    print("    ", v, k)
nn = {r[0] for r in mine["Numbers not in the log"].iter_rows(min_row=4, values_only=True) if r[0]}
print("3. numbers not in the log:", len(nn), "| overlap with the list:", len(nn & seen), "| together a full range:", sorted(nn | seen) == list(range(min(seen), max(seen) + 1)))
print("4. sheets:", mine.sheetnames)
