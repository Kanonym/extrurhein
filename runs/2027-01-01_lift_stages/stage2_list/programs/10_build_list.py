# Builds the Excel list (one line per transport) and the figures block.
# Reads the files as they are. Corrects nothing: both spellings of the tray number stay, the pairing is marked "proposed".
# Run: python3 10_build_list.py | tee 10_build_list.txt
import csv, collections, datetime as dt, json, pathlib, re, statistics as st
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L

B = pathlib.Path("/srv/desk/p/Factory_files")
OUT = B / "results" / "Lift-transports_16-to-24-Nov-2026.xlsx"
SCR = pathlib.Path("/srv/desk/p/scratch")
FMT = "%d.%m.%Y %H:%M:%S"
D, TD = dt.datetime, dt.timedelta
NOW = D(2026, 11, 24, 13, 40)
t = lambda s: D.strptime(s, FMT) if s else None
sec = lambda a, b: None if a is None or b is None else (b - a).total_seconds()
def mmss(x):
    if x is None: return "-"
    x = int(round(x)); return f"{x//60}:{x%60:02d}"
def read(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.reader(f, delimiter=";"))[1:]

# ------------------------------------------------------------------ read
O = []
for w in ("KW47", "KW48"):
    f = f"Transportauftraege_{w}.csv"
    for n, r in enumerate(read(B/"IT"/f), start=2):
        O.append(dict(file=f, ref=f"{w}:{n}", id=r[0], tray=r[1], von=r[2], nach=r[3], start=t(r[4]), sent=t(r[5]),
                      acc=t(r[6]), done=t(r[7]), msg=r[8], src=None, dst=None, notes=[], shift=[], other=[]))
byid = {o["id"]: o for o in O}
PL = {"LASER1": ("Laser", "laser"), "KANT2": ("Bending press", "bending press"), "SCHWEISS1": ("Welding", "welding place")}
E, VIS = [], {}
KIND = {"Kassette eingezogen": "pulled", "Start": "start", "Fertig": "finish", "Kassette ausgeschoben": "pushed", "Platz frei": "free"}
for pl, (folder, _) in PL.items():
    vis, cur = [], None
    for w in ("KW47", "KW48"):
        f = f"{pl}_{w}.csv"
        for n, r in enumerate(read(B/folder/f), start=2):
            k, _, fa = r[3].partition(" FA-")
            e = dict(file=f, line=n, ref=f"{pl}_{w}:{n}", time=t(r[0]), place=r[1], tray=r[2], text=r[3], kind=KIND[k], fa=("FA-"+fa) if fa else None, order=None, end=None)
            E.append(e)
            if e["kind"] == "pulled": cur = dict(place=pl, tray=e["tray"]); vis.append(cur)
            assert e["tray"] == cur["tray"] and e["kind"] not in cur
            cur[e["kind"]] = e
    VIS[pl] = vis

# ------------------------------------------------------------------ pair in two independent ways
# way 1: by place and sequence only (the tray number is not looked at)
way1 = {}
for pl, vis in VIS.items():
    for o, v in zip([o for o in O if o["nach"] == pl], vis): way1[(o["id"], "dst")] = v
    for o, v in zip([o for o in O if o["von"] == pl], [v for v in vis if "pushed" in v]): way1[(o["id"], "src")] = v
# way 2: by place, tray number without the K, and nearest time
way2 = {}
for o in O:
    num = o["tray"][1:]
    if o["nach"] in VIS and o["done"]:
        c = [v for v in VIS[o["nach"]] if v["tray"] == num and v["pulled"]["time"] >= o["done"]]
        way2[(o["id"], "dst")] = min(c, key=lambda v: v["pulled"]["time"])
    if o["von"] in VIS:
        c = [v for v in VIS[o["von"]] if v["tray"] == num and "pushed" in v and (o["done"] is None or ("free" in v and v["free"]["time"] <= o["done"]))]
        way2[(o["id"], "src")] = max(c, key=lambda v: v["pushed"]["time"])
assert way1.keys() == way2.keys() and all(way1[k] is way2[k] for k in way1), "the two ways of pairing disagree"
digits_equal = sum(byid[i]["tray"][1:] == v["tray"] for (i, _), v in way1.items())
assert digits_equal == len(way1)
for (i, end), v in way1.items():
    o = byid[i]; o[end] = v
    for k in (("pulled", "start") if end == "dst" else ("finish", "pushed", "free")):
        if k in v:
            assert v[k]["order"] is None
            v[k]["order"] = i; v[k]["end"] = "end of the trip" if end == "dst" else "start of the trip"
g = lambda o, end, k, f="time": (o[end] or {}).get(k, {}).get(f) if o[end] else None

# ------------------------------------------------------------------ periods, results, notes
SWAP_FROM, SWAP_TO = D(2026,11,23,15,42), D(2026,11,23,17,20)     # service report
UPD, RESTART, OFFON = D(2026,11,23,22,15), D(2026,11,23,22,31), D(2026,11,24,7,19)
FIRST = "TA-49356"                                                # first order sent after the swap
first_i = next(i for i, o in enumerate(O) if o["id"] == FIRST)
SHIFT = 250                                                       # seconds, checked below
prev = None
for i, o in enumerate(O):
    o["after"] = i >= first_i
    o["free"] = g(o, "src", "free"); o["pushed"] = g(o, "src", "pushed"); o["pulled"] = g(o, "dst", "pulled")
    o["d_free"], o["d_done"] = sec(o["start"], o["free"]), sec(o["start"], o["done"])
    o["result"] = ("open: files end" if o["done"] is None else "late: fault on 18 Nov" if o["msg"] else
                   "late: since the computer swap" if o["after"] else "fits")
for a, o in zip([None]+sorted([x for x in O if x["done"]], key=lambda x: x["done"])[:-1], sorted([x for x in O if x["done"]], key=lambda x: x["done"])):
    ready = o["start"] + TD(seconds=SHIFT if o["after"] else 0)
    o["queued"] = bool(a and a["done"] > ready)
HELD = ["TA-49356","TA-49357","TA-49360","TA-49363","TA-49366","TA-49367"]
FAULT = [o["id"] for o in O if o["msg"]]
STAND = []
for o in O:
    if o["id"] == FIRST: o["notes"].append("First trip after the computer swap")
    if o["id"] in HELD:
        o["notes"].append("Order was held back during the swap and sent at 17:05" + (f"; tray had been standing at the machine since {o['pushed']:%H:%M:%S}" if o["pushed"] else ""))
    if o["id"] == "TA-49470": o["notes"].append("First trip after the FLS update (23 Nov 22:15, restart 22:31): same delay as before the update")
    if o["id"] == "TA-49513": o["notes"].append("First trip after the lift was switched off and on (07:19): same delay as before")
    if o["id"] == "TA-49484": o["notes"].append("This is the tray at the laser that the shift leader describes at 06:38")
    if o["msg"]: o["notes"].append("Order list says 'ueberfaellig' (overdue)")
    if o.get("queued"): o["notes"].append("Had to wait for the trip before")
    w = sec(o["done"], o["pulled"])
    if w is not None and w > 60:
        STAND.append(o)
        o["notes"].append(("Delivered at the end of the shift, pulled in the next morning" if w > 7200 else f"Tray stood {mmss(w)} at the machine before it was pulled in; looks like a break, but there is no file with the break times"))
    if o["sent"].date() != o["start"].date(): o["notes"].append(f"Sent on {o['sent']:%d %b %H:%M} for the next working day")
    if o["done"] is None: o["notes"].append("Not finished when the files end (24 Nov, 13:25). Needs a newer export")
    o["match"] = (f"proposed: {o['tray']} = {(o['src'] or o['dst'])['tray']}? (class 2)" if (o["src"] or o["dst"]) else "no machine message yet (class 7)")

# ------------------------------------------------------------------ other files, entry by entry
X = []   # file, place in file, date, time, who, text, english, orders, how
txt = (B/"Shift leaders"/"Teams-Export_Schichtuebergabe_Blech.txt").read_text(encoding="utf-8").splitlines()
TE = {  # minute -> (english, orders or None, how placed)
 ("16.11.2026 13:46",0): ("Laser is running, sheets for tomorrow are ready", [], "Not about a trip"),
 ("17.11.2026 21:51",0): ("Bending press 2 has a new tool, fits", [], "Not about a trip"),
 ("18.11.2026 10:14",0): ("Lift red! Tray hangs askew. Maintenance is coming", ["TA-47954","TA-47956","TA-47959"], "By time: these trips were waiting at that minute"),
 ("18.11.2026 10:35",0): ("Works again", FAULT, "By time: these five trips were waiting at that minute"),
 ("19.11.2026 13:44",0): ("Light barrier at the laser was dirty, has been cleaned", [], "Not about one trip. No trip was late on that day"),
 ("20.11.2026 13:50",0): ("From Monday a new colleague at the laser, still being trained", [], "Not about a trip"),
 ("23.11.2026 13:48",0): ("This afternoon the manufacturer of the lift comes, new computer", [], "Announcement, not about a trip"),
 ("23.11.2026 15:47",0): ("Lift is locked until about 17:00, trays stay where they are until then", HELD, "By content: the orders that were held back"),
 ("23.11.2026 17:22",0): ("Lift is running again, the technician has left", [], "No trip at that minute: between TA-49367 and TA-49372"),
 ("23.11.2026 19:42",0): ("Lift is somehow sluggish today, bending press keeps waiting", ["TA-49403","TA-49406","TA-49409","TA-49412","TA-49415","TA-49416"], "By time: waiting at that minute or done up to 5 minutes before"),
 ("23.11.2026 19:44",0): ("Red lamp?", ["TA-49406","TA-49409","TA-49412","TA-49415","TA-49416"], "By time, as above"),
 ("23.11.2026 19:44",1): ("No, green", ["TA-49406","TA-49409","TA-49412","TA-49415","TA-49416"], "By time, as above"),
 ("23.11.2026 21:49",0): ("Backlog at the welding place, the laser could not keep up either. Please have a look tomorrow", [], "About the whole late shift"),
 ("24.11.2026 06:38",0): ("Lift stands still and the tray lies at the laser. Lamp green. After a few minutes it moves after all??", ["TA-49484","TA-49487","TA-49489","TA-49490"], "By content: TA-49484 is the tray at the laser. By time: the other three were waiting too"),
 ("24.11.2026 07:10",0): ("Called the manufacturer, nobody there. They will call back", [], "Not about a trip"),
 ("24.11.2026 07:19",0): ("Switched the lift off and on", [], "No trip at that minute: between TA-49500 and TA-49513"),
 ("24.11.2026 07:52",0): ("Did not help, it is doing it again", ["TA-49512"], "By time: done up to 5 minutes before"),
 ("24.11.2026 08:41",0): ("Maintenance finds nothing. Light barrier cleaned again", ["TA-49541","TA-49543"], "By time: waiting at that minute or done up to 5 minutes before"),
 ("24.11.2026 08:43",0): ("Is it perhaps because of last night's update?", [], "A question about all trips. The times say no: see tab 'Open points'"),
 ("24.11.2026 09:31",0): ("Lift stands still again, everybody is waiting. Called IT, Jens is coming", ["TA-49553","TA-49556","TA-49557","TA-49560"], "By time: waiting at that minute or done up to 5 minutes before"),
}
seen = collections.Counter(); teams = 0
for n, line in enumerate(txt, start=1):
    m = re.match(r"^\[(\d\d\.\d\d\.\d{4}) (\d\d:\d\d)\] ([^:]+): (.*)$", line)
    if not m: continue
    teams += 1
    key = f"{m[1]} {m[2]}"; en, orders, how = TE[(key, seen[key])]; seen[key] += 1
    X.append(["Teams export (shift leaders)", f"line {n}", D.strptime(m[1], "%d.%m.%Y"), m[2], m[3], m[4], en, orders, how])
    mm = D.strptime(key, "%d.%m.%Y %H:%M")
    for i in orders:
        o = byid[i]; o["shift"].append(f"[{m[1][:6]} {m[2]}] {m[4]}")
        if "By time" in how and "content" not in how: assert o["start"] <= mm+TD(seconds=59) and o["done"] >= mm-TD(minutes=5), (key, i)
assert teams == len(TE) == 20
AFTER_ALL = [o["id"] for o in O if o["after"]]
SR = "Service report Ohlwein 23.11.2026"
X += [
 [SR, "header", D(2026,11,23), "15:42-17:20", "Ohlwein Lifttechnik", "Vorbeugender Tausch des Steuerungs-PC, Festplatte meldet Lesefehler", "Preventive swap of the control computer, hard disk reports read errors", HELD, "By time: the orders that were held back"],
 [SR, "work 1", D(2026,11,23), "", "Ohlwein Lifttechnik", "Einstellungen und Protokolle gesichert", "Settings and logs saved", [], "Shows that the lift has its own logs. They are not in the folder"],
 [SR, "work 2", D(2026,11,23), "", "Ohlwein Lifttechnik", "PC getauscht, LiftControl 3.2 aufgespielt, Fächer, Fahrwege und Protokolle zurückgeladen", "Computer replaced, LiftControl 3.2 installed, compartments, routes and logs loaded back", AFTER_ALL, "All 140 orders sent after the swap"],
 [SR, "work 3", D(2026,11,23), "", "Ohlwein Lifttechnik", "Datum und Uhrzeit nach Hallenuhr eingestellt", "Date and time set by the hall clock", AFTER_ALL, "All 140 orders sent after the swap"],
 [SR, "work 4", D(2026,11,23), "", "Ohlwein Lifttechnik", "Verbindung zum Auftragsrechner (FLS) geprüft: steht", "Connection to the order server (FLS) checked: works", AFTER_ALL, "Fits: every order is accepted within 3 seconds"],
 [SR, "work 5", D(2026,11,23), "", "Ohlwein Lifttechnik", "Lichtschranken und Endschalter einzeln geprüft", "Light barriers and end switches checked one by one", [], "Not about a trip"],
 [SR, "work 6", D(2026,11,23), "", "Ohlwein Lifttechnik", "Probelauf mit fünf Fahrten im Handbetrieb, ohne Befund", "Test run with five trips by hand, nothing found", [], "Cannot be matched: no order and no machine message for these five trips"],
 [SR, "remark", D(2026,11,23), "", "Ohlwein Lifttechnik", "Anlage läuft, Lampe grün, keine Störung im Protokoll. Netzwerk des Kunden: nur die Verbindung zum FLS ist freigegeben.", "Lift runs, lamp green, no fault in the log. Customer network: only the connection to the FLS is open", AFTER_ALL, "All 140 orders sent after the swap"],
]
ws0 = openpyxl.load_workbook(B/"Maintenance"/"Wartungsliste_2026_Lift.xlsx").active
ME = {2: ("Chain tightened, guides greased", [], "Before 16 November"), 3: ("Control cabinet: new filter mat", [], "Before 16 November"),
      4: ("Red lamp, E-117: tray lay askew on the fork, straightened. Stop at compartment 2-11 straightened", FAULT, "By date and content: the five overdue trips"),
      5: ("Light barrier at the laser weak, reflector cleaned. Signal good again", [], "Not about one trip. No trip was late on that day"),
      6: ("Control computer replaced. Test run good, report enclosed", HELD, "By date and content: the orders that were held back"),
      7: ("Stands still at times, no fault. Switched off and on again. No change", ["TA-49513"], "By the shift message of 07:19: the first trip after it"),
      8: ("Motor, chain, end switches, light barriers looked at: in order. Cause not found", [], "Fits: the move itself takes as long as before")}
mrows = 0
for r in range(2, ws0.max_row+1):
    d, asset, what, who, h, rem = [ws0.cell(r, c).value for c in range(1, 7)]
    mrows += 1; en, orders, how = ME[r]
    X.append(["Maintenance list 2026", f"row {r}", D.strptime(d, "%d.%m.%y"), "", who, f"{asset}: {what} ({h} Std.)" + (f". {rem}" if rem else ""), en, orders, how])
ws1 = openpyxl.load_workbook(B/"IT"/"Aenderungen_FLS_2026.xlsx").active
CE = {2: ("FLS 4.18.0, feedback from the paint shop", [], "Before 16 November"), 3: ("Labels for incoming goods, new format", [], "Before 16 November"),
      4: ("FLS 4.18.2, transport module: tray number shown with three digits. Restart 22:31. Tested before", ["TA-49470","TA-49471"], "By time: sent before the update, carried out after it")}
crows = 0
for r in range(2, ws1.max_row+1):
    d, h, what, rs, rem = [ws1.cell(r, c).value for c in range(1, 6)]
    crows += 1; en, orders, how = CE[r]
    X.append(["FLS change list 2026", f"row {r}", D.strptime(d, "%d.%m.%y"), h, "", f"{what}. Neustart: {rs}" + (f". {rem}" if rem else ""), en, orders, how])
ws2 = openpyxl.load_workbook(B/"IT"/"Rechnerliste_Blech.xlsx").active
prows = 0
for r in range(2, 7):
    v = [ws2.cell(r, c).value for c in range(1, 7)]; prows += 1
    X.append(["Computer list (as of 02.11.2026)", f"row {r}", D(2026,11,2), "", "", f"{v[0]}: {v[1]}, {v[2]}, aufgestellt {v[3]}, Zeit von: {v[4]}, Zugang: {v[5]}",
              f"{v[0]}: set up {v[3]}, takes its time from: {'time server' if v[4]=='Zeitserver' else v[4]}, access: {'manufacturer only' if 'Hersteller' in v[5] else v[5]}", [],
              "Older than the computer swap: describes the old lift computer" if v[0] == "LIFT" else "Not about a trip"])
for o in O:
    if o["id"] in FAULT: o["other"].append("Maintenance list 18.11.26: Rote Lampe, E-117: Kassette lag schief auf der Gabel, ausgerichtet")
    if o["id"] in HELD: o["other"].append("Service report 23.11.2026, 15:42-17:20: PC getauscht, Uhrzeit nach Hallenuhr eingestellt | Maintenance list 23.11.26: Steuerungs-PC getauscht")
    if o["id"] in ("TA-49470","TA-49471"): o["other"].append("FLS change list 23.11.26, 22:15: FLS 4.18.2, Neustart 22:31 (order sent before, carried out after)")
    if o["id"] == "TA-49513": o["other"].append("Maintenance list 24.11.26: Aus- und wieder eingeschaltet, keine Änderung")

# ------------------------------------------------------------------ figures
fin = [o for o in O if o["done"]]
bef = [o for o in fin if not o["after"]]; aft = [o for o in fin if o["after"]]
bef_ok = [o for o in bef if not o["msg"]]
free_trip = lambda o: o["free"] and not o["queued"] and not o["msg"]
FIG = []
def fig(key, name, val, src, flt): FIG.append(dict(key=key, name=name, value=val, source=src, filter=flt)); return val
ORD, MAC = "order list (2 files)", "machine logs (6 files)"
N = fig("n", "Transports in the order list", len(O), ORD, "all lines, one per order number")
r = collections.Counter(o["result"] for o in O)
fig("fits", "Result 'fits'", r["fits"], ORD, "finished, before the swap, no 'ueberfaellig'")
fig("late", "Result 'late: since the computer swap'", r["late: since the computer swap"], ORD, "finished, order sent after the swap (from TA-49356)")
fig("fault", "Result 'late: fault on 18 Nov'", r["late: fault on 18 Nov"], ORD, "Meldung = 'ueberfaellig'")
fig("open", "Result 'open: files end'", r["open: files end"], ORD, "Fertig gemeldet empty")
assert sum(r.values()) == N
fig("finished", "Finished transports", len(fin), ORD, "Fertig gemeldet filled")
src_n = sum(o["von"] != "PUFFER" for o in O); dst_n = sum(o["nach"] != "PUFFER" for o in O); assert src_n + dst_n == N
fig("from_machine", "Trips machine to shelf", src_n, ORD, "Nach = PUFFER"); fig("to_machine", "Trips shelf to machine", dst_n, ORD, "Von = PUFFER")
ev = fig("events", "Machine messages", len(E), MAC, "all lines")
kinds = collections.Counter(e["kind"] for e in E)
for k, nme in (("pulled","Kassette eingezogen"),("start","Start FA-..."),("finish","Fertig FA-..."),("pushed","Kassette ausgeschoben"),("free","Platz frei")):
    fig("ev_"+k, f"  of these '{nme}'", kinds[k], MAC, f"Meldung = '{nme}'")
assert sum(kinds.values()) == ev
placed = sum(e["order"] is not None for e in E); fig("placed", "Machine messages placed beside a transport (proposal)", placed, MAC, "pairing by place and sequence")
fig("left", "Machine messages left over", ev-placed, MAC, "no transport found")
prop = sum(bool(o["src"] or o["dst"]) for o in O)
fig("prop", "Transports with a proposed match (K109 = 109)", prop, "both", "machine message placed, waits for a yes")
fig("nomsg", "Transports without any machine message", N-prop, "both", "TA-49637, open when the files end")
fig("exact", "Transports matched exactly or after an approved rule", 0, "both", "no rule is approved yet")
assert prop + (N-prop) == N
fig("pairs", "Pairs where both ways of pairing give the same result, and the digits agree", digits_equal, "both", "way 1: place and sequence; way 2: place, digits, nearest time")
trF = {o["tray"] for o in O}; trM = {e["tray"] for e in E}
fig("trays", "Different trays", len(trF), "both", "distinct Kassette in the order list"); assert {x[1:] for x in trF} == trM and len(trM) == len(trF)
chain, last = 0, {}
for o in O:
    if o["tray"] in last and last[o["tray"]] != o["von"]: chain += 1
    last[o["tray"]] = o["nach"]
fig("chain", "Breaks in a tray's way (next trip starts elsewhere than the last one ended)", chain, ORD, "per tray, in order")
fig("acc", "Longest time from sent to accepted, seconds", int(max(sec(o["sent"], o["acc"]) for o in O)), ORD, "Angenommen - Gesendet, all transports")
fig("early", "Trips that started before 'Start ab'", sum(1 for o in fin if (o["d_free"] is not None and o["d_free"] < 0) or o["d_done"] < 0), "both", "Platz frei or Fertig gemeldet earlier than Start ab")
fig("lead", "Longest time an order was there before 'Start ab' on the same day, minutes", round(max(sec(o["acc"], o["start"]) for o in O if o["acc"].date()==o["start"].date())/60), ORD, "Start ab - Angenommen")
two = [sec(o["pushed"], o["sent"]) for o in O if o["von"] in ("KANT2","SCHWEISS1")]
fig("clk_all", "Push-outs at bending press and welding place", len(two), "both", "order sent in reaction to the push-out")
fig("clk_2s", "  of these: order sent exactly 2 seconds later", sum(x == 2 for x in two), "both", "Gesendet - Kassette ausgeschoben = 2 s")
fig("clk_rest", "  of these: held back during the swap", sum(x != 2 for x in two), "both", "TA-49356, TA-49366")
def med(v): return st.median(v)
hand = [(o["nach"], o["after"], sec(o["done"], o["pulled"])) for o in O if o["pulled"] and sec(o["done"], o["pulled"]) < 60]
assert len({(a, b) for a, b, _ in hand}) == 6   # three places, before and after
fig("hand", "Reported done to tray pulled in, seconds, all three places, before and after the swap", f"{int(min(h[2] for h in hand))} to {int(max(h[2] for h in hand))}", "both", f"Kassette eingezogen - Fertig gemeldet, without the trays that stood longer (n={len(hand)})")
for pl in PL:
    for a in (False, True):
        v = [h[2] for h in hand if h[0] == pl and h[1] == a]; assert 5 <= min(v) and max(v) <= 24 and 14 <= st.median(v) <= 15
fig("b_med", "Before the swap: Start ab to reported done, median", mmss(med([o["d_done"] for o in bef_ok])), ORD, f"finished, before the swap, not overdue (n={len(bef_ok)})")
fig("b_min", "Before the swap: Start ab to reported done, shortest", mmss(min(o["d_done"] for o in bef_ok)), ORD, "same")
fig("b_max", "Before the swap: Start ab to reported done, longest", mmss(max(o["d_done"] for o in bef_ok)), ORD, "same")
fig("a_min", "After the swap: Start ab to reported done, shortest", mmss(min(o["d_done"] for o in aft)), ORD, f"finished, after the swap (n={len(aft)})")
fig("a_med", "After the swap: Start ab to reported done, median", mmss(med([o["d_done"] for o in aft])), ORD, "same")
fig("a_max", "After the swap: Start ab to reported done, longest", mmss(max(o["d_done"] for o in aft)), ORD, "same")
PT, shifts = {}, []
for pl in PL:
    b = [o["d_free"] for o in bef if o["von"] == pl and free_trip(o)]; a = [o["d_free"] for o in aft if o["von"] == pl and free_trip(o)]
    PT[pl] = dict(nb=len(b), na=len(a), b=mmss(med(b)), a=mmss(med(a)), diff=int(round(med(a)-med(b))), mb=min(b), ma=min(a)); shifts.append(med(a)-med(b))
    nm = PL[pl][1]
    fig(f"f_b_{pl}", f"Start ab to tray gone, {nm}, before, median", PT[pl]["b"], "both", f"trips that did not wait for the trip before (n={len(b)})")
    fig(f"f_a_{pl}", f"Start ab to tray gone, {nm}, after, median", PT[pl]["a"], "both", f"same (n={len(a)})")
    fig(f"f_d_{pl}", f"  difference, {nm}, seconds", PT[pl]["diff"], "both", "after - before")
allb = [o["d_free"] for o in bef if free_trip(o)]; alla = [o["d_free"] for o in aft if free_trip(o)]
fig("f_b", "Start ab to tray gone, all three places, before, median", mmss(med(allb)), "both", f"n={len(allb)}")
fig("f_a", "Start ab to tray gone, all three places, after, median", mmss(med(alla)), "both", f"n={len(alla)}")
offs = int(round(med(shifts))); assert offs == SHIFT, offs
fig("offset", "How much later the lift starts since the swap", f"{mmss(offs)} (4 min 10 s)", "both", "median of the three places")
x1 = [o["d_free"] for o in aft if free_trip(o) and o["start"] < UPD]; x2 = [o["d_free"] for o in aft if free_trip(o) and o["start"] > RESTART]
fig("upd_b", "Start ab to tray gone after the swap, before the FLS update", mmss(med(x1)), "both", f"n={len(x1)}"); fig("upd_a", "Start ab to tray gone after the FLS update", mmss(med(x2)), "both", f"n={len(x2)}")
y1 = [o["d_free"] for o in aft if free_trip(o) and RESTART < o["start"] < OFFON]; y2 = [o["d_free"] for o in aft if free_trip(o) and o["start"] > OFFON]
fig("off_b", "Start ab to tray gone on 24 Nov, before off and on (07:19)", mmss(med(y1)), "both", f"n={len(y1)}"); fig("off_a", "Start ab to tray gone on 24 Nov, after off and on", mmss(med(y2)), "both", f"n={len(y2)}")
fig("late_before_update", "Late trips finished before the FLS update (23 Nov 22:15)", sum(o["done"] < UPD for o in aft), ORD, "late since the swap, Fertig gemeldet < 22:15")
fig("h_before_update", "First late trip before the FLS update", f"{int(sec(byid[FIRST]['start'], UPD)//3600)} h {int(sec(byid[FIRST]['start'], UPD)%3600//60)} min", ORD, "22:15 - Start ab of TA-49356 (17:06:30)")
mv_b = [sec(o["free"], o["done"]) for o in bef if o["free"]]; mv_a = [sec(o["free"], o["done"]) for o in aft if o["free"]]
fig("mv_b", "Move machine to shelf, before, median, seconds", int(med(mv_b)), "both", f"Platz frei to Fertig gemeldet (n={len(mv_b)})"); fig("mv_a", "Move machine to shelf, after, median, seconds", int(med(mv_a)), "both", f"n={len(mv_a)}")
fig("od_min", "Shortest delay marked 'ueberfaellig'", mmss(min(o["d_done"] for o in O if o["msg"])), ORD, "the five of 18 Nov"); fig("od_max", "Longest delay marked 'ueberfaellig'", mmss(max(o["d_done"] for o in O if o["msg"])), ORD, "the five of 18 Nov")
fig("first6", "First six automatic trips after the swap: Start ab to reported done", f"{mmss(min(byid[i]['d_done'] for i in HELD))} to {mmss(max(byid[i]['d_done'] for i in HELD))}", ORD, "TA-49356 to TA-49367, done " + f"{min(byid[i]['done'] for i in HELD):%H:%M:%S} to {max(byid[i]['done'] for i in HELD):%H:%M:%S}")
W = {}
for pl, vis in VIS.items():
    out = []
    for lo, hi in ((D(2026,11,16), SWAP_FROM), (D(2026,11,23,17,17), NOW)):
        w = [sec(a["pushed"]["time"], b["pulled"]["time"]) for a, b in zip(vis, vis[1:]) if "pushed" in a and lo <= a["pushed"]["time"] < hi]
        w = [d for d in w if d < 900]; out.append((mmss(med(w)), len(w)))
    W[pl] = out; nm = PL[pl][1]
    fig(f"w_b_{pl}", f"Machine waits for the next tray, {nm}, before, median", out[0][0], MAC, f"ausgeschoben to next eingezogen, under 15 min (n={out[0][1]})")
    fig(f"w_a_{pl}", f"Machine waits for the next tray, {nm}, after, median", out[1][0], MAC, f"same (n={out[1][1]})")
J = collections.Counter(e["time"].date() for e in E if e["kind"] == "finish" and dt.time(6) <= e["time"].time() <= dt.time(13, 25))
today = J.pop(dt.date(2026,11,24))
fig("jobs_today", "Jobs finished at the three machines on 24 Nov, 06:00 to 13:25", today, MAC, "Fertig FA-...")
fig("jobs_before", "Jobs finished in the same hours on the six working days before", f"{min(J.values())} to {max(J.values())}", MAC, "16, 17, 18, 19, 20, 23 Nov")
fig("stand", "Trays that stood at a machine for about half an hour or longer before they were pulled in", len(STAND), "both", "eingezogen - Fertig gemeldet > 60 s: " + ", ".join(f"{o['id']} {mmss(sec(o['done'], o['pulled']))}" for o in STAND))
fig("stand_br", "  of these at times that look like a break", sum(sec(o["done"], o["pulled"]) < 7200 for o in STAND), "both", "delivered about 11:00, 11:30, 12:00 or 18:00")
br = [sec(o["done"], o["pulled"]) for o in STAND if sec(o["done"], o["pulled"]) < 7200]
fig("stand_rng", "  how long these stood", f"{mmss(min(br))} to {mmss(max(br))}", "both", "shortest and longest")
nums = [int(o["id"][3:]) for o in O]
fig("gaps", "Order numbers between the first and the last that are not in the list", nums[-1]-nums[0]+1-len(nums), ORD, "TA-47011 to TA-49642"); assert len(set(nums)) == len(nums)
fig("dups", "Order numbers that appear twice", len(nums)-len(set(nums)), ORD, "")
jobs = collections.defaultdict(set)
for e in E:
    if e["fa"]: jobs[e["fa"]].add(e["tray"])
fig("jobs", "Different jobs (FA numbers)", len(jobs), MAC, ""); fig("job_trays", "Jobs that appear on more than one tray", sum(len(v) > 1 for v in jobs.values()), MAC, "")
ordf = sorted(fin, key=lambda o: o["done"])
fig("overlap", "Trips that overlap with the trip before", sum(1 for a, b in zip(ordf, ordf[1:]) if b["free"] and b["free"] < a["done"]), "both", "Platz frei earlier than the previous Fertig gemeldet")
fig("neg", "Entries with an end before the start", sum(1 for o in O if o["acc"] < o["sent"] or (o["done"] and o["done"] < o["acc"])), ORD, "Angenommen < Gesendet, or Fertig < Angenommen")
lastt = max([e["time"] for e in E] + [o["done"] for o in fin] + [o["sent"] for o in O])
fig("future", "Entries later than today 13:40 (planned times left out)", sum(1 for x in [e["time"] for e in E]+[o["done"] for o in fin]+[o["sent"] for o in O] if x > NOW), "both", "")
fig("last", "Last entry in all files", f"{lastt:%d.%m.%Y %H:%M:%S}", "both", "")
fig("teams", "Messages in the Teams export", teams, "Teams export", ""); fig("maint", "Entries in the maintenance list", mrows, "maintenance list", ""); fig("chg", "Entries in the FLS change list", crows, "FLS change list", ""); fig("pcs", "Computers in the computer list", prows, "computer list", "")
F = {f["key"]: f["value"] for f in FIG}

# ------------------------------------------------------------------ Excel
INK, ACC, LINE = "1A1D21", "1F5C8B", "D6D9DD"
fill = lambda c: PatternFill("solid", start_color=c, end_color=c)
SOFT = {"a": "E4EDF4", "g": "E3EFE7", "w": "F7EBDA", "c": "F9E9E7", "n": "F2F3F5"}
thin = Side(style="thin", color=LINE); med_ = Side(style="medium", color="9AA3AB")
base = Font(name="Calibri", size=10, color=INK); bold = Font(name="Calibri", size=10, bold=True, color=INK)
wb = openpyxl.Workbook()
def sheet(name, heads, rows, widths, freeze, groups=None, dates=(), durs=(), wrap=(), first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = name; r0 = 1
    if groups:
        c = 1
        for title, span, col in groups:
            ws.cell(1, c, title).font = bold
            for k in range(c, c+span):
                ws.cell(1, k).fill = fill(SOFT[col]); ws.cell(1, k).border = Border(left=med_ if k == c else None, bottom=thin)
            if span > 1: ws.merge_cells(start_row=1, start_column=c, end_row=1, end_column=c+span-1)
            ws.cell(1, c).alignment = Alignment(wrap_text=True, vertical="center", horizontal="left")
            c += span
        ws.row_dimensions[1].height = 46; r0 = 2
    starts = set()
    if groups:
        c = 1
        for _, span, _ in groups: starts.add(c); c += span
    for c, h in enumerate(heads, 1):
        x = ws.cell(r0, c, h); x.font = bold; x.fill = fill(SOFT["n"]); x.alignment = Alignment(wrap_text=True, vertical="center")
        x.border = Border(bottom=med_, left=med_ if c in starts else None)
    ws.row_dimensions[r0].height = 58 if groups else 34
    for i, row in enumerate(rows, r0+1):
        for c, v in enumerate(row, 1):
            x = ws.cell(i, c, v); x.font = base; x.border = Border(bottom=thin, left=med_ if c in starts else None)
            x.alignment = Alignment(vertical="top", wrap_text=c in wrap)
            if c in dates and v is not None and not isinstance(v, str): x.number_format = "DD.MM.YYYY HH:MM:SS"; x.alignment = Alignment(vertical="top", horizontal="left")
            if c in durs and v is not None and not isinstance(v, str): x.number_format = "[m]:ss"; x.alignment = Alignment(vertical="top", horizontal="center")
    for c, w in enumerate(widths, 1): ws.column_dimensions[L(c)].width = w
    ws.freeze_panes = freeze; ws.auto_filter.ref = f"A{r0}:{L(len(heads))}{r0+len(rows)}"
    ws.sheet_view.zoomScale = 100; ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"; ws.page_setup.paperSize = 8; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
    ws.print_title_rows = f"1:{r0}"
    return ws
dur = lambda s: None if s is None else s/86400
heads = ["Order\n(Auftrag)", "Tray\n(Kassette)", "From\n(Von)", "To\n(Nach)", "Planned start\n(Start ab)", "Sent\n(Gesendet)", "Accepted\n(Angenommen)", "Reported done\n(Fertig gemeldet)", "Message\n(Meldung)",
         "Machine", "Tray as written there", "Job finished", "Finished at\n(Fertig)", "Tray pushed out\n(ausgeschoben)", "Place free\n(Platz frei)",
         "Machine", "Tray as written there", "Tray pulled in\n(eingezogen)", "Job started", "Started at\n(Start)",
         "Message written while the trip waited, or up to 5 min after it", "Entry about this trip\n(empty = no entry)", "Lift's own log",
         "Planned start to place free\n(min:s)", "Planned start to reported done\n(min:s)", "Result", "Note", "Match of the tray number", "Where it stands\n(file:line)"]
groups = [("Order list of the FLS\nIT/Transportauftraege_KW47.csv and _KW48.csv", 9, "a"),
          ("Log of the machine where the trip STARTS\nPlaced beside the order as a proposal, waits for your yes", 6, "n"),
          ("Log of the machine where the trip ENDS\nPlaced beside the order as a proposal, waits for your yes", 5, "a"),
          ("Shift leaders\n(Teams export)", 1, "n"), ("Maintenance list, service report, FLS changes", 1, "a"), ("FILE MISSING", 1, "c"),
          ("Worked out from the times", 2, "n"), ("What I make of it. Nothing in the files was changed", 4, "a")]
rows = []
for o in O:
    s, d = o["src"] or {}, o["dst"] or {}
    frm = o["von"] != "PUFFER"; to = o["nach"] != "PUFFER"
    refs = [o["ref"]]
    for v, ks in ((s, ("finish","pushed","free")), (d, ("pulled","start"))):
        by = collections.OrderedDict()
        for k in ks:
            if k in v: by.setdefault(v[k]["ref"].split(":")[0], []).append(v[k]["line"])
        refs += [f"{f}:{min(l)}" + (f"-{max(l)}" if len(l) > 1 else "") for f, l in by.items()]
    rows.append([o["id"], o["tray"], o["von"], o["nach"], o["start"], o["sent"], o["acc"], o["done"], o["msg"] or None,
                 o["von"] if frm else "shelf: no log", s.get("tray"), g(o,"src","finish","fa"), g(o,"src","finish"), o["pushed"], o["free"] if o["free"] else ("not yet" if frm else None),
                 o["nach"] if to else "shelf: no log", d.get("tray"), o["pulled"] if o["pulled"] else ("not yet" if to else None), g(o,"dst","start","fa"), g(o,"dst","start"),
                 " | ".join(o["shift"]) or None, " | ".join(o["other"]) or None, "no file", dur(o["d_free"]), dur(o["d_done"]), o["result"], ". ".join(o["notes"]) or None, o["match"], ", ".join(refs)])
ws = sheet("Transports", heads, rows, [10,9,11,11,18.5,18.5,18.5,18.5,12, 12.5,9,11.5,18.5,18.5,18.5, 12.5,9,18.5,11.5,18.5, 50,50,10, 14,14,28,60,31,34], "E3", groups, dates={5,6,7,8,13,14,15,18,20}, durs={24,25}, first=True)
RC = {"fits": None, "late: since the computer swap": "w", "late: fault on 18 Nov": "c", "open: files end": "n"}
for i, o in enumerate(O, 3):
    c = RC[o["result"]]
    if c: ws.cell(i, 26).fill = fill(SOFT[c]); ws.cell(i, 26).font = bold; ws.cell(i, 25).fill = fill(SOFT[c])
ids = lambda a: ", ".join(a)
OP = [
 ["0", "Decision: approve or reject", "Read K109 (order list) and 109 (machine logs) as the same tray.",
  f"The order list writes a K before the number, the machines do not. Paired by place and sequence, without looking at the tray number, the digits agree in all {F['pairs']:,} pairs. Only right as long as no second kind of tray uses the same digits with another letter.",
  f"{F['prop']:,} transports, {F['trays']} trays, {F['events']:,} machine messages", "You", "Approve: the machine times count as matched, both ways of writing stay. Reject: they stay beside the transports as a proposal. Point 1 stays the same in both cases."],
 ["1", "Look at this first", "The clock of the lift's new computer. Since the computer was replaced on 23 Nov the lift starts every trip about 4 min 10 s later than before.",
  f"Order list: before the swap {F['b_med']} from planned start to reported done (longest {F['b_max']}), after it {F['a_med']} (shortest {F['a_min']}). Orders are accepted within {F['acc']} s as before. Service report, work 3: time set by the hall clock. Computer list (2 Nov): the lift takes its time from srv-fls.",
  f"{F['late']} finished trips, TA-49356 to TA-49642", "Not proven: nothing in the folder comes from the lift itself", "Read the time on the lift's computer and on srv-fls at the same moment. If I am right, the lift is about 4 min 10 s behind."],
 ["2", "Does not fit", "Computer list and service report disagree about where the lift gets its time.", "Computer list of 2 Nov: 'Zeit von: srv-fls'. Service report of 23 Nov: 'nach Hallenuhr eingestellt' and 'nur die Verbindung zum FLS ist freigegeben'.", "all since TA-49356", "The computer list is older than the swap", "Ask Ohlwein whether the new computer takes its time from srv-fls."],
 ["3", "Does not fit", "The shift leader suspects the FLS update of 23 Nov, 22:15. The delay is older.", f"{F['late_before_update']} late trips were finished before 22:15. First late trip: planned 17:06:30. Delay before the update {F['upd_b']}, after it {F['upd_a']}.", "TA-49356 to TA-49469", "", "Leave the update where it is."],
 ["4", "Does not fit", "The service report says 'Anlage läuft', but the first automatic trips were late already.", f"Six trips between 17:11 and 17:17: {F['first6']} from planned start to reported done. The test run was by hand. Trips by hand have no order and no planned start.", ids(HELD), "", "Tell Ohlwein."],
 ["5", "Does not fit", "The FLS shows no message for the late trips.", f"'ueberfaellig' stands only at the five trips of 18 Nov ({F['od_min']} to {F['od_max']}). The longest delay without a mark is {F['a_max']}.", "all since TA-49356", "", "For later: ask for a lower limit for 'ueberfaellig'."],
 ["6", "Does not fit, harmless", "The service report starts at 15:42, but two trips were finished after that.", "TA-49351 done 15:45:49, TA-49352 done 15:48:29. Probably the last open orders. The report's times may also come from another clock.", "TA-49351, TA-49352", "", "Nothing."],
 ["7", "Does not fit, harmless", "FLS change 'tray number with three digits' cannot be seen in the order list.", "The tray number is written the same way (K and three digits) in all lines before and after 23 Nov, 22:31.", "", "", "Nothing."],
 ["8", "Cannot be matched", "When the lift itself started a trip, what it waited for, and what its clock said.", "No file from the lift is in the folder. Service report, work 1 and 2: logs were saved and loaded back, so they exist.", "all 1,317", "Lift's own log (LiftControl), 16 to 24 Nov, new computer and backup of the old one. Access: manufacturer only", "Ask Ohlwein for it."],
 ["9", "Cannot be matched", "The five test trips by hand on 23 Nov.", "Only in the service report (work 6). No order and no machine message.", "", "Lift's own log", "Comes with point 8."],
 ["10", "Cannot be matched", "The shelf side of every transport, and compartment 2-11.", "The order list only says PUFFER. The maintenance list names compartment 2-11 for 18 Nov. Probably tray K113 (TA-47954), the first of the five, but that is a guess.", "all 1,317", "Lift's own log, or a list of the compartments", "Comes with point 8."],
 ["11", "Cannot be matched", "Two trips that were still open when the files end.", "TA-49636: tray pushed out 13:25:06, not fetched yet. TA-49637: planned 13:28:00, no machine message yet.", "TA-49636, TA-49637", "Newer export of the order list and of LASER1", "Leave them open, or send new exports and I run the list again."],
 ["12", "Cannot be matched", f"{F['stand']} trays stood at a machine for about half an hour or longer before they were pulled in.", f"{F['stand_br']} of them ({F['stand_rng']} min) about 11:00, 11:30, 12:00 or 18:00, so probably breaks. One over night (18 to 19 Nov). Not the lift: it had delivered them.", ids([o["id"] for o in STAND]), "Break and shift times", "Only if you want to be sure."],
 ["13", "Question", "Order numbers jump by 1 to 3.", f"{F['gaps']:,} numbers between TA-47011 and TA-49642 are not in the list. Every tray's next trip starts where the last one ended, so I see no missing trip of this lift.", "", "FLS: who uses the other numbers?", "Only if you want to be sure."],
 ["14", "Question", "The lift has four names in the files.", "'Lift Pufferlager' (maintenance), 'Pufferlager Blech, PLB-21-0447' (manufacturer), 'LIFT' (computer list), 'Lift' (shift leaders). I read them as one and the same lift.", "", "", "Tell me if there is a second lift."],
]
ws = sheet("Open points", ["No.", "Kind", "What", "What the files say", "Transports", "Missing file, or who knows", "Next step"], OP, [6,22,46,70,30,40,46], "C2", wrap={2,3,4,5,6,7})
for i, x in enumerate(OP, 2):
    c = "c" if x[1].startswith("Look") else "g" if x[1].startswith("Decision") else "w" if x[1] == "Does not fit" else "a" if x[1].startswith("Cannot") else "n"
    ws.cell(i, 2).fill = fill(SOFT[c]); ws.cell(i, 2).font = bold
def short(a): return "-" if not a else ids(a) if len(a) <= 8 else f"{a[0]} to {a[-1]} ({len(a)} orders)"
sheet("Other entries", ["File", "Where", "Date", "Time", "Who", "Text as written", "In English (my short version)", "Placed beside", "Why there"],
      [[x[0], x[1], x[2], x[3] or "no time", x[4] or "-", x[5], x[6], short(x[7]), x[8]] for x in X], [30,10,12,12,20,62,56,38,50], "C2", wrap={6,7,8,9})
for row in wb["Other entries"].iter_rows(min_row=2, min_col=3, max_col=3): row[0].number_format = "DD.MM.YYYY"; row[0].alignment = Alignment(horizontal="left", vertical="top")
sheet("Machine messages", ["File", "Line", "Time\n(Zeit)", "Place\n(Platz)", "Tray\n(Kassette)", "Message\n(Meldung)", "Placed beside order\n(proposal)", "Tray as written in the order list", "Which end"],
      [[e["file"], e["line"], e["time"], e["place"], e["tray"], e["text"], e["order"], byid[e["order"]]["tray"], e["end"]] for e in sorted(E, key=lambda e: (e["time"], e["file"], e["line"]))], [22,8,18.5,12,10,26,18,18,18], "A2", dates={3})
rng = lambda v: (min(v), max(v))
def srow(name, what, n, a, b, clock, note): return [name, what, n, a, b, clock, note]
S = [srow("MISSING: lift's own log (LiftControl)", "The lift's own times, faults, compartments", None, None, None, "unknown", "Not in the folder. Only the manufacturer has access. Without it the lift's clock cannot be checked from here")]
for w in ("KW47","KW48"):
    v = [o for o in O if o["file"].endswith(w+".csv")]; a = [o["sent"] for o in v]+[o["done"] for o in v if o["done"]]
    S.append(srow(f"IT/Transportauftraege_{w}.csv", "Order list of the FLS", len(v), *rng(a), "FLS server", "Window: first and last of Gesendet and Fertig gemeldet"))
for pl, (folder, nm) in PL.items():
    for w in ("KW47","KW48"):
        v = [e["time"] for e in E if e["file"] == f"{pl}_{w}.csv"]; S.append(srow(f"{folder}/{pl}_{w}.csv", f"Log of the {nm}", len(v), *rng(v), "machine computer, time server", ""))
S += [srow("Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt", "Messages of the shift leaders", teams, D(2026,11,16,13,46), D(2026,11,24,9,31), "Teams, minutes only", "Ends at 09:31 today. Later messages are not in it"),
      srow("Maintenance/Wartungsliste_2026_Lift.xlsx", "Maintenance list of the lift", mrows, D(2026,7,14), D(2026,11,24), "date only", "No times of day. Two entries are older than 16 November"),
      srow("Maintenance/Servicebericht_20261123.pdf", "Service report of the manufacturer", 1, D(2026,11,23,15,42), D(2026,11,23,17,20), "not stated, perhaps the hall clock", ""),
      srow("IT/Aenderungen_FLS_2026.xlsx", "Changes to the FLS", crows, D(2026,10,6,21,50), D(2026,11,23,22,15), "minutes only", "Two entries are older than 16 November"),
      srow("IT/Rechnerliste_Blech.xlsx", "Computers in the sheet metal hall", prows, D(2026,11,2), D(2026,11,2), "-", "As of 2 November: older than the swap, describes the OLD lift computer")]
ws = sheet("Sources", ["File", "What it is", "Entries", "First entry", "Last entry", "Clock", "Remark"], S, [50,38,10,19,19,32,80], "A2", dates={4,5}, wrap={7})
ws.cell(2, 1).fill = fill(SOFT["c"]); ws.cell(2, 1).font = bold
for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
    row[2].alignment = Alignment(horizontal="left", vertical="top")
    k = row[0].value
    f_ = "DD.MM.YYYY" if ("Wartungsliste" in k or "Rechnerliste" in k) else "DD.MM.YYYY HH:MM" if any(z in k for z in ("Teams", "Servicebericht", "Aenderungen")) else None
    if f_: row[3].number_format = row[4].number_format = f_
n0 = ws.max_row + 2
for k, tx in enumerate(["No file states its time zone. I read all times as local plant time.",
                        f"Clock check: after a push-out at the bending press or the welding place the FLS sends the order exactly 2 seconds later, in {F['clk_2s']} of {F['clk_all']} cases. The other {F['clk_rest']} were held back during the swap. At the laser the order is sent in advance, so I checked it another way: from 'reported done' (FLS) to 'pulled in' (machine) it takes {F['hand']} seconds at all three places, before and after the swap. So the FLS and the three machine computers run together.",
                        "The dates of the files themselves are all the same and later than today, so they do not say when an export was made. I used the last entry inside each file."]):
    ws.cell(n0+k, 1, tx).font = base
sheet("Figures", ["Figure", "Value", "Counted from", "Filter"], [[f["name"], f["value"], f["source"], f["filter"]] for f in FIG], [78,20,24,110], "A2", wrap={4})
for row in wb["Figures"].iter_rows(min_row=2, min_col=2, max_col=2): row[0].alignment = Alignment(horizontal="left", vertical="top")
import math
for name in ("Open points", "Other entries", "Sources", "Figures"):
    w_ = wb[name]
    for row in w_.iter_rows(min_row=2):
        if not any(c.border.bottom.style for c in row): continue
        n_ = 1
        for c in row:
            if isinstance(c.value, str) and c.alignment.wrap_text:
                n_ = max(n_, math.ceil(len(c.value) / (w_.column_dimensions[L(c.column)].width * 1.02)))
        w_.row_dimensions[row[0].row].height = 14.5*n_ + 3
for row in wb["Machine messages"].iter_rows(min_row=2, min_col=2, max_col=2): row[0].alignment = Alignment(horizontal="left", vertical="top")
wb.properties.title = "Lift in the sheet metal hall: transports 16 to 24 November 2026"; wb.properties.creator = "Claude for Manufacturing (data-consolidate)"
wb.save(OUT)

# ------------------------------------------------------------------ hand over to the report program and print
json.dump(dict(F=F, FIG=FIG, PT=PT, W={k: [list(x) for x in v] for k, v in W.items()}, OP=OP,
               S=[[x.isoformat(sep=" ") if isinstance(x, D) else x for x in r] for r in S],
               trips=[dict(id=o["id"], start=o["start"].isoformat(), d=o["d_done"], res=o["result"]) for o in fin],
               cls=dict(results=dict(r))), open(SCR/"10_figures.json", "w"), indent=1, ensure_ascii=False)
print("written:", OUT, OUT.stat().st_size, "bytes"); print("tabs:", {w.title: (w.max_row, w.max_column) for w in wb.worksheets})
print("\nFIGURES BLOCK")
for f in FIG: print(f"  {f['name']:<90} {str(f['value']):>22}   [{f['source']}] {f['filter']}")
