"""How long does a station wait for the next cassette? Time from the end of one step
(Ende) to the start of the next step (Beginn) at the same station, both weeks.

Left out of the comparison, and counted below:
 - gaps that hold a recorded stop at the station (tool, nozzle, torch, gas, angle, sheet)
 - gaps that hold the 30 min break (longer than 25 min)
 - gaps over night or over the weekend
 - the lift fault on 18 November and the lift lock on 23 November
"""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from statistics import mean, median

from read_files import DAY, STATIONS, bookings, plan, rates, stops

B = bookings("FLS/Rueckmeldungen_KW47.csv") + bookings("FLS/Rueckmeldungen_KW48.csv")
S = stops("FLS/Stillstaende_KW47.csv") + stops("FLS/Stillstaende_KW48.csv")
NORM = 5.5     # Schichtmodell: Kassettenwechsel, Richtwert
R = rates()

gaps = []
for s in STATIONS:
    rows = sorted((r for r in B if r["Station"] == s), key=lambda r: r["von"])
    for a, b in zip(rows, rows[1:]):
        g = int((b["von"] - a["bis"]).total_seconds() // 60)
        why = ""
        if a["bis"].date() != b["von"].date():
            why = "night"
        else:
            for e in S:
                if e["Station"] == s and e["flag"] != "end_before_start" and e["von"] >= a["bis"] - timedelta(minutes=1) and e["bis"] <= b["von"] + timedelta(minutes=1):
                    why = {"40": "lock", "31": "fault", "99": ""}.get(e["Grund"], "stop")
            if not why and g > 25:
                why = "break"
        gaps.append(dict(s=s, g=g, why=why, end=a["bis"], start=b["von"], a=a, b=b))

print("gaps", len(gaps), Counter(x["why"] or "plain" for x in gaps))
LOCK = datetime(2026, 11, 23, 15, 46)
plain = [x for x in gaps if not x["why"]]
last = [x for x in plain if x["end"].date() < DAY]
before = [x for x in plain if x["end"].date() == DAY and x["end"] < LOCK]
after = [x for x in plain if x["end"].date() == DAY and x["end"] >= LOCK]


def show(name, xs):
    v = [x["g"] for x in xs]
    print("%-34s n %3d  median %4.1f  mean %5.2f  min %d  max %d  longer than 8 min: %d" % (name, len(v), median(v), mean(v), min(v), max(v), sum(1 for i in v if i > 8)))


print("\nPlain cassette changes, minutes")
show("last week, all stations", last)
for d in range(16, 21):
    show("  %d November" % d, [x for x in last if x["end"].day == d])
show("  last week, late shifts only", [x for x in last if x["end"].hour >= 14])
show("  last week, 17:15 to 22:00", [x for x in last if (x["end"].hour, x["end"].minute) >= (17, 15)])
show("Monday until the lock", before)
show("Monday after the lock", after)
for s in STATIONS:
    show("  last week " + s, [x for x in last if x["s"] == s])
    show("  Monday until the lock " + s, [x for x in before if x["s"] == s])
    show("  Monday after the lock " + s, [x for x in after if x["s"] == s])
print("shortest after the lock against longest before it (Monday):", min(x["g"] for x in after), "against", max(x["g"] for x in before))
print("longest plain change last week:", max((x["g"], x["s"], str(x["end"])) for x in last))

print("\nEvery change on Monday from 15:00 on (station, end of step, start of next, minutes)")
for x in sorted((x for x in gaps if x["end"] >= datetime(2026, 11, 23, 15, 0)), key=lambda x: x["end"]):
    print("  %-10s %s line %d -> %s line %d  %3d min %s" % (x["s"], x["end"].strftime("%H:%M"), x["a"]["_line"], x["start"].strftime("%H:%M"), x["b"]["_line"], x["g"], x["why"]))

un = [e for e in S if e["von"].date() == DAY and e["Grund"] == "99"]
hit = 0
for e in un:
    m = [x for x in gaps if x["s"] == e["Station"] and abs((x["end"] - e["von"]).total_seconds()) <= 60]
    last_step = max(r["bis"] for r in B if r["Station"] == e["Station"])
    if m:
        hit += 1
    else:
        print("  wait without a following booking: %s %s-%s, last booked step ended %s" % (e["Station"], e["von"].strftime("%H:%M"), e["bis"].strftime("%H:%M"), last_step.strftime("%H:%M")))
print("waits with code 99:", len(un), "| start within 1 min of the end of a step and end with the next step:", hit)
before99 = [e for e in S if e["Grund"] == "99" and e["von"] < datetime(2026, 11, 23, 17, 15)]
print("code 99 before the lock was lifted, both weeks:", len(before99))

print("\nWhat the lift cost beyond a normal change (%.1f min each)" % NORM)
lock = [e for e in S if e["von"].date() == DAY and e["Grund"] == "40"]
for name, xs in (("lock (40)", lock), ("waits after it (99)", un)):
    m = sum(e["min"] for e in xs)
    extra = m - NORM * len(xs)
    eur = sum((e["min"] - NORM) / 60 * R[e["Station"]][0] for e in xs)
    print("  %-20s %2d waits, %3d min recorded, %5.1f min beyond normal, %.2f EUR beyond normal" % (name, len(xs), m, extra, eur))
tot = [e["min"] - NORM for e in lock + un]
print("  together %.1f min beyond normal" % sum(tot))

print("\nWere the machines themselves slower? Minutes per step (Beginn to Ende), without steps that hold the break or a night")
dur = defaultdict(list)
for r in B:
    m = int((r["bis"] - r["von"]).total_seconds() // 60)
    if r["von"].date() != r["bis"].date() or m > 35:
        continue
    k = "last week" if r["bis"].date() < DAY else ("Monday early" if r["bis"] <= datetime(2026, 11, 23, 14, 0) else "Monday late")
    dur[(r["Station"], k)].append(m)
for s in STATIONS:
    for k in ("last week", "Monday early", "Monday late"):
        v = dur[(s, k)]
        print("  %-10s %-13s n %3d  median %4.1f  mean %5.2f" % (s, k, len(v), median(v), mean(v)))

print("\nWhat today looks like if every change keeps taking as long as after the lock (estimate)")
m_after, m_last = mean(x["g"] for x in after), mean(x["g"] for x in last)
print("  mean change after the lock %.2f min, last week %.2f min, plan value %.1f min" % (m_after, m_last, NORM))
std = {r["station"]: r["std"] for r in plan()}
su = [0, 0]
for s in STATIONS:
    n, a = 900 / (std[s] + NORM), 900 / (std[s] + m_after)
    su[0] += n
    su[1] += a
    print("  %-10s 900 min / (%.1f + %.1f) = %.1f steps, with slow changes %.1f steps, %.1f fewer" % (s, std[s], NORM, n, a, n - a))
print("  all three: %.0f fewer steps in two shifts (%.1f against %.1f)" % (su[0] - su[1], su[1], su[0]))
print("  extra waiting per change %.1f min; per station and day about %.0f min" % (m_after - NORM, (m_after - NORM) * 900 / (sum(std.values()) / 3 + m_after)))

print("\nPlan against time available: planned steps x (Richtwert + 5.5 min), 900 min per station")
for s in STATIONS:
    n = sum(1 for r in plan() if r["station"] == s)
    print("  %-10s %d x (%.1f + 5.5) = %.0f min" % (s, n, std[s], n * (std[s] + NORM)))

print("\nThe two orders needed today, minutes of work left at plan values (work %s, change after the lock %.0f min)" % (std, m_after))
print("  FA-209864: Kantbank 2 %.1f + change + Schweissplatz 1 %.1f = %.0f min" % (std["KANT2"], std["SCHWEISS1"], std["KANT2"] + std["SCHWEISS1"] + m_after))
print("  FA-209868: Laser 1 %.1f + change + Kantbank 2 %.1f + change + Schweissplatz 1 %.1f = %.0f min" % (std["LASER1"], std["KANT2"], std["SCHWEISS1"], sum(std.values()) + 2 * m_after))
