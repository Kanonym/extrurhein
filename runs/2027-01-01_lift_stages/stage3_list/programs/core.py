#!/usr/bin/env python3
"""Shared part of the build: reads the files of the lift folder and puts them side
by side, one record per transport. NO VALUE IS CHANGED: every field is carried as
the file writes it. Times are parsed only to sort and to calculate differences.

How a record is put together (all four rules wait for the person's yes):
  rule 1  order number   TA-47011 (server)  = ID=47011 (lift)
  rule 2  tray number    K109 (server)      = LHM=0109 (lift) = 109 (workplace)
  rule 3  places         LASER1 = ST01, KANT2 = ST02, SCHWEISS1 = ST03, PUFFER = 1-01 .. 4-12
  rule 4  workplace lines and the lift lines PLATZ_BELEGT / PLATZ_FREI carry no
          order number: n-th visit of a tray at a place = n-th order for it
Rule 5 (add 250 s to the lift times after the PC change) is NOT used anywhere here.
"""
import collections
import csv
import datetime as dt
import glob
import os
import re

ROOT = "/srv/desk/l/Factory_files"
F = "%d.%m.%Y %H:%M:%S"
NOW = dt.datetime(2026, 11, 24, 13, 40)          # given by the person
PLACE = {"LASER1": "ST01", "KANT2": "ST02", "SCHWEISS1": "ST03"}
TRIP = ["AUFTRAG_EIN", "FAHRT_START", "LHM_AUF", "LHM_AB", "FERTIG"]


def t(s):
    return dt.datetime.strptime(s, F) if s else None


def sec(a, b):
    return None if a is None or b is None else int((a - b).total_seconds())


def load_fls():
    out = []
    for p in sorted(glob.glob(ROOT + "/IT/Transportauftraege_*.csv")):
        with open(p, encoding="ascii", newline="") as fh:
            for i, r in enumerate(csv.DictReader(fh, delimiter=";"), 2):
                r["file"], r["line"] = os.path.basename(p), i
                out.append(r)
    return out


def load_lift():
    out = []
    for p in sorted(glob.glob(ROOT + "/The lift/LiftControl_*.log")):
        with open(p, encoding="ascii", newline="") as fh:
            for i, l in enumerate(fh.read().split("\r\n"), 1):
                if not l or l.startswith("#") or l.startswith("Zeit;"):
                    continue
                c = l.split(";")
                out.append(dict(file=os.path.basename(p), line=i, zeit=c[0], t=t(c[0]), ev=c[1], auf=c[2], lhm=c[3], ang=c[4], seq=len(out)))
    return out


def load_wp():
    out = []
    for p in sorted(glob.glob(ROOT + "/*/*_KW4?.csv")):
        if "Transport" in p:
            continue
        with open(p, encoding="ascii", newline="") as fh:
            for i, r in enumerate(csv.DictReader(fh, delimiter=";"), 2):
                out.append(dict(file=os.path.basename(p), line=i, zeit=r["Zeit"], t=t(r["Zeit"]), platz=r["Platz"], k=r["Kassette"], m=r["Meldung"]))
    return out


def load_chat():
    out = []
    p = ROOT + "/Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt"
    with open(p, encoding="utf-8") as fh:
        for i, l in enumerate(fh, 1):
            m = re.match(r"\[(\d\d\.\d\d\.\d{4} \d\d:\d\d)\] ([^:]+): (.*)", l.rstrip("\r\n"))
            if m:
                out.append(dict(line=i, t=dt.datetime.strptime(m.group(1), "%d.%m.%Y %H:%M"), who=m.group(2), text=m.group(3), raw=l.rstrip("\r\n")))
    return out


def refs(lines):
    """'file:3,5,7; file2:9' for a set of source lines."""
    d = collections.OrderedDict()
    for r in lines:
        d.setdefault(r["file"], []).append(r["line"])
    return "; ".join("%s:%s" % (f, ",".join(str(x) for x in sorted(v))) for f, v in d.items())


def join():
    fls, lift, wp = load_fls(), load_lift(), load_wp()
    used_lift, used_wp = set(), set()
    # the lift log changes PC between PROGRAMMENDE and the next PROGRAMMSTART on 23 Nov
    swap = next(r["seq"] for r in lift if r["ev"] == "PROGRAMMSTART" and r["t"].date() == dt.date(2026, 11, 23))
    trip = collections.defaultdict(dict)
    for r in lift:
        if r["auf"]:
            n = r["auf"].replace("ID=", "")
            assert r["ev"] not in trip[n], ("same event twice", r)
            trip[n][r["ev"]] = r
    # lift lines without an order number, in file order, per place and tray
    bel = collections.defaultdict(list)
    frei = collections.defaultdict(list)
    for r in lift:
        if r["ev"] == "PLATZ_BELEGT":
            bel[(r["ang"], r["lhm"])].append(r)
        if r["ev"] == "PLATZ_FREI":
            frei[(r["ang"], r["lhm"])].append(r)
    # workplace lines per place, tray and kind, in time order
    W = collections.defaultdict(list)
    for r in wp:
        W[(r["platz"], r["k"], r["m"].split(" FA-")[0])].append(r)
    cnt = collections.Counter()
    rows = []
    for o in fls:
        n = o["Auftrag"][3:]                                   # rule 1
        L = trip[n]
        ein = L["AUFTRAG_EIN"]
        q, z, start = re.match(r"Q=(\S+) Z=(\S+) START=(.+)", ein["ang"]).groups()
        out_trip = o["Von"] != "PUFFER"                        # tray leaves a workplace
        pl = o["Von"] if out_trip else o["Nach"]
        k = o["Kassette"][1:]                                  # rule 2
        cnt[(pl, k, out_trip)] += 1
        i = cnt[(pl, k, out_trip)] - 1                         # rule 4: n-th visit

        def nth(key):
            v = W[key]
            return v[i] if i < len(v) else None
        if out_trip:
            w = dict(work=nth((pl, k, "Fertig")), out=nth((pl, k, "Kassette ausgeschoben")), free=nth((pl, k, "Platz frei")))
        else:
            w = {"in": nth((pl, k, "Kassette eingezogen")), "work": nth((pl, k, "Start"))}
        w = {a: b for a, b in w.items() if b}
        for b in w.values():
            used_wp.add((b["file"], b["line"]))
        # same-place / tray checks as written
        same = dict(tray=ein["lhm"].replace("LHM=", "").lstrip("0") == k,
                    places=(q == PLACE[pl] and re.fullmatch(r"[1-4]-\d\d", z) is not None) if out_trip else (z == PLACE[pl] and re.fullmatch(r"[1-4]-\d\d", q) is not None),
                    start=start == o["Start ab"],
                    lift_inside=len({x["lhm"] for x in L.values()}) == 1 and ("LHM_AUF" not in L or L["LHM_AUF"]["ang"] == q) and ("LHM_AB" not in L or L["LHM_AB"]["ang"] == z))
        rows.append(dict(n=n, o=o, L=L, q=q, z=z, start=start, out=out_trip, pl=pl, k=k, w=w, same=same,
                         new=ein["seq"] > swap, visit=i))
        for x in L.values():
            used_lift.add(x["seq"])
    # PLATZ_BELEGT / PLATZ_FREI: give each to its trip by place + tray + position in the log
    for r in rows:
        L, sta, lhm = r["L"], PLACE[r["pl"]], r["L"]["AUFTRAG_EIN"]["lhm"]
        r["bel"] = r["frei"] = None
        if r["out"]:
            # the tray was reported at the place before it is picked up, after its last delivery there
            hi = L["LHM_AUF"]["seq"] if "LHM_AUF" in L else 10 ** 9
            c = [x for x in bel[(sta, lhm)] if x["seq"] < hi and x["seq"] not in used_lift]
            if c and (r["w"].get("out") is None or abs(sec(r["w"]["out"]["t"], c[-1]["t"])) < 600):
                r["bel"] = c[-1]
                used_lift.add(c[-1]["seq"])
            if "LHM_AUF" in L:
                c = [x for x in frei[(sta, lhm)] if x["seq"] > L["LHM_AUF"]["seq"] and x["seq"] not in used_lift]
                if c and sec(c[0]["t"], L["LHM_AUF"]["t"]) < 60:
                    r["frei"] = c[0]
                    used_lift.add(c[0]["seq"])
        elif "LHM_AB" in L:
            c = [x for x in frei[(sta, lhm)] if x["seq"] > L["LHM_AB"]["seq"] and x["seq"] not in used_lift]
            wi = r["w"].get("in")
            if c and wi and abs(sec(wi["t"], c[0]["t"])) < 600:
                r["frei"] = c[0]
                used_lift.add(c[0]["seq"])
    return dict(fls=fls, lift=lift, wp=wp, rows=rows, swap=swap, used_lift=used_lift, used_wp=used_wp,
                rest_lift=[r for r in lift if r["seq"] not in used_lift],
                rest_wp=[r for r in wp if (r["file"], r["line"]) not in used_wp])


def calc(r):
    """Differences in seconds. Each says which clocks it uses. Nothing is shifted."""
    o, L, w = r["o"], r["L"], r["w"]
    wf = w.get("free") if r["out"] else w.get("in")
    return dict(
        accept=sec(t(o["Angenommen"]), L["AUFTRAG_EIN"]["t"]),                         # server - lift
        finish=sec(t(o["Fertig gemeldet"]), L["FERTIG"]["t"]) if "FERTIG" in L and o["Fertig gemeldet"] else None,   # server - lift
        place=sec(wf["t"], r["frei"]["t"]) if wf and r["frei"] else None,              # workplace - lift
        late_server=sec(t(o["Fertig gemeldet"]), t(o["Start ab"])) if o["Fertig gemeldet"] else None,                # server only
        late_lift=sec(L["FAHRT_START"]["t"], t(r["start"])) if "FAHRT_START" in L else None,                        # lift only
        trip=sec(L["FERTIG"]["t"], L["FAHRT_START"]["t"]) if "FERTIG" in L else None,                               # lift only
        waited=sec(w["free"]["t"], w["out"]["t"]) if r["out"] and "free" in w and "out" in w else None)             # workplace only


def result(r):
    c = calc(r)
    if "FERTIG" not in r["L"]:
        return "Lift clock 4:10 behind, still open"
    if r["new"]:
        miss = (r["out"] and not r["bel"]) or not r["frei"]
        return "Lift clock 4:10 behind, 1 line missing" if miss else "Lift clock 4:10 behind"
    if r["o"]["Meldung"]:
        return "Fits, late after fault E-117"
    return "Fits"


if __name__ == "__main__":
    J = join()
    R = J["rows"]
    print("transports", len(R), "| lift lines", len(J["lift"]), "on a transport", len(J["used_lift"]), "without", len(J["rest_lift"]),
          "| workplace lines", len(J["wp"]), "on a transport", len(J["used_wp"]), "without", len(J["rest_wp"]))
    print("without a transport:", collections.Counter(r["ev"] for r in J["rest_lift"]))
    print("same tray / places / start / inside the lift log:", [sum(r["same"][k] for r in R) for k in ("tray", "places", "start", "lift_inside")])
    print("results:", collections.Counter(result(r) for r in R))
    for r in R:
        if "missing" in result(r) or "open" in result(r):
            print("  ", r["o"]["Auftrag"], r["o"]["Kassette"], r["o"]["Von"], ">", r["o"]["Nach"], result(r), "| PLATZ_BELEGT", r["bel"] and r["bel"]["zeit"], "| PLATZ_FREI", r["frei"] and r["frei"]["zeit"], "| workplace", {a: b["zeit"] for a, b in r["w"].items()})
    for name in ("accept", "finish", "place"):
        for new in (False, True):
            v = [calc(r)[name] for r in R if r["new"] is new and calc(r)[name] is not None]
            print("  ", name, "new PC" if new else "old PC", "n", len(v), "min", min(v), "max", max(v))
    b = [sec(r["w"]["out"]["t"], r["bel"]["t"]) for r in R if r["bel"]]
    print("   pushed out (workplace) - PLATZ_BELEGT (lift): ", collections.Counter(b))
