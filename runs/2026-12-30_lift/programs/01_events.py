# Which event types are in each lift log, and everything that is not an ordinary trip event.
import glob, os, collections
base = "/srv/cases/lift/Lift/Lift_Hersteller/"
files = sorted(glob.glob(base + "LiftControl_*.log"))
per = {}
usual = {"AUFTRAG_EIN", "FAHRT_START", "LHM_AUF", "LHM_AB", "FERTIG", "PLATZ_FREI", "PLATZ_BELEGT", "GRUNDSTELLUNG"}
for f in files:
    c = collections.Counter()
    lines = open(f, encoding="utf-8", errors="replace").read().splitlines()
    for ln in lines[2:]:
        p = ln.split(";")
        c[p[1]] += 1
    per[os.path.basename(f)] = c
kinds = sorted({k for c in per.values() for k in c})
print("event".ljust(20), *[n[12:20].rjust(9) for n in per])
for k in kinds:
    print(k.ljust(20), *[str(c.get(k, 0)).rjust(9) for c in per.values()])
print()
print("Lines whose event is not an ordinary trip event, with line numbers:")
for f in files:
    for i, ln in enumerate(open(f, encoding="utf-8", errors="replace").read().splitlines(), 1):
        if i <= 2: continue
        if ln.split(";")[1] not in usual:
            print(os.path.basename(f), i, ln)
