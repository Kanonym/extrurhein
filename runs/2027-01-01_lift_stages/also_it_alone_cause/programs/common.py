"""Loads the eight logs exactly as delivered. Nothing is corrected here."""
import csv, datetime as dt, os
BASE = "/srv/desk/q/Factory_files"
FMT = "%d.%m.%Y %H:%M:%S"
STATIONS = {
    "LASER1": ["Laser/LASER1_KW47.csv", "Laser/LASER1_KW48.csv"],
    "KANT2": ["Bending press/KANT2_KW47.csv", "Bending press/KANT2_KW48.csv"],
    "SCHWEISS1": ["Welding/SCHWEISS1_KW47.csv", "Welding/SCHWEISS1_KW48.csv"],
}
ORDERS = ["IT/Transportauftraege_KW47.csv", "IT/Transportauftraege_KW48.csv"]

def ts(s):
    s = s.strip()
    return dt.datetime.strptime(s, FMT) if s else None

def load_station(name):
    out = []
    for f in STATIONS[name]:
        with open(os.path.join(BASE, f), encoding="utf-8", newline="") as fh:
            for i, r in enumerate(csv.DictReader(fh, delimiter=";"), start=2):
                out.append({"file": f, "line": i, "t": ts(r["Zeit"]), "platz": r["Platz"], "kas": r["Kassette"], "msg": r["Meldung"]})
    return out

def load_orders():
    out = []
    for f in ORDERS:
        with open(os.path.join(BASE, f), encoding="utf-8", newline="") as fh:
            for i, r in enumerate(csv.DictReader(fh, delimiter=";"), start=2):
                out.append({"file": f, "line": i, "ta": r["Auftrag"], "kas": r["Kassette"], "von": r["Von"], "nach": r["Nach"],
                            "ab": ts(r["Start ab"]), "sent": ts(r["Gesendet"]), "acc": ts(r["Angenommen"]), "done": ts(r["Fertig gemeldet"]),
                            "msg": r["Meldung"]})
    return out

def s(td):
    return td.total_seconds()
