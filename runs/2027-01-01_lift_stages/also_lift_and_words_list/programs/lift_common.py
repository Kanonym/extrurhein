"""Reads the seven LiftControl logs as they are. Changes nothing.

Used by the other programs in this folder.
"""
import datetime as dt
import glob
import os
import re

BASE = "/srv/desk/j/Factory_files"
LOGDIR = os.path.join(BASE, "The lift")
FMT = "%d.%m.%Y %H:%M:%S"


def read_logs():
    """One dict per log line: file, line number, time, event, order id, tray, details."""
    rows, rejects = [], []
    for path in sorted(glob.glob(os.path.join(LOGDIR, "LiftControl_*.log"))):
        name = os.path.basename(path)
        with open(path, encoding="utf-8", newline="") as fh:
            for no, raw in enumerate(fh.read().split("\r\n"), 1):
                if raw == "" or raw.startswith("#") or raw.startswith("Zeit;"):
                    continue
                parts = raw.split(";")
                if len(parts) != 5:
                    rejects.append((name, no, raw))
                    continue
                zeit, event, auftrag, lhm, angaben = parts
                rows.append({
                    "file": name, "line": no,
                    "t": dt.datetime.strptime(zeit, FMT),
                    "event": event,
                    "id": int(auftrag[3:]) if auftrag.startswith("ID=") else None,
                    "lhm": lhm[4:] if lhm.startswith("LHM=") else None,
                    "info": angaben, "raw": raw,
                })
    return rows, rejects


ORDER_RE = re.compile(r"^Q=(\S+) Z=(\S+) START=(\d\d\.\d\d\.\d{4} \d\d:\d\d:\d\d)$")


def parse_order(info):
    m = ORDER_RE.match(info)
    if not m:
        raise ValueError(info)
    return m.group(1), m.group(2), dt.datetime.strptime(m.group(3), FMT)


def hms(td):
    """A timedelta or seconds as m:ss with sign."""
    s = int(round(td.total_seconds() if hasattr(td, "total_seconds") else td))
    sign = "-" if s < 0 else ""
    s = abs(s)
    if s >= 3600:
        return "%s%d:%02d:%02d" % (sign, s // 3600, s % 3600 // 60, s % 60)
    return "%s%d:%02d" % (sign, s // 60, s % 60)
