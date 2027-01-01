"""Step 5: what are the long gaps? Lists tray changes over 8 min before the swap and over 10 min after it,
and the long jobs, to see whether breaks are hidden in them."""
from load import *
for m in ("LASER1", "KANT2", "SCHWEISS1"):
    E = machine(m)
    print("\n" + ENGLISH[m])
    for i, e in enumerate(E):
        if e["msg"] == "Kassette ausgeschoben":
            nx = [x for x in E[i + 1:i + 6] if x["msg"] == "Kassette eingezogen"]
            if nx and nx[0]["t"].date() == e["t"].date():
                d = secs(nx[0]["t"] - e["t"])
                if d > (480 if e["t"] < SWAP_OFF else 600):
                    fr = [x for x in E[i + 1:i + 6] if x["msg"] == "Platz frei"][0]
                    print("  change  out %s  place free %s  next in %s  = %s" % (e["t"].strftime(FMT), fr["t"].strftime("%H:%M:%S"), nx[0]["t"].strftime("%H:%M:%S"), mmss(d)))
    jobs = []
    for i, e in enumerate(E):
        if e["msg"].startswith("Start FA"):
            f = [x for x in E[i + 1:i + 3] if x["msg"] == e["msg"].replace("Start", "Fertig")]
            if f and f[0]["t"].date() == e["t"].date():
                jobs.append((e["t"], f[0]["t"]))
    lg = [(a, b) for a, b in jobs if secs(b - a) > 1800]
    print("  jobs over 30 min: %d of %d; start times:" % (len(lg), len(jobs)), ", ".join("%s (%s)" % (a.strftime("%d.%m. %H:%M"), mmss(secs(b - a))) for a, b in lg))
