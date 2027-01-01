# Tests of the other explanations people have named, each against the numbers.
from common import *
import numpy as np
d = pd.read_pickle("/srv/desk/o/scratch/orders.pkl"); e = pd.read_pickle("/srv/desk/o/scratch/e.pkl"); s = load_st()
ok = d.done.notna()
print("== When does it start? ==")
last_ok = d[(d.sent < SWAP_A) & ok].iloc[-1]; first_bad = d[d.sent >= SWAP_A].iloc[0]
print("last order on the old PC :", last_ok.Auftrag, "start ab", last_ok.start_ab, "done", last_ok.done, "late", mmss(last_ok.late))
print("first order on the new PC:", first_bad.Auftrag, "sent", first_bad.sent, "start ab", first_bad.start_ab, "done", first_bad.done, "late", mmss(first_bad.late))
n = d[(d.sent >= SWAP_A) & ok]
print("orders sent and finished since the swap:", len(n), "| fastest", mmss(n.late.min()), "| finished under 4:00 after 'Start ab':", int((n.late < 240).sum()))
b = d[(d.sent < SWAP_A) & ok & (d.Meldung == "")]
print("orders before the swap, without the 5 fault orders of 18.11.:", len(b), "| slowest", mmss(b.late.max()), "| over 4:00:", int((b.late > 240).sum()))
print("so the two groups do not overlap:", b.late.max() < n.late.min())
print("orders finished between first order on new PC and the FLS update 22:15:", int(((d.sent >= SWAP_A) & (d.done < UPD_A)).sum()), " all late:", bool((d[(d.sent >= SWAP_A) & (d.done < UPD_A)].late > 240).all()))
print("hours between first late order (start ab) and the update:", round((UPD_A - first_bad.start_ab).total_seconds()/3600, 1))
print("\n== FLS update 22:15/22:31: any step? ==")
fr = e[e.after & (e.gap > 0)]
x, y = fr[fr.done < UPD_A].late, fr[fr.done > UPD_B].late
print("free orders before update n=%d median %s, after n=%d median %s" % (len(x), mmss(x.median()), len(y), mmss(y.median())))
print("orders sent between 22:00 and 06:00:", int(((d.sent.dt.hour >= 22) | (d.sent.dt.hour < 6)).sum()))
print("cassette numbers already 3 digits before the update:", bool((d[d.sent < UPD_A].Kassette.str.len() == 4).all()))
print("earlier FLS change 12.11. and 06.10. lie before the first log row", d.sent.min())
print("\n== Lift switched off and on 24.11. about 07:19 ==")
x, y = fr[(fr.done > UPD_B) & (fr.done < POWER)].late, fr[fr.done > POWER].late
print("free orders before n=%d median %s, after n=%d median %s" % (len(x), mmss(x.median()), len(y), mmss(y.median())))
print("\n== Network: does the lift PC answer? ==")
for lab, g in [("before swap", d[d.sent < SWAP_A]), ("after swap", d[d.sent >= SWAP_A])]:
    print(lab, "n", len(g), "answer 'Angenommen' after", int(g.ack.min()), "to", int(g.ack.max()), "s, missing:", int(g.acc.isna().sum()))
print("\n== Red-lamp fault E-117 of 18.11.: how does a real fault look in FLS? ==")
f = d[d.Meldung != ""]; print("orders flagged 'ueberfaellig':", len(f), "late from", mmss(f.late.min()), "to", mmss(f.late.max()))
print("latest order without the flag in all files:", mmss(d[(d.Meldung == "") & ok].late.max()))
print("\n== Light barrier at the laser, 19.11. ==")
for lab, lo, hi in [("18.11. after the fault", "2026-11-18 11:00", "2026-11-18 22:00"), ("19.11. until 13:44", "2026-11-19 06:00", "2026-11-19 13:44"), ("19.11. 13:44 on", "2026-11-19 13:44", "2026-11-19 22:00")]:
    g = d[(d.start_ab >= lo) & (d.start_ab < hi) & (d.station == "LASER1")]; h = d[(d.start_ab >= lo) & (d.start_ab < hi) & (d.station != "LASER1")]
    print("%-24s laser n=%d median %s max %s | others n=%d median %s max %s" % (lab, len(g), mmss(g.late.median()), mmss(g.late.max()), len(h), mmss(h.late.median()), mmss(h.late.max())))
print("\n== New colleague at the laser since Monday 23.11. 06:00 ==")
def stage(st, lo, hi):
    g = s[(s.station == st) & (s.t >= lo) & (s.t < hi)].copy(); g["kind"] = g.Meldung.str.split(" FA").str[0]
    g["prev"] = g.t.shift(1); g["pk"] = g.kind.shift(1); g["dt"] = (g.t - g.prev).dt.total_seconds()
    return g
for lab, lo, hi in [("KW47", "2026-11-16", "2026-11-21"), ("23.11. 06:00 to swap", "2026-11-23 06:00", "2026-11-23 15:42"), ("since swap", "2026-11-23 17:05", "2026-11-24 13:40")]:
    for st in ["LASER1", "KANT2", "SCHWEISS1"]:
        g = stage(st, lo, hi)
        a = g[(g.kind == "Start") & (g.pk == "Kassette eingezogen")]["dt"]; r = g[(g.kind == "Fertig") & (g.pk == "Start") & (g["dt"] < 3*3600)]["dt"]; o = g[(g.kind == "Kassette ausgeschoben") & (g.pk == "Fertig")]["dt"]
        print("%-22s %-10s pulled in->start median %3.0f s (n=%d) | run time median %s | done->pushed out %s..%s s" % (lab, st, a.median(), len(a), mmss(r.median()), int(o.min()), int(o.max())))
print("\n== Never early: smallest 'done - start ab' before the swap ==")
print("min", d[(d.sent < SWAP_A)].late.min(), "s over", int((d.sent < SWAP_A).sum()), "orders; shortest pure trip", 47, "s")
print("\n== How much room is there at the laser if the lift clock were AHEAD? 'Start ab' minus 'Kassette ausgeschoben', laser collect orders ==")
L = d[(d.Nach == "PUFFER") & (d.Von == "LASER1")].copy(); L["room"] = (L.start_ab - L.out).dt.total_seconds(); L2 = L[L["lead"] == 870]
print(L2.room.describe().round(1).to_string()); print("share under 60 s:", round((L2.room < 60).mean(), 3))
print(L[L.room < 0][["Auftrag","sent","start_ab","out","done","room"]].to_string())
