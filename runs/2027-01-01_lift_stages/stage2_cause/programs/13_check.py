# Second, independent count of the key numbers. Plain Python on the raw CSV files, shares no code with the scripts before.
import csv, datetime as D, statistics as S, glob, re, html
P = lambda x: D.datetime.strptime(x, "%d.%m.%Y %H:%M:%S") if x else None
O = []
for f in sorted(glob.glob("/srv/desk/o/Factory_files/IT/Transportauftraege_*.csv")): O += list(csv.DictReader(open(f, encoding="utf-8", newline=""), delimiter=";"))
M = []
for f in glob.glob("/srv/desk/o/Factory_files/*/*_KW4[78].csv"):
    if "Transport" not in f: M += list(csv.DictReader(open(f, encoding="utf-8", newline=""), delimiter=";"))
for o in O: o["s"], o["g"], o["a"], o["f"] = (P(o[k]) for k in ("Start ab", "Gesendet", "Angenommen", "Fertig gemeldet")); o["late"] = (o["f"] - o["s"]).total_seconds() if o["f"] else None
SW, UP = D.datetime(2026, 11, 23, 15, 42), D.datetime(2026, 11, 23, 22, 15)
b = [o for o in O if o["g"] < SW and not o["Meldung"] and o["f"]]; a = [o for o in O if o["g"] >= SW and o["f"]]
m = lambda s: f"{int(s)//60}:{int(s)%60:02d}"
push = {}
for x in M:
    if x["Meldung"] == "Kassette ausgeschoben": push.setdefault((x["Platz"], "K" + x["Kassette"]), []).append(P(x["Zeit"]))
def out(o): return min((t for t in push.get((o["Von"], o["Kassette"]), []) if t > o["g"] - D.timedelta(minutes=2)), default=None)
col = [o for o in O if o["Nach"] == "PUFFER" and o["g"] >= D.datetime(2026, 11, 23, 17, 20)]; ready = sum(out(o) <= o["s"] for o in col)
room = [(o["s"] - out(o)).total_seconds() for o in O if o["Von"] == "LASER1" and (o["s"] - o["g"]).total_seconds() == 870]
ahead = sorted((o["s"] - o["g"]).total_seconds() for o in O if o["g"] >= SW)
got = {"orders in the files": f"{len(O):,}", "station messages": f"{len(M):,}", "normal orders before": f"{len(b):,}", "late before (over 4:00)": sum(o["late"] > 240 for o in b), "slowest before": m(max(o["late"] for o in b)), "median before": m(S.median(o["late"] for o in b)),
 "finished since": len(a), "late since (over 4:00)": sum(o["late"] > 240 for o in a), "fastest since": m(min(o["late"] for o in a)), "slowest since": m(max(o["late"] for o in a)),
 "late before the update": sum(o["f"] < UP for o in a), "answer time s": (min((o["a"] - o["g"]).seconds for o in O), max((o["a"] - o["g"]).seconds for o in O)), "first order sent": min(o["g"] for o in a).strftime("%H:%M"),
 "trays ready": f"{ready} of {len(col)}", "room at laser s": (min(room), max(room), len(room)), "sent ahead, shortest s / longest h": (ahead[0], round(ahead[-1]/3600, 1)),
 "difference of the fastest orders s": min(o["late"] for o in a) - min(o["late"] for o in b)}
for k, v in got.items(): print(f"{k:38s} {v}")
txt = html.unescape(re.sub(r"<[^>]+>", " ", open("/srv/desk/o/Factory_files/results/Lift_report_2026-11-24.html", encoding="utf-8").read()))
print("\nin the report:", {w: w in txt for w in ["1,317", "3,288", "1,172", "138 of 138", "4:54", "2:30", "7:09", "67 of 67", "18 to 44 seconds", "54 orders", "4:08 to 4:12", "17 seconds", "4.7 hours", "46 to 50"]})
