#!/usr/bin/env python3
"""Step 9: every number that the report and the reply use, with its source and filter.
Run: python3 figures.py | tee figures.txt
"""
import collections
import datetime as dt
import statistics as st
from core import *

J = join()
R = J["rows"]
C = [(r, calc(r)) for r in R]
OLD = [(r, c) for r, c in C if not r["new"]]
NEW = [(r, c) for r, c in C if r["new"]]
RESULT = collections.Counter(result(r) for r in R)
FIG = collections.OrderedDict()
S, L_, W_ = "server list", "lift log", "workplace files"


def add(key, label, value, src, flt):
    FIG[key] = (label, value, src, flt)
    return value


def rng(v):
    return "%d to %d" % (min(v), max(v)) if min(v) != max(v) else "%d" % min(v)


def med(v):
    m = st.median(v)
    return int(m) if m == int(m) else m


add("n", "Transports in the server list", len(J["fls"]), S, "all data lines, KW47 %d + KW48 %d" % (sum("KW47" in r["file"] for r in J["fls"]), sum("KW48" in r["file"] for r in J["fls"])))
add("n_lift", "Orders in the lift log", sum(r["ev"] == "AUFTRAG_EIN" for r in J["lift"]), L_, "lines AUFTRAG_EIN")
a, b = {r["Auftrag"] for r in J["fls"]}, {r["auf"] for r in J["lift"] if r["auf"]}
add("raw", "Same order number on both sides, exactly as written", len(a & b), S + ", " + L_, "no reading rule")
a, b = {x[3:] for x in a}, {x[3:] for x in b}
add("both", "Same order number on both sides with rule 1", len(a & b), S + ", " + L_, "digits after 'TA-' and 'ID='")
add("only", "Order numbers on one side only", len(a ^ b), S + ", " + L_, "same rule")
add("dup", "Order numbers used twice", len(J["fls"]) - len({r["Auftrag"] for r in J["fls"]}), S, "count of repeated numbers; the lift log has none either")
add("trays", "Different trays", len({r["k"] for r in R}), "all machine files", "101 to 124")
for k, lab in (("tray", "Transports with the same tray in both"), ("places", "Transports with the same two places in both"), ("start", "Transports with the same start time in both"), ("lift_inside", "Transports where the lift log agrees with itself (order, pick up, put down)")):
    add("same_" + k, lab, sum(r["same"][k] for r in R), S + ", " + L_, "rules 1 to 4")
add("old", "Transports accepted by the old PC", len(OLD), L_, "AUFTRAG_EIN before the program start of 23.11.2026 16:48:10")
add("new", "Transports accepted by the new PC", len(NEW), L_, "AUFTRAG_EIN after it")
add("new_started", "... of these started", sum("FAHRT_START" in r["L"] for r, c in NEW), L_, "FAHRT_START present")
add("new_done", "... of these finished", sum("FERTIG" in r["L"] for r, c in NEW), L_, "FERTIG present")
for k in ("Fits", "Fits, late after fault E-117", "Lift clock 4:10 behind", "Lift clock 4:10 behind, 1 line missing", "Lift clock 4:10 behind, still open"):
    add("res:" + k, "Result '%s'" % k, RESULT[k], "Excel list", "column Result")
assert sum(RESULT.values()) == FIG["n"][1] and FIG["old"][1] + FIG["new"][1] == FIG["n"][1]
# lines
add("lift_lines", "Lines in the lift log", len(J["lift"]), L_, "without the two header lines of each file")
add("lift_used", "... on a transport", len(J["used_lift"]), L_, "rules 1 and 5")
add("lift_rest", "... on no transport", len(J["rest_lift"]), L_, "all others")
rc = collections.Counter(r["ev"] for r in J["rest_lift"])
add("home", "... of these returns to the home place", rc["GRUNDSTELLUNG"], L_, "GRUNDSTELLUNG")
add("hand", "... of these trips by hand", rc["FAHRT_HAND"], L_, "FAHRT_HAND")
add("rest_other", "... of these modes, program stops, fault", sum(rc.values()) - rc["GRUNDSTELLUNG"] - rc["FAHRT_HAND"], L_, "BETRIEBSART, PROGRAMMENDE, PROGRAMMSTART, STOERUNG, QUITTIERT")
assert FIG["lift_used"][1] + FIG["lift_rest"][1] == FIG["lift_lines"][1] and FIG["home"][1] + FIG["hand"][1] + FIG["rest_other"][1] == FIG["lift_rest"][1]
add("wp_lines", "Lines in the workplace files", len(J["wp"]), W_, "three places, two weeks, without headers")
for pl_, nm_ in (("LASER1", "laser"), ("KANT2", "bending press"), ("SCHWEISS1", "welding place")):
    add("wp_" + pl_, "... of these from the " + nm_, sum(r["platz"] == pl_ for r in J["wp"]), W_, pl_)
add("wp_used", "... on a transport", len(J["used_wp"]), W_, "rule 5")
add("lift_noid", "Lift lines without an order number, placed by rule 5", sum(r["ev"] in ("PLATZ_BELEGT", "PLATZ_FREI") for r in J["lift"]), L_, "PLATZ_BELEGT, PLATZ_FREI")
# workplace lines that should have a partner in the lift log
miss = []
for r in R:
    if r["out"] and "out" in r["w"] and not r["bel"]:
        miss.append((r["w"]["out"], r["o"]["Auftrag"], "PLATZ_BELEGT"))
    wf = r["w"].get("free") if r["out"] else r["w"].get("in")
    if wf and not r["frei"]:
        miss.append((wf, r["o"]["Auftrag"], "PLATZ_FREI"))
add("miss", "Workplace lines without the matching lift line", len(miss), W_ + ", " + L_, "lift program off: 23.11. 15:50:25 to 16:48:10, 24.11. 07:10:10 to 07:12:55 (lift log times)")
add("fa", "Transports with a production order (FA)", sum("work" in r["w"] for r in R), W_, "rule 5; the one without is not delivered yet")
add("fa_distinct", "Different production orders", len({r["w"]["work"]["m"].split(" ")[1] for r in R if "work" in r["w"]}), W_, "FA numbers")
visits = collections.defaultdict(list)
for r in J["wp"]:
    if r["m"] == "Kassette eingezogen":
        visits[(r["platz"], r["k"])].append(r["t"])
add("revisit", "Shortest time until a tray is back at the same place, minutes", int(min(sec(y, x) for v in visits.values() for x, y in zip(v, v[1:])) // 60), W_, "'Kassette eingezogen', same place and tray")
# shelf
where, breaks, firsts, known = {}, 0, 0, 0
for r in J["lift"]:
    if r["ev"] == "LHM_AUF":
        if r["lhm"] in where:
            known += 1
            breaks += where[r["lhm"]] != r["ang"]
        else:
            firsts += 1
    if r["ev"] == "LHM_AB":
        where[r["lhm"]] = r["ang"]
add("picks", "Pick-ups where the last put-down is known", known, L_, "LHM_AUF after an earlier LHM_AB of the same tray")
add("breaks", "... picked up at another place than put down", breaks, L_, "same")
add("firsts", "First pick-ups without an earlier line", firsts, L_, "one per tray, stock of 16 Nov is in no file")
# clocks
for k, lab in (("accept", "Accepted: server minus lift, s"), ("finish", "Finished: server minus lift, s"), ("place", "Workplace free: workplace minus lift, s")):
    for nm, grp in (("old", OLD), ("new", NEW)):
        v = [c[k] for r, c in grp if c[k] is not None]
        add("%s_%s" % (k, nm), "%s, %s PC" % (lab, nm), rng(v), S + ", " + L_ if k != "place" else W_ + ", " + L_, "%d pairs" % len(v))
v = {nm: [sec(r["w"]["out"]["t"], r["bel"]["t"]) for r in R if r["bel"] and (r["bel"]["seq"] >= J["swap"]) is flag] for nm, flag in (("old", False), ("new", True))}   # by the PC that wrote the line
for nm in v:
    add("ready_" + nm, "Tray ready: workplace minus lift, s, %s PC" % nm, rng(v[nm]), W_ + ", " + L_, "%d pairs" % len(v[nm]))
add("offset", "Clock difference, s", 250, L_, "smallest difference accept and finish after the change, 0 before; = 4 min 10 s")
assert min(c["accept"] for r, c in NEW) == 250 and min(c["accept"] for r, c in OLD) == 0
# lateness, one clock each
late = {nm: [c["late_server"] for r, c in grp if c["late_server"] is not None] for nm, grp in (("old", OLD), ("new", NEW))}
add("late_old", "Finished after the start time, median s, old PC", med(late["old"]), S, "server clock only, %d transports" % len(late["old"]))
add("late_new", "Finished after the start time, median s, new PC", med(late["new"]), S, "server clock only, %d transports" % len(late["new"]))
add("late_new_rng", "... range, new PC", rng(late["new"]), S, "same")
add("late_new_min", "... the same in minutes, new PC", "%.1f to %.1f" % (min(late["new"]) / 60, max(late["new"]) / 60), S, "same")
add("late_old_250", "... 250 s or more late, old PC", sum(x >= 250 for x in late["old"]), S, "all five after fault E-117 on 18 Nov")
add("late_new_250", "... 250 s or more late, new PC", sum(x >= 250 for x in late["new"]), S, "all of them")
ll = {nm: [c["late_lift"] for r, c in grp if c["late_lift"] is not None] for nm, grp in (("old", OLD), ("new", NEW))}
add("ll_old", "Trip begins after the start time, median s, old PC", med(ll["old"]), L_, "lift clock only, %d trips" % len(ll["old"]))
add("ll_new", "Trip begins after the start time, median s, new PC", med(ll["new"]), L_, "lift clock only, %d trips" % len(ll["new"]))
add("early", "Trips that began before the start time", sum(x < 0 for x in ll["old"] + ll["new"]), L_, "lift clock only, %d trips" % len(ll["old"] + ll["new"]))
tr = {nm: [c["trip"] for r, c in grp if c["trip"] is not None] for nm, grp in (("old", OLD), ("new", NEW))}
add("trip_old", "Time of a trip, median s, old PC", med(tr["old"]), L_, "FAHRT_START to FERTIG, %d trips" % len(tr["old"]))
add("trip_new", "Time of a trip, median s, new PC", med(tr["new"]), L_, "FAHRT_START to FERTIG, %d trips" % len(tr["new"]))
# suspects
upd = dt.datetime(2026, 11, 23, 22, 31)
res_ = dt.datetime(2026, 11, 24, 7, 17, 5)
add("late_before_upd", "Late trips between PC change and server restart", sum(t(r["o"]["Fertig gemeldet"]) < upd for r, c in NEW if c["late_server"] is not None), S, "finished before 23.11.2026 22:31, new PC")
add("late_after_upd", "Late trips after the server restart", sum(t(r["o"]["Fertig gemeldet"]) >= upd for r, c in NEW if c["late_server"] is not None), S, "finished after it")
assert FIG["late_before_upd"][1] + FIG["late_after_upd"][1] == FIG["new_done"][1] == FIG["late_new_250"][1]
inside = 0
for d in sorted({(r["Von"], r["Nach"]) for r in J["fls"]}):
    x = [(t(r["Gesendet"]), sec(t(r["Start ab"]), t(r["Gesendet"]))) for r in J["fls"] if (r["Von"], r["Nach"]) == d]
    b_, c_ = [s for q, s in x if q < upd], [s for q, s in x if q >= upd]
    inside += min(b_) <= min(c_) and max(c_) <= max(b_)
add("lead", "Directions where the lead time of the orders did not change with the server update", "%d of 6" % inside, S, "'Start ab' minus 'Gesendet': range after lies inside range before")
add("acc", "Time from sent to accepted, s", rng([sec(t(r["Angenommen"]), t(r["Gesendet"])) for r in J["fls"]]), S, "all transports")
x = [c["accept"] for r, c in NEW if t(r["o"]["Angenommen"]) < dt.datetime(2026, 11, 24, 7, 14, 20)]
y = [c["accept"] for r, c in NEW if t(r["o"]["Angenommen"]) >= res_]
add("re_before", "Clock difference before the lift was switched off and on, s", rng(x), S + ", " + L_, "new PC, %d orders" % len(x))
add("re_after", "Clock difference after it, s", rng(y), S + ", " + L_, "%d orders" % len(y))
add("overdue_old", "Transports marked 'ueberfaellig' on 18 Nov", sum(r["o"]["Meldung"] == "ueberfaellig" for r, c in OLD), S, "column Meldung; %d to %d s late" % (min(c["late_server"] for r, c in C if r["o"]["Meldung"]), max(c["late_server"] for r, c in C if r["o"]["Meldung"])))
add("overdue_new", "Transports marked 'ueberfaellig' since the PC change", sum(r["o"]["Meldung"] != "" for r, c in NEW), S, "column Meldung")
# tray change at the workplaces
chg = {}
n_new = 0
for pl in PLACE:
    last_, d = None, {"old": [], "new": []}
    for r in [q for q in J["wp"] if q["platz"] == pl]:
        if r["m"] == "Kassette ausgeschoben":
            last_ = r
        if r["m"] == "Kassette eingezogen" and last_ and last_["t"].date() == r["t"].date():
            if last_["t"] >= dt.datetime(2026, 11, 23, 17, 4):
                d["new"].append(sec(r["t"], last_["t"]))
            elif last_["t"] < dt.datetime(2026, 11, 23, 15, 42):
                d["old"].append(sec(r["t"], last_["t"]))
    chg[pl] = d
    n_new += len(d["new"])
    add("chg_old_" + pl, "Tray change at %s, median min, before the PC change" % pl, round(st.median(d["old"]) / 60, 1), W_, "pushed out until next tray drawn in, same day, %d changes" % len(d["old"]))
    add("chg_new_" + pl, "Tray change at %s, median min, since the PC change" % pl, round(st.median(d["new"]) / 60, 1), W_, "%d changes" % len(d["new"]))
add("chg_n", "Tray changes since the PC change, all three places", n_new, W_, "pushed out from 23.11.2026 17:04 on, same day")
add("chg_h", "Extra waiting, hours, all three places together", round(n_new * 250 / 3600, 1), "calculated", "%d changes x 250 s" % n_new)
# 24 Nov, lift in automatic while people looked at it
f = [r["t"] for r in J["lift"] if r["ev"] == "FERTIG" and dt.datetime(2026, 11, 24, 7, 13) <= r["t"] <= dt.datetime(2026, 11, 24, 8, 38)]
add("mode24", "Changes to hand or service mode on 24 Nov", sum(r["ev"] == "BETRIEBSART" and r["ang"] != "Automatik" and r["t"].date() == dt.date(2026, 11, 24) for r in J["lift"]), L_, "BETRIEBSART; only entry of the day: Automatik 07:13:03")
add("trips24", "Trips between the restart and the chat line of 08:41 on 24 Nov", len(f), L_, "FERTIG 07:13 to 08:38 on the lift clock")
pz = max(sec(y_, x_) for x_, y_ in zip(f, f[1:]))
add("pause24", "Longest pause between two of these trips, minutes", -(-pz // 60), L_, "FERTIG to FERTIG, %d s, rounded up; the maintenance list has 0,5 hours for the check" % pz)
# other
nums = [int(r["Auftrag"][3:]) for r in J["fls"]]
add("gaps", "Numbers between the first and last order that neither file uses", max(nums) - min(nums) + 1 - len(nums), S + ", " + L_, "%d to %d" % (min(nums), max(nums)))
add("chat", "Chat lines", len(load_chat()), "Teams export", "all lines with a time")
import openpyxl
for k_, lab_, f_, sh_ in (("maint", "Entries in the maintenance list", "Maintenance/Wartungsliste_2026_Lift.xlsx", "Lift"), ("flschg", "Entries in the change list of the FLS", "IT/Aenderungen_FLS_2026.xlsx", "FLS")):
    add(k_, lab_, openpyxl.load_workbook(ROOT + "/" + f_)[sh_].max_row - 1, f_, "rows below the header")
add("pcs", "Computers in the computer list", sum(1 for x_ in openpyxl.load_workbook(ROOT + "/IT/Rechnerliste_Blech.xlsx")["Blech"].iter_rows(min_row=2, values_only=True) if x_[1]), "IT/Rechnerliste_Blech.xlsx", "rows with a computer name")
add("logs", "Log files of the lift", len({r["file"] for r in J["lift"]}), L_, "one per working day")
# lookups
add("look1", "Hits for 'ID=47954' in the list", sum(r["L"]["AUFTRAG_EIN"]["auf"] == "ID=47954" for r in R), "Excel list", "column Lift log, Order")
add("look2", "Hits for 'LHM=0113' in the list", sum(r["L"]["AUFTRAG_EIN"]["lhm"] == "LHM=0113" for r in R), "Excel list", "column Lift log, Tray")
add("look3", "Hits for tray '113' in the workplace columns", sum(any(v["k"] == "113" for v in r["w"].values()) for r in R), "Excel list", "column Workplace file, Tray")
add("look4", "Hits for 'K113' in the server columns", sum(r["o"]["Kassette"] == "K113" for r in R), "Excel list", "column Server list, Tray")
MISS = miss
CHG = chg

if __name__ == "__main__":
    for k, (lab, v, s, f_) in FIG.items():
        print("%-18s | %-75s | %-12s | %s | %s" % (k, lab, v, s, f_))
    print("missing lift lines:", [(m[0]["zeit"], m[0]["platz"], m[0]["k"], m[0]["m"], m[1], m[2]) for m in miss])
