#!/usr/bin/env python3
"""Step 3: can the workplace lines and the lift lines without an order number be
given to one transport each? By place + tray + order in time. Reads only.
Run: python3 03_workplaces.py | tee 03_workplaces.txt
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

PL = {"LASER1": "ST01", "KANT2": "ST02", "SCHWEISS1": "ST03"}
by = collections.defaultdict(dict)
for r in lift:
    if r["id"]:
        by[r["id"]][r["ev"]] = r

print("=== D. Cycle inside each workplace file (order of messages, per place)")
for pl in PL:
    rows = [r for r in wp if r["platz"] == pl]
    visits, cur, odd = [], None, []
    seq = ["Kassette eingezogen", "Start", "Fertig", "Kassette ausgeschoben", "Platz frei"]
    for r in rows:
        kind = r["m"].split(" FA-")[0]
        if kind == "Kassette eingezogen":
            cur = dict(k=r["k"], ev={kind: r})
            visits.append(cur)
        else:
            if cur is None or cur["k"] != r["k"] or kind in cur["ev"]:
                odd.append((r["file"], r["line"], r["t"], r["k"], r["m"]))
            cur["ev"][kind] = r
    inc = [(v["k"], sorted(set(seq) - set(v["ev"]))) for v in visits if set(seq) - set(v["ev"])]
    mm = [v for v in visits if "Start" in v["ev"] and "Fertig" in v["ev"] and v["ev"]["Start"]["m"][6:] != v["ev"]["Fertig"]["m"][7:]]
    print(pl, "rows", len(rows), "visits", len(visits), "odd", odd, "incomplete", inc, "start/finish FA differ", len(mm))

print("\n=== E. Workplace <-> server, by place + tray + order in time")
A = collections.defaultdict(list)
for r in fls:
    pl = r["Nach"] if r["Von"] == "PUFFER" else r["Von"]
    kind = "in" if r["Von"] == "PUFFER" else "out"
    A[(pl, r["Kassette"][1:], kind)].append(r)
W = collections.defaultdict(list)
for r in wp:
    k = {"Kassette eingezogen": "in", "Kassette ausgeschoben": "out", "Platz frei": "free"}.get(r["m"])
    if k:
        W[(r["platz"], r["k"], k)].append(r)
tot = collections.Counter()
lag = collections.defaultdict(list)
for key in sorted(set(A) | {k for k in W if k[2] != "free"}):
    a, w = A.get(key, []), W.get(key, [])
    if len(a) != len(w):
        print("  counts differ", key, "server", len(a), "workplace", len(w), [(x["Auftrag"]) for x in a][-2:], [(str(x["t"])) for x in w][-2:])
    for x, y in zip(a, w):
        tot[key[2]] += 1
        if key[2] == "in":
            lag[("in", key[0])].append((t(x["Start ab"]), sec(y["t"], t(x["Fertig gemeldet"])), x["Auftrag"]))
        else:
            lag[("out", key[0])].append((t(x["Start ab"]), sec(t(x["Gesendet"]), y["t"]), x["Auftrag"]))
print("matched", dict(tot))
for k in sorted(lag):
    v = [s for _, s, _ in lag[k]]
    lab = "drawn in (workplace) - finished (server)" if k[0] == "in" else "sent (server) - pushed out (workplace)"
    print("  ", k, lab, "n", len(v), "min", min(v), "median", st.median(v), "max", max(v))
    swap = dt.datetime(2026, 11, 23, 16, 48)
    for name, part in (("before", [s for tt, s, _ in lag[k] if tt < swap]), ("after", [s for tt, s, _ in lag[k] if tt >= swap])):
        print("       ", name, "n", len(part), "min", min(part), "median", st.median(part), "max", max(part))

print("\n=== F. Lift lines without an order number: PLATZ_BELEGT and PLATZ_FREI")
L = collections.defaultdict(list)
for r in lift:
    if r["ev"] in ("PLATZ_BELEGT", "PLATZ_FREI"):
        L[(r["ev"], r["ang"], r["lhm"].lstrip("0"))].append(r)
# PLATZ_BELEGT = tray pushed out at the place. PLATZ_FREI = tray drawn in (after a delivery) or taken by the lift
for pl, sta in PL.items():
    out_w = sorted([r for r in wp if r["platz"] == pl and r["m"] == "Kassette ausgeschoben"], key=lambda r: r["t"])
    bel = sorted([r for r in lift if r["ev"] == "PLATZ_BELEGT" and r["ang"] == sta], key=lambda r: (r["file"], r["line"]))
    print(pl, "pushed out (workplace)", len(out_w), "PLATZ_BELEGT (lift)", len(bel))
    i = 0
    miss = []
    diffs = []
    for o in out_w:
        if i < len(bel) and bel[i]["lhm"].lstrip("0") == o["k"] and abs(sec(o["t"], bel[i]["t"])) < 600:
            diffs.append((o["t"], sec(o["t"], bel[i]["t"])))
            i += 1
        else:
            miss.append((str(o["t"]), o["k"], o["file"], o["line"]))
    print("   not in the lift log:", miss, "left over in the lift log:", len(bel) - i)
    sw = dt.datetime(2026, 11, 23, 16, 48)
    for name, part in (("before", [s for tt, s in diffs if tt < sw]), ("after", [s for tt, s in diffs if tt >= sw])):
        print("   workplace - lift", name, "n", len(part), "min", min(part), "median", st.median(part), "max", max(part))
    fr_w = sorted([r for r in wp if r["platz"] == pl and r["m"] in ("Platz frei", "Kassette eingezogen")], key=lambda r: r["t"])
    fre = sorted([r for r in lift if r["ev"] == "PLATZ_FREI" and r["ang"] == sta], key=lambda r: (r["file"], r["line"]))
    print("   place empties (workplace: drawn in + free)", len(fr_w), "PLATZ_FREI (lift)", len(fre))
    i = 0
    miss, diffs = [], []
    for o in fr_w:
        if i < len(fre) and fre[i]["lhm"].lstrip("0") == o["k"] and abs(sec(o["t"], fre[i]["t"])) < 600:
            diffs.append((o["t"], sec(o["t"], fre[i]["t"])))
            i += 1
        else:
            miss.append((str(o["t"]), o["k"], o["m"], o["file"], o["line"]))
    print("   not in the lift log:", miss, "left over in the lift log:", len(fre) - i)
    for name, part in (("before", [s for tt, s in diffs if tt < sw]), ("after", [s for tt, s in diffs if tt >= sw])):
        print("   workplace - lift", name, "n", len(part), "min", min(part), "median", st.median(part), "max", max(part))

print("\n=== G. Production orders (FA) seen at the workplaces")
fa = collections.defaultdict(list)
for r in wp:
    m = re.match(r"(Start|Fertig) (FA-\d+)", r["m"])
    if m:
        fa[m.group(2)].append((r["t"], r["platz"], r["k"], m.group(1)))
print("distinct FA", len(fa), "lines per FA", collections.Counter(len(v) for v in fa.values()))
print("places per FA", collections.Counter(len({x[1] for x in v}) for v in fa.values()))
print("trays per FA", collections.Counter(len({x[2] for x in v}) for v in fa.values()))
print("FA with one line only", {k: [(str(a), b, c, d) for a, b, c, d in v] for k, v in fa.items() if len(v) == 1})
print("FA with more than two lines", {k: [(str(a), b, c, d) for a, b, c, d in v] for k, v in list(fa.items()) if len(v) > 2})
