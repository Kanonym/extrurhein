#!/usr/bin/env python3
"""Which clock moved, the lift's or the order computer's? The people at the stations are a third clock:
they give signals (tray ready, tray taken) and they have breaks. If their rhythm moved on the lift's
clock too, it is the lift's clock that is off, not the order computer's.
    python3 lift_breaks.py | tee lift_breaks.txt
"""
import collections
import datetime as dt

from lift_read import ORDER_KINDS, load, orders

ev, _ = load()
o = orders(ev)
STOP = dt.datetime(2026, 11, 23, 15, 50, 25)
RUN = dt.datetime(2026, 11, 23, 16, 48, 10)

# signals given by people at a station: tray ready (PLATZ_BELEGT), tray taken off (PLATZ_FREI not right after a pick-up)
pick = {(d["LHM_AUF"][0]["seq"]) for d in o.values() if d["LHM_AUF"]}
people = []
last_pick = {}
for e in ev:
    if e["kind"] == "LHM_AUF":
        last_pick[(e["info"], e["lhm"])] = e["time"]
    if e["kind"] == "PLATZ_BELEGT":
        people.append((e["info"], "ready", e["time"], e))
    if e["kind"] == "PLATZ_FREI":
        lp = last_pick.get((e["info"], e["lhm"]))
        if lp and 0 <= (e["time"] - lp).total_seconds() <= 2:
            continue                         # the lift took it away, no person involved
        people.append((e["info"], "taken", e["time"], e))
print("signals given by people:", len(people), dict(collections.Counter((p[0], p[1]) for p in people)))

sod = lambda x: x.hour * 3600 + x.minute * 60 + x.second
hms = lambda s: "%02d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60)

print("\n== 1. stretches of the day without any signal at a station, all days before the stop together (longer than 20 min)")
quiet = {}
for s in ("ST01", "ST02", "ST03"):
    v = sorted(sod(p[2]) for p in people if p[0] == s and p[2] <= STOP)
    days = len({p[2].date() for p in people if p[0] == s and p[2] <= STOP})
    print("  ", s, "signals", len(v), "days", days, "first", hms(v[0]), "last", hms(v[-1]))
    for a, b in zip(v, v[1:]):
        if b - a > 20 * 60:
            quiet.setdefault(s, []).append((a, b))
            print("       no signal between", hms(a), "and", hms(b), "=", round((b - a) / 60, 1), "min")

print("\n== 2. signals after the stop that fall into these quiet stretches, on the lift's clock and 250 s later")
for s, kind, when, e in people:
    if when >= RUN:
        x = sod(when)
        for a, b in quiet.get(s, []):
            if a < x < b:
                y = x + 250
                print("  ", s, kind, when, "tray", e["lhm"], "| quiet stretch", hms(a), "-", hms(b),
                      "| with +250 s:", hms(y), "->", "outside" if not a < y < b else "still inside", e["file"], e["line"])

print("\n== 3. the trays that waited through a break: put down, and taken afterwards")
for i, d in o.items():
    a = d["AUFTRAG_EIN"][0]
    if d["LHM_AB"] and a["z"].startswith("ST"):
        dn = d["LHM_AB"][0]
        fr = next((e for e in ev[dn["seq"]:] if e["info"] == a["z"] and e["lhm"] == a["lhm"] and e["kind"] in ("PLATZ_FREI", "PLATZ_BELEGT")), None)
        if fr and fr["kind"] == "PLATZ_FREI" and 300 < (fr["time"] - dn["time"]).total_seconds() < 7200:
            print("  ", a["z"], "tray", a["lhm"], "order", i, "put down", dn["time"], "taken", fr["time"],
                  "| plus 250 s:", (dn["time"] + dt.timedelta(seconds=250)).time(), (fr["time"] + dt.timedelta(seconds=250)).time() if dn["time"] > RUN else "")

print("\n== 4. what happens with trays that are put down shortly before a quiet stretch (before the stop)")
for s, lst in quiet.items():
    for a, b in lst:
        for i, d in o.items():
            an = d["AUFTRAG_EIN"][0]
            if d["LHM_AB"] and an["z"] == s and d["LHM_AB"][0]["time"] <= STOP:
                dn = d["LHM_AB"][0]
                x = sod(dn["time"])
                if a - 420 <= x <= b:
                    fr = next((e for e in ev[dn["seq"]:] if e["info"] == s and e["lhm"] == an["lhm"] and e["kind"] == "PLATZ_FREI"), None)
                    print("  ", s, "stretch", hms(a), "-", hms(b), "| put down", dn["time"], "taken", fr["time"].time(), "after", int((fr["time"] - dn["time"]).total_seconds()), "s")

print("\n== 5. first and last signal of people per day (lift clock)")
by = collections.OrderedDict()
for s, kind, when, e in people:
    by.setdefault(when.date(), []).append((when, s, kind))
for d, v in by.items():
    print("  ", d, "first", v[0][0].time(), v[0][1], v[0][2], "| last", v[-1][0].time(), v[-1][1], v[-1][2])
