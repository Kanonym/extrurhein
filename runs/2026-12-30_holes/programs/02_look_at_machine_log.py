"""First look at the BAZ3 (CNC 3) log: columns, times, gaps, program runs.
Run: python3 02_look_at_machine_log.py | tee 02_look_at_machine_log.txt"""
import csv, glob, os, datetime as dt, collections
BASE = "/srv/cases/holes/CNC3_holes/IT/"
allrows = []
for p in sorted(glob.glob(BASE + "BAZ3_LOG_2026_KW*.csv")):
    with open(p, encoding="ascii", newline="") as f:
        raw = f.read().splitlines()
    head = raw[0]
    print(os.path.basename(p), "| header:", head, "| rows:", len(raw) - 1)
    allrows += [(os.path.basename(p), l) for l in raw[1:]]
print("rows total:", len(allrows))
print("different field counts:", collections.Counter(l.count(";") for _, l in allrows))
print("first rows:"); [print("  ", l) for _, l in allrows[:3]]
