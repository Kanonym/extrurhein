# Test 1: is the wait tied to the written start time, or to another moment (order sent, order accepted, tray pushed out)?
#         The true trigger is the one that leaves the smallest spread.
# Test 2: last week's lift with one number changed. start = later of (previous trip done, 'Start ab' + offset); done = start + trip.
# Test 3: what the same model says for the two orders still open at the end of the file.
from common import *
import numpy as np
e = pd.read_pickle("/srv/desk/o/scratch/e.pkl"); d = pd.read_pickle("/srv/desk/o/scratch/orders.pkl")
fr = e[e.after & (e.gap > 0) & (e.lead < 3600)].copy()
print("Test 1. free orders after the swap (without the one that waited over night), n =", len(fr))
for lab, col in [("'Start ab'", "start_ab"), ("'Gesendet'", "sent"), ("'Angenommen'", "acc")]:
    x = (fr.done - fr[col]).dt.total_seconds(); print("  done minus %-13s spread (standard deviation) %6.1f s   from %s to %s" % (lab, x.std(), mmss(x.min()), mmss(x.max())))
c = fr[(fr.dir == "collect")]
for lab, col in [("'Start ab'", "start_ab"), ("tray pushed out", "out")]:
    x = (c.done - c[col]).dt.total_seconds(); print("  collect only, n=%d: done minus %-16s spread %6.1f s   from %s to %s" % (len(c), lab, x.std(), mmss(x.min()), mmss(x.max())))
# Test 2
b = e[~e.after & (e.Meldung == "")]; trip = b[b.gap > 0].groupby("route").late.median()
def run(x, off):
    x = x.sort_values("done"); due = x.start_ab + pd.Timedelta(seconds=off); st = np.maximum(due, x.prev_done.where(x.prev_done.notna(), due))
    return (x.done - st).dt.total_seconds() - x.route.map(trip)
ra = run(e[e.after], 250.5); r0 = run(e[e.after], 0); rb = run(b, 0)
day = lambda r: "n=%d  median %+.0f s, 95%% within %.0f s, largest miss %.0f s" % (len(r), r.median(), r.abs().quantile(.95), r.abs().max())
print("\nTest 2. prediction error of the finish time")
print("  before the swap, offset 0      ", day(rb)); print("  since the swap,  offset 0      ", day(r0)); print("  since the swap,  offset 4:10   ", day(ra))
print("  worst rows since the swap with offset 4:10:"); i = ra.abs().sort_values(ascending=False).index[:5]
print(e.loc[i, ["Auftrag", "route", "start_ab", "prev_done", "done", "late", "gap"]].assign(err=ra.loc[i]).to_string())
# Test 3
print("\nTest 3. open at the end of the file")
o = d[d.done.isna()]
prev = d.done.max()
for r in o.itertuples():
    due = r.start_ab + pd.Timedelta(seconds=250.5); st = max(due, prev); fin = st + pd.Timedelta(seconds=float(trip[r.Von + ">" + r.Nach])); prev = fin
    print("  ", r.Auftrag, r.Kassette, r.Von, ">", r.Nach, "start ab", r.start_ab.time(), "-> leaves about", st.strftime("%H:%M:%S"), "done about", fin.strftime("%H:%M:%S"))
# first six orders
print("\nFirst six orders on the new PC"); print(d[(d.sent >= SWAP_A) & (d.sent < SWAP_B)][["Auftrag", "Kassette", "Von", "Nach", "sent", "acc", "start_ab", "done", "late"]].to_string())
# tray lies out
p = d[(d.dir == "collect") & d.phys.notna() & d.out.notna()].copy(); p["lies"] = (p.phys - p.out).dt.total_seconds()
p = p[(p.lies > 0) & (p.lies < 3600) & (p.Meldung == "")]
print("\ntray lies pushed out until 'Platz frei': before median %s (n=%d), after 17:20 median %s (n=%d)" % (mmss(p[p.sent < SWAP_A].lies.median()), (p.sent < SWAP_A).sum(), mmss(p[p.sent >= SWAP_B].lies.median()), (p.sent >= SWAP_B).sum()))
# cost without staff breaks: a change where the tray sat delivered for more than 2 min before it was pulled in is a break, not the lift
a = pd.read_pickle("/srv/desk/o/scratch/after_changes.pkl"); bb = pd.read_pickle("/srv/desk/o/scratch/before_changes.pkl")
brk = d[(d.dir == "deliver") & (d.phys_minus_done > 120)][["station", "phys"]]
print("\nbreaks (tray delivered, pulled in more than 2 min later):"); print(d[(d.dir == "deliver") & (d.phys_minus_done > 120)][["station", "Auftrag", "done", "phys"]].to_string())
isbrk = lambda x: [((brk.station == s) & (brk.phys == t)).any() for s, t in zip(x.station, x.nt)]
a["brk"] = isbrk(a); bb["brk"] = isbrk(bb); a2, b2 = a[~a.brk], bb[~bb.brk]
t = pd.DataFrame({"n_before": b2.groupby("station").size(), "median_before_s": b2.groupby("station").chg.median(), "n_since": a2.groupby("station").size(), "median_since_s": a2.groupby("station").chg.median()})
t["extra_min"] = [(a2[a2.station == k].chg - t.median_before_s[k]).sum()/60 for k in t.index]
print("\ntray change time without breaks"); print(t.round(1).to_string())
print("all places: median before %s, since %s; changes since 23.11. 17:20: %d; extra waiting %.0f min = %.1f h; per change %s" % (mmss(b2.chg.median()), mmss(a2.chg.median()), len(a2), t.extra_min.sum(), t.extra_min.sum()/60, mmss(t.extra_min.sum()*60/len(a2))))
