#!/usr/bin/env python3
"""Step 2: compare the files pairwise. Reads only, changes nothing.
Run: python3 02_compare.py | tee 02_compare.txt
"""
import csv, glob, os, re, collections, statistics as st, datetime as dt

ROOT = "/srv/desk/l/Factory_files"
F = "%d.%m.%Y %H:%M:%S"


def t(s):
    return dt.datetime.strptime(s, F) if s else None


def sec(a, b):
    return (a - b).total_seconds()


fls = []
for p in sorted(glob.glob(ROOT + "/IT/Transportauftraege_*.csv")):
    for i, r in enumerate(csv.DictReader(open(p, encoding="ascii", newline=""), delimiter=";"), 2):
        r["_file"], r["_line"] = os.path.basename(p), i
        fls.append(r)
lift = []
for p in sorted(glob.glob(ROOT + "/The lift/LiftControl_*.log")):
    for i, l in enumerate(open(p, encoding="ascii", newline="").read().split("\r\n"), 1):
        if not l or l[0] == "#" or l.startswith("Zeit;"):
            continue
        c = l.split(";")
        lift.append(dict(file=os.path.basename(p), line=i, t=t(c[0]), ev=c[1], id=c[2].replace("ID=", ""), lhm=c[3].replace("LHM=", ""), ang=c[4]))
wp = []
for p in sorted(glob.glob(ROOT + "/*/*_KW4?.csv")):
    if "Transport" in p:
        continue
    for i, r in enumerate(csv.DictReader(open(p, encoding="ascii", newline=""), delimiter=";"), 2):
        wp.append(dict(file=os.path.basename(p), line=i, t=t(r["Zeit"]), platz=r["Platz"], k=r["Kassette"], m=r["Meldung"]))

by = collections.defaultdict(lambda: collections.defaultdict(list))
for r in lift:
    if r["id"]:
        by[r["id"]][r["ev"]].append(r)

print("=== A. Order numbers")
a = {r["Auftrag"][3:] for r in fls}
b = set(by)
print("server", len(a), "lift", len(b), "both", len(a & b), "only server", sorted(a - b), "only lift", sorted(b - a))
print("as written, without any reading rule: matches", len({r["Auftrag"] for r in fls} & {"ID=" + x for x in b}))
print("events per order other than 1:", {(x, e): len(v) for x in by for e, v in by[x].items() if len(v) != 1})
need = ["AUFTRAG_EIN", "FAHRT_START", "LHM_AUF", "LHM_AB", "FERTIG"]
print("orders with a missing event:", {x: [e for e in need if e not in by[x]] for x in by if any(e not in by[x] for e in need)})

print("\n=== B. Tray, source, target, start time")
ST = {"LASER1": "ST01", "KANT2": "ST02", "SCHWEISS1": "ST03"}
bad = collections.Counter()
maps = collections.Counter()
for r in fls:
    x = by[r["Auftrag"][3:]]
    e = x["AUFTRAG_EIN"][0]
    if r["Kassette"][1:] != e["lhm"].lstrip("0"):
        bad["tray"] += 1
        print("  tray differs", r["Auftrag"], r["Kassette"], e["lhm"])
    lh = {y["lhm"] for v in x.values() for y in v}
    if len(lh) > 1:
        bad["tray within lift"] += 1
        print("  tray differs inside lift log", r["Auftrag"], lh)
    q, z, s = re.match(r"Q=(\S+) Z=(\S+) START=(.+)", e["ang"]).groups()
    maps[(r["Von"], q if q.startswith("ST") else "Fach", r["Nach"], z if z.startswith("ST") else "Fach")] += 1
    if s != r["Start ab"]:
        bad["start"] += 1
        print("  start differs", r["Auftrag"], r["Start ab"], s)
    if "LHM_AUF" in x and x["LHM_AUF"][0]["ang"] != q:
        bad["pick place"] += 1
        print("  pick differs", r["Auftrag"], q, x["LHM_AUF"][0]["ang"])
    if "LHM_AB" in x and x["LHM_AB"][0]["ang"] != z:
        bad["put place"] += 1
        print("  put differs", r["Auftrag"], z, x["LHM_AB"][0]["ang"])
print("disagreements", dict(bad))
for k, v in sorted(maps.items()):
    print("  ", v, k)
comp = sorted({q for r in lift if r["ev"] in ("LHM_AUF", "LHM_AB") for q in [r["ang"]]})
print("places seen", len(comp), comp)

print("\n=== C. Clock: server time minus lift time, same message, per order")


def summary(name, rows):
    """rows: (lift time, seconds)"""
    print(name, "n", len(rows))
    swap = dt.datetime(2026, 11, 23, 15, 50, 25)
    for lab, part in (("before the PC was changed", [s for tt, s in rows if tt < swap]), ("after", [s for tt, s in rows if tt >= swap])):
        if part:
            print("   ", lab, "n", len(part), "min", min(part), "median", st.median(part), "max", max(part))


ein, fer = [], []
for r in fls:
    x = by[r["Auftrag"][3:]]
    ein.append((x["AUFTRAG_EIN"][0]["t"], sec(t(r["Angenommen"]), x["AUFTRAG_EIN"][0]["t"])))
    if r["Fertig gemeldet"] and "FERTIG" in x:
        fer.append((x["FERTIG"][0]["t"], sec(t(r["Fertig gemeldet"]), x["FERTIG"][0]["t"])))
summary("Angenommen (server) - AUFTRAG_EIN (lift)", ein)
summary("Fertig gemeldet (server) - FERTIG (lift)", fer)
print("by day, median and range")
for name, rows in (("accept", ein), ("finish", fer)):
    d = collections.defaultdict(list)
    for tt, s in rows:
        d[(tt.date(), "evening 23." if tt >= dt.datetime(2026, 11, 23, 16, 48) and tt.date() == dt.date(2026, 11, 23) else "")].append(s)
    for k in sorted(d):
        print("  ", name, k[0], k[1], "n", len(d[k]), "min", min(d[k]), "median", st.median(d[k]), "max", max(d[k]))
print("by hour from 23.11. 15:00")
d = collections.defaultdict(list)
for tt, s in ein + fer:
    if tt >= dt.datetime(2026, 11, 23, 14, 0):
        d[tt.replace(minute=0, second=0)].append(s)
for k in sorted(d):
    print("  ", k, "n", len(d[k]), "min", min(d[k]), "median", st.median(d[k]), "max", max(d[k]))
