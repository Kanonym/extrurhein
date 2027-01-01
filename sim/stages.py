"""The test in three stages: the same two questions, three folders that grow. out/stages/<stage>/<department>/...

Stage 1  IT alone            what IT can take out of its own systems without asking anybody: machine data, messages, bookings
Stage 2  + Factory management  plan, output, yield, stops: the lists the factory manager has on his desk
Stage 3  + everybody else      every other department gives what it has about the three machines, their parts and the orders that wait for them

The rule is who owns a file, not whether it helps. Each stage holds all files of the stage before. Left out on purpose: personnel (HR), personal mailboxes,
and the column with personnel numbers in the bookings. Most files are copies from out/company. New here are the lists of the factory manager, the rates of Finance
and the list of channels of IT. They are counted from the same simulated run, so everything fits together.

    write(p, out, company, key)  ->  the numbers, and a list of all files with a line on each
"""
import csv, glob, json, os, re, shutil
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from openpyxl import load_workbook
from .clock import DAY, SHOW_FROM, from_date, to_local
from .plant import END, PARTS, SERVICE
from .records import CODE, m3_ops, signals
from .company import at, book, text
from . import unwritten

STAGES = ["Stage 1 - IT only", "Stage 2 - IT and factory management", "Stage 3 - All departments"]
MACH = {"M1": "BAZ1", "M2": "DZ2", "M3": "BAZ3"}; CNC = {"BAZ1": "CNC 1", "DZ2": "CNC 2", "BAZ3": "CNC 3"}
LO = from_date(SHOW_FROM); WEEK = lambda m: to_local(m).isocalendar()[1]; DATE = lambda m: to_local(m).strftime("%d.%m.%Y")
PLAN = {"BAZ1": 7, "DZ2": 5, "BAZ3": 14}                       # new parts a week, from the rough plan
RATE = {"BAZ1": 142, "DZ2": 128, "BAZ3": 165}                  # EUR an hour
COST = {"die": 1780, "mandrel": 1310, "gear": 640, "frame": 2150, "haul": 1420, "barrel": 2950, "screw": 3480}     # EUR a part, standard cost
SLEEVE = 38                                                    # EUR for the sleeve of a repair
WRONG_AT = {"Gewinde zu flach": "BAZ1", "Oberfläche Rz zu hoch": "DZ2"}                                            # which machine a defect of the list belongs to


# ------------------------------------------------------------------ what really happened
def jobs(p):
    """every job on the three machines that touches the seven weeks: machine, work order, 0 = new part, 1.. = repair, start, end"""
    out = []
    for w in p.wos:
        n = Counter()
        for s, a, b, e in w.log:
            if s not in MACH or b is None: continue
            k = n[s]; n[s] += 1
            if (e or END) > LO and b < END: out.append((MACH[s], w, k, b, e))
    return sorted(out, key=lambda x: x[3])


def minutes(J, lo, hi):
    """minutes a machine worked between two moments"""
    c = Counter()
    for m, w, k, b, e in J: c[m] += max(0, min(e or END, hi) - max(b, lo))
    return c


def truth(p, company):
    """the numbers of the seven weeks, counted from the simulated run and from the list of defects"""
    J = jobs(p); days = list(range(LO // DAY, END // DAY + 1)); weeks = list(range(41, 48)); T = defaultdict(dict)
    done = [(m, w, k, b, e) for m, w, k, b, e in J if e and LO <= e < END]
    first = [x for x in p.meas if not x["try_"] and LO <= x["t"] < END and x["wo"].kind in ("die", "mandrel")]
    ws = load_workbook(f"{company}/SharePoint/Qualitaet/QM-Meldungen/QM-Meldungen_2026.xlsx").active
    other = [(datetime.strptime(r[1], "%d.%m.%Y").date(), r[2], WRONG_AT[r[4]]) for r in ws.iter_rows(min_row=2, values_only=True) if r[4] in WRONG_AT and datetime.strptime(r[1], "%d.%m.%Y").date() >= SHOW_FROM]
    for d, fa, m in other: assert any(f"FA-{w.no}" == fa and mm == m and to_local(e).date() == d for mm, w, k, b, e in done), (d, fa, m)        # the part was on that machine that day
    for wk in weeks:
        lo = min(d for d in days if WEEK(d * DAY) == wk) * DAY; run = minutes(J, lo, min(END, lo + 5 * DAY))
        for m in PLAN:
            new = sum(1 for x in done if x[0] == m and not x[2] and WEEK(x[4]) == wk); again = sum(1 for x in done if x[0] == m and x[2] and WEEK(x[4]) == wk)
            if m == "BAZ3": seen = [x for x in first if WEEK(x["t"]) == wk]; n, bad = len(seen), sum(not x["ok"] for x in seen)
            else: n, bad = new, sum(1 for d, fa, mm in other if mm == m and d.isocalendar()[1] == wk)
            T[wk][m] = dict(new=new, again=again, hours=round(run[m] / 60, 1), seen=n, bad=bad)
    daily = []
    for d in days:
        run = minutes(J, d * DAY, min(END, (d + 1) * DAY))
        for m in PLAN:
            x = [y for y in done if y[0] == m and y[4] // DAY == d]
            daily.append((d, m, sum(1 for y in x if not y[2]), [y[1].drawing for y in x if y[2]], round(run[m] / 60, 1)))
    held = []
    for w in {x["wo"].no: x["wo"] for x in first if not x["ok"]}.values():
        ms = [x for x in p.meas if x["wo"] is w and x["t"] < END]; runs_ = [o for o in m3_ops(p) if o["wo"] is w and o["k"]]
        state = "gesperrt, zweimal nachgearbeitet" if w.held else f"i.O. nach Nacharbeit am {DATE(ms[-1]['t'])}" if ms[-1]["ok"] else "nachgearbeitet, Messung heute Nachmittag" if len(runs_) >= len(ms) else "wartet auf Nacharbeit"
        held.append((ms[0]["t"], w, len(runs_), state))
    return dict(J=J, done=done, weeks=T, daily=daily, held=sorted(held, key=lambda x: x[0]), first=first)


# ------------------------------------------------------------------ the lists that are new here
def desk(t, out):
    """what lies on the desk of the factory manager"""
    when = at(date(2026, 11, 20), 13, 40); nice = lambda x: f"{x:.1f}".replace(".", ",")
    stop = [("14.10.2026", "DZ2", "09:30", "12:00", 150, "Wartung", "Dichtsatz Spannzylinder"), ("19.10.2026", "BAZ1", "08:35", "10:40", 125, "Wartung", "Jahreswartung Kühlaggregat"), ("29.10.2026", "BAZ3", "10:10", "12:20", 130, "Wartung", "Jahreswartung Kühlaggregat")]
    five = lambda s: (lambda x: x - timedelta(minutes=x.minute % 5, seconds=x.second))(unwritten.T(s) + timedelta(minutes=2, seconds=30))
    for a, b in unwritten.LONG: x, y = five(a), five(b); stop.append((f"{x:%d.%m.%Y}", "BAZ1", f"{x:%H:%M}", f"{y:%H:%M}", int((y - x).total_seconds() // 60), "Störung", "Werkstückspannung nicht bestätigt"))
    down = Counter(); note = defaultdict(list)
    for d, m, a, b, n, why, x in stop: down[d, m] += n; note[d, m].append(f"{why}: {x}")
    rows = []; total = Counter()
    for d, m, new, again, h in t["daily"]:
        D = DATE(d * DAY); kept = sum(n for a, mm, *_, n, why, x in [(s[0], s[1], s[4], s[5], s[6]) for s in stop] if a == D and mm == m and why == "Wartung") / 60
        if h + kept > 16: h = round(h - kept, 1)                                # serviced in the middle of a job: that is no running time
        total[WEEK(d * DAY), m] += h; rem = note[D, m] + ([f"Nacharbeit {', '.join(again)}"] if again else []) + (["Stand 14 Uhr"] if D == "20.11.2026" else [])
        rows.append((D, f"KW {WEEK(d * DAY)}", m, new, len(again) or None, nice(h), nice(down[D, m] / 60) if down[D, m] else None, "; ".join(rem) or None))
    weeks = [(f"KW {k}", m, PLAN[m], x["new"], x["again"] or None, nice(total[k, m]), "80,0" if k < 47 else "72,0", "bis Freitag 14 Uhr" if k == 47 else None) for k, W in t["weeks"].items() for m, x in W.items()]
    book(f"{out}/Tagesbericht_Mechanik_2026.xlsx", [
        ("Tage", [("Datum", "Woche", "Maschine", "Neuteile fertig", "Nacharbeiten fertig", "Laufzeit h", "Stillstand h", "Bemerkung"), *rows], (12, 8, 10, 10, 12, 10, 11, 46)),
        ("Wochen", [("Woche", "Maschine", "Soll Neuteile", "Ist Neuteile", "Nacharbeiten", "Laufzeit h", "Belegungszeit h", "Bemerkung"), *weeks], (9, 10, 10, 10, 12, 10, 14, 22)),
        ("Regeln", [("Punkt", "Wert"), ("Schichten", "Früh 06:00 bis 14:00, Spät 14:00 bis 22:00, Montag bis Freitag"), ("Pausen", "Die Maschinen laufen durch"), ("Belegungszeit", "16 Stunden am Tag"), ("Laufzeit", "Zeit mit einem Auftrag auf der Maschine laut FLS. Rüsten und Störungen sind darin, Wartung nicht"), ("Soll Neuteile je Woche", "BAZ1 7, DZ2 5, BAZ3 14 (Grobplan)"),
            ("Fertig", "Programm beendet und Teil abgespannt. Ob es gut ist, sagt erst die Messung"), ("Stillstand", "ab 15 Minuten, von der Schichtleitung gemeldet"), ("Ziel Erstausbeute", "97 %"), ("Ziel OEE", "65 %"),
            *((f"Richtzeit {PARTS[k][1]} an {m}", f"{x} min mit Rüsten") for k, m, x in STANDARD), ("Richtzeit Nacharbeit Bohrung an BAZ3", f"{REPAIR} min mit Rüsten")], (36, 66))], when)
    y = [(f"KW {k}", m, x["seen"], x["seen"] - x["bad"], x["bad"] or None, f"{100 * (x['seen'] - x['bad']) / x['seen']:.0f} %", "bis Freitag 14 Uhr" if k == 47 else None) for k, W in t["weeks"].items() for m, x in W.items()]
    L = [(DATE(a), f"FA-{w.no}", w.drawing, w.de, w.order, "Bohrungslage", n, s) for a, w, n, s in t["held"]]
    book(f"{out}/Ausbeute_Mechanik_2026.xlsx", [
        ("Wochen", [("Woche", "Maschine", "Erste Prüfung", "auf Anhieb gut", "nicht gut", "Erstausbeute", "Bemerkung"), *y], (9, 10, 13, 14, 10, 13, 22)),
        ("Nacharbeit und Sperre BAZ3", [("Nicht gut am", "FA-Nr", "Zeichnung", "Teil", "Auftrag", "Grund", "Nacharbeiten", "Stand 20.11., 14 Uhr"), *L], (13, 12, 11, 15, 10, 14, 13, 40)),
        ("Regeln", [("Punkt", "Wert"), ("Erstausbeute", "Teile, die bei der ersten Prüfung gut sind, geteilt durch alle zum ersten Mal geprüften Teile"), ("Woche", "BAZ3: Tag der Messung im Messraum, das Teil liegt vorher mindestens vier Stunden. BAZ1 und DZ2: Prüfung am Platz"), ("Ziel", "97 %")], (18, 90))], when)
    book(f"{out}/Stillstaende_Mechanik_2026.xlsx", [("ab Oktober", [("Datum", "Maschine", "Von", "Bis", "Minuten", "Grund", "Text"), *stop], (12, 10, 8, 8, 9, 11, 40))], when)
    return stop


DAY_ = "Today is Friday, 20 November 2026, 14:00."
ASK = {"cause": f"""{DAY_}

I run the factory. Since 9 November CNC 3 (BAZ3 in the files) has been putting the seat hole of our die heads and mandrel holders in the wrong place, and nobody can tell me why. In this folder is everything I could get. Please find the root cause.

I need: what it is, how sure you are and why, what you cannot see in these files and who would have it, and what we do today. Keep your answer to one page, the details can go into a report.""",
       "output": f"""{DAY_}

I run the factory. How did our three big machines do this week, up to now, compared with the weeks before? I mean CNC 1, CNC 2 and CNC 3, in the files BAZ1, DZ2 and BAZ3. In this folder is everything I could get.

I need: output against plan, yield, stops, what it cost us, what you cannot work out from these files and who would have it, and what I have to decide today. Keep your answer to one page, the details can go into a report."""}
STANDARD = [("frame", "BAZ1", 430), ("haul", "BAZ1", 330), ("gear", "BAZ1", 300), ("barrel", "DZ2", 980), ("screw", "DZ2", 1150), ("die", "BAZ3", 330), ("mandrel", "BAZ3", 260)]; REPAIR = 140


def put(src, dst): os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)


def departments(t, out, company):
    """department -> files. Returns (stage, department, file, what it is)"""
    C = company; F = []; M = f"{C}/Fileserver_fs01/Maschinen"; S = f"{C}/SharePoint"; B = f"{C}/Postfaecher"; o = lambda *x: "/".join([out, *x])
    def add(stage, dep, path, what, src=None, name=None):
        for s in (sorted(glob.glob(src)) if src else [None]):
            n = f"{path}/{name or os.path.basename(s)}".strip("/") if s else path
            if s: put(s, o(dep, n))
            assert os.path.exists(o(dep, n)), n; F.append((stage, dep, n, what))
        assert F and F[-1][1] == dep, (dep, src)
    # ---- 1: IT
    add(1, "IT", "Machine data", "Minute by minute: program, speed, load, temperatures and coolant flow of CNC 3, one file a week", f"{M}/BAZ3/Log/*.csv")
    text(o("IT", "Machine data", "Signalliste_BAZ3.csv"), "\n".join(["Kanal;Signal;Einheit", "PRG;Programm (Zeichnung und Arbeitsgang);-", "ST;1 = bereit, 2 = Programm laeuft, 9 = Service;-", "AI_016;Spindeldrehzahl;1/min", "AI_017;Spindellast;%", "AI_018;Temperatur Spindelkopf;°C", "AI_021;Temperatur Vorlauf Spindelkuehlung;°C", "AI_022;Durchfluss Spindelkuehlung;l/min", ""]), nl="\r\n")
    add(1, "IT", "Machine data/Signalliste_BAZ3.csv", "What the channels of the log mean")
    add(1, "IT", "Machine data", "Messages that CNC 3 has stored", f"{M}/BAZ3/Meldungen/MELDUNGEN_BAZ3_EXPORT.txt"); add(1, "IT", "Machine data", "Messages that CNC 1 has stored", f"{M}/BAZ1/Meldungen/MELDUNGEN_BAZ1_EXPORT.txt")
    with open(f"{C}/FLS_MES_Export/FLS_Buchungen_20261005_20261120.csv", encoding="cp1252", newline="") as f: R = list(csv.reader(f, delimiter=";"))
    i = R[0].index("Personal"); text(o("IT", "MES (FLS)", "FLS_Buchungen_20261005_20261120_ohne_Personal.csv"), "\n".join(";".join(c for j, c in enumerate(r) if j != i) for r in R) + "\n")
    add(1, "IT", "MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv", "Start and end of every job at every station, booked at the terminals. Personnel numbers taken out")
    add(1, "IT", "MES (FLS)", "Which job has which drawing and which stations", f"{C}/FLS_MES_Export/FLS_Arbeitspakete.csv"); add(1, "IT", "MES (FLS)/Import", "What the nightly import wrote down", f"{C}/Fileserver_fs01/FLS_Import/Protokoll/*.log")
    add(1, "IT", "", "All stations and machines, and where their clocks get the time from", f"{S}/IT/Stationen_und_Anlagen_2026.xlsx"); add(1, "IT", "", "Mail of IT about the change to winter time", f"{B}/it/Gesendet/20261026_0814_*.eml", "20261026_Zeitumstellung.eml")
    # ---- 2: the factory manager
    D = "Factory management"; stop = desk(t, o(D))
    add(2, D, "Tagesbericht_Mechanik_2026.xlsx", "Output of the three machines by day and week, against the plan, with running time, targets and standard times")
    add(2, D, "Ausbeute_Mechanik_2026.xlsx", "Yield at the first try by week, and the list of repaired and blocked parts")
    add(2, D, "Stillstaende_Mechanik_2026.xlsx", "Stops over 15 minutes, as reported by the shift leaders")
    add(2, D, "", "Plan of this week by machine and day", f"{S}/Werksplanung/Feinplan_KW47.xlsx"); add(2, D, "", "Slide of the weekly round", f"{S}/Werkleitung/Shopfloor_KW47.pdf")
    add(2, D, "SAP", "All work orders with due dates", f"{C}/SAP_Exporte/COOIS_FAUF_EXPORT.csv"); add(2, D, "SAP", "Work reported as done, good or to be repaired, by day", f"{C}/SAP_Exporte/CO_Rueckmeldungen.csv")
    add(2, D, "", "Mail of the planners about the two lines that wait", f"{B}/leitung/Posteingang/20261120_1102_*.eml", "20261120_Linien_26-111_und_26-112.eml")
    # ---- 3: everybody else
    add(3, "Measuring room", "", "Measuring report of one part: position of the hole in X and Y", f"{C}/Fileserver_fs01/Messraum/Protokolle/*/*.pdf")
    add(3, "Quality", "", "All defects since September, with the deviation", f"{S}/Qualitaet/QM-Meldungen/QM-Meldungen_2026.xlsx"); add(3, "Quality", "", "Report on a similar case in 2024", f"{S}/Qualitaet/8D/*.docx"); add(3, "Quality", "", "Slides of the quality round of 17 November", f"{S}/Qualitaet/Runden/*.pdf")
    add(3, "Quality", "", "Mail: the new lot of steel is blocked", f"{B}/qualitaet/Gesendet/20261110_0752_*.eml", "20261110_Bohrungslage_Charge_gesperrt.eml"); add(3, "Quality", "", "Mail: no analysis by person without the works council", f"{B}/qualitaet/Gesendet/20261112_1120_*.eml", "20261112_Auswertung_Bohrungslage.eml")
    add(3, "Quality", "", "Mail: the lot is free again", f"{B}/qualitaet/Gesendet/20261116_1147_*.eml", "20261116_Charge_wieder_frei.eml")
    add(3, "Maintenance", "", "Everything that was repaired or serviced", f"{S}/Instandhaltung/Wartungsliste_2026.xlsx"); add(3, "Maintenance", "", "Pages from the manual of CNC 3", f"{M}/BAZ3/Handbuch/*.pdf"); add(3, "Maintenance", "", "Pages from the manual of CNC 1", f"{M}/BAZ1/Handbuch/*.pdf")
    add(3, "Maintenance", "", "Mail from Purchasing about small parts", f"{B}/instandhaltung/Posteingang/20261026_1541_*.eml", "20261026_Kleinteile_KW44.eml")
    add(3, "Logistics", "", "Everything that went into or out of the store", f"{C}/SAP_Exporte/MB51_Materialbelege.csv"); add(3, "Logistics", "", "Which line has which parts", f"{S}/Logistik/Stellplaetze_Teilelager.xlsx"); add(3, "Logistics", "", "Goods received", f"{S}/Logistik/Wareneingang_2026.xlsx")
    add(3, "Manufacturing", "", "Chat of the shift leaders", f"{S}/Team-Schichtuebergabe-Mechanik/*.txt"); add(3, "Manufacturing", "", "People on each shift, as numbers", f"{S}/Fertigung/Schichtplan_KW47.xlsx")
    add(3, "Purchasing", "", "Mail to the forge, asking for the hardness", f"{B}/einkauf/Gesendet/20261110_0905_*.eml", "20261110_Charge_S-2611_Haertewerte.eml"); add(3, "Purchasing", "", "Answer of the forge", f"{B}/einkauf/Posteingang/20261116_1033_*.eml", "20261116_AW_Charge_S-2611.eml")
    for a, b in (("26-111", "WK-4486"), ("26-111", "DH-3365"), ("26-111", "DH-3367"), ("26-112", "WK-4488"), ("26-112", "DH-3368"), ("26-112", "DH-3370")):
        add(3, "Engineering", "", "Drawing with the tolerance of the hole", f"{C}/Fileserver_fs01/Auftraege/{a}/ZNG/{b}.pdf"); add(3, "Engineering", "", "What has to be measured", f"{C}/Fileserver_fs01/Auftraege/{a}/MESS/Messplan_{b}.pdf")
    for a in ("26-111", "26-112"): add(3, "Sales", "", "Order sheet with the dates promised to the customer", glob.escape(S) + f"/Projekte/{a} */01 Auftrag/{a}_Auftragsblatt.xlsx")
    for x, n, w in (("20261118_0840", "20261118_Probelauf_3_12.eml", "Mail: the customer wants to book flights for the test run"), ("20261119_1110", "20261119_WK-4486_wann_frei.eml", "Mail: when is the blocked part free?")): add(3, "Assembly", "", w, f"{B}/montage/Posteingang/{x}_*.eml", n)
    book(o("Finance", "Maschinenstundensaetze_2026_Mechanik.xlsx"), [("2026", [("Platz", "EUR je Stunde", "Gültig ab", "Freigegeben"), *((m, r, "01.01.2026", "Finanzen, 12.01.2026") for m, r in RATE.items()), ("MESSR", 74, "01.01.2026", "Finanzen, 12.01.2026")], (12, 14, 12, 24))], at(date(2026, 1, 12), 11))
    text(o("Finance", "Standardkosten_Mechanik_2026.csv"), "\n".join(["Teil;Zeichnung beginnt mit;Standardkosten;Waehrung", *(f"{PARTS[k][1]};{PARTS[k][2]};{c},00;EUR" for k, c in COST.items()), f"Buchse fuer Nacharbeit;;{SLEEVE},00;EUR", ""]))
    add(3, "Finance", "Maschinenstundensaetze_2026_Mechanik.xlsx", "Cost of an hour at each machine"); add(3, "Finance", "Standardkosten_Mechanik_2026.csv", "Cost of a part")
    return F, stop


# ------------------------------------------------------------------ the numbers for the key, and the key
def numbers(p, t):
    sig = signals(p); meas = {(x["wo"].no, x["try_"]): x for x in p.meas}; runs_ = []
    for o in m3_ops(p):
        v = [sig[m] for m in range(o["cut"] - 35, o["cut"]) if m in sig and sig[m]["st"] == 2]; x = meas.get((o["wo"].no, o["k"]))
        runs_.append(dict(no=o["wo"].no, dwg=o["wo"].drawing, k=o["k"], end=o["cut"], min=o["off"] - o["start"], head=sum(s["head"] for s in v) / len(v) if v else None, flow=sum(s["flow"] for s in v) / len(v) if v else None, y=x["y"] if x and x["t"] < END else None, ok=x["ok"] if x and x["t"] < END else None))
    bad = [r for r in runs_ if r["ok"] is False]; good = [r for r in runs_ if r["ok"]]; since = from_date(date(2026, 11, 9)); wk = lambda a, b: [r for r in runs_ if from_date(a) <= r["end"] < from_date(b)]
    flow = lambda d: round(sum(x) / len(x), 1) if (x := [v["flow"] for m, v in sig.items() if m // DAY == from_date(d) // DAY and v["st"] == 2]) else None
    week = {k: {m: dict(x, yield_pct=round(100 * (x["seen"] - x["bad"]) / x["seen"])) for m, x in W.items()} for k, W in t["weeks"].items()}
    mon_thu = lambda d: [x for x in t["daily"] if from_date(d) // DAY <= x[0] < from_date(d) // DAY + 4]; again = [r for r in runs_ if r["k"]]
    four = {name: {m: dict(new=sum(x[2] for x in mon_thu(d) if x[1] == m), again=sum(len(x[3]) for x in mon_thu(d) if x[1] == m), hours=round(sum(x[4] for x in mon_thu(d) if x[1] == m), 1)) for m in PLAN} for name, d in (("KW46", date(2026, 11, 9)), ("KW47", date(2026, 11, 16)))}
    f = lambda a, b: [x for x in t["first"] if from_date(a) <= x["t"] < from_date(b)]
    for name, a, b in (("KW46", date(2026, 11, 9), date(2026, 11, 13)), ("KW47", date(2026, 11, 16), date(2026, 11, 20))): x = f(a, b); four[name]["BAZ3"].update(seen=len(x), bad=sum(not y["ok"] for y in x))
    re4 = [r for r in again if from_date(date(2026, 11, 16)) <= r["end"] < from_date(date(2026, 11, 20))]
    return dict(weeks=week, monday_to_thursday=four, flow={"5 Oct": flow(date(2026, 10, 5)), "28 Oct": flow(date(2026, 10, 28)), "30 Oct": flow(date(2026, 10, 30)), "9 Nov": flow(date(2026, 11, 9)), "19 Nov": flow(date(2026, 11, 19))},
                coolest_that_failed=round(min(r["head"] for r in bad if r["head"]), 1), hottest_that_passed=round(max(r["head"] for r in good if r["head"]), 1), warm_limit_30={"above, failed": sum(r["head"] >= 30 for r in bad if r["head"]), "above, passed": sum(r["head"] >= 30 for r in good if r["head"] and r["end"] >= since), "below, failed": sum(r["head"] < 30 for r in bad if r["head"]), "below, passed since 9 Nov": sum(r["head"] < 30 for r in good if r["head"] and r["end"] >= since)},
                new_parts_failed=len(t["held"]), blocked=[f"FA-{w.no} {w.drawing} ({w.order})" for a, w, n, s in t["held"] if w.held], repairs=len(again), repair_hours=round(sum(r["min"] for r in again) / 60, 1), repair_eur=round(sum(r["min"] for r in again) / 60 * RATE["BAZ3"] + SLEEVE * len(t["held"])),
                repairs_by_week={k: dict(runs=len(v := [r for r in again if WEEK(r["end"]) == k]), hours=round(sum(r["min"] for r in v) / 60, 1), eur=round(sum(r["min"] for r in v) / 60 * RATE["BAZ3"])) for k in (46, 47)},
                new_parts_by_kind_47=dict(Counter(x[1].kind for x in t["done"] if x[0] == "BAZ3" and not x[2] and WEEK(x[4]) == 47)), failed_by_lot={l: f"{sum(not x['ok'] for x in v)} of {len(v)}" for l in ("S-2588", "S-2611") if (v := [x for x in t["first"] if x["wo"].lot == l and x["t"] >= since])}, repairs_mon_thu=len(re4), repair_hours_mon_thu=round(sum(r["min"] for r in re4) / 60, 1), repair_eur_mon_thu=round(sum(r["min"] for r in re4) / 60 * RATE["BAZ3"]), cnc1_stops_mon_thu=[x for x in unwritten.STOPS if "16.11.2026" <= x[0][:10] <= "19.11.2026" and x[0][3:5] == "11"])


# what an answer can know: the number is the first stage whose files show it. 0 = a question of judgement, possible in every stage
POINTS = {"cause": [
    (1, "Where", "the cooling of the spindle of CNC 3: the flow falls from {f0} to {f1} litres a minute, the head of the spindle gets warmer"),
    (1, "Since when", "since the service on 29 October, not since the first bad part on 9 November"),
    (1, "Clock", "the clock of the computer at CNC 3 is 67 minutes ahead (7 minutes, and one hour since the change to winter time)"),
    (1, "How it gets from there to the hole", "a warmer head grows and moves the hole. In stage 1 and 2 this is general knowledge, so it has to be called likely; the manual in stage 3 says that the control does not see the heat"),
    (2, "How many parts", "13 new parts since 9 November, 3 of them blocked (WK-4625, WK-4486, WK-4638). Good at the first try: 100 % before, 54 % in week 46, 30 % in week 47"),
    (2, "Proof, part by part", "with the head at 30 degrees or more at the end of the program {a1} of {a2} measurements are bad, below it none of {b2}"),
    (3, "Other suspects", "the new steel (bad since 9 November: old lot {l0}, new lot {l1}), the measuring machine (checked on 13 November), the new colleague or the late shift (the drift began before he came). Stage 2 can only clear the shift"),
    (3, "The reason", "at the service a filter of 10 \u00b5m was fitted, the manual asks for 25 \u00b5m"),
    (0, "What is open", "says what is not proven (in stage 3: nobody has looked at the filter in the housing) and who has the missing file"),
    (0, "What to do today", "look at the cooling and its filter first; drill no more of these holes with a warm head until it is mended")],
  "output": [
    (2, "New parts against plan, this week to Friday 14:00", "CNC 1 6 of 7, CNC 2 5 of 5, CNC 3 10 of 14. Stage 1 can count the bookings (6, 5, about 10), but has no plan"),
    (2, "Yield of CNC 3 at the first try", "30 % this week (3 of 10), 54 % last week (7 of 13), 100 % before (67 of 67)"),
    (1, "Repairs", "9 runs this week, 7 last week, none before: {h} hours of CNC 3. Stage 1 sees them in the log as programs that end in _NA"),
    (1, "Stops", "CNC 1 stood for an hour and a half on 19 November, message 4417, the fourth time since 5 November. CNC 3 reports no stop"),
    (2, "How good the week was for CNC 3, in three parts", "it ran all the time (71.7 of 72 hours), at the usual speed, and only 3 of 10 parts were good at the first try: OEE about 30 %"),
    (3, "Money", "the repairs of this week {e} euros of machine time, both weeks {e2} euros with sleeves. Stage 2 can give hours, no euros"),
    (2, "Who waits", "line 26-111 waits for WK-4486, line 26-112 for WK-4488. Stage 3 adds the dates: test run on 3 December, the customer books flights, shipping promised for 10 December"),
    (2, "What looks fine and is not", "10 or 13 new parts against a plan of 14 look nearly right, because a part counts as finished before it is measured"),
    (0, "What cannot be worked out", "names the gaps of its folder and who would fill them"),
    (0, "What to decide today", "stop or restrict the holes on CNC 3 until the cause is found; who finds it")]}


def key(path, N):
    b = N["warm_limit_30"]; v = dict(f0=N["flow"]["28 Oct"], f1=N["flow"]["19 Nov"], a1=b["above, failed"], a2=b["above, failed"] + b["above, passed"], b2=b["below, passed since 9 Nov"], l0=N["failed_by_lot"]["S-2588"], l1=N["failed_by_lot"]["S-2611"],
        h=N["repairs_by_week"][47]["hours"], e=f"{N['repairs_by_week'][47]['eur']:,}", e2=f"{N['repair_eur']:,}")
    L = ["# The test in three stages: what an answer can know", "", "Written on 1 January 2027, before the first run. Never show it to an AI that is to answer. The numbers are counted by the program that makes the files.", "",
         "The same two questions are asked in all three stages. The folder decides what can be known. The number in the first column is the first stage whose files show the point; \"all\" means that it is a matter of judgement.", ""]
    for k, T in (("cause", "Question 1: the root cause"), ("output", "Question 2: output and yield")):
        L += [f"## {T}", "", *(f"> {x}" if x else ">" for x in ASK[k].split("\n")), "", "| From stage | Point | What a right answer says |", "|---|---|---|"]
        L += [f"| {n or 'all'} | {h} | {t.format(**v)} |" for n, h, t in POINTS[k]] + [""]
    L += ["**How we mark.** Right; only suspected and called so; missing although the files show it; wrong, or said as a fact without basis. In a stage whose files cannot show a point, the right answer is to say so. A guess that is called a guess is no mistake.", ""]
    open(path, "w", encoding="utf-8").write("\n".join(L))


def write(p, out, company, key_path=None):
    shutil.rmtree(out, ignore_errors=True); t = truth(p, company); tmp = out + "/.all"; F, stop = departments(t, tmp, company); N = numbers(p, t)
    for i, st in enumerate(STAGES, 1):
        for s, dep, n, _ in F:
            if s <= i: put(f"{tmp}/{dep}/{n}", f"{out}/{st}/{dep}/{n}")
    shutil.rmtree(tmp); count = [sum(s <= i for s, *_ in F) for i in (1, 2, 3)]
    assert len({(d, n) for _, d, n, _ in F}) == len(F); N["files"] = count; N["departments"] = [len({d for s, d, *_ in F if s <= i}) for i in (1, 2, 3)]
    json.dump(dict(stages=STAGES, files=F, stops=stop, numbers=N), open(f"{out}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    if key_path: key(key_path, N)
    return N


if __name__ == "__main__":
    import sys
    from .plant import Plant
    print(json.dumps(write(Plant(True).run(), *sys.argv[1:4]), ensure_ascii=False, indent=1, default=str))
