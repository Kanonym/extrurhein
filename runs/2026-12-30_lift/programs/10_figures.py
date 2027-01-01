# Every number used in the document, computed here and written to 10_figures.json. Nothing is typed by hand.
from lib import *
import collections, json, openpyxl
O = fls(); L = lift(); S = stations(); byid = {o["id"]: o for o in O}
new = False
for e in L:
    if e["file"] == "LiftControl_20261123.log" and e["line"] >= 964: new = True
    e["pc"] = "new" if new else "old"
ev = collections.defaultdict(dict)
for e in L:
    if e["id"]: ev[e["id"]][e["ev"]] = e
UP = datetime(2026,11,23,22,15); RS = datetime(2026,11,23,22,31)
pc = lambda i: ev[i]["AUFTRAG_EIN"]["pc"]
med = st.median
F = collections.OrderedDict()
def put(k, v): F[k] = v

# pairs and clock difference
put("orders_fls", len(O)); put("orders_paired", sum(1 for o in O if "AUFTRAG_EIN" in ev[o["id"]]))
D = {i: sec(byid[i]["acc"] - x["AUFTRAG_EIN"]["t"]) for i, x in ev.items()}
old = [i for i in D if pc(i) == "old"]; neu = [i for i in D if pc(i) == "new"]
b4 = [i for i in neu if byid[i]["acc"] < UP]; af = [i for i in neu if byid[i]["acc"] > RS]
for k, g in (("old", old), ("new", neu), ("new_before_update", b4), ("new_after_update", af)):
    put("diff_%s" % k, dict(n=len(g), min=min(D[i] for i in g), max=max(D[i] for i in g), first=str(min(byid[i]["acc"] for i in g)), last=str(max(byid[i]["acc"] for i in g))))
put("hours_constant", round(sec(max(byid[i]["acc"] for i in neu) - min(byid[i]["acc"] for i in neu)) / 3600, 1))
# stations against lift
so = collections.defaultdict(list)
for s in S: so[(s["platz"], s["kas"], s["msg"])].append(s)
r = {"old": [], "new": []}
for e in L:
    if e["ev"] == "PLATZ_BELEGT":
        c = [s for s in so[(PLACE[e["ang"]], e["kas"], "Kassette ausgeschoben")] if -60 <= sec(s["t"] - e["t"]) <= 900]
        r[e["pc"]].append(sec(min(c, key=lambda s: abs(sec(s["t"] - e["t"])))["t"] - e["t"]))
for k in r: put("station_diff_" + k, dict(n=len(r[k]), min=min(r[k]), max=max(r[k])))
# stations against FLS (no lift): order for the pick-up leaves the FLS after the cassette is out
v = []
for o in O:
    if o["von"] in ("KANT2", "SCHWEISS1"):
        c = [s for s in so[(o["von"], o["kas"], "Kassette ausgeschoben")] if -30 <= sec(s["t"] - o["sent"]) <= 5]
        if c: v.append(sec(o["sent"] - min(c, key=lambda s: abs(sec(s["t"] - o["sent"])))["t"]))
put("station_vs_fls", dict(n=len(v), of=sum(o["von"] in ("KANT2", "SCHWEISS1") for o in O), min=min(v), max=max(v)))
# received before sent
put("received_before_sent_new", dict(n=sum(sec(byid[i]["sent"] - ev[i]["AUFTRAG_EIN"]["t"]) > 1 for i in neu), of=len(neu)))
put("received_before_sent_old", dict(n=sum(sec(byid[i]["sent"] - ev[i]["AUFTRAG_EIN"]["t"]) > 1 for i in old), of=len(old)))
# late starts
def realstart(i):
    e = ev[i]["FAHRT_START"]; return e["t"] + timedelta(seconds=250 if e["pc"] == "new" else 0)
T = {i: sec(realstart(i) - byid[i]["start"]) for i, x in ev.items() if "FAHRT_START" in x}
tn = [i for i in T if pc(i) == "new"]; to = [i for i in T if pc(i) == "old"]
put("late_start_new", dict(n=sum(T[i] >= 250 for i in tn), of=len(tn))); put("late_start_old", dict(n=sum(T[i] >= 250 for i in to), of=len(to), days=sorted({str(byid[i]["start"].date()) for i in to if T[i] >= 250})))
put("exact_on_lift_clock", dict(n=sum(T[i] == 250 for i in tn), of=len(tn), later=sum(T[i] > 250 for i in tn), earlier=sum(T[i] < 250 for i in tn)))
fin = None; direct = home = 0; homemax = 0
for e in sorted((e for e in L if e["pc"] == "new"), key=lambda e: (e["t"], e["line"])):
    if e["ev"] == "FERTIG": fin = e["t"]
    if e["ev"] == "FAHRT_START" and T[e["id"]] > 250:
        if fin and sec(e["t"] - fin) == 2: direct += 1
        else: home += 1; homemax = max(homemax, T[e["id"]] - 250)
put("later_direct_after_trip", direct); put("later_home_move", dict(n=home, max_s=homemax))
# start time to finished
fo = {i: sec(byid[i]["done"] - byid[i]["start"]) for i in old}; fn = {i: sec(byid[i]["done"] - byid[i]["start"]) for i in neu if byid[i]["done"]}
put("finish_old", dict(n=len(fo), median=ms(med(fo.values())), max=ms(max(fo.values())))); put("finish_new", dict(n=len(fn), median=ms(med(fn.values())), min=ms(min(fn.values())), max=ms(max(fn.values())), max_id=max(fn, key=fn.get)))
w47 = [sec(o["done"] - o["start"]) for o in O if o["file"].endswith("KW47.csv")]
put("finish_kw47", dict(n=len(w47), median=ms(med(w47))))
fb = [x for i, x in fn.items() if byid[i]["done"] < UP]
put("finished_before_update", dict(n=len(fb), min=ms(min(fb)), first_done=str(min(byid[i]["done"] for i in fn)), last_done=str(max(byid[i]["done"] for i in fn if byid[i]["done"] < UP))))
put("overdue_flag", dict(n=sum(o["msg"] == "ueberfaellig" for o in O), days=sorted({str(o["start"].date()) for o in O if o["msg"]}), since_swap=sum(bool(byid[i]["msg"]) for i in neu)))
# mechanics, faults, connection
du = {k: [sec(x["FERTIG"]["t"] - x["FAHRT_START"]["t"]) for i, x in ev.items() if "FERTIG" in x and pc(i) == k] for k in ("old", "new")}
put("trip_duration", dict(old_median=med(du["old"]), old_n=len(du["old"]), new_median=med(du["new"]), new_n=len(du["new"])))
put("fault_lines", dict(all=sum(e["ev"] == "STOERUNG" for e in L), since_swap=sum(e["ev"] == "STOERUNG" and e["pc"] == "new" for e in L), e131=sum("E-131" in e["raw"] for e in L)))
c = [sec(o["acc"] - o["sent"]) for o in O]; put("sent_to_accepted", dict(n=len(c), min=min(c), max=max(c)))
pk = [i for i in neu if byid[i]["von"] != "PUFFER"]
ok = sum(any(s["t"] <= byid[i]["start"] and sec(byid[i]["start"] - s["t"]) < 7200 for s in so[(byid[i]["von"], byid[i]["kas"], "Kassette ausgeschoben")]) for i in pk)
put("cassette_there", dict(n=ok, of=len(pk)))
m = {"LASER1": "ST01", "KANT2": "ST02", "SCHWEISS1": "ST03"}
put("same_order_data", dict(n=sum(byid[i]["kas"] == x["AUFTRAG_EIN"]["kas"] and byid[i]["start"] == x["AUFTRAG_EIN"]["start"] and (byid[i]["von"] == "PUFFER" or m[byid[i]["von"]] == x["AUFTRAG_EIN"]["q"]) and (byid[i]["nach"] == "PUFFER" or m[byid[i]["nach"]] == x["AUFTRAG_EIN"]["z"]) for i, x in ev.items()), of=len(ev)))
mo = [i for i in old if byid[i]["start"].date().day == 23]; x = [fo[i] for i in mo]
put("monday_before_swap", dict(n=len(x), max=ms(max(x)), first=str(min(byid[i]["start"] for i in mo)), last=str(max(byid[i]["done"] for i in mo))))
for p in m:
    x = [fn[i] for i in fn if p in (byid[i]["von"], byid[i]["nach"])]; put("finish_new_" + p, dict(n=len(x), median=ms(med(x))))
# restart on 24.11.
a = [i for i in neu if ev[i]["AUFTRAG_EIN"]["file"].endswith("1124.log") and ev[i]["AUFTRAG_EIN"]["line"] < 123]; b = [i for i in neu if ev[i]["AUFTRAG_EIN"]["file"].endswith("1124.log") and ev[i]["AUFTRAG_EIN"]["line"] > 125]
put("restart", dict(before_n=len(a), before=[min(D[i] for i in a), max(D[i] for i in a)], after_n=len(b), after=[min(D[i] for i in b), max(D[i] for i in b)]))
# stations: wait of a full cassette, change of cassette
tot = cnt = 0
for p in ("LASER1", "KANT2", "SCHWEISS1"):
    seq = sorted((s for s in S if s["platz"] == p), key=lambda s: (s["t"], s["line"])); out = fi = None; w = {"old": [], "new": []}; g = {"old": [], "new": []}
    A = datetime(2026,11,23,15,49); B = datetime(2026,11,23,17,5)
    for s in seq:
        if s["msg"] == "Kassette ausgeschoben": out = s["t"]
        if s["msg"] == "Platz frei" and out:
            if out.date() == s["t"].date() and (s["t"] < A or out > B): w["old" if s["t"] < A else "new"].append(sec(s["t"] - out))
            out = None
        if s["msg"].startswith("Fertig"): fi = s["t"]
        if s["msg"].startswith("Start") and fi:
            if fi.date() == s["t"].date() and (s["t"] < A or fi > B): g["old" if s["t"] < A else "new"].append(sec(s["t"] - fi))
            fi = None
    put("station_" + p, dict(wait_old=ms(med(w["old"])), wait_old_n=len(w["old"]), wait_new=ms(med(w["new"])), wait_new_n=len(w["new"]), change_old=ms(med(g["old"])), change_old_n=len(g["old"]), change_new=ms(med(g["new"])), change_new_n=len(g["new"]), diff=ms(med(g["new"]) - med(g["old"]))))
    tot += (med(g["new"]) - med(g["old"])) * len(g["new"]); cnt += len(g["new"])
put("station_loss", dict(changes=cnt, minutes=round(tot / 60), hours=round(tot / 3600, 1)))
# alarm at 4 minutes
for lim in (240, 600):
    x = [i for i in fo if fo[i] > lim]; y = [i for i in fn if fn[i] > lim]
    put("alarm_%d" % (lim // 60), dict(before=len(x), before_of=len(fo), before_days=sorted({str(byid[i]["start"].date()) for i in x}), after=len(y), after_of=len(fn), first=str(min(byid[i]["start"] for i in y) + timedelta(seconds=lim)) if y else None))
# maintenance list
ws = openpyxl.load_workbook(BASE + "Instandhaltung/Wartungsliste_2026_Lift.xlsx")["Lift"]
R = [[c.value for c in r] for r in ws.iter_rows(min_row=2)]
txt = collections.Counter((x[2], x[5]) for x in R)
put("maintenance", dict(rows=len(R), this_lift=sum(x[1] == "Lift Pufferlager" for x in R), other=sum(x[1] != "Lift Pufferlager" for x in R), same_text_twice=sum(v > 1 for v in txt.values()), rows_24=sum(x[0] == "24.11.26" for x in R)))
# open orders: prediction
z = collections.defaultdict(list)
for i, x in ev.items():
    if "FERTIG" in x: z[(x["AUFTRAG_EIN"]["q"], x["AUFTRAG_EIN"]["z"])].append(sec(x["FERTIG"]["t"] - x["FAHRT_START"]["t"]))
for i in sorted(o["id"] for o in O if not o["done"]):
    q = med(z[(ev[i]["AUFTRAG_EIN"]["q"], ev[i]["AUFTRAG_EIN"]["z"])]); o = byid[i]
    put("open_%d" % i, dict(start=str(o["start"]), expect=str((o["start"] + timedelta(seconds=250 + q + 1)).time())[:8], right_clock=str((o["start"] + timedelta(seconds=q + 1)).time())[:8], route_n=len(z[(ev[i]["AUFTRAG_EIN"]["q"], ev[i]["AUFTRAG_EIN"]["z"])])))
for key, lo, hi in (("near_0841", datetime(2026,11,24,8,38), datetime(2026,11,24,8,43)), ("near_1005", datetime(2026,11,24,10,5), datetime(2026,11,24,10,9))):
    x = [i for i in tn if lo <= realstart(i) <= hi and "FERTIG" in ev[i]]
    put(key, dict(n=len(x), first=str(min(realstart(i) for i in x).time()), last=str((max(ev[i]["FERTIG"]["t"] for i in x) + timedelta(seconds=250)).time())))
put("modes_24", [(e["line"], e["raw"]) for e in L if e["ev"] == "BETRIEBSART" and e["file"].endswith("1124.log")])
put("longest_normal_before", ms(max(x for i, x in fo.items() if byid[i]["msg"] == "")))
put("tray117_start_fls", str(realstart(49552).time()))
import os, re, subprocess
rep = subprocess.run(["pdftotext", "-layout", BASE + "Lift_Hersteller/Servicebericht_20261123.pdf", "-"], capture_output=True, text=True).stdout
put("report_timesync_hits", sum(len(re.findall(w, rep, re.I)) for w in ("Zeitserver", "Abgleich", "synchron", "NTP")))
put("files_in_folder", sum(len(f) for d, _, f in os.walk(BASE) if not d.rstrip("/").endswith("results")))
put("last_lift_line", dict(lift=str(L[-1]["t"]), fls=str(L[-1]["t"] + timedelta(seconds=250)), raw=L[-1]["raw"]))
put("last_fls_done", str(max(o["done"] for o in O if o["done"]))); put("last_station", str(max(s["t"] for s in S)))
json.dump(F, open("/srv/cases/lift/scratch/10_figures.json", "w"), indent=1, ensure_ascii=False)
for k, v in F.items(): print(k.ljust(28), v)
