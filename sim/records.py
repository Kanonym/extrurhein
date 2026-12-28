"""Turns one simulated run into the files a plant like this would hand over: German exports, clocks that
disagree, no common part number, two bookings that contradict the machine."""
import csv, os, random
from datetime import datetime, timedelta, date
from .clock import *
from .plant import *
from . import unwritten

CODE = {"GI":"WE","LA":"LASER","PB":"KANT","RW":"ROBSW","M1":"BAZ1","M2":"DZ2","M3":"BAZ3","MR":"MESSR","OT":"LACK","SM":"SUMA","VM":"VORM","EM":"ENDM","TR":"PROBE","VS":"VERS"}
WORK = [s for s in CODE if s != "SM"]
LO = from_date(SHOW_FROM); LAST = date(2026, 11, 20)
NEW_OP = date(2026, 11, 9)
DROP = (from_date(date(2026,11,5), 9, 12), from_date(date(2026,11,5), 11, 34))           # log PC down
MUE = "\u00b5"

def de(x, n=1): return f"{x:.{n}f}".replace(".", ",")
def is_late(m): return m % DAY >= 480
def machine_clock(m):
    """CNC 3 runs on its own PC clock: 7 min fast, and never set back when summer time ended on 25 Oct 2026"""
    l = to_local(m).replace(tzinfo=None) + timedelta(minutes=7)
    return l + timedelta(hours=1) if to_local(m).date() >= date(2026, 10, 25) else l
def operator(m):
    d = to_local(m).date(); late = is_late(m); wk = d.isocalendar()[1]
    if d < NEW_OP: return ("P-204" if late else "P-117") if wk % 2 else ("P-117" if late else "P-204")
    return ("P-231" if late else "P-117") if wk == 46 else ("P-117" if late else "P-231")
def staff(s, m):
    if s == "M3": return operator(m)
    i = WORK.index(s); return f"P-{120 + 2 * i + (is_late(m) + to_local(m).isocalendar()[1]) % 2 + (6 if i > 5 else 0)}"
def terminal(s): return f"T{WORK.index(s) + 3:02d}"

def wcsv(path, head, rows, enc="cp1252"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding=enc, newline="", errors="replace") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(head); w.writerows(rows)

def m3_ops(p, lo=LO):
    """every run on CNC 3 whose program ended inside the period"""
    o = [dict(wo=w, k=k, start=a, cut=c, off=e) for w in p.wos for k, (a, c, e) in enumerate(w.ops) if lo <= c < END]
    return sorted(o, key=lambda x: x["start"])

def signals(p):
    """minute -> values exactly as the machine log shows them; both data versions are built from this"""
    r = random.Random(77); amb = {}; out = {}
    runs = sorted([(a, c, w, k) for w in p.wos for k, (a, c, e) in enumerate(w.ops)], key=lambda x: x[0]); i = 0
    for m, prog, load, dT, q, rpm in p.spindle.rows:
        if m < LO or m >= END or DROP[0] <= m < DROP[1]: continue
        d = to_local(m).date(); amb.setdefault(d, 20.6 + r.gauss(0, .35))
        while i < len(runs) - 1 and runs[i + 1][0] <= m: i += 1
        a, c, w, k = runs[i]; run = bool(prog) and prog != "WARTUNG"
        name = (w.drawing.replace("-", "") + ("_NA" if k else "_OP20")) if run else ""
        out[m] = dict(prg=name, st=9 if prog == "WARTUNG" else 2 if run else 1, rpm=rpm, load=round(load * 100, 1) if run else 0.0,
                      head=round(amb[d] + dT + .5 * ((m % DAY) / DAY) + r.gauss(0, .06), 1), sup=round(20.0 + r.gauss(0, .12), 1), flow=round(q, 1))
    return out

def alarms(p, sig):
    r = random.Random(41); out = []; nxt = 0
    for m, v in sig.items():
        if v["st"] == 2 and v["flow"] < 16 and m >= nxt:
            out.append((m, "7041", "HINWEIS", "Durchfluss Spindelkuehlung niedrig")); nxt = m + r.randint(35, 260)
    t = from_date(date(2026,10,6), 9)
    while t < END:
        out.append((t, "6002", "WARNUNG", "Werkzeugstandzeit T14 abgelaufen")); t += int(r.uniform(3.5, 6.5) * DAY)
    for m0 in range(LO, END, DAY):
        for _ in range(r.choice([0, 0, 1, 1, 2])):
            m = m0 + r.randint(5, 900)
            if m < END: out.append((m, *r.choice([("3204","HINWEIS","Spaenefoerderer Fuellstand"),("5110","HINWEIS","Tuer Beladeplatz offen"),("3310","HINWEIS","Schmierstoff Fuehrungen nachfuellen"),("5204","HINWEIS","Palette nicht verriegelt, Vorgang wiederholt"),("3207","HINWEIS","Kuehlschmierstoff Fuellstand Haupttank")])))
    out += [(SERVICE[0], "9000", "INFO", "Servicemodus EIN"), (SERVICE[1], "9001", "INFO", "Servicemodus AUS")]
    return sorted(out)

def conflicts(p):
    """two first runs that one system books on the wrong machine"""
    c = [o["wo"] for o in m3_ops(p) if o["k"] == 0 and o["start"] > from_date(date(2026,11,10))]
    bad = {x["wo"].no for x in p.meas if not x["ok"]}
    return next(w.no for w in c if w.no in bad and w.order.startswith("E-")), next(w.no for w in c if w.no not in bad)

def raw(p, out):
    r = random.Random(99); sig = signals(p); al = alarms(p, sig); inmes, insap = conflicts(p)
    fs, qs, ms = f"{out}/Fileserver_fs01", f"{out}/SharePoint_Qualitaet", f"{out}/SharePoint_Instandhaltung"
    sap, mes = f"{out}/SAP_Exporte", f"{out}/FLS_MES_Export"
    # ---- MES bookings
    rows = []
    for w in p.wos:
        first = True
        for s, a, b, e in w.log:
            if s in ("SM", "HO") or b is None: continue
            c = CODE[s]
            if s == "M3":
                if first and w.no == inmes: c = "BAZ1"
                first = False
            if LO <= b < END: rows.append((min(END - 1, b + r.randint(0, 6)), w, c, "AN", s, b))
            if e and LO <= e < END and r.random() > .03:
                t = e
                if is_late(e) and r.random() < (.7 if s == "M3" else .35): t = e // DAY * DAY + 938 + r.randint(0, 18)      # booked in one go before going home
                rows.append((min(END - 1, max(t, e)), w, c, "AB", s, e))
    rows.sort(key=lambda x: (x[0], x[1].no))
    wcsv(f"{mes}/FLS_Buchungen_20261005_20261120.csv", ["Buchung","FA-Nr","Bezeichnung","Platz","Art","Personal","Terminal"],
         [(to_local(t).strftime("%d.%m.%Y %H:%M"), f"FA-{w.no}", w.de, c, art, staff(s, tt), terminal(s)) for t, w, c, art, s, tt in rows])
    # ---- SAP
    au = lambda w: f"{w.no:012d}"; D = lambda d: d.strftime("%d.%m.%Y")
    done = lambda w: w.log[-1][0] == "SM" or (w.log[-1][0] == "VS" and w.log[-1][3] and w.log[-1][3] < END)
    wl = [w for w in p.wos if w.log and w.log[0][1] < END and (w.log[-1][3] is None or w.log[-1][3] >= LO)]
    wcsv(f"{sap}/COOIS_FAUF_EXPORT.csv", ["Auftrag","Materialkurztext","Zeichnung","Kundenauftrag","Menge","ME","Eckstarttermin","Eckendtermin","Systemstatus"],
         [(au(w), w.de, w.drawing, w.order, "1,000", "ST", D(to_local(w.release)), D(to_local(w.due)), "RÜCK GLFT" if done(w) else "FREI TRÜC" if any(l[3] and l[3] < END for l in w.log) else "FREI") for w in wl])
    conf = []; bad = {(x["wo"].no, x["try_"]) for x in p.meas if not x["ok"]}
    for w in wl:
        op, seen = 0, {}
        for s, a, b, e in w.log:
            if s in ("SM","HO"): continue
            k = seen.get(s, 0); seen[s] = k + 1
            if k == 0: op += 10; base = op; seen["#" + s] = op
            v = seen["#" + s] + k
            if not e or not LO <= e < END: continue
            d = to_local(e).date() if e % DAY < 660 else workday(e // DAY + 1)                 # after 17:00 it is posted the next working day
            if d > LAST: continue
            rej = s == "MR" and (w.no, k) in bad
            conf.append((d, au(w), f"{v:04d}", "BAZ1" if s == "M3" and k == 0 and w.no == insap else CODE[s], "0,000" if rej or (k and s == "M3") else "1,000", "1,000" if rej or (k and s == "M3") else "0,000", "ST"))
    conf.sort()
    wcsv(f"{sap}/CO_Rueckmeldungen.csv", ["Buchungsdatum","Auftrag","Vorgang","Arbeitsplatz","Gutmenge","Nacharbeit","ME"], [(D(d), *x) for d, *x in conf])
    T = "Schmiederohling 1.2311 vergütet"; K = "KST 4410"
    mb = [(date(2026,8,17),"101","SMR-1180",T,"S-2588",160,""),(LOT_RECEIPT,"101","SMR-1180",T,"S-2611",120,""),(date(2026,10,28),"101","FLT-4711-10",f"Filterelement 10 {MUE}m","",2,""),(date(2026,10,29),"201","FLT-4711-10",f"Filterelement 10 {MUE}m","",-1,K),
          (date(2026,10,8),"201","FLT-2200-05","Filtermatte Schaltschrank G4","",-4,K),(date(2026,10,12),"101","SBL-0600","Schweißdraht 1,2 G4Si1, 15 kg","",12,""),(date(2026,10,14),"201","DIC-0912","Dichtsatz Spannzylinder","",-1,K),(date(2026,10,19),"201","FLT-3105-25",f"Filterelement 25 {MUE}m","",-1,K),
          (date(2026,10,22),"201","FLT-2210-01","Zuluftfilter Lackierkabine","",-6,K),(date(2026,10,29),"101","OEL-0068","Hydrauliköl HLP 68, 20 l","",6,""),(date(2026,11,3),"201","OEL-0068","Hydrauliköl HLP 68, 20 l","",-2,K),(date(2026,11,5),"101","WPL-1204","Wendeplatte APKT, 10er Pack","",20,""),
          (date(2026,11,10),"201","FLT-2200-05","Filtermatte Schaltschrank G4","",-2,K),(date(2026,11,17),"201","DUE-0140","Laserdüse 1,4 mm","",-1,K)]
    for w in wl:
        if w.lot and w.log[0][3] and LO <= w.log[0][3] < END: mb.append((to_local(w.log[0][3]).date(), "261", "SMR-1180", T, w.lot, -1, au(w)))
    mb += unwritten.STOCK; mb.sort(key=lambda x: (x[0], x[1])); q = lambda n: f"{abs(n)},000" + ("-" if n < 0 else "")
    wcsv(f"{sap}/MB51_Materialbelege.csv", ["Materialbeleg","Buchungsdatum","Werk","LOrt","BwA","Material","Materialkurztext","Charge","Menge","ME","Auftrag/Kostenstelle"],
         [((5000071200 if m[1] == "101" else 4900318400) + 3 * i, D(m[0]), "1000", "0001", *m[1:5], q(m[5]), "ST", m[6]) for i, m in enumerate(mb)])
    # ---- machine log, one file per week, vendor column names
    wk = {}
    for m, v in sig.items():
        wk.setdefault(to_local(m).isocalendar()[1], []).append((machine_clock(m).strftime("%d.%m.%Y %H:%M:%S"), v["prg"], v["st"], v["rpm"], de(v["load"]), de(v["head"]), de(v["sup"]), de(v["flow"])))
    for k, x in wk.items(): wcsv(f"{fs}/Maschinen/BAZ3/Log/BAZ3_LOG_2026_KW{k}.csv", ["ZEIT","PRG","ST","AI_016","AI_017","AI_018","AI_021","AI_022"], x)
    os.makedirs(f"{fs}/Maschinen/BAZ3/Meldungen", exist_ok=True)
    with open(f"{fs}/Maschinen/BAZ3/Meldungen/MELDUNGEN_BAZ3_EXPORT.txt", "w", encoding="cp1252", newline="") as f:
        f.write("BAZ3 MELDEARCHIV   EXPORT 20.11.2026\r\n" + "-" * 78 + "\r\n")
        for m, n, k, x in al: f.write(f"{machine_clock(m):%Y%m%d %H%M}{r.randint(0, 59):02d}  {n}  {k:<8} {x}\r\n")
    from . import docs
    docs.measuring(p, f"{fs}/Messraum/Protokolle", r)
    docs.manual(f"{fs}/Maschinen/BAZ3/Handbuch/BAZ3_Betriebsanleitung_Kap5-7_Auszug.pdf")
    unwritten.check(p); os.makedirs(f"{fs}/Maschinen/BAZ1/Meldungen", exist_ok=True); unwritten.archive(f"{fs}/Maschinen/BAZ1/Meldungen/MELDUNGEN_BAZ1_EXPORT.txt"); docs.manual1(f"{fs}/Maschinen/BAZ1/Handbuch/BAZ1_Betriebsanleitung_Kap9_Auszug.pdf")
    docs.slips(p, f"{fs}/Auftraege")
    docs.maintenance(f"{ms}/Wartungsliste_2026.xlsx")
    docs.ncr_list(p, f"{qs}/QM-Meldungen/QM-Meldungen_2026.xlsx")
    docs.old_8d(f"{qs}/8D/8D-2024-017_Werkzeugkopf_Bohrungslage.docx")
    docs.slides(p, f"{qs}/Runden/Qualitaetsrunde_KW47.pdf")
    docs.teams(p, al, f"{out}/Teams_Schichtuebergabe/Teams-Export_Schichtuebergabe_Mechanik.txt")
    docs.mails(p, f"{out}/E-Mails")

# ---------------------------------------------------------------------- aligned version, built from the same log values
def clean(p, out):
    os.makedirs(out, exist_ok=True); sig = signals(p)
    def w(name, head, rows):
        with open(f"{out}/{name}", "w", newline="", encoding="utf-8") as f: c = csv.writer(f); c.writerow(head); c.writerows(rows)
    iso = lambda m: to_utc(m).strftime("%Y-%m-%dT%H:%MZ")
    meas = {(x["wo"].no, x["try_"]): x for x in p.meas}; rows = []
    for o in m3_ops(p):
        w_ = o["wo"]; x = meas.get((w_.no, o["k"])); t = [sig[m] for m in range(o["cut"] - 35, o["cut"]) if m in sig and sig[m]["st"] == 2]
        rows.append((w_.no, w_.drawing, w_.label, w_.order, "rework" if o["k"] else "first run", iso(o["start"]), iso(o["cut"]), "late" if is_late(o["cut"] - 1) else "early", w_.lot,
                     f"{sum(v['head'] for v in t)/len(t):.1f}", f"{sum(v['flow'] for v in t)/len(t):.1f}", *((iso(x["t"]), x["x"], x["y"], "in tolerance" if x["ok"] else "out of tolerance") if x and x["t"] < END else ("","","","not measured yet"))))
    w("cnc3_runs.csv", ["work_order","drawing","part","customer_order","run","program_start_utc","program_end_utc","shift_at_program_end","forging_lot","spindle_head_c_last_35min","coolant_flow_l_min_last_35min","measured_utc","bore_x_um","bore_y_um","result_tol_25um"], rows)
    w("cnc1_flanges.csv", ["work_order","drawing","forging_lot","measured_utc","bore_x_um","bore_y_um","result_tol_25um"], [(x["wo"].no, x["wo"].drawing, x["wo"].lot, iso(x["t"]), x["x"], x["y"], "in tolerance" if x["ok"] else "out of tolerance") for x in p.meas if x["wo"].kind == "gear" and LO <= x["t"] < END])
    w("cnc3_signals_5min.csv", ["utc","program","spindle_rpm","spindle_load_pct","spindle_head_c","coolant_supply_c","coolant_flow_l_min"], [(iso(m), v["prg"], v["rpm"], v["load"], v["head"], v["sup"], v["flow"]) for m, v in sig.items() if m % 5 == 0])
    w("cnc3_messages.csv", ["utc","number","class","text"], [(iso(m), a, b, c) for m, a, b, c in alarms(p, sig)])
    h = lambda t: iso(t)
    w("events.csv", ["when","precision","source","event"], sorted([("2026-10-08","date","maintenance","Cabinet filter mats changed, hall 2"),("2026-10-14","date","maintenance","CNC 2 clamping cylinder resealed"),("2026-10-19","date","maintenance","CNC 1 cooling unit, annual service"),("2026-10-25","date","IT","End of summer time; CNC 3 PC clock not changed (corrected here)"),
        ("2026-10-27","date","SAP","Forging lot S-2611 received"),("2026-10-28","date","SAP","Filter element FLT-4711-10 received, 2 pieces"),(h(SERVICE[0]),"minute","maintenance, machine","CNC 3 cooling unit, annual service, filter element changed"),(h(SERVICE[1]),"minute","machine","CNC 3 back in service"),
        ("2026-11-03","date","maintenance","Press brake 1 hydraulic oil topped up"),("2026-11-05","date","maintenance","CNC 3 log PC restarted, no signals for 2 h 22 min"),("2026-11-09","date","MES","Operator P-231 on CNC 3 alone, late shift"),(h(HOLD_NEW_LOT[0]),"minute","quality","Lot S-2611 on hold; blanks already issued are finished, new jobs use S-2588"),
        ("2026-11-12","date","maintenance","Robot welding cell, wire feeder"),("2026-11-13","date","measuring room","CMM checked with reference part, below 2 um"),("2026-11-16","date","MES","Shifts rotate: P-231 early, P-117 late"),(h(HOLD_NEW_LOT[1]),"minute","quality","Hold on S-2611 lifted, hardness within specification")]))
    open(f"{out}/manual_excerpt.md", "w").write("""# CNC 3 manual, chapters 5 to 7, translated excerpt

| Item | Value |
|---|---|
| Way lubrication, consumption | 0.8 l per 100 h |
| Chip conveyor, message 3204 | empty container |
| Spindle cooling, flow for full compensation accuracy | 20 to 24 l/min |
| Spindle cooling, lowest flow for compensation | 16 l/min, below that message 7041 (note, clears itself) |
| Spindle cooling, shutdown | 8 l/min, message 7042 |
| Coolant supply | 20 C, +/- 0.5 |
| Filter element spindle cooling | 25 um, change yearly |

The control compensates the thermal shift of the overhanging head in Y from spindle speed and running time, not from the measured head temperature. Z is reset by the workpiece probe.
""")
    open(f"{out}/README.md", "w").write("""# Prepared version

Same plant and period as the original records, joined by hand: one row per program run on CNC 3, all times in UTC.
Tolerance of the seat bore position: +/- 25 um in X and Y. Parts rest at least four hours before they are measured.
Rework: the seat is bored larger, a sleeve is set, and the seat is finished again on CNC 3.
""")
