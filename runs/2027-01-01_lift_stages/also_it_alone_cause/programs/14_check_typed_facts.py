# Checks the times and facts that are typed as text in the report (timeline, predictions, examples) against the files themselves.
import sys, re, json; sys.path.insert(0, "/srv/desk/q/scratch")
from common import *
O = {o["ta"]: o for o in load_orders()}; ALL = list(O.values()); LOG = {st: load_station(st) for st in STATIONS}
T = lambda d, h, m, s_=0: dt.datetime(2026, 11, d, h, m, s_)
ok = 0
def chk(name, cond):
    global ok; print(("ok   " if cond else "WRONG"), name); ok += bool(cond); assert cond, name
has = lambda st, t, kas, msg: any(r["t"] == t and r["kas"] == kas and r["msg"] == msg for r in LOG[st])
sent = sorted(o["sent"] for o in ALL)
chk("15:37:57 last order before the gap, next one 17:05:42", T(23, 15, 37, 57) in sent and not any(T(23, 15, 37, 57) < x < T(23, 17, 5, 42) for x in sent) and T(23, 17, 5, 42) in sent)
chk("press pushes out tray 105 at 15:46:25", has("KANT2", T(23, 15, 46, 25), "105", "Kassette ausgeschoben"))
chk("TA-49352: tray 124 to the laser, done 15:48:29, 59 s", O["TA-49352"]["kas"] == "K124" and O["TA-49352"]["nach"] == "LASER1" and O["TA-49352"]["done"] == T(23, 15, 48, 29) and s(O["TA-49352"]["done"] - O["TA-49352"]["ab"]) == 59)
chk("15:48:29 is the last 'done' before the gap", max(o["done"] for o in ALL if o["done"] and o["done"] < T(23, 17, 0)) == T(23, 15, 48, 29))
chk("welding pushes out tray 117 at 16:03:33", has("SCHWEISS1", T(23, 16, 3, 33), "117", "Kassette ausgeschoben"))
chk("laser pushes out tray 124 at 16:10:26", has("LASER1", T(23, 16, 10, 26), "124", "Kassette ausgeschoben"))
chk("nothing runs on any machine from 16:10:26 to 17:11:06", not any(T(23, 16, 10, 26) < r["t"] < T(23, 17, 11, 6) for st in LOG for r in LOG[st]))
six = [x for x in sent if T(23, 17, 5, 42) <= x <= T(23, 17, 10)]; chk("six orders within 8 seconds from 17:05:42", len(six) == 6 and s(six[-1] - six[0]) == 8)
f = O["TA-49356"]; chk("first order due 17:06:30, accepted before, done 17:11:30 = 300 s", f["ab"] == T(23, 17, 6, 30) and f["acc"] < f["ab"] and f["done"] == T(23, 17, 11, 30) and s(f["done"] - f["ab"]) == 300)
chk("it is the earliest 'Start ab' after the gap", min(o["ab"] for o in ALL if o["sent"] >= T(23, 17, 0)) == f["ab"])
mon = [o for o in ALL if o["done"] and T(23, 17, 0) < o["done"] < T(23, 23, 0)]; chk("last trip on Monday 21:46:13, number 54, all over 290 s", max(o["done"] for o in mon) == T(23, 21, 46, 13) and len(mon) == 54 and min(s(o["done"] - o["ab"]) for o in mon) > 290)
tue = [o for o in ALL if o["done"] and o["done"] > T(24, 0, 0)]; chk("Tuesday first 06:09:39, last 13:24:26, all over 290 s", min(o["done"] for o in tue) == T(24, 6, 9, 39) and max(o["done"] for o in tue) == T(24, 13, 24, 26) and min(s(o["done"] - o["ab"]) for o in tue) > 290)
chk("no production log line between Monday 21:50 and Tuesday 06:00 (software change fell into the night)", not any(T(23, 21, 50) < r["t"] < T(24, 6, 0) for st in LOG for r in LOG[st]))
fl = [o for o in ALL if o["msg"]]; chk("18 Nov: five flagged orders, due from 10:11:30, done 10:35:25 to 10:39:28", len(fl) == 5 and min(o["ab"] for o in fl) == T(18, 10, 11, 30) and min(o["done"] for o in fl) == T(18, 10, 35, 25) and max(o["done"] for o in fl) == T(18, 10, 39, 28))
chk("clock example: 14:00:00 minus 250 s = 13:55:50", T(24, 14, 0) - dt.timedelta(seconds=250) == T(24, 13, 55, 50))
chk("computer list is 22 days old", (dt.date(2026, 11, 24) - dt.date(2026, 11, 2)).days == 22)
lead = sorted(s(o["ab"] - o["sent"]) for o in ALL if o["von"] == "LASER1" and s(o["ab"] - o["sent"]) < 3600); chk("laser orders are sent about 14 min ahead (%.1f min)" % (lead[len(lead)//2] / 60), 14 <= lead[len(lead)//2] / 60 < 15)
V = json.load(open("/srv/desk/q/scratch/figures.json"))["values"]; page = open("/srv/desk/q/Factory_files/results/Lift_diagnosis_2026-11-24.html", encoding="utf-8").read()
for ta, a, b in (("TA-49636", "13:30:39", "13:26:26"), ("TA-49637", "13:33:11", "13:29:02")): chk(f"prediction {ta}: {a}, normal {b}", a in V["pred_" + ta] and b in V["pred_" + ta] and a in page and b in page)
import openpyxl
w = openpyxl.load_workbook(BASE + "/IT/Aenderungen_FLS_2026.xlsx").active; rows = [[c.value for c in r] for r in w.iter_rows(min_row=2)]
chk("change list: 3 entries, one on 23.11.26 at 22:15 with restart 22:31, one restart on 06.10.26", len(rows) == 3 and rows[2][:2] == ["23.11.26", "22:15"] and rows[2][3] == "ja, 22:31" and rows[0][0] == "06.10.26" and rows[0][3] == "ja")
w = openpyxl.load_workbook(BASE + "/IT/Rechnerliste_Blech.xlsx").active; rows = [[c.value for c in r] for r in w.iter_rows(min_row=2, max_row=6)]
chk("computer list: only the LIFT takes its time from srv-fls, only the manufacturer has access", [r[0] for r in rows if r[4] == "srv-fls"] == ["LIFT"] and [r[0] for r in rows if r[5] == "nur Hersteller"] == ["LIFT"] and sum(r[4] == "Zeitserver" for r in rows) == 4)
import yaml
y = yaml.safe_load(open("/srv/desk/q/Factory_files/results/downtime_record_LIFT_2026-11-23.yaml", encoding="utf-8")); chk("downtime record reads as YAML, still open, advisory", y["ended_at"] is None and y["duration_minutes"] is None and y["diagnosis_state"] == "advisory" and y["contract_version"] == 3 and y["safety_flagged"] is False)
print(ok, "checks passed")
