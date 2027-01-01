# Clock self-check between FLS and machine PCs, job chain per tray, lift overlaps, gaps in order numbers, offset by route and by day.
import runpy, io, contextlib, datetime as dt, statistics as st, collections
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path("/srv/desk/p/scratch/02_match.py")
O, V, sec, res = g["O"], g["V"], g["sec"], g["res"]
SW0, SW1 = dt.datetime(2026,11,23,15,42), dt.datetime(2026,11,23,17,5)
print("### 1. same event in two systems: tray pushed out (machine PC) -> order sent (FLS)")
for pl in ("KANT2","SCHWEISS1","LASER1"):
    for lab, a, b in (("before swap", dt.datetime(2026,11,16), SW0), ("after swap", SW1, dt.datetime(2026,11,25))):
        d = [sec(o["pushed"], o["sent"]) for o in O if o["von"] == pl and o["pushed"] and a <= o["sent"] < b]
        print("  ", pl, lab, "n", len(d), collections.Counter(d).most_common(6), "min", min(d), "max", max(d))
print("   orders sent more than 5 s after push-out at KANT2/SCHWEISS1:")
for o in O:
    if o["von"] in ("KANT2","SCHWEISS1"):
        d = sec(o["pushed"], o["sent"])
        if abs(d-2) > 3: print("     ", o["id"], o["von"], d, o["pushed"], o["sent"])
print("\n### 2. job number on a tray: does the same job travel laser -> bending -> welding on the same tray?")
jobs = collections.defaultdict(list)
for pl, vs in V.items():
    for v in vs:
        fa = v["start"]["msg"].split(" ")[1]
        jobs[fa].append((v["start"]["time"], pl, v["tray"]))
pat = collections.Counter(); multi = []
for fa, l in jobs.items():
    l.sort(); pat[" > ".join(x[1] for x in l)] += 1
    if len({x[2] for x in l}) > 1: multi.append((fa, l))
print("   job routes", pat.most_common())
print("   jobs seen on more than one tray:", len(multi)); [print("     ", m) for m in multi[:20]]
dup = [(fa, l) for fa, l in jobs.items() if len(l) != len({x[1] for x in l})]
print("   jobs twice at the same place:", len(dup)); [print("     ", m) for m in dup[:20]]
# tray's own sequence of visits
tr = collections.defaultdict(list)
for pl, vs in V.items():
    for v in vs: tr[v["tray"]].append((v["pulled"]["time"], pl, v["start"]["msg"].split(" ")[1]))
seqs = collections.Counter()
chg = collections.Counter()
for k, l in tr.items():
    l.sort()
    for a, b in zip(l, l[1:]):
        seqs[(a[1], b[1], "same job" if a[2] == b[2] else "other job")] += 1
print("   tray: next place and job", seqs.most_common())
nums = sorted(int(f[3:]) for f in jobs); print("   job numbers", nums[0], nums[-1], "count", len(nums), "missing in range", nums[-1]-nums[0]+1-len(nums))
print("\n### 3. lift can only carry one tray: overlap of trips (place free .. done / done-30s .. done)")
ev = sorted([o for o in O if o["done"]], key=lambda o: o["done"])
mn = min((sec(a["done"], b["done"]), a["id"], b["id"]) for a, b in zip(ev, ev[1:]))
print("   smallest distance between two finished trips", mn)
ov = [(a["id"], b["id"], a["done"], b["free"]) for a, b in zip(ev, ev[1:]) if b["free"] and b["free"] < a["done"]]
print("   place free earlier than the previous trip's done:", ov[:10], len(ov))
inv = [(a["id"], b["id"]) for a, b in zip(ev, ev[1:]) if a["start"] > b["start"]]
print("   trips done in another order than Start ab:", len(inv), inv[:10])
print("\n### 4. order numbers that are not in the list")
ns = [int(o["id"][3:]) for o in O]; print("   range", ns[0], ns[-1], "numbers", ns[-1]-ns[0]+1, "in list", len(ns), "not in list", ns[-1]-ns[0]+1-len(ns))
print("   first orders of the week 48 file:", O[1047]["id"], "last of week 47:", O[1046]["id"])
print("\n### 5. Start ab -> event, only trips that did not have to wait for the trip before (previous trip done before Start ab + known offset)")
def unq(o, prev, off): return prev is None or prev["done"] <= o["start"] + dt.timedelta(seconds=off)
prev = None; by = collections.defaultdict(list); free_by = collections.defaultdict(list)
for o in ev:
    per = "before" if o["done"] < SW0 else "after" if o["start"] > SW1 else "between"
    off = 0 if per == "before" else 250
    if unq(o, prev, off):
        by[(o["von"], o["nach"], per)].append(sec(o["start"], o["done"]))
        if o["free"]: free_by[(o["von"], per)].append(sec(o["start"], o["free"]))
    prev = o
for k in sorted(by): print("   done", k, "n", len(by[k]), "min", min(by[k]), "median", st.median(by[k]), "max", max(by[k]))
for k in sorted(free_by): print("   place free", k, "n", len(free_by[k]), "min", min(free_by[k]), "median", st.median(free_by[k]), "mean", round(st.mean(free_by[k]),1), "max", max(free_by[k]))
print("\n### 6. does the offset move after the swap? (unqueued trips, pickups: place free - Start ab)")
prev = None; pts = []
for o in ev:
    if o["start"] > SW1 and unq(o, prev, 250) and o["free"]: pts.append(((o["start"]-SW1).total_seconds()/3600, sec(o["start"], o["free"]), o["id"], o["start"]))
    prev = o
n = len(pts); mx = sum(p[0] for p in pts)/n; my = sum(p[1] for p in pts)/n
b = sum((p[0]-mx)*(p[1]-my) for p in pts)/sum((p[0]-mx)**2 for p in pts)
print("   n", n, "mean", round(my,1), "slope s/hour", round(b,3))
for lab, lo, hi in (("23.11. before FLS restart 22:31", dt.datetime(2026,11,23,17), dt.datetime(2026,11,23,22,31)), ("24.11. before lift off/on 07:19", dt.datetime(2026,11,24), dt.datetime(2026,11,24,7,19)), ("24.11. after lift off/on", dt.datetime(2026,11,24,7,19), dt.datetime(2026,11,25))):
    x = [p[1] for p in pts if lo <= p[3] < hi]; print("   ", lab, "n", len(x), "min", min(x), "median", st.median(x), "max", max(x))
