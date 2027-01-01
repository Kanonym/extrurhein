#!/usr/bin/env python3
"""Reads the seven LiftControl logs, changes nothing, and gives back events and orders.

Used by the other programs in this folder (import lift_read). Run alone it prints an overview:
    python3 lift_read.py | tee lift_read.txt
"""
import collections
import datetime as dt
import pathlib
import re

BASE = pathlib.Path("/srv/desk/h/Factory_files/The lift")
TS = "%d.%m.%Y %H:%M:%S"
DETAIL = re.compile(r"^Q=(\S+) Z=(\S+) START=(\d\d\.\d\d\.\d{4} \d\d:\d\d:\d\d)$")


def t(s):
    return dt.datetime.strptime(s, TS)


def load():
    """All events in file order: dicts with file, line, time, kind, id, lhm, info, raw."""
    events, odd = [], []
    for p in sorted(BASE.glob("LiftControl_*.log")):
        raw = p.read_bytes()
        text = raw.decode("ascii")          # fails loudly if a file is not plain ASCII
        lines = text.split("\r\n")
        if lines[-1] == "":
            lines = lines[:-1]
        for n, line in enumerate(lines, 1):
            if n <= 2:
                continue
            f = line.split(";")
            if len(f) != 5:
                odd.append((p.name, n, line))
                continue
            when, kind, oid, lhm, info = f
            m_id = re.fullmatch(r"ID=(\d+)", oid)
            m_lhm = re.fullmatch(r"LHM=(\d+)", lhm)
            if (oid and not m_id) or (lhm and not m_lhm):
                odd.append((p.name, n, line))
            e = {"file": p.name, "line": n, "time": t(when), "kind": kind,
                 "id": m_id.group(1) if m_id else None,
                 "lhm": m_lhm.group(1) if m_lhm else None, "info": info, "raw": line,
                 "seq": len(events)}
            if kind == "AUFTRAG_EIN":
                m = DETAIL.match(info)
                if not m:
                    odd.append((p.name, n, line))
                else:
                    e["q"], e["z"], e["start"] = m.group(1), m.group(2), t(m.group(3))
            events.append(e)
    return events, odd


ORDER_KINDS = ["AUFTRAG_EIN", "FAHRT_START", "LHM_AUF", "LHM_AB", "FERTIG"]


def orders(events):
    """order id -> kind -> list of events (so a double would show up as two)."""
    o = collections.OrderedDict()
    for e in events:
        if e["id"]:
            o.setdefault(e["id"], collections.defaultdict(list))[e["kind"]].append(e)
    return o


if __name__ == "__main__":
    ev, odd = load()
    print("events", len(ev), " lines that do not fit the format:", len(odd))
    for x in odd:
        print("  odd:", x)
    print("\nper file: first and last event, number of events")
    by = collections.OrderedDict()
    for e in ev:
        by.setdefault(e["file"], []).append(e)
    for f, es in by.items():
        back = [(a["line"], b["line"]) for a, b in zip(es, es[1:]) if b["time"] < a["time"]]
        print(" ", f, es[0]["time"], es[-1]["time"], len(es), "| time runs backwards at lines:", back)
    kinds = collections.Counter(e["kind"] for e in ev)
    print("\nevents by kind:", dict(kinds))
    o = orders(ev)
    print("\ndifferent order numbers:", len(o))
    shapes = collections.Counter()
    for i, d in o.items():
        shapes[tuple((k, len(d[k])) for k in ORDER_KINDS)] += 1
    for s, n in shapes.most_common():
        print("  ", n, s)
    print("\norders that are not complete:")
    for i, d in o.items():
        s = [len(d[k]) for k in ORDER_KINDS]
        if s != [1, 1, 1, 1, 1]:
            print("  ", i, dict(zip(ORDER_KINDS, s)))
            for k in ORDER_KINDS:
                for e in d[k]:
                    print("       ", e["file"], e["line"], e["raw"])
