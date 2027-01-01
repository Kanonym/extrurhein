# What the later starts mean at the machines; which trips were waiting when somebody wrote a message; speed of the lift itself.
import runpy, io, contextlib, datetime as dt, statistics as st, re, pathlib, collections
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path("/srv/desk/p/scratch/02_match.py")
O, V, sec = g["O"], g["V"], g["sec"]
D = dt.datetime
SW0, SW1 = D(2026,11,23,15,42), D(2026,11,23,17,5)
ms = lambda x: f"{int(x//60)}:{int(round(x%60)):02d}"
print("### tray pushed out -> next tray pulled in, per machine (breaks, nights, fault of 18.11. and the swap itself left out: only waits under 15 min)")
for pl, vs in V.items():
    for lab, lo, hi in (("before", D(2026,11,16), SW0), ("after", D(2026,11,23,17,17), D(2026,11,25))):
        w = [sec(a["pushed"]["time"], b["pulled"]["time"]) for a, b in zip(vs, vs[1:]) if lo <= a["pushed"]["time"] < hi]
        x = [d for d in w if d < 900]
        print("  ", pl, lab, "n", len(x), "left out", len(w)-len(x), "median", ms(st.median(x)), "min", ms(min(x)), "max", ms(max(x)))
print("\n### jobs finished per machine between 06:00 and 13:25 on each day")
for pl, vs in V.items():
    c = collections.Counter(v["finish"]["time"].date().isoformat() for v in vs if "finish" in v and dt.time(6) <= v["finish"]["time"].time() <= dt.time(13,25))
    print("  ", pl, dict(c))
print("### jobs finished per machine in the late shift 14:00-22:00")
for pl, vs in V.items():
    c = collections.Counter(v["finish"]["time"].date().isoformat() for v in vs if "finish" in v and dt.time(14) <= v["finish"]["time"].time() <= dt.time(22))
    print("  ", pl, dict(c))
print("\n### the move itself: place free -> reported done (seconds)")
for lab, lo, hi in (("before", D(2026,11,16), SW0), ("after", SW1, D(2026,11,25))):
    x = [sec(o["free"], o["done"]) for o in O if o["free"] and o["done"] and lo <= o["start"] < hi]
    print("  ", lab, "n", len(x), "min", min(x), "median", st.median(x), "max", max(x))
print("\n### finished trips after the swap: how late")
a = [o for o in O if o["start"] >= SW1 and o["done"]]
x = [sec(o["start"], o["done"]) for o in a]
print("   n", len(a), "min", ms(min(x)), "median", ms(st.median(x)), "max", ms(max(x)), "first", a[0]["id"], a[0]["start"], "last", a[-1]["id"])
b = [o for o in O if o["done"] and o["start"] < SW0 and not o["msg"]]
y = [sec(o["start"], o["done"]) for o in b]
print("   before, without the 5 overdue: n", len(b), "min", ms(min(y)), "median", ms(st.median(y)), "max", ms(max(y)))
m = [o for o in O if SW0 <= o["start"] < SW1]; print("   start ab inside the service window:", [(o["id"], str(o["start"]), str(o["done"])) for o in m])
u = [o for o in a if o["done"] < D(2026,11,23,22,15)]; print("   late trips done before the FLS update (23.11. 22:15):", len(u), u[0]["id"], "..", u[-1]["id"])
print("   overlap of the two groups: longest before", ms(max(y)), "| shortest after", ms(min(x)))
ov = [sec(o["start"], o["done"]) for o in O if o["msg"]]; print("   overdue marks: delays", [ms(v) for v in ov], "| longest delay without a mark", ms(max(x)))
print("\n### shift messages and the trips waiting at that minute (Start ab .. 5 min after reported done)")
txt = pathlib.Path("/srv/desk/p/Factory_files/Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt").read_text(encoding="utf-8")
n = 0
for mm in re.finditer(r"^\[(\d\d\.\d\d\.\d{4} \d\d:\d\d)\] ([^:]+): (.*?)\r?$", txt, re.M):
    n += 1; t = D.strptime(mm.group(1), "%d.%m.%Y %H:%M")
    hit = [o for o in O if o["start"] <= t + dt.timedelta(seconds=59) and (o["done"] is None or o["done"] >= t - dt.timedelta(minutes=5))]
    print("  ", mm.group(1), mm.group(2), "|", mm.group(3)); print("       ->", [(o["id"], o["tray"], o["von"], o["nach"], o["start"].strftime("%H:%M:%S"), o["done"].strftime("%H:%M:%S") if o["done"] else None) for o in hit])
print("   messages", n)
