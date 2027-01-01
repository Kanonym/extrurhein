"""Shared reader for the lift case. Reads only files below /srv/desk/k/Factory_files.
Every other script imports this one. It changes nothing."""
import csv
import glob
import os
import re
from datetime import datetime, timedelta
from statistics import median

BASE = "/srv/desk/k/Factory_files"
FMT = "%d.%m.%Y %H:%M:%S"
PLACE = {"ST01": "LASER1", "ST02": "KANT2", "ST03": "SCHWEISS1"}
ENGLISH = {"LASER1": "laser", "KANT2": "bending press", "SCHWEISS1": "welding place", "PUFFER": "shelf"}


def ts(s):
    return datetime.strptime(s.strip(), FMT)


def secs(td):
    return td.total_seconds()


def mmss(s):
    if s is None:
        return "-"
    sign = "-" if s < 0 else ""
    s = abs(int(round(s)))
    if s >= 3600:
        return "%s%d:%02d:%02d" % (sign, s // 3600, s % 3600 // 60, s % 60)
    return "%s%d:%02d" % (sign, s // 60, s % 60)


def lift_log():
    """All lift log lines as dicts, in file order, with file name and line number."""
    out = []
    for path in sorted(glob.glob(BASE + "/The lift/LiftControl_*.log")):
        with open(path, encoding="utf-8", newline="") as f:
            for n, line in enumerate(f, 1):
                line = line.rstrip("\r\n")
                if n <= 2 or not line:
                    continue
                t, ev, order, lhm, info = line.split(";", 4)
                out.append({"file": os.path.basename(path), "line": n, "t": ts(t), "ev": ev,
                            "id": order.replace("ID=", "") or None,
                            "lhm": lhm.replace("LHM=", "") or None, "info": info})
    return out


def lift_orders(log):
    """One dict per order: times of every step on the LIFT clock."""
    o = {}
    for r in log:
        if not r["id"]:
            continue
        d = o.setdefault(r["id"], {"id": r["id"], "lhm": r["lhm"]})
        if r["ev"] == "AUFTRAG_EIN":
            m = re.match(r"Q=(\S+) Z=(\S+) START=(.+)$", r["info"])
            d.update(q=m.group(1), z=m.group(2), start=ts(m.group(3)), ein=r["t"])
        elif r["ev"] == "FAHRT_START":
            d["fahrt"] = r["t"]
        elif r["ev"] == "LHM_AUF":
            d["auf"] = r["t"]
        elif r["ev"] == "LHM_AB":
            d["ab"] = r["t"]
        elif r["ev"] == "FERTIG":
            d["fertig"] = r["t"]
    return o


def fls_orders():
    """One dict per order: times on the FLS clock."""
    o = {}
    for path in sorted(glob.glob(BASE + "/IT/Transportauftraege_KW*.csv")):
        with open(path, encoding="utf-8", newline="") as f:
            for n, r in enumerate(csv.DictReader(f, delimiter=";"), 2):
                i = r["Auftrag"].replace("TA-", "")
                assert i not in o, "order twice: " + i
                o[i] = {"id": i, "kass": r["Kassette"], "von": r["Von"], "nach": r["Nach"],
                        "start": ts(r["Start ab"]), "sent": ts(r["Gesendet"]),
                        "acc": ts(r["Angenommen"]) if r["Angenommen"] else None,
                        "done": ts(r["Fertig gemeldet"]) if r["Fertig gemeldet"] else None,
                        "msg": r["Meldung"], "file": os.path.basename(path), "line": n}
    return o


def machine(name):
    """Events of one work place on its own clock."""
    folder = {"LASER1": "Laser", "KANT2": "Bending press", "SCHWEISS1": "Welding"}[name]
    out = []
    for path in sorted(glob.glob("%s/%s/%s_KW*.csv" % (BASE, folder, name))):
        with open(path, encoding="utf-8", newline="") as f:
            for n, r in enumerate(csv.DictReader(f, delimiter=";"), 2):
                out.append({"t": ts(r["Zeit"]), "kass": r["Kassette"], "msg": r["Meldung"],
                            "file": os.path.basename(path), "line": n})
    return out


# The two fixed points of the case, both read from the lift log of 23.11.
SWAP_OFF = ts("23.11.2026 15:50:25")   # PROGRAMMENDE, old PC
SWAP_ON = ts("23.11.2026 16:48:10")    # PROGRAMMSTART, new PC (on the new PC's own clock)
FLS_UPDATE = ts("23.11.2026 22:15:00")
FLS_RESTART = ts("23.11.2026 22:31:00")


def describe(v):
    v = sorted(v)
    return {"n": len(v), "min": v[0], "median": median(v), "max": v[-1]}
