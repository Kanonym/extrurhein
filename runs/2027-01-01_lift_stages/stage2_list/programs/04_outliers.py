# Every transport that is outside the normal pattern of its period.
import runpy, io, contextlib, datetime as dt, statistics as st
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path("/srv/desk/p/scratch/03_look.py")
O, sec, line, V = g["O"], g["sec"], g["line"], g["V"]
print("### reported done -> pulled in longer than 60 s")
for o in O:
    d = sec(o["done"], o["pulled"])
    if d is not None and d > 60: print(round(d), line(o))
print("\n### pulled in before reported done")
for o in O:
    d = sec(o["done"], o["pulled"])
    if d is not None and d < 0: print(round(d), line(o))
print("\n### before the swap: start ab -> done longer than 100 s")
T0 = dt.datetime(2026,11,23,15,42)
for o in O:
    d = sec(o["start"], o["done"])
    if d is not None and o["start"] < T0 and d > 100: print(round(d), line(o))
print("\n### place free before start ab")
for o in O:
    d = sec(o["start"], o["free"])
    if d is not None and d < 0: print(round(d), line(o))
print("\n### reported done before start ab")
for o in O:
    d = sec(o["start"], o["done"])
    if d is not None and d < 0: print(round(d), line(o))
print("\n### machine: waiting time between two visits (place free -> next pulled in), and work time")
for k, vs in V.items():
    w = [(sec(a["free"]["time"], b["pulled"]["time"]), a, b) for a, b in zip(vs, vs[1:]) if "free" in a]
    for lab, lo, hi in (("before swap", dt.datetime(2026,11,16), T0), ("after swap", dt.datetime(2026,11,23,17,20), dt.datetime(2026,11,25))):
        x = [d for d, a, b in w if lo <= a["free"]["time"] < hi and d < 3600]
        print(k, lab, "n", len(x), "median", st.median(x), "min", min(x), "max", max(x))
    for d, a, b in w:
        if d > 600: print("    gap", round(d), a["tray"], a["free"]["time"], "->", b["tray"], b["pulled"]["time"])
    w = [(sec(v["start"]["time"], v["finish"]["time"]), v) for v in vs if "finish" in v]
    x = [d for d, v in w if d < 5400]
    print(k, "work time n", len(x), "median", st.median(x), "min", min(x), "max", max(x), "| longer than 40 min:", [(round(d/60), v["tray"], str(v["start"]["time"]), str(v["finish"]["time"])) for d, v in w if d > 2400])
