# Clock check for the laser: 'reported done' (FLS) -> 'pulled in' (machine computer), per place, before and after the swap.
import runpy, io, contextlib, datetime as dt, statistics as st
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path("/srv/desk/p/scratch/02_match.py")
O, sec = g["O"], g["sec"]; SW = dt.datetime(2026,11,23,17,5)
for pl in ("LASER1", "KANT2", "SCHWEISS1"):
    for lab, f in (("before", lambda o: o["sent"] < SW), ("after", lambda o: o["sent"] >= SW)):
        x = [sec(o["done"], o["pulled"]) for o in O if o["nach"] == pl and o["pulled"] and f(o)]
        y = [d for d in x if d < 60]
        print(f"{pl:10} {lab:7} n={len(y):3} (left out, tray stood longer: {len(x)-len(y)})  min {min(y):.0f}  median {st.median(y):.1f}  max {max(y):.0f} seconds")
