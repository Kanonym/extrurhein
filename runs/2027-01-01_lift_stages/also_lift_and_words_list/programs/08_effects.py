"""What the people in the hall feel, what was held up by the red lamp on 18 Nov,
what the log shows while maintenance checked the lift on 24 Nov, and shelf 2-11 after the repair."""
import collections
import datetime as dt
import statistics as st
from lift_common import read_logs, parse_order, hms

rows, _ = read_logs()
D = dt.datetime
OFF, ON = D(2026, 11, 23, 15, 50, 25), D(2026, 11, 23, 16, 48, 10)
T = collections.OrderedDict()
for r in rows:
    if r["id"] is None:
        continue
    t = T.setdefault(r["id"], {"id": r["id"], "lhm": r["lhm"]})
    if r["event"] == "AUFTRAG_EIN":
        t["q"], t["z"], t["start"] = parse_order(r["info"])
    t[r["event"]] = r["t"]

go = sorted((t for t in T.values() if "FAHRT_START" in t), key=lambda t: t["FAHRT_START"])

print("trip start minus planned start, by period (without 18 Nov 10:12 to 10:45):")
for name, c in (("before", lambda t: t["FAHRT_START"] < OFF and not D(2026, 11, 18, 10, 12) <= t["FAHRT_START"] <= D(2026, 11, 18, 10, 45)), ("after", lambda t: t["FAHRT_START"] > ON)):
    v = [(t["FAHRT_START"] - t["start"]).total_seconds() for t in go if c(t)]
    print("   ", name, "n", len(v), "on the second", sum(1 for x in v if x == 0), "median", hms(st.median(v)), "max", hms(max(v)))

print("\nheld up by the red lamp on 18 Nov: trips whose planned start was before the lift ran again")
for t in go:
    if D(2026, 11, 18, 10, 10) <= t["FAHRT_START"] <= D(2026, 11, 18, 11, 10):
        print("   ", t["id"], t["lhm"], t["q"], "->", t["z"], "planned", t["start"].time(), "started", t["FAHRT_START"].time(), "late", hms(t["FAHRT_START"] - t["start"]), "done", t["FERTIG"].time())

print("\nexchange at a station: finished tray put down by the worker -> next tray brought by the lift")
ev = collections.defaultdict(list)
for r in rows:
    if r["event"] == "PLATZ_BELEGT" or (r["event"] == "LHM_AB" and r["info"].startswith("ST")):
        ev[r["info"]].append(r)
for s in ("ST01", "ST02", "ST03"):
    for name, lo, hi in (("before", D(2026, 11, 16), D(2026, 11, 23, 15, 45)), ("after", D(2026, 11, 23, 17, 2), D(2026, 11, 25))):
        v = []
        l = ev[s]
        for a, b in zip(l, l[1:]):
            if a["event"] == "PLATZ_BELEGT" and b["event"] == "LHM_AB" and lo <= a["t"] < hi:
                v.append((b["t"] - a["t"]).total_seconds())
        print("   ", s, name, "n", len(v), "min", hms(min(v)), "median", hms(st.median(v)), "max", hms(max(v)))

print("\n24 Nov, between the restart and the chat message 'maintenance finds nothing' (08:41):")
a, b = D(2026, 11, 24, 7, 13, 3), D(2026, 11, 24, 8, 41, 59)
s = [t for t in go if a <= t["FAHRT_START"] <= b]
print("   trips started:", len(s), "| mode lines:", [r["raw"] for r in rows if r["event"] in ("BETRIEBSART", "STOERUNG", "PROGRAMMENDE", "PROGRAMMSTART", "QUITTIERT") and r["t"] >= D(2026, 11, 24)])
marks = [a] + [x for t in s for x in (t["FAHRT_START"], t["FERTIG"])] + [b]
pauses = [(marks[i + 1] - marks[i], marks[i], marks[i + 1]) for i in range(0, len(marks) - 1, 2)]
print("   longest times without a trip:", [(hms(p[0]), str(p[1].time()), str(p[2].time())) for p in sorted(pauses, reverse=True)[:5]])
b2 = D(2026, 11, 24, 10, 20)
s2 = [t for t in go if a <= t["FAHRT_START"] <= b2]
marks = [a] + [x for t in s2 for x in (t["FAHRT_START"], t["FERTIG"])] + [b2]
pauses = [(marks[i + 1] - marks[i], marks[i], marks[i + 1]) for i in range(0, len(marks) - 1, 2)]
print("   until 10:20 (maintenance list saved):", len(s2), "trips, longest times without a trip:", [(hms(p[0]), str(p[1].time()), str(p[2].time())) for p in sorted(pauses, reverse=True)[:5]])

print("\nshelf 2-11:")
u = [t for t in go if "2-11" in (t["q"], t["z"])]
print("   trips to or from 2-11:", len(u), "| after the repair on 18 Nov 10:34:", sum(1 for t in u if t["FAHRT_START"] > D(2026, 11, 18, 10, 35)), "| faults after that:", sum(1 for r in rows if r["event"] == "STOERUNG" and r["t"] > D(2026, 11, 18, 10, 35)))

print("\ntrips that had to wait for a light barrier (source not yet occupied or target not yet free):")
state = {s: [] for s in ("ST01", "ST02", "ST03")}
for r in rows:
    if r["event"] in ("PLATZ_BELEGT", "PLATZ_FREI"):
        state[r["info"]].append((r["t"], r["event"]))
    elif r["event"] == "LHM_AB" and r["info"] in state:
        state[r["info"]].append((r["t"], "PLATZ_BELEGT"))
n = 0
margins = []
for k, t in enumerate(go):
    due = max(t["start"], t["AUFTRAG_EIN"], go[k - 1]["FERTIG"] + dt.timedelta(seconds=2) if k else t["start"])
    for place, want in ((t["q"], "PLATZ_BELEGT"), (t["z"], "PLATZ_FREI")):
        if place in state:
            last = [x for x in state[place] if x[0] <= t["FAHRT_START"]]
            if last and last[-1][1] == want:
                margins.append((due - last[-1][0]).total_seconds())
                if last[-1][0] > due:
                    n += 1
                    print("   ", t["id"], place, want, last[-1][0], "due", due)
print("   found:", n, "of", len(margins), "checked; smallest time between signal and due moment:", min(margins), "s")

print("\nstops in the log:")
for r in rows:
    if r["event"] in ("STOERUNG", "QUITTIERT", "BETRIEBSART", "PROGRAMMENDE", "PROGRAMMSTART"):
        print("   ", r["file"], r["line"], r["raw"])
print("   red lamp 18 Nov: fault to automatic", hms(D(2026, 11, 18, 10, 34, 45) - D(2026, 11, 18, 10, 12, 7)))
print("   PC swap: service to automatic", hms(D(2026, 11, 23, 17, 0, 20) - D(2026, 11, 23, 15, 49, 10)), "as printed (two different clocks)")
print("   restart: program end to automatic", hms(D(2026, 11, 24, 7, 13, 3) - D(2026, 11, 24, 7, 10, 10)))
