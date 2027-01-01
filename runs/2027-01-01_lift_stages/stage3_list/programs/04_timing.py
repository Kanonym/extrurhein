#!/usr/bin/env python3
"""Step 4: lateness, measured on ONE clock at a time (no time is shifted), and
the other suspects: server update, restart, mechanics, light barrier.
Run: python3 04_timing.py | tee 04_timing.txt
"""
import csv, glob, os, re, collections, statistics as st, datetime as dt

ROOT = "/srv/desk/l/Factory_files"
F = "%d.%m.%Y %H:%M:%S"


def t(s):
    return dt.datetime.strptime(s, F) if s else None


def sec(a, b):
    return (a - b).total_seconds()


def q(v):
    v = sorted(v)
    n = len(v)
    return "n %d min %g p10 %g median %g p90 %g max %g" % (n, v[0], v[int(.1 * n)], st.median(v), v[min(n - 1, int(.9 * n))], v[-1])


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
by = collections.defaultdict(dict)
for r in lift:
    if r["id"]:
        by[r["id"]][r["ev"]] = r

SWAP_IDX = next(i for i, r in enumerate(lift) if r["ev"] == "PROGRAMMSTART" and r["t"].day == 23)
pos = {(r["file"], r["line"]): i for i, r in enumerate(lift)}
newpc = {x for x in by if pos[(by[x]["AUFTRAG_EIN"]["file"], by[x]["AUFTRAG_EIN"]["line"])] > SWAP_IDX}
done_new = {x for x in by if "FAHRT_START" in by[x] and pos[(by[x]["FAHRT_START"]["file"], by[x]["FAHRT_START"]["line"])] > SWAP_IDX}
print("orders accepted by the new PC", len(newpc), "trips started on the new PC", len(done_new), "accepted on old, driven on new", sorted(done_new - newpc))
print("first order accepted by the new PC:", [(r["Auftrag"], r["Angenommen"]) for r in fls if r["Auftrag"][3:] in newpc][0], str(by[[r["Auftrag"][3:] for r in fls if r["Auftrag"][3:] in newpc][0]]["AUFTRAG_EIN"]["t"]))

print("\n=== H. On the SERVER clock only: finished minus 'Start ab'")
for lab, sel in (("old PC", lambda x: x not in done_new), ("new PC", lambda x: x in done_new)):
    v = [sec(t(r["Fertig gemeldet"]), t(r["Start ab"])) for r in fls if r["Fertig gemeldet"] and sel(r["Auftrag"][3:])]
    print(" ", lab, q(v), "| 250 s or more late:", sum(s >= 250 for s in v))
print("=== I. On the LIFT clock only: trip start minus START")
for lab, sel in (("old PC", lambda x: x not in done_new), ("new PC", lambda x: x in done_new)):
    v = [sec(by[r["Auftrag"][3:]]["FAHRT_START"]["t"], t(r["Start ab"])) for r in fls if "FAHRT_START" in by[r["Auftrag"][3:]] and sel(r["Auftrag"][3:])]
    print(" ", lab, q(v), "| exactly 0 s:", sum(s == 0 for s in v), "| before START:", sum(s < 0 for s in v), "| more than 120 s:", sum(s > 120 for s in v))
print("=== J. On the WORKPLACE clock only: tray pushed out until taken away")
for pl in ("LASER1", "KANT2", "SCHWEISS1"):
    last = {}
    v = {"old": [], "new": []}
    for r in [x for x in wp if x["platz"] == pl]:
        if r["m"] == "Kassette ausgeschoben":
            last = r
        if r["m"] == "Platz frei" and last:
            side = "new" if r["t"] >= dt.datetime(2026, 11, 23, 17, 4) else "old"
            v[side].append((sec(r["t"], last["t"]), str(last["t"]), r["k"]))
    for s in v:
        print("  ", pl, s, q([x[0] for x in v[s]]), "longest", sorted(v[s], reverse=True)[:3])
print("=== K. On the WORKPLACE clock only: changeover, tray pushed out until next tray drawn in")
for pl in ("LASER1", "KANT2", "SCHWEISS1"):
    last = None
    v = {"old": [], "new": []}
    for r in [x for x in wp if x["platz"] == pl]:
        if r["m"] == "Kassette ausgeschoben":
            last = r
        if r["m"] == "Kassette eingezogen" and last:
            d = sec(r["t"], last["t"])
            if last["t"].date() == r["t"].date():
                side = "new" if last["t"] >= dt.datetime(2026, 11, 23, 17, 4) else "old"
                v[side].append((d, str(last["t"]), r["k"]))
    for s in v:
        print("  ", pl, s, q([x[0] for x in v[s]]), "longest", sorted(v[s], reverse=True)[:3])

print("\n=== L. Mechanics: trip time, start to finish, on the lift clock")
for lab, sel in (("old PC", lambda x: x not in done_new), ("new PC", lambda x: x in done_new)):
    v = [(sec(by[x]["FERTIG"]["t"], by[x]["FAHRT_START"]["t"]), x) for x in by if "FERTIG" in by[x] and sel(x)]
    print(" ", lab, q([a for a, _ in v]), "longest", sorted(v, reverse=True)[:4])

print("\n=== M. Server update 23.11. 22:15 / restart 22:31: lead time 'Start ab' minus 'Gesendet'")
upd = dt.datetime(2026, 11, 23, 22, 31)
for a, b in (("KANT2", "PUFFER"), ("PUFFER", "KANT2"), ("LASER1", "PUFFER"), ("PUFFER", "LASER1"), ("SCHWEISS1", "PUFFER"), ("PUFFER", "SCHWEISS1")):
    for lab, f in (("before", lambda x: x < upd), ("after", lambda x: x >= upd)):
        v = [sec(t(r["Start ab"]), t(r["Gesendet"])) for r in fls if r["Von"] == a and r["Nach"] == b and f(t(r["Gesendet"])) and sec(t(r["Start ab"]), t(r["Gesendet"])) < 7200]
        print("  ", a, ">", b, lab, q(v))
print("=== N. Late trips on the new PC, before and after the server update, and around the restart (server clock: finished minus Start ab)")
for lab, lo, hi in (("23.11. 17:04 to 22:00, before the update", dt.datetime(2026, 11, 23, 17, 4), upd), ("24.11. 06:00 to 07:14, after update, before restart", upd, dt.datetime(2026, 11, 24, 7, 14, 20)), ("24.11. from 07:17, after restart", dt.datetime(2026, 11, 24, 7, 17, 5), dt.datetime(2026, 11, 25))):
    v = [sec(t(r["Fertig gemeldet"]), t(r["Start ab"])) for r in fls if r["Fertig gemeldet"] and r["Auftrag"][3:] in newpc and lo <= t(r["Fertig gemeldet"]) < hi]
    d = [sec(t(r["Angenommen"]), by[r["Auftrag"][3:]]["AUFTRAG_EIN"]["t"]) for r in fls if r["Auftrag"][3:] in newpc and lo <= t(r["Angenommen"]) < hi]
    print("  ", lab, q(v), "| clock difference", q(d))
print("same for the old PC", q([sec(t(r["Fertig gemeldet"]), t(r["Start ab"])) for r in fls if r["Fertig gemeldet"] and r["Auftrag"][3:] not in done_new]))

print("\n=== O. Trips finished per clock hour (server)")
h = collections.defaultdict(lambda: collections.Counter())
for r in fls:
    if r["Fertig gemeldet"]:
        x = t(r["Fertig gemeldet"])
        h[x.hour][x.date()] += 1
days = sorted({d for c in h.values() for d in c})
print("hour ", " ".join(d.strftime("%d.%m") for d in days))
for k in sorted(h):
    print("  %02d " % k, " ".join("%5d" % h[k][d] for d in days))
