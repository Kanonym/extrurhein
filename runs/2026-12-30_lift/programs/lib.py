# Shared readers for all programs in this folder. Reads the exports as they are, changes nothing.
import csv, glob, os, re, statistics as st
from datetime import datetime, timedelta
BASE = "/srv/cases/lift/Lift/"
F = "%d.%m.%Y %H:%M:%S"
def t(s):
    s = (s or "").strip()
    return datetime.strptime(s, F) if s else None

def fls():
    out = []
    for f in ["FLS/Transportauftraege_KW47.csv", "FLS/Transportauftraege_KW48.csv"]:
        with open(BASE + f, encoding="utf-8", newline="") as fh:
            for n, r in enumerate(csv.DictReader(fh, delimiter=";"), 2):
                out.append(dict(file=f, line=n, id=int(r["Auftrag"].split("-")[1]), kas=int(r["Kassette"][1:]),
                                von=r["Von"], nach=r["Nach"], start=t(r["Start ab"]), sent=t(r["Gesendet"]),
                                acc=t(r["Angenommen"]), done=t(r["Fertig gemeldet"]), msg=(r["Meldung"] or "").strip()))
    return out

def lift():
    out = []
    for f in sorted(glob.glob(BASE + "Lift_Hersteller/LiftControl_*.log")):
        with open(f, encoding="utf-8", newline="") as fh:
            for n, ln in enumerate(fh.read().splitlines(), 1):
                if n <= 2 or not ln.strip():
                    continue
                p = ln.split(";")
                m = re.match(r"ID=(\d+)", p[2]); k = re.match(r"LHM=(\d+)", p[3])
                ang = p[4] if len(p) > 4 else ""
                s = re.search(r"START=(.+)$", ang); q = re.search(r"Q=(\S+)", ang); z = re.search(r"Z=(\S+)", ang)
                out.append(dict(file=os.path.basename(f), line=n, t=t(p[0]), ev=p[1], id=int(m.group(1)) if m else None,
                                kas=int(k.group(1)) if k else None, ang=ang, start=t(s.group(1)) if s else None,
                                q=q.group(1) if q else None, z=z.group(1) if z else None, raw=ln))
    return out

def stations():
    out = []
    for f in sorted(glob.glob(BASE + "Stationen/*.csv")):
        with open(f, encoding="utf-8", newline="") as fh:
            for n, r in enumerate(csv.DictReader(fh, delimiter=";"), 2):
                out.append(dict(file=os.path.basename(f), line=n, t=t(r["Zeit"]), platz=r["Platz"],
                                kas=int(r["Kassette"]), msg=r["Meldung"]))
    return out

PLACE = {"ST01": "LASER1", "ST02": "KANT2", "ST03": "SCHWEISS1"}
SWAP_END = datetime(2026, 11, 23, 15, 50, 25)      # PROGRAMMENDE, old PC (lift clock, old PC)
SWAP_NEW = datetime(2026, 11, 23, 16, 48, 10)      # PROGRAMMSTART, new PC (lift clock, new PC)
def sec(d): return d.total_seconds()
def ms(s):
    sign = "-" if s < 0 else ""
    s = abs(int(round(s)))
    return f"{sign}{s//60}:{s%60:02d}"
def summ(v):
    v = sorted(v)
    return f"n={len(v)} min={v[0]:.0f} median={st.median(v):.1f} mean={st.mean(v):.2f} max={v[-1]:.0f} (s)" if v else "n=0"
