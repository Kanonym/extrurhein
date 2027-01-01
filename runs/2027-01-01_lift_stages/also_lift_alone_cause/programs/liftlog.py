"""Shared reader for the LiftControl logs. Imported by the numbered programs in this folder.
Reads only '/srv/desk/g/Factory_files/The lift/*.log'. Changes nothing.

All times are what the lift wrote into its own log, i.e. the clock of the lift's control PC ("lift clock").
START is the start time the order computer wrote into the order ("order computer clock")."""
import datetime as dt, glob, os, re
from collections import OrderedDict

FOLDER = "/srv/desk/g/Factory_files/The lift"
T = "%d.%m.%Y %H:%M:%S"
DETAIL = re.compile(r"Q=(\S+) Z=(\S+) START=(\d\d\.\d\d\.\d{4} \d\d:\d\d:\d\d)")

# the service stop on Monday, exactly as logged
SERVICE_ON = dt.datetime(2026, 11, 23, 15, 49, 10)   # BETRIEBSART Service
PROG_END   = dt.datetime(2026, 11, 23, 15, 50, 25)   # PROGRAMMENDE
PROG_START = dt.datetime(2026, 11, 23, 16, 48, 10)   # PROGRAMMSTART
AUTO_ON    = dt.datetime(2026, 11, 23, 17, 0, 20)    # BETRIEBSART Automatik
RESTART_END   = dt.datetime(2026, 11, 24, 7, 10, 10)
RESTART_START = dt.datetime(2026, 11, 24, 7, 12, 55)


def read_events():
    """Every data line of all logs, in file order: dict(file, line, t, ev, id, lhm, info)."""
    out = []
    for path in sorted(glob.glob(os.path.join(FOLDER, "*.log"))):
        with open(path, encoding="utf-8-sig", newline="") as f:
            for n, raw in enumerate(f, 1):
                line = raw.rstrip("\r\n")
                if not line or line.startswith("#") or line.startswith("Zeit;"):
                    continue
                p = (line.split(";") + [""] * 5)[:5]
                out.append(dict(file=os.path.basename(path), line=n,
                                t=dt.datetime.strptime(p[0], T), ev=p[1],
                                id=p[2].replace("ID=", ""), lhm=p[3].replace("LHM=", ""), info=p[4]))
    return out


def read_orders(events):
    """One record per order ID with everything the log says about it."""
    O = OrderedDict()
    for e in events:
        if not e["id"]:
            continue
        o = O.setdefault(e["id"], dict(id=e["id"], lhm=e["lhm"]))
        if e["ev"] == "AUFTRAG_EIN":
            m = DETAIL.match(e["info"])
            o.update(t_in=e["t"], q=m.group(1), z=m.group(2), start=dt.datetime.strptime(m.group(3), T),
                     in_file=e["file"], in_line=e["line"])
        elif e["ev"] == "FAHRT_START":
            o.update(t_go=e["t"], go_file=e["file"], go_line=e["line"])
        elif e["ev"] == "LHM_AUF":
            o.update(t_up=e["t"], up_at=e["info"])
        elif e["ev"] == "LHM_AB":
            o.update(t_down=e["t"], down_at=e["info"])
        elif e["ev"] == "FERTIG":
            o.update(t_done=e["t"])
    return O


def is_station(p):
    return p.startswith("ST")


def phase(t):
    """'before' or 'after' the service stop on Monday 23.11."""
    return "before" if t < PROG_END else "after"


def mmss(seconds):
    s = int(round(abs(seconds)))
    return ("-" if seconds < 0 else "") + "%d:%02d" % (s // 60, s % 60)
