#!/usr/bin/env python3
"""Step 8: a few remaining checks that the report quotes. Reads only.
Run: python3 08_extra_checks.py | tee 08_extra_checks.txt
"""
import collections
import datetime as dt
import statistics as st
from core import *

J = join()
R = J["rows"]
print("trays per source:", "server", len({r["Kassette"] for r in J["fls"]}), "| lift", len({r["lhm"] for r in J["lift"] if r["lhm"]}),
      {p: len({r["k"] for r in J["wp"] if r["platz"] == p}) for p in PLACE})
print("sent to accepted (server), seconds: min/max", min(sec(t(r["Angenommen"]), t(r["Gesendet"])) for r in J["fls"]), max(sec(t(r["Angenommen"]), t(r["Gesendet"])) for r in J["fls"]))
fa = collections.defaultdict(list)
for r in J["wp"]:
    if "FA-" in r["m"]:
        fa[r["m"].split(" ")[1]].append(r)
order = collections.Counter()
for k, v in fa.items():
    seq = []
    for r in sorted(v, key=lambda q: q["t"]):
        if not seq or seq[-1] != r["platz"]:
            seq.append(r["platz"])
    order[" > ".join(seq)] += 1
print("way of the production orders through the workplaces:", dict(order))
for pl in PLACE:
    d = {"old": [], "new": []}
    s = {}
    for r in [x for x in J["wp"] if x["platz"] == pl]:
        if r["m"].startswith("Start"):
            s = r
        if r["m"].startswith("Fertig") and s and s["t"].date() == r["t"].date():
            d["new" if s["t"] >= dt.datetime(2026, 11, 23, 17, 4) else "old"].append(sec(r["t"], s["t"]) / 60)
    print("work time per tray, minutes, median", pl, {k: (len(v), round(st.median(v), 1)) for k, v in d.items()})
g = [sec(b["t"], a["t"]) for a, b in zip(J["lift"], J["lift"][1:]) if b["ev"] == "GRUNDSTELLUNG" and a["ev"] in ("FERTIG", "PLATZ_FREI")]
fin = None
h = []
for r in J["lift"]:
    if r["ev"] == "FERTIG":
        fin = r
    if r["ev"] == "GRUNDSTELLUNG" and fin:
        h.append(sec(r["t"], fin["t"]))
print("finished to home place, seconds: min/median", min(h), st.median(h), "| home place is always", {r["ang"] for r in J["lift"] if r["ev"] == "GRUNDSTELLUNG"})
x = next(r for r in R if r["o"]["Auftrag"] == "TA-49484")
print("example TA-49484:", {k: v["zeit"] for k, v in x["L"].items()}, "| ready", x["bel"]["zeit"], "| free", x["frei"]["zeit"], "| workplace", {k: v["zeit"] for k, v in x["w"].items()}, "| server", x["o"]["Start ab"], x["o"]["Fertig gemeldet"])
print("events in the lift log that the handbook names as faults:", [r["zeit"] + " " + r["ang"] for r in J["lift"] if r["ev"] == "STOERUNG"])
inside = 0
upd = dt.datetime(2026, 11, 23, 22, 31)
for a in sorted({(r["Von"], r["Nach"]) for r in J["fls"]}):
    v = [(t(r["Gesendet"]), sec(t(r["Start ab"]), t(r["Gesendet"]))) for r in J["fls"] if (r["Von"], r["Nach"]) == a]
    b, c = [s for q, s in v if q < upd], [s for q, s in v if q >= upd]
    inside += min(b) <= min(c) and max(c) <= max(b)
print("directions where the lead time after the server update lies inside the range before it:", inside, "of 6")
g = [(sec(b["t"], a["t"]), a["zeit"], b["zeit"]) for a, b in zip([r for r in J["lift"] if r["ev"] == "FERTIG"], [r for r in J["lift"] if r["ev"] == "FERTIG"][1:]) if a["t"].date() == dt.date(2026, 11, 24) and a["t"] < dt.datetime(2026, 11, 24, 9, 40)]
print("longest pauses between two trips on 24.11. until 09:40 (lift clock):", sorted(g, reverse=True)[:4])
