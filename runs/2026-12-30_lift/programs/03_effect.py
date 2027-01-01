# What the clock does to the trips, when it began, and what speaks for or against other causes.
from lib import *
import collections
O = fls(); L = lift(); S = stations(); byid = {o["id"]: o for o in O}
OFF = 250
new = False
for e in L:
    if e["file"] == "LiftControl_20261123.log" and e["line"] >= 964: new = True
    e["pc"] = "new" if new else "old"
ev = collections.defaultdict(dict)
for e in L:
    if e["id"]: ev[e["id"]][e["ev"]] = e
UPDATE = datetime(2026, 11, 23, 22, 15); RESTART = datetime(2026, 11, 23, 22, 31)

print("1. Lateness in FLS time: 'Fertig gemeldet' minus 'Start ab'")
lat = collections.defaultdict(list)
for o in O:
    if o["done"]:
        lat[ev[o["id"]]["FERTIG"]["pc"]].append((sec(o["done"] - o["start"]), o["id"]))
for k in ("old", "new"):
    v = [x for x, _ in lat[k]]
    print(" ", k, "PC:", summ(v), "| median", ms(st.median(v)), "| min", ms(min(v)), "| max", ms(max(v)))
v_old_normal = [x for x, i in lat["old"]]
print("  old PC, orders finished more than 5:00 after Start ab:", sum(x > 300 for x, _ in lat["old"]), "of", len(lat["old"]), [(i, ms(x)) for x, i in lat["old"] if x > 300])
print("  new PC, orders finished more than 5:00 after Start ab:", sum(x > 300 for x, _ in lat["new"]), "of", len(lat["new"]))
print("  new PC, orders finished less than 5:00 after Start ab:", [(i, ms(x)) for x, i in lat["new"] if x <= 300])
print("  FLS alarm threshold 10:00, reached after the swap by:", [(i, ms(x)) for x, i in lat["new"] if x >= 600])
print("  five latest after the swap:", [(i, ms(x)) for x, i in sorted(lat["new"], reverse=True)[:5]])

print("\n2. Real start of the trip (lift FAHRT_START + 250 s on the new PC) minus 'Start ab'")
d = collections.defaultdict(list)
for i, x in ev.items():
    if "FAHRT_START" in x:
        e = x["FAHRT_START"]
        real = e["t"] + timedelta(seconds=OFF if e["pc"] == "new" else 0)
        d[e["pc"]].append((sec(real - byid[i]["start"]), i))
for k in ("old", "new"):
    v = [x for x, _ in d[k]]
    print(" ", k, "PC:", summ(v), "median", ms(st.median(v)))
print("  new PC: trips that really started at least 4:10 after Start ab:", sum(x >= 250 for x, _ in d["new"]), "of", len(d["new"]))
print("  old PC: trips that started at least 4:10 after Start ab:", sum(x >= 250 for x, _ in d["old"]), "of", len(d["old"]), [(i, ms(x), str(byid[i]["start"])) for x, i in d["old"] if x >= 250])
print("  new PC: started exactly at START on the lift clock:", sum(x == 250 for x, _ in d["new"]), "| later because another trip was running:", sum(x > 250 for x, _ in d["new"]))

print("\n3. When did it begin? First orders on the new PC, FLS time")
seq = sorted((o for o in O if ev[o["id"]]["AUFTRAG_EIN"]["pc"] == "new"), key=lambda o: o["acc"])
for o in seq[:8]:
    e = ev[o["id"]]
    print("  TA-%d K%d %s>%s | Start ab %s | FLS accepted %s | lift accepted %s | diff %d s | lift FAHRT_START %s | FLS done %s" % (
        o["id"], o["kas"], o["von"], o["nach"], o["start"].time(), o["acc"].time(), e["AUFTRAG_EIN"]["t"].time(), sec(o["acc"] - e["AUFTRAG_EIN"]["t"]), e["FAHRT_START"]["t"].time(), o["done"].time()))
last_old = [o for o in O if ev[o["id"]]["AUFTRAG_EIN"]["pc"] == "old"]
o = max(last_old, key=lambda o: o["acc"]); e = ev[o["id"]]
print("  last order accepted by the old PC: TA-%d, FLS accepted %s, lift %s (%s line %d)" % (o["id"], o["acc"], e["AUFTRAG_EIN"]["t"], e["AUFTRAG_EIN"]["file"], e["AUFTRAG_EIN"]["line"]))

print("\n4. The FLS update, 23.11. 22:15, restart 22:31")
before = [(sec(o["acc"] - ev[o["id"]]["AUFTRAG_EIN"]["t"]), o["id"]) for o in seq if o["acc"] < UPDATE]
after = [(sec(o["acc"] - ev[o["id"]]["AUFTRAG_EIN"]["t"]), o["id"]) for o in seq if o["acc"] > RESTART]
print("  orders accepted by the new PC before the update:", len(before), "clock difference", summ([x for x, _ in before]))
print("  orders accepted after the restart:              ", len(after), "clock difference", summ([x for x, _ in after]))
lb = [sec(o["done"] - o["start"]) for o in seq if o["done"] and o["done"] < UPDATE]
la = [sec(o["done"] - o["start"]) for o in seq if o["done"] and o["done"] > RESTART]
print("  finished late, before the update: %d of %d over 5:00, median %s" % (sum(x > 300 for x in lb), len(lb), ms(st.median(lb))))
print("  finished late, after the restart: %d of %d over 5:00, median %s" % (sum(x > 300 for x in la), len(la), ms(st.median(la))))
print("  last trip before the update:", max(o["done"] for o in seq if o["done"] and o["done"] < UPDATE), "| first after:", min(o["done"] for o in seq if o["done"] and o["done"] > RESTART))
print("  lead time FLS (Start ab minus Gesendet), pick-ups at KANT2/SCHWEISS1:")
for lab, sel in (("KW47", [o for o in O if o["file"].endswith("KW47.csv")]), ("23.11. before update", [o for o in O if o["file"].endswith("KW48.csv") and o["sent"] < UPDATE]), ("24.11. after update", [o for o in O if o["sent"] > RESTART])):
    v = [sec(o["start"] - o["sent"]) for o in sel if o["von"] in ("KANT2", "SCHWEISS1")]
    print("    ", lab, summ(v))
print("  start time in FLS and in the lift log identical:", sum(byid[i]["start"] == x["AUFTRAG_EIN"]["start"] for i, x in ev.items()), "of", len(ev))

print("\n5. Does the clock run away further? Difference by hour on the new PC")
h = collections.defaultdict(list)
for o in seq: h[o["acc"].strftime("%d.%m. %H")].append(sec(o["acc"] - ev[o["id"]]["AUFTRAG_EIN"]["t"]))
for k, v in h.items(): print("  ", k + " h", summ(v))
r = [e for e in L if e["file"] == "LiftControl_20261124.log" and e["ev"] in ("PROGRAMMENDE", "PROGRAMMSTART")]
r0 = [sec(o["acc"] - ev[o["id"]]["AUFTRAG_EIN"]["t"]) for o in seq if o["acc"].date().day == 24 and ev[o["id"]]["AUFTRAG_EIN"]["t"] < r[0]["t"]]
r1 = [sec(o["acc"] - ev[o["id"]]["AUFTRAG_EIN"]["t"]) for o in seq if o["acc"].date().day == 24 and ev[o["id"]]["AUFTRAG_EIN"]["t"] > r[1]["t"]]
print("  24.11. before the restart (lift %s to %s):" % (r[0]["t"].time(), r[1]["t"].time()), summ(r0)); print("  24.11. after the restart:", summ(r1))

print("\n6. Mechanics: duration of a trip on the lift's own clock, FAHRT_START to FERTIG")
for k in ("old", "new"):
    v = [sec(x["FERTIG"]["t"] - x["FAHRT_START"]["t"]) for x in ev.values() if "FERTIG" in x and x["FAHRT_START"]["pc"] == k]
    print(" ", k, "PC:", summ(v))
print("  STOERUNG lines after the swap:", [e["raw"] for e in L if e["ev"] == "STOERUNG" and e["pc"] == "new"])
print("  STOERUNG lines in all seven days:", [(e["file"], e["line"], e["raw"]) for e in L if e["ev"] == "STOERUNG"])
