#!/usr/bin/env python3
"""Step 6: how safe is the workplace match, what ran while people worked at the
lift, number gaps, weekend, cost of the delay. Reads only.
Run: python3 06_safety_and_match_checks.py | tee 06_safety_and_match_checks.txt
"""
import csv, glob, os, re, collections, statistics as st, datetime as dt

ROOT = "/srv/desk/l/Factory_files"
F = "%d.%m.%Y %H:%M:%S"


def t(s):
    return dt.datetime.strptime(s, F) if s else None


fls = []
for p in sorted(glob.glob(ROOT + "/IT/Transportauftraege_*.csv")):
    for i, r in enumerate(csv.DictReader(open(p, encoding="ascii", newline=""), delimiter=";"), 2):
        r["_file"], r["_line"] = os.path.basename(p), i
        fls.append(r)
wp = []
for p in sorted(glob.glob(ROOT + "/*/*_KW4?.csv")):
    if "Transport" in p:
        continue
    for i, r in enumerate(csv.DictReader(open(p, encoding="ascii", newline=""), delimiter=";"), 2):
        wp.append(dict(file=os.path.basename(p), line=i, t=t(r["Zeit"]), platz=r["Platz"], k=r["Kassette"], m=r["Meldung"]))
lift = []
for p in sorted(glob.glob(ROOT + "/The lift/LiftControl_*.log")):
    for i, l in enumerate(open(p, encoding="ascii", newline="").read().split("\r\n"), 1):
        if not l or l[0] == "#" or l.startswith("Zeit;"):
            continue
        c = l.split(";")
        lift.append(dict(file=os.path.basename(p), line=i, t=t(c[0]), ev=c[1], id=c[2].replace("ID=", ""), lhm=c[3].replace("LHM=", ""), ang=c[4]))

print("=== V. Is the match place + tray + order in time safe?")
vis = collections.defaultdict(list)
for r in wp:
    if r["m"] == "Kassette eingezogen":
        vis[(r["platz"], r["k"])].append(r["t"])
g = sorted((b - a).total_seconds() / 60 for v in vis.values() for a, b in zip(v, v[1:]))
print("shortest time between two visits of the same tray at the same place, minutes:", [round(x) for x in g[:5]], "pairs", len(g))
A = collections.defaultdict(list)
for r in fls:
    pl = r["Nach"] if r["Von"] == "PUFFER" else r["Von"]
    A[(pl, r["Kassette"][1:], "in" if r["Von"] == "PUFFER" else "out")].append(r)
W = collections.defaultdict(list)
for r in wp:
    W[(r["platz"], r["k"], r["m"].split(" FA-")[0])].append(r)
okin = okout = nin = nout = 0
late = []
for (pl, k, d), v in A.items():
    if d == "in":
        for o, e in zip(v, W[(pl, k, "Kassette eingezogen")]):
            nin += 1
            okin += t(o["Fertig gemeldet"]) <= e["t"]
            nx = [x for x in fls if x["Kassette"] == o["Kassette"] and t(x["Gesendet"]) > t(o["Gesendet"])]
            gap = (e["t"] - t(o["Fertig gemeldet"])).total_seconds()
            if gap > 60:
                late.append((gap, o["Auftrag"], pl, k, o["Fertig gemeldet"], str(e["t"])))
    else:
        for o, e, f in zip(v, W[(pl, k, "Kassette ausgeschoben")], W[(pl, k, "Platz frei")] + [None]):
            nout += 1
            if f:
                okout += e["t"] <= t(o["Start ab"]) <= f["t"] and (not o["Fertig gemeldet"] or f["t"] <= t(o["Fertig gemeldet"]))
                if not (e["t"] <= t(o["Start ab"]) <= f["t"] <= t(o["Fertig gemeldet"])):
                    print("    order in time differs", o["Auftrag"], pl, k, str(e["t"]), o["Start ab"], str(f["t"]), o["Fertig gemeldet"])
print("deliveries: drawn in after 'finished':", okin, "of", nin)
print("returns: pushed out <= Start ab <= place free <= finished:", okout, "of", nout)
print("tray drawn in more than 60 s after the delivery:", len(late))
for x in sorted(late, reverse=True):
    print("    %d s" % x[0], x[1:])

print("\n=== W. Spaces, capitals, empty fields in the keys")
for p in sorted(glob.glob(ROOT + "/*/*.csv") + glob.glob(ROOT + "/The lift/*.log")):
    txt = open(p, encoding="ascii", newline="").read()
    cells = [c for l in txt.split("\r\n") for c in l.split(";")]
    print("  ", os.path.basename(p), "cells with a space at an end:", sum(c != c.strip() for c in cells), "| lines without CRLF:", txt.count("\n") - txt.count("\r\n"))

print("\n=== X. Order numbers: range and gaps")
n = [int(r["Auftrag"][3:]) for r in fls]
print("first", min(n), "last", max(n), "range", max(n) - min(n) + 1, "used", len(n), "not used", max(n) - min(n) + 1 - len(n), "step sizes", collections.Counter(b - a for a, b in zip(sorted(n), sorted(n)[1:])))

print("\n=== Y. Weekend 21./22.11.")
we = {dt.date(2026, 11, 21), dt.date(2026, 11, 22)}
print("server lines with a time on the weekend:", sum(any(r[k] and t(r[k]).date() in we for k in ("Start ab", "Gesendet", "Angenommen", "Fertig gemeldet")) for r in fls), "| workplace lines:", sum(r["t"].date() in we for r in wp), "| lift log files for these days: none in the folder")

print("\n=== Z. 24.11.: mode changes in the lift log and trips between 07:17 and 08:41 (server clock)")
print("   mode changes on 24.11.:", [(str(r["t"]), r["ang"]) for r in lift if r["ev"] == "BETRIEBSART" and r["t"].date() == dt.date(2026, 11, 24)])
print("   mode changes on 19.11.:", [(str(r["t"]), r["ang"]) for r in lift if r["ev"] == "BETRIEBSART" and r["t"].date() == dt.date(2026, 11, 19)])
f = [r["Auftrag"] for r in fls if r["Fertig gemeldet"] and dt.datetime(2026, 11, 24, 7, 52) <= t(r["Fertig gemeldet"]) <= dt.datetime(2026, 11, 24, 8, 42)]
print("   trips finished between 07:52 and 08:42:", len(f), f[0], "...", f[-1])
f = [r["Auftrag"] for r in fls if r["Fertig gemeldet"] and dt.datetime(2026, 11, 19, 13, 0) <= t(r["Fertig gemeldet"]) <= dt.datetime(2026, 11, 19, 13, 45)]
print("   19.11. trips finished between 13:00 and 13:45:", len(f))

print("\n=== AA. Laser on 24.11. around 06:38 (workplace file)")
for r in wp:
    if r["platz"] == "LASER1" and dt.datetime(2026, 11, 24, 6, 20) <= r["t"] <= dt.datetime(2026, 11, 24, 6, 45):
        print("   ", r["t"], r["k"], r["m"])
for r in fls:
    if "LASER1" in (r["Von"], r["Nach"]) and dt.datetime(2026, 11, 24, 6, 25) <= t(r["Start ab"]) <= dt.datetime(2026, 11, 24, 6, 45):
        print("   ", [r[c] for c in ("Auftrag", "Kassette", "Von", "Nach", "Start ab", "Angenommen", "Fertig gemeldet")])

print("\n=== AB. What the delay costs (workplace clock): tray changes since 23.11. 17:04, each 250 s longer")
tot = 0
for pl in ("LASER1", "KANT2", "SCHWEISS1"):
    last, v = None, []
    for r in [x for x in wp if x["platz"] == pl]:
        if r["m"] == "Kassette ausgeschoben":
            last = r
        if r["m"] == "Kassette eingezogen" and last and last["t"].date() == r["t"].date() and last["t"] >= dt.datetime(2026, 11, 23, 17, 4):
            v.append((r["t"] - last["t"]).total_seconds())
    tot += len(v)
    print("  ", pl, "tray changes", len(v))
print("   together", tot, "x 250 s =", round(tot * 250 / 3600, 2), "hours")
