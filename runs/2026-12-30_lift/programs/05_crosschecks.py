# Remaining checks: other wait conditions (manual 3.2), FLS update, connection, new colleague, maintenance history.
from lib import *
import collections, openpyxl
O = fls(); L = lift(); S = stations(); byid = {o["id"]: o for o in O}
new = False
for e in L:
    if e["file"] == "LiftControl_20261123.log" and e["line"] >= 964: new = True
    e["pc"] = "new" if new else "old"
ev = collections.defaultdict(dict)
for e in L:
    if e["id"]: ev[e["id"]][e["ev"]] = e

print("1. The 41 trips on the new PC that started later than START on the lift clock: what were they waiting for?")
trips = sorted((e for e in L if e["ev"] in ("FAHRT_START", "FERTIG") and e["pc"] == "new"), key=lambda e: (e["t"], e["line"]))
gaps = []
last_fin = None
for e in trips:
    if e["ev"] == "FERTIG": last_fin = e["t"]
    elif sec(e["t"] - byid[e["id"]]["start"]) > 0:
        gaps.append((e["id"], sec(e["t"] - byid[e["id"]]["start"]), sec(e["t"] - last_fin) if last_fin else None))
print("  number:", len(gaps), "| seconds between the end of the trip before and the start:", collections.Counter(g[2] for g in gaps), "| extra wait max", ms(max(g[1] for g in gaps)))

print("\n2. Was the cassette really there when the start time (FLS time) came? Pick-ups at the stations on the new PC")
n = ok = 0; rest = []
for i, x in ev.items():
    o = byid[i]
    if x["AUFTRAG_EIN"]["pc"] != "new" or o["von"] == "PUFFER": continue
    n += 1
    c = [s for s in S if s["platz"] == o["von"] and s["kas"] == o["kas"] and s["msg"] == "Kassette ausgeschoben" and s["t"] <= o["start"] and sec(o["start"] - s["t"]) < 7200]
    ok += bool(c)
    if not c: rest.append((i, o["von"], str(o["start"])))
print("  pick-ups:", n, "| cassette pushed out before 'Start ab':", ok, "| others:", rest)

print("\n3. FLS and lift hold the same order: cassette, start time, places")
m = {"LASER1": "ST01", "KANT2": "ST02", "SCHWEISS1": "ST03"}
same_k = sum(byid[i]["kas"] == x["AUFTRAG_EIN"]["kas"] for i, x in ev.items())
same_s = sum(byid[i]["start"] == x["AUFTRAG_EIN"]["start"] for i, x in ev.items())
same_p = sum((byid[i]["von"] == "PUFFER" or m[byid[i]["von"]] == x["AUFTRAG_EIN"]["q"]) and (byid[i]["nach"] == "PUFFER" or m[byid[i]["nach"]] == x["AUFTRAG_EIN"]["z"]) for i, x in ev.items())
print("  cassette", same_k, "| start time", same_s, "| places", same_p, "| of", len(ev))

print("\n4. Connection: seconds from 'Gesendet' to 'Angenommen'")
SW = datetime(2026,11,23,17,0); UP = datetime(2026,11,23,22,15)
for lab, sel in (("old PC", [o for o in O if o["acc"] < SW]), ("new PC before update", [o for o in O if SW < o["acc"] < UP]), ("new PC after update", [o for o in O if o["acc"] > UP])):
    print("  ", lab.ljust(22), summ([sec(o["acc"] - o["sent"]) for o in sel]))

print("\n5. New colleague at the laser from Monday: Monday 23.11. before the swap, all orders and orders with LASER1")
mon = [o for o in O if o["start"].date().day == 23 and ev[o["id"]]["AUFTRAG_EIN"]["pc"] == "old"]
for lab, sel in (("all", mon), ("LASER1", [o for o in mon if "LASER1" in (o["von"], o["nach"])])):
    v = [sec(o["done"] - o["start"]) for o in sel]; print("  ", lab.ljust(8), summ(v), "median", ms(st.median(v)), "max", ms(max(v)))
print("   After the swap by station:")
for p in ("LASER1", "KANT2", "SCHWEISS1"):
    v = [sec(o["done"] - o["start"]) for o in O if o["done"] and ev[o["id"]]["AUFTRAG_EIN"]["pc"] == "new" and p in (o["von"], o["nach"])]; print("  ", p.ljust(10), summ(v), "median", ms(st.median(v)))

print("\n6. Maintenance history (Wartungsliste_2026_Lift.xlsx)")
ws = openpyxl.load_workbook(BASE + "Instandhaltung/Wartungsliste_2026_Lift.xlsx")["Lift"]
rows = [dict(row=r[0].row, datum=r[0].value, anlage=r[1].value, was=r[2].value, wer=r[3].value, std=r[4].value, bem=r[5].value or "") for r in ws.iter_rows(min_row=2)]
print("  query A, rows with Anlage == 'Lift Pufferlager':", sum(r["anlage"] == "Lift Pufferlager" for r in rows), "of", len(rows))
print("  query B, rows for any other asset (siblings):", [r["row"] for r in rows if r["anlage"] != "Lift Pufferlager"])
for w in ("steht", "wartet", "uhr", "zeit", "träge", "eingeschaltet", "pc"):
    print("  query C, text contains '%s':" % w, [(r["row"], r["datum"]) for r in rows if w in (r["was"] + " " + r["bem"]).lower()])
g = collections.Counter(r["was"] + " | " + r["bem"] for r in rows)
print("  template check, same text more than once:", [k for k, v in g.items() if v > 1])

print("\n7. Coverage of the lift log")
for f in sorted({e["file"] for e in L}):
    x = [e for e in L if e["file"] == f]
    print("  ", f, len(x), "lines", x[0]["t"], "to", x[-1]["t"], "(lift clock)")
last = L[-1]; print("   last line in FLS time:", last["t"] + timedelta(seconds=250), "|", last["raw"])

print("\n8. Open orders in the FLS export of 13:30 and what they should show if the clock is the cause")
dur = [sec(x["FERTIG"]["t"] - x["FAHRT_START"]["t"]) for x in ev.values() if "FERTIG" in x and x["FAHRT_START"]["pc"] == "new"]
q1, q9 = sorted(dur)[len(dur)//10], sorted(dur)[len(dur)*9//10]
for o in O:
    if not o["done"]:
        a = o["start"] + timedelta(seconds=250)
        print("   TA-%d K%d %s>%s line %d Start ab %s | starts at the earliest %s FLS time | finished about %s (from %s to %s)" % (o["id"], o["kas"], o["von"], o["nach"], o["line"], o["start"].time(), a.time(), (a + timedelta(seconds=st.median(dur) + 1)).time().replace(microsecond=0), (a + timedelta(seconds=min(dur))).time(), (a + timedelta(seconds=max(dur) + 2)).time()))
print("   trip duration on the new PC: min %d, 10%% %d, median %.1f, 90%% %d, max %d s" % (min(dur), q1, st.median(dur), q9, max(dur)))
z = {}
for x in ev.values():
    if "FERTIG" in x: z.setdefault((x["AUFTRAG_EIN"]["q"], x["AUFTRAG_EIN"]["z"]), []).append(sec(x["FERTIG"]["t"] - x["FAHRT_START"]["t"]))
for i in (49636, 49637):
    k = (ev[i]["AUFTRAG_EIN"]["q"], ev[i]["AUFTRAG_EIN"]["z"]); print("   route", i, k, "durations seen before:", sorted(z.get(k, [])))

print("\n9. Idle time of the three stations between two jobs, estimate of the loss since the swap")
tot = 0; cnt = 0
for p in ("LASER1", "KANT2", "SCHWEISS1"):
    seq = sorted((s for s in S if s["platz"] == p), key=lambda s: (s["t"], s["line"])); fin = None; a = []; b = []
    for s in seq:
        if s["msg"].startswith("Fertig"): fin = s["t"]
        if s["msg"].startswith("Start") and fin:
            if fin.date() == s["t"].date():
                if s["t"] < datetime(2026,11,23,15,49): a.append(sec(s["t"] - fin))
                elif fin > datetime(2026,11,23,17,5): b.append(sec(s["t"] - fin))
            fin = None
    d = st.median(b) - st.median(a); tot += d * len(b); cnt += len(b)
    print("  ", p.ljust(10), "median before", ms(st.median(a)), "after", ms(st.median(b)), "difference", ms(d), "x", len(b), "changes")
print("   sum of difference x changes: %d changes, %.0f min = %.1f h" % (cnt, tot / 60, tot / 3600))
