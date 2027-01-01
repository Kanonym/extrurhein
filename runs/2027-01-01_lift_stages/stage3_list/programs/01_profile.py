#!/usr/bin/env python3
"""Step 1: what is in each file. Reads only, changes nothing.
Run: python3 01_profile.py | tee 01_profile.txt
"""
import csv, glob, os, re, collections, datetime as dt

ROOT = "/srv/desk/l/Factory_files"
F = "%d.%m.%Y %H:%M:%S"


def t(s):
    return dt.datetime.strptime(s, F) if s else None


print("=== 1. Transport orders sent by the server (FLS)")
fls = []
for p in sorted(glob.glob(ROOT + "/IT/Transportauftraege_*.csv")):
    rows = list(csv.DictReader(open(p, encoding="ascii", newline=""), delimiter=";"))
    print(os.path.basename(p), "rows", len(rows))
    for i, r in enumerate(rows, 2):
        r["_file"], r["_line"] = os.path.basename(p), i
        fls.append(r)
print("columns", [k for k in fls[0] if not k.startswith("_")])
ids = collections.Counter(r["Auftrag"] for r in fls)
print("orders", len(fls), "distinct numbers", len(ids), "used twice", [k for k, v in ids.items() if v > 1])
print("number pattern", collections.Counter(re.sub(r"\d", "9", r["Auftrag"]) for r in fls))
print("tray pattern", collections.Counter(re.sub(r"\d", "9", r["Kassette"]) for r in fls))
print("trays", sorted(set(r["Kassette"] for r in fls)))
print("from>to", collections.Counter((r["Von"], r["Nach"]) for r in fls))
print("Meldung", collections.Counter(r["Meldung"] for r in fls))
for k in ("Start ab", "Gesendet", "Angenommen", "Fertig gemeldet"):
    v = [t(r[k]) for r in fls if r[k]]
    print(k, "filled", len(v), "empty", len(fls) - len(v), "min", min(v), "max", max(v))
print("rows where a time is empty or there is a remark:")
for r in fls:
    if r["Meldung"] or not all(r[k] for k in ("Start ab", "Gesendet", "Angenommen", "Fertig gemeldet")):
        print("  ", r["_file"], r["_line"], [r[k] for k in r if not k.startswith("_")])
print("sent not in rising order:", sum(1 for a, b in zip(fls, fls[1:]) if t(a["Gesendet"]) > t(b["Gesendet"])))

print("\n=== 2. Lift logs")
lift = []
for p in sorted(glob.glob(ROOT + "/The lift/LiftControl_*.log")):
    lines = open(p, encoding="ascii", newline="").read().split("\r\n")
    n = 0
    hdr = [l for l in lines if l.startswith("#") or l.startswith("Zeit;")]
    for i, l in enumerate(lines, 1):
        if not l or l.startswith("#") or l.startswith("Zeit;"):
            continue
        c = l.split(";")
        lift.append(dict(file=os.path.basename(p), line=i, zeit=c[0], ev=c[1], auf=c[2], lhm=c[3], ang=";".join(c[4:]), n=len(c)))
        n += 1
    print(os.path.basename(p), "rows", n, "header lines", len(hdr), hdr)
print("events", collections.Counter(r["ev"] for r in lift))
print("field count", collections.Counter(r["n"] for r in lift))
print("events by file")
for f in sorted(set(r["file"] for r in lift)):
    print("  ", f, dict(collections.Counter(r["ev"] for r in lift if r["file"] == f)))
print("Auftrag pattern", collections.Counter((r["ev"], re.sub(r"\d", "9", r["auf"])) for r in lift))
print("LHM pattern", collections.Counter((r["ev"], re.sub(r"\d", "9", r["lhm"])) for r in lift))
print("Angaben pattern")
for k, v in collections.Counter((r["ev"], re.sub(r"\d", "9", r["ang"])) for r in lift).most_common():
    print("  ", v, k)
print("times going back inside a file:")
for a, b in zip(lift, lift[1:]):
    if a["file"] == b["file"] and t(a["zeit"]) > t(b["zeit"]):
        print("  ", a["file"], a["line"], a["zeit"], a["ev"], a["auf"], "->", b["line"], b["zeit"], b["ev"], b["auf"])
rare = {k for k, v in collections.Counter(r["ev"] for r in lift).items() if v < 200}
print("rare events:", rare)
for r in lift:
    if r["ev"] in rare:
        print("  ", r["file"], r["line"], r["zeit"], r["ev"], r["auf"], r["lhm"], r["ang"])

print("\n=== 3. Workplaces")
for p in sorted(glob.glob(ROOT + "/*/*_KW4?.csv")):
    if "Transport" in p:
        continue
    rows = list(csv.DictReader(open(p, encoding="ascii", newline=""), delimiter=";"))
    print(os.path.basename(p), "rows", len(rows), "first", rows[0]["Zeit"], "last", rows[-1]["Zeit"])
    print("   Platz", collections.Counter(r["Platz"] for r in rows))
    print("   Meldung", collections.Counter(re.sub(r"\d", "9", r["Meldung"]) for r in rows))
    print("   Kassette pattern", collections.Counter(re.sub(r"\d", "9", r["Kassette"]) for r in rows))
    back = [(i + 2, a["Zeit"], b["Zeit"]) for i, (a, b) in enumerate(zip(rows, rows[1:])) if t(a["Zeit"]) > t(b["Zeit"])]
    print("   times going back:", back)
