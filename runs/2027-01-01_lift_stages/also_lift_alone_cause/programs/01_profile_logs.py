#!/usr/bin/env python3
"""Step 1: what is in the seven LiftControl logs? Structure, event types, windows, order of time stamps.
Reads only the files in 'The lift'. Writes nothing."""
import collections, datetime as dt, glob, os, re

FOLDER = "/srv/desk/g/Factory_files/The lift"
T = "%d.%m.%Y %H:%M:%S"

def rows(path):
    """Yield (line_no, time, event, order, carrier, detail, raw). Header lines are returned separately."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        for n, raw in enumerate(f, 1):
            line = raw.rstrip("\r\n")
            if not line:
                yield n, None, "EMPTY", "", "", "", line; continue
            if line.startswith("#") or line.startswith("Zeit;"):
                yield n, None, "HEADER", "", "", "", line; continue
            p = line.split(";")
            try:
                t = dt.datetime.strptime(p[0], T)
            except ValueError:
                yield n, None, "UNPARSED", "", "", "", line; continue
            p += [""] * (5 - len(p))
            yield n, t, p[1], p[2], p[3], ";".join(p[4:]), line

if __name__ == "__main__":
    events_all = collections.Counter()
    for path in sorted(glob.glob(os.path.join(FOLDER, "*.log"))):
        name = os.path.basename(path)
        R = list(rows(path))
        data = [r for r in R if r[1]]
        ev = collections.Counter(r[2] for r in data)
        events_all += ev
        print("==", name, "| lines", len(R), "| data rows", len(data),
              "| first", data[0][1], "| last", data[-1][1])
        print("   headers:", [r[6] for r in R if r[2] == "HEADER"])
        print("   unparsed:", [(r[0], r[6]) for r in R if r[2] in ("UNPARSED", "EMPTY")][:10])
        print("   events:", dict(ev.most_common()))
        back = [(a[0], a[6], b[6]) for a, b in zip(data, data[1:]) if b[1] < a[1]]
        print("   time stamps going backwards:", len(back))
        for b in back[:10]:
            print("      line", b[0], "|", b[1], "  ->  ", b[2])
        gaps = sorted(((b[1]-a[1]).total_seconds(), a[0], a[6], b[6]) for a, b in zip(data, data[1:]))[::-1][:6]
        print("   longest gaps between two lines (s):")
        for g in gaps:
            print("      %5d s after line %d | %s  ->  %s" % (g[0], g[1], g[2], g[3]))
        print("   shapes of the detail field:", collections.Counter(
            (r[2], re.sub(r"\d", "9", r[5])) for r in data).most_common(40))
        print()
    print("ALL EVENTS:", dict(events_all.most_common()))
