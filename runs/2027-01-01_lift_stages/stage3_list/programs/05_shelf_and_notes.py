#!/usr/bin/env python3
"""Step 5: shelf places (does a tray leave from where it was put?), tray paths,
the E-117 fault, program stops, and what was going on when people wrote a note.
Run: python3 05_shelf_and_notes.py | tee 05_shelf_and_notes.txt
"""
import csv, glob, os, re, collections, datetime as dt

ROOT = "/srv/desk/l/Factory_files"
F = "%d.%m.%Y %H:%M:%S"


def t(s):
    return dt.datetime.strptime(s, F) if s else None


fls = []
for p in sorted(glob.glob(ROOT + "/IT/Transportauftraege_*.csv")):
    for i, r in enumerate(csv.DictReader(open(p, encoding="ascii", newline=""), delimiter=";"), 2):
        r["_file"], r["_line"] = os.path.basename(p), i
        fls.append(r)
S = {r["Auftrag"][3:]: r for r in fls}
lift = []
for p in sorted(glob.glob(ROOT + "/The lift/LiftControl_*.log")):
    for i, l in enumerate(open(p, encoding="ascii", newline="").read().split("\r\n"), 1):
        if not l or l[0] == "#" or l.startswith("Zeit;"):
            continue
        c = l.split(";")
        lift.append(dict(file=os.path.basename(p), line=i, t=t(c[0]), ev=c[1], id=c[2].replace("ID=", ""), lhm=c[3].replace("LHM=", ""), ang=c[4], raw=l))

print("=== P. Shelf: walk through the log in order; where is each tray, what is in each compartment")
where, slot, first, problems = {}, {}, {}, collections.Counter()
for r in lift:
    if r["ev"] == "LHM_AUF":
        if r["lhm"] in where and where[r["lhm"]] != r["ang"]:
            problems["picked from another place than put"] += 1
            print("   tray", r["lhm"], "was at", where[r["lhm"]], "picked at", r["ang"], r["file"], r["line"], r["id"])
        if r["lhm"] not in where:
            first[r["lhm"]] = (r["ang"], str(r["t"]))
        if slot.get(r["ang"]) not in (None, r["lhm"]):
            problems["another tray was in that place"] += 1
            print("   place", r["ang"], "held", slot[r["ang"]], "but", r["lhm"], "was picked", r["file"], r["line"], r["id"])
        slot[r["ang"]] = None
        where[r["lhm"]] = "fork"
    if r["ev"] == "LHM_AB":
        if slot.get(r["ang"]):
            problems["put into a full place"] += 1
            print("   place", r["ang"], "still held", slot[r["ang"]], "when", r["lhm"], "was put", r["file"], r["line"], r["id"], str(r["t"]))
        where[r["lhm"]] = r["ang"]
        slot[r["ang"]] = r["lhm"]
print("problems", dict(problems))
print("first pick of each tray (start stock, not in any file):", len(first))
print("trays at the end:", {k: v for k, v in sorted(where.items())})

print("\n=== Q. Tray path on the server list: does every tray alternate out / in with the same place?")
last = {}
bad = 0
for r in sorted(fls, key=lambda r: (t(r["Fertig gemeldet"]) or dt.datetime(2026, 11, 25), r["Auftrag"])):
    k = r["Kassette"]
    if k in last and last[k] != r["Von"]:
        bad += 1
        print("   ", r["Auftrag"], k, "last seen at", last[k], "now taken from", r["Von"])
    last[k] = r["Nach"]
print("breaks in the path:", bad)

print("\n=== R. Trips overlap in the lift log? earliest start time first (handbook 3.3)?")
run = None
ov = 0
pend = {}
viol = []
bel = collections.defaultdict(lambda: None)
for r in lift:
    if r["ev"] == "AUFTRAG_EIN":
        pend[r["id"]] = (t(re.search(r"START=(.+)", r["ang"]).group(1)), r)
    if r["ev"] == "FAHRT_START":
        if run:
            ov += 1
        run = r["id"]
        me = pend.pop(r["id"])[0]
        due = [(s, i) for i, (s, e) in pend.items() if s < me and s <= r["t"]]
        if due:
            viol.append((r["id"], str(r["t"]), str(me), [(i, str(s)) for s, i in due]))
    if r["ev"] == "FERTIG":
        run = None
print("overlaps", ov, "trips started although an earlier order was due:", len(viol))
for v in viol[:12]:
    print("   ", v)

print("\n=== S. Around the fault E-117 (18.11.)")
i0 = next(i for i, r in enumerate(lift) if r["ev"] == "STOERUNG")
for r in lift[i0 - 8:i0 + 14]:
    print("   ", r["file"], r["line"], r["raw"])
print("   last time compartment 2-11 was used before:", [(r["raw"]) for r in lift[:i0] if r["ang"] == "2-11"][-3:])

print("\n=== T. Around the PC change (23.11.) and the restart (24.11.)")
for a, b, f in ((954, 984, "LiftControl_20261123.log"), (116, 134, "LiftControl_20261124.log")):
    for r in lift:
        if r["file"] == f and a <= r["line"] <= b:
            print("   ", r["line"], r["raw"])

print("\n=== U. Which transports were due but not finished when a note was written (server clock)")
notes = [l.rstrip("\n") for l in open(ROOT + "/Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt", encoding="utf-8") if l.startswith("[")]
for n in notes:
    nt = dt.datetime.strptime(n[1:17], "%d.%m.%Y %H:%M")
    hit = [(r["Auftrag"], r["Kassette"], r["Von"] + ">" + r["Nach"], r["Start ab"][11:], r["Fertig gemeldet"][11:]) for r in fls if t(r["Start ab"]) <= nt + dt.timedelta(seconds=59) and (not r["Fertig gemeldet"] or t(r["Fertig gemeldet"]) >= nt)]
    print("  ", n)
    print("       due and not finished:", hit)
