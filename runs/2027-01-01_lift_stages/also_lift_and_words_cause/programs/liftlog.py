"""Shared reader for the LiftControl logs. Times are the lift's own clock, except START, which the
order computer (FLS) wrote into the order on ITS clock."""
import glob, re
from datetime import datetime, timedelta
import pandas as pd

BASE = "/srv/desk/i/Factory_files/The lift/"
FMT = "%d.%m.%Y %H:%M:%S"
SWAP_END = datetime(2026, 11, 23, 15, 50, 25)    # PROGRAMMENDE of the old PC
SWAP_NEW = datetime(2026, 11, 23, 16, 48, 10)    # PROGRAMMSTART on the new PC

def events():
    rows = []
    for p in sorted(glob.glob(BASE + "LiftControl_*.log")):
        name = p.rsplit("/", 1)[1]
        for i, l in enumerate(open(p, encoding="ascii").read().splitlines(), 1):
            if l.startswith("#") or l.startswith("Zeit;") or not l.strip():
                continue
            t, ev, oid, lhm, info = l.split(";")
            r = dict(file=name, line=i, t=datetime.strptime(t, FMT), ev=ev,
                     id=int(oid[3:]) if oid else None, lhm=lhm[4:] if lhm else None, info=info)
            if ev == "AUFTRAG_EIN":
                m = re.match(r"Q=(\S+) Z=(\S+) START=(.+)$", info)
                r.update(q=m[1], z=m[2], start=datetime.strptime(m[3], FMT))
            rows.append(r)
    return pd.DataFrame(rows)

def orders(ev=None):
    ev = events() if ev is None else ev
    o = ev[ev.ev == "AUFTRAG_EIN"].set_index("id")[["t", "lhm", "q", "z", "start", "file", "line"]]
    o = o.rename(columns={"t": "ein"})
    for k, c in (("FAHRT_START", "fahrt"), ("LHM_AUF", "auf"), ("LHM_AB", "ab"), ("FERTIG", "fertig")):
        o[c] = ev[ev.ev == k].set_index("id").t
    return o.reset_index()
