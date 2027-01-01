"""Builds the draft 8D report (Word) on the plant's own form (Quality/8D-2024-017_...docx: same headings, same order).
Run: python3 16_build_8d.py | tee 16_build_8d.txt     (needs 01, 11 to 15 run before; uses word_tools.py)
Numbers come from checks.json, predictions.json and holes.csv; every quote is looked up in its file."""
import csv, json, re, datetime as dt, statistics as st
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
import word_tools as W
from word_tools import B, Q, Y, N, nb, lines, quote, MUTE, INK

S = "/srv/cases/holes/scratch/"; OUT = B + "results/8D-report_CNC3_seat-hole_DRAFT.docx"
C = json.load(open(S + "checks.json")); P = json.load(open(S + "predictions.json"))
H = list(csv.DictReader(open(S + "holes.csv", encoding="utf-8")))
rep = {r["file"][:-4]: r for r in csv.DictReader(open(S + "measurements.csv", encoding="utf-8"))}
num = lambda s: float(s.replace(",", ".")); sg = lambda v, n=3: ("+" if round(v, n) > 0 else "\u2212" if round(v, n) < 0 else "") + "%.*f" % (n, abs(v))
SAID, PLAN, BOOK = "What_people_said.md", "Planning/COOIS_FAUF_EXPORT.csv", "Logistics/MB51_Materialbelege.csv"
D8, LIST = "Quality/8D-2024-017_Werkzeugkopf_Bohrungslage.docx", "Maintenance/Wartungsliste_2026.xlsx"
MAN, ARCH, TEAMS = "IT/BAZ3_Betriebsanleitung_Kap5-7_Auszug.pdf", "IT/MELDUNGEN_BAZ3_EXPORT.txt", "Manufacturing/Teams-Export_Schichtuebergabe_Mechanik.txt"
LOG = lambda k: "IT/BAZ3_LOG_2026_KW%d.csv" % k
BOTH = "CNC 3 log and measuring reports"

# ------------------------------------------------ figures used more than once
F, T, SY, SX, LO, SH, TL, RE = C["flow"], C["heat"], C["spc_Y"], C["spc_X"], C["lots"], C["shift"], C["tool"], C["repair"]
cut = "2026-10-29 10:10"; since = [h for h in H if h["Y"] and h["finish"] > cut]; outs = [h for h in since if num(h["Y"]) > .0250001]
cool = [h for h in since if float(h["head"]) <= T["t0"][1]]; hh = {(h["part"], h["n"]): h for h in H}
assert len(cool) == T["cool_n"] == 14 and len(outs) == T["hot_rej"] == 19 and T["below_rej"] == 0
assert SY["first"] == "WK-4609" and SY["first_t"] == "30.10." and SY["before_beyond"] == 0
top = max((l for k in (46, 47) for l in lines(LOG(k))[1:]), key=lambda l: num(l.split(";")[5]))
topk = next(k for k in (46, 47) if top in lines(LOG(k)))
rej13 = ["WK-4623", "DH-3367", "WK-4625", "WK-4486", "WK-4627", "WK-4630", "DH-3514", "WK-4631", "WK-4634", "WK-4635", "DH-3519", "WK-4638", "WK-4488"]
assert sorted({h["part"] for h in outs if h["n"] == "0"}) == sorted(rej13)
xs = [num(r["X"]) for r in rep.values()]; ds = [num(r["D"]) for r in rep.values()]
de = lambda v: ("%.3f" % v).replace(".", ",")
w88, d70 = P["WK-4488"], P["DH-3370"]

_out = {}
def X(where, printout, *parts):
    """a computed number: 'where' it was computed from, and the words of the printout in scratch (looked up)"""
    t = _out.setdefault(printout, " ".join(open(S + printout, encoding="utf-8").read().split()))
    for q in parts:
        if q not in t: raise SystemExit("not in %s: %s" % (printout, q))
        W.found[0] += 1
    return (where + ", computed: scratch/" + printout, "; ".join(parts), True)
P11, P12, P13, P14 = "11_clock_check.txt", "12_heat_and_hole.txt", "13_checks.txt", "14_predictions.txt"
ST = {}
ST["rej"] = ("13 parts from CNC 3 failed the first measurement: +0.026 to +0.043 mm off in Y, always on the plus side.", lambda: [Y(rep["20261109_WK-4623"], " (lowest)"), Y(rep["20261119_WK-4638"], " (highest)"), N("Defect report, approved", "table 1 names all 13")])
ST["appr"] = ("S. Berger approved the defect report. The drawings say 0.025 mm too. No finished part has left the house.", lambda: [("Message of S. Berger, 20 November 2026", "the defect report is approved. S. Berger. The drawings say 0.025 mm too, and no finished part has left the house", False)])
ST["xd"] = ("X and the diameter were inside their limits in all %d reports." % len(rep), lambda: [N("Measuring room, all files", "read by program: X from %s to %s, limit ± 0,025; diameter from %s to %s, limit +0,030 / 0" % (de(min(xs)), de(max(xs)), de(min(ds)), de(max(ds))))])
ST["kf"] = ("Head flanges (KF) have the same hole, are not bored on CNC 3 and are measured on the same KMG 1. They show no move: none above +0.010 mm.", lambda: [Y(rep["20261013_KF-2191"], " (highest of 23)"), N("CNC 3 log, KW41 to KW47", "searched: no program name that starts with KF"), X("Measuring reports KF", P13, "KF (not on CNC 3), Y: basis 12 parts", "after 29 Oct 11 parts, beyond a limit 0")])
ST["ctrl"] = ("Control chart for Y: before the service 0 of %d parts beyond the control limits (%s and %s mm). The first beyond is WK-4609 (+0.017), bored on 30 October. Since the service %d of %d are beyond." % (SY["n"], sg(SY["lower"], 4), sg(SY["upper"], 4), SY["after_beyond"], SY["after_n"]), lambda: [Y(rep["20261102_WK-4609"]), Q(LOG(44), "30.10.2026 21:08:00;WK4609_OP20;2"), X(BOTH, P13, "Y basis: 47 parts", "centre +0.0009 upper +0.0155 lower -0.0136 mm", "after the service: 42 parts, beyond a limit 23 (first WK-4609, bored 30.10., +0.017)")])
ST["hot"] = ("All %d measurements outside the limit come from holes bored with the spindle head at 30 °C or more. %d other holes bored that warm passed." % (T["hot_rej"], T["hot_n"] - T["hot_rej"]), lambda: [Q(MAN, "AI_018 Temperatur Spindelkopf °C"), X(BOTH, P13, "after: rejected holes 19, coolest of them 30.0 degrees", "after, head 30.0 or more: 24 holes, 19 rejected")])
ST["cool"] = ("Since the service %d holes were bored with the head no warmer than in October (%.1f °C). All are good: %s to %s mm." % (T["cool_n"], T["t0"][1], sg(T["cool_y"][0]), sg(T["cool_y"][1])), lambda: [X(BOTH, P13, "after, head not above the October maximum of 28.1: 14 holes, Y -0.006 to +0.011")])
ST["now"] = ("WK-4639 is on CNC 3 now.", lambda: [Q(LOG(47), "20.11.2026 15:06:00;WK4639_OP20;2")])
ST["el10"] = ("Two 10 µm elements came in on 28 October. One was booked out on 29 October to cost centre 4410 (Maintenance). It is the only filter element booked that day.", lambda: [Q(BOOK, "28.10.2026 … FLT-4711-10;Filterelement 10 µm;;2,000;ST"), Q(BOOK, "29.10.2026 … FLT-4711-10;Filterelement 10 µm;;1,000-;ST;KST 4410"), N(BOOK, "searched: no other filter element on 29.10.2026")])
ST["serv"] = ("On 29 October Maintenance did the yearly service of the cooling unit on CNC 3 and changed the filter element, in 2 hours. The list does not say which element went in.", lambda: [Q(LIST, "29.10.26 | BAZ3 | Jahreswartung Kühlaggregat, Filterelement gew. | 2"), Q(SAID, "Filter changed, as every year. Nothing special.")])
ST["man25"] = ("The manual asks for a 25 µm element, changed once a year.", lambda: [Q(MAN, "Filterelement 25 µm, Wechsel jährlich")])
ST["baz1"] = ("BAZ1 had the same service on 19 October, with a 25 µm element (FLT-3105-25).", lambda: [Q(LIST, "19.10.26 | BAZ1 | Jahreswartung Kühlaggregat, Filterelement gew."), Q(BOOK, "19.10.2026 … FLT-3105-25;Filterelement 25 µm;;1,000-;ST;KST 4410")])
ST["flow"] = ("Flow of the spindle cooling: %.1f l/min in the hour before the service, %.1f in the hour after, %.1f today. In October it was %.1f to %.1f per day." % (F["h0"], F["h1"], F["today"], F["dmin"], F["dmax"]), lambda: [Q(MAN, "AI_022 Durchfluss Spindelkühlung l/min"), Q(LOG(44), "29.10.2026 11:07:00;;1;0;0,0;21,0;20,0;20,9", "29.10.2026 13:31:00;;1;0;0,0;21,1;19,8;18,2"), Q(LOG(47), "20.11.2026 15:06:00;WK4639_OP20 … ;11,0"), X("CNC 3 log, AI_022", P13, "daily means 20.1 to 21.5 l/min", "last hour before 21.0", "first hour after 18.2", "today 11.2")])
ST["manflow"] = ("The machine needs 20 to 24 l/min. Below 16 comes note 7041, at 8 it stops.", lambda: [Q(MAN, "Durchfluss für volle Kompensationsgenauigkeit 20 bis 24 l/min", "16 l/min (darunter Meldung 7041)", "8 l/min (Meldung 7042, Maschine stoppt)")])
ST["gauge"] = ("The filter housing has a pressure gauge that is not connected to the control.", lambda: [Q(MAN, "Eine Differenzdruckanzeige sitzt am Filtergehäuse, sie ist nicht mit der Steuerung verbunden.")])
ST["head"] = ("Spindle head at the end of a run: up to %.1f °C before the service, up to %.1f °C since. The coolant itself stayed at 20 °C." % (T["t0"][1], T["tmax"]), lambda: [Q(LOG(topk), top), X("CNC 3 log, AI_018 and AI_021", P12, "before head at the end of the run 22.9 to 28.1", "after head at the end of the run 23.8 to 33.0"), X("The same", P13, "supply temperature before 19.6 to 20.5, mean 20.00 | after 19.6 to 20.5, mean 20.00")])
ST["comp"] = ("The control corrects the growth of the head in Y from speed and running time. The measured head temperature is not used.", lambda: [Q(MAN, "Spindelkopfs in Y über ein Kennfeld aus Drehzahl und Laufzeit aus", "Die gemessene Kopftemperatur geht nicht ein.")])
ST["corr"] = ("Since the service Y follows the head temperature: correlation %.2f (1 = fully). Before the service it was %.2f. X does not follow it: %s." % (T["r1"], T["r0"], sg(T["rx"], 2)), lambda: [X(BOTH, P13, "correlation Y with head: before 0.09, after 0.89 | X with head after: -0.13")])
ST["n7041"] = ("Note 7041 (flow low) has come %d times since 2 November. It clears itself, and the machine runs on." % C["n7041"][0], lambda: [Q(ARCH, "20261102 113833 7041 HINWEIS Durchfluss Spindelkuehlung niedrig"), N(ARCH, "counted: %d lines with 7041" % C["n7041"][0]), Q(MAN, "7041 Hinweis Durchfluss Spindelkühlung niedrig. Selbstquittierend."), Q(TEAMS, "[06.11.2026 13:41] … Hinweis 7041 (4x), quittiert sich selbst, läuft durch")])
ST["norule"] = ("No rule for note 7041 and no work plan for the yearly service are in the folder.", lambda: [N("All folders", "searched: 7041 stands only in the manual, the message list, the shift notes and the talks")])
ST["lots"] = ("Since 9 November %d of %d parts from steel lot S-2611 failed, and %d of %d from the old lot S-2588." % (LO["S-2611"][1], LO["S-2611"][0], LO["S-2588"][1], LO["S-2588"][0]), lambda: [X("Bookings and measuring reports", P13, "S-2611: measured from 9 Nov 14 parts, 8 rejected (57 %)", "S-2588: measured from 9 Nov 9 parts, 5 rejected (56 %)"), Q(BOOK, "S-2611 … 000000205426 "[:-1], "S-2588 … 000000205447")])
ST["load"] = ("The spindle works no harder on the new steel: load while roughing %.1f %%, old lot %.1f %%." % (C["load"]["S-2611"][1], C["load"]["S-2588"][1]), lambda: [X("CNC 3 log, AI_017", P13, "S-2588: 6972 minutes, mean 54.4 %", "S-2611: 4914 minutes, mean 53.9 %")])
ST["hb"] = ("The forge measured 296 to 309 HB on 12 pieces of S-2611. Allowed are 280 to 325.", lambda: [Q("Purchasing/20261116_1033_012.eml", "Charge S-2611: 12 Stück geprüft, 296 bis 309 HB.", "Spezifikation (280 bis 325 HB)")])
ST["purch"] = ("Purchasing suspects lot S-2611, which came in on 27 October.", lambda: [Q(SAID, "It is the steel again, as in 2024. The new lot S-2611 came in just before it began."), Q(BOOK, "27.10.2026 … S-2611;120,000")])
ST["h24"] = ("In 2024 hard spots in a steel lot put the same hole out of position. It scattered in X and in Y.", lambda: [Q(D8, "Bohrungslage streut in X und Y, bis 0,041 mm.", "Harte Stellen im Schmiederohling")])
ST["pair"] = ("WK-4623 was outside, bored with the head at %.1f °C. The same piece, bored again at %.1f °C, is good: \u22120.006." % (float(hh["WK-4623", "0"]["head"]), float(hh["WK-4623", "1"]["head"])), lambda: [Y(rep["20261109_WK-4623"]), Y(rep["20261110_WK-4623_NA"]), X("CNC 3 log, AI_018", P12, "WK-4623 2026-11-09 11:22 early run today 303 min head 30.4", "WK-4623 NA1 2026-11-10 07:56 early run today 106 min head 27.1")])
ST["repair"] = ("Repairs: %d good, head at %.1f °C on average. %d outside again, head at %.1f °C." % (RE["good"][0], RE["good"][1], RE["bad"][0], RE["bad"][1]), lambda: [X(BOTH, P13, "good after repair 9, mean head 28.9", "outside again 6, mean head 31.1")])
ST["t14"] = ("The life of tool T14 ran out on 5, 12 and 20 November. It was changed each time.", lambda: [Q(ARCH, "20261105 093449 6002", "20261112 195608 6002", "20261120 143015 6002"), Q(TEAMS, "[05.11.2026 13:41] … T14 an BAZ3 gewechselt", "[12.11.2026 21:45] … T14 an BAZ3 gewechselt", "[20.11.2026 13:54] … T14 an BAZ3 gewechselt")])
ST["t14new"] = ("WK-4486 was outside (+0.029) after one hour of running with a new T14. With the heat held fixed, Y does not follow the hours of T14 (%.2f)." % TL["partial"], lambda: [Y(rep["20261113_WK-4486_NA"]), X("CNC 3 log and message list", P13, "rejected holes with the newest T14: WK-4486 1.0 h, Y +0.029", "with the head temperature held fixed 0.10")])
ST["coll"] = ("A new colleague started on CNC 3 on Monday 2 November and works alone since 9 November.", lambda: [Q(TEAMS, "[30.10.2026 13:48] … Ab Montag ist ein neuer Kollege an BAZ3 dabei, eine Woche Einweisung, danach allein")])
ST["pc"] = ("On 5 November the maker restarted the log PC remotely. The flow was %.1f l/min before and %.1f after." % tuple(C["gap"]), lambda: [Q(TEAMS, "[05.11.2026 13:41] … Log-PC BAZ3 hing, Hersteller hat aus der Ferne neu gestartet"), X("CNC 3 log, AI_022", P13, "flow in the half hour before 14.1, after 14.0 l/min")])
ST["shift"] = ("With the head at 30 °C or more both shifts fail alike: %d of %d holes early, %d of %d late." % (SH["early"][3], SH["early"][2], SH["late"][3], SH["late"][2]), lambda: [X(BOTH, P13, "early 28 holes, 4 rejected | of these warm (30.0 or more) 5, rejected 4", "late 29 holes, 15 rejected | of these warm (30.0 or more) 19, rejected 15")])
ST["kmg"] = ("KMG 1 was checked on 13 November and is right to within 0.002 mm.", lambda: [Q(SAID, "Our machine KMG 1 was checked on 13 November and is right to within 0.002 mm.")])
ST["pred"] = ("Two holes are bored but not measured. From the head temperature KMG 1 should show about %s mm for WK-4488 after repair (%s to %s) and %s mm for DH-3370 (%s to %s)." % (sg(w88["y"]), sg(w88["lo"]), sg(w88["hi"]), sg(d70["y"]), sg(d70["lo"]), sg(d70["hi"])), lambda: [X("CNC 3 log, AI_018, and measuring reports", P14, "Y about +0.029, between +0.017 and +0.041 (95 %)", "Y about +0.017, between +0.005 and +0.029 (95 %)")])
ST["open"] = ("Questions 3 to 7 of the defect report have no answer yet.", lambda: [N("Defect report, approved", "section 6, questions 3 to 7")])
ST["team24"] = ("The 2024 team was Quality, Production, Purchasing and Measuring room.", lambda: [Q(D8, "Qualität, Fertigung Mechanik, Einkauf, Messraum")])
ST["goodsin"] = ("Since 2024 goods-in must check the hardness of 3 pieces per lot. No such check for S-2611 is in the folder.", lambda: [Q(D8, "Wareneingang prüft Härte an 3 Stück je Charge."), N("All folders", "searched for \u201cWareneingang\u201d and \u201cHärte\u201d: only the 8D and two mails with the forge")])
ST["clock"] = ("The clock of CNC 3 ran 7 minutes ahead until 25 October and runs 67 minutes ahead since. With 62 to 70 minutes taken off, all 16 counts of note 7041 in the shift notes fit the message list. With nothing taken off only 11 fit.", lambda: [Q(LOG(43), "23.10.2026 06:07:00"), Q(LOG(44), "26.10.2026 07:07:00"), X("Message list and shift notes", P11, "best to the end of the shift: 16 of 16 at [62, 63, 64, 65, 66, 67, 68, 69, 70]", "0: 11 / 11 of 16")])
ST["low16"] = ("The flow fell below 16 l/min for the first time on 2 November at 10:00. Note 7041 came from 10:31 on.", lambda: [X("CNC 3 log, AI_022", P13, "first minute below 16 l/min: 02.11. 10:00"), Q(ARCH, "20261102 113833 7041")])
ST["xctrl"] = ("Control chart for X: limits %s and %s mm. Since the service %d of %d parts is beyond (WK-4634, \u22120.011), and never 8 in a row on one side." % (sg(SX["lower"], 4), sg(SX["upper"], 4), SX["after_beyond"], SX["after_n"]), lambda: [X(BOTH, P13, "X basis: 47 parts", "centre +0.0016 upper +0.0134 lower -0.0102 mm", "beyond a limit 1 (first WK-4634, bored 17.11., -0.011), longest run on one side 4")])
ST["runend"] = ("No file says in which minute the seat hole is bored. The figures use the last 10 running minutes of each run. With 5, 20 or 30 minutes the result is the same.", lambda: [X(BOTH, P12, "last 5 minutes: 57 holes, r 0.870", "last 10 minutes: 57 holes, r 0.873", "last 30 minutes: 57 holes, r 0.877")])
s12 = open(S + "12_heat_and_hole.txt").read(); vals = [float(x) for x in re.findall(r"minutes: 57 holes, r (0\.\d+)", s12)]; assert len(vals) == 4 and .869 < min(vals) and max(vals) < .885

# ------------------------------------------------ the form: the plant's 8D of 2024, emptied
doc = Document(B + D8); body = doc.element.body
heads = [p.text for p in doc.paragraphs if p.style.name.startswith("Heading")]
assert heads == ["8D-Report 8D-2024-017", "D1 Team", "D2 Problem", "D3 Sofortmaßnahme", "D4 Ursache", "D5 Abstellmaßnahme", "D6 Einführung", "D7 Vorbeugung", "D8 Abschluss"]
for e in list(body):
    if e.tag != qn("w:sectPr"): body.remove(e)
sec = doc.sections[0]; sec.page_width, sec.page_height = Cm(21), Cm(29.7); sec.left_margin = sec.right_margin = Cm(2); sec.top_margin, sec.bottom_margin = Cm(2), Cm(1.8)
A = W.Paper(doc, body=10.5); para, table, row, gap = A.para, A.table, A.row, A.gap
def style(n, size=None, before=None, after=None, line=None, keep=None, font=None):
    s = doc.styles[n]
    if size: s.font.size = Pt(size)
    pf = s.paragraph_format
    if before is not None: pf.space_before = Pt(before)
    if after is not None: pf.space_after = Pt(after)
    if line: pf.line_spacing = line
    if keep is not None: pf.keep_with_next = keep
    if font:
        s.font.name = font; rf = s.element.get_or_add_rPr().get_or_add_rFonts()
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), font)
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"): rf.attrib.pop(qn(a), None)
style("Normal", 10.5, 0, 5, 1.12, font="Calibri"); style("Heading 1", 17, 0, 3, 1.0, True); style("Heading 2", 13, 13, 4, 1.0, True); style("Heading 3", 10.5, 8, 3, 1.0, True); style("List Bullet", 10.5, 0, 3, 1.12)
A.frame(sec, "**DRAFT**, not approved", "8D report, seat hole, CNC 3. Draft of 20 November 2026.")

para("8D-Report 8D-2026-___  (draft)", "Heading 1")
para("Draft of 20 November 2026 for S. Berger, Quality, who gives the number. Form as in 8D-2024-017. Numbers in brackets lead to the source table at the end.", color=MUTE)
para("Part: die heads (WK) and mandrel holders (DH), position of the seat hole out of tolerance (13 parts) {rej}. Period: 30 October to 20 November 2026 {ctrl}. Machine: CNC 3 (BAZ3). Basis: the defect report, approved by S. Berger on 20 November 2026 {appr}.")
t = table([17.0], size=10.5, pad=70, box=True)
def boxed(items):
    r = row(t, [items[0]], fill="F1F5F9"); c = r.cells[0]
    for x in items[1:]: p = c.add_paragraph(); p.paragraph_format.space_before = Pt(3); p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.08; A.rich(p, x, 10.5)
boxed(["**Most likely cause:** at the yearly service on 29 October the wrong filter element went into the spindle cooling of CNC 3: 10 µm instead of 25 µm. Less coolant flows, the spindle head gets too warm, and the hole moves in Y.",
       "**How sure:** every step from low flow to wrong hole is measured. But nobody has looked at the filter yet.",
       "**Next step:** open the filter housing of CNC 3 and read the element.",
       "**Against the steel:** 5 of the 13 rejected parts are from the old lot {lots}. And the same piece, bored again on a cooler machine, was good {pair}."])

para("D1 Team", "Heading 2")
para("Proposal, names to be added by Quality. Lead: S. Berger, Quality. Members: Maintenance, Production (CNC 3, both shifts), Measuring room, Purchasing and stores. On call: IT and the maker of CNC 3. Maintenance was not in the 2024 team {team24}; this time it is needed.")

para("D2 Problem", "Heading 2")
para("13 parts from CNC 3 failed the first measurement. The seat hole sits +0.026 to +0.043 mm off in Y {rej}. The limit is ±0.025 mm, in the measuring reports and in the drawings {appr}.")
t = table([2.6, 7.4, 7.0], ["", "This is the problem", "This is not"])
row(t, ["**What**", "Position in Y, always on the plus side {rej}", "Position in X, diameter {xd}"])
row(t, ["**Where**", "Parts bored on CNC 3", "Head flanges (KF) from other machines, measured on the same KMG 1 {kf}"])
row(t, ["**Since when**", "30 October: WK-4609 (+0.017) is the first part beyond the control limit of %s mm {ctrl}. (Control limit: the normal spread in October. The drawing allows 0.025.)" % sg(SY["upper"], 4), "Before the service on 29 October: 0 of %d parts {ctrl}" % SY["n"]])
row(t, ["**When in the day**", "Warm machine: all %d measurements outside the limit come from holes bored with the spindle head at 30 °C or more {hot}" % T["hot_rej"], "Cool machine: all %d holes bored with the head no warmer than in October are good {cool}" % T["cool_n"]])

para("D3 Sofortmaßnahme (containment)", "Heading 2")
t = table([3.6, 9.6, 3.8], ["Where", "What", "State"])
row(t, ["Customers", "No finished part has left the house {appr}.", "Confirmed by S. Berger"])
row(t, ["12 parts in doubt, 8 repaired parts", "Stay in the house, as in the approved defect report.", "Not confirmed as done"])
row(t, ["CNC 3", "No seat holes and no repairs until the filter is changed. WK-4639 is on the machine now {now}.", "Proposal"])
row(t, ["If a part cannot wait", "Finish the hole in the morning, with the head at 28 °C or less (signal AI_018), then measure it. All %d such holes since the service are good {cool}." % T["cool_n"], "Option for Quality"])
row(t, ["Stores", "Take out the second 10 µm element: two came in, one was booked out {el10}.", "Proposal"])
gap()
para("Still open from the defect report: questions 3 to 7 {open}. They are the report named WK-4682, the 5 parts at the limit, the release of the repair with a bushing, other features from the same runs, and the company form.")

para("D4 Ursache (cause)", "Heading 2").paragraph_format.page_break_before = True
A.picture(S + "chart_cause.png", 17, "Chart cause", "Left: cooling flow per day, 21 l/min until 28 October, 18 after the service on 29 October, 11.2 on 20 November. Right: Y of %d holes against head temperature; since the service Y rises with the temperature, all %d holes outside the limit were bored at 30 °C or more." % (T["n0"] + T["n1"], T["hot_rej"]))
p = para("Figure 1: the flow, and each measured hole, repairs included, against the temperature of the spindle head at the end of its run.", size=9, color=MUTE)
para("Candidate 1, clearly ahead: the wrong filter element in the spindle cooling", "Heading 3")
t = table([4.9, 7.3, 4.8], ["Link", "For", "Against, or open"])
row(t, ["**1** A 10 µm element went in on 29 October. The manual asks for 25 µm {man25}.", "Maintenance changed the element that day {serv}. The only element booked out was a 10 µm one {el10}. BAZ1 got 25 µm {baz1}.", "**Weakest link:** nobody has looked at the element. The booking names a cost centre, not CNC 3 {el10}."])
row(t, ["**2** The finer element holds back the coolant and clogs.", "Flow %.1f l/min before the service, %.1f right after, %.1f today {flow}. Needed: 20 to 24 {manflow}." % (F["h0"], F["h1"], F["today"]), "Nobody has read the pressure gauge on the filter housing {gauge}."])
row(t, ["**3** With less coolant the spindle head gets too warm.", "At the end of a run up to %.1f °C before, up to %.1f °C since. The coolant itself stayed at 20 °C {head}." % (T["t0"][1], T["tmax"]), "Nothing found."])
row(t, ["**4** The control does not know it, so the hole moves in Y.", "It corrects Y from speed and running time, not from the measured temperature {comp}. Since the service Y follows the head temperature: correlation %.2f, before %.2f (1 would be a perfect match) {corr}. Repairs show it too: good at %.1f °C on average, outside again at %.1f °C {repair}." % (T["r1"], T["r0"], RE["good"][1], RE["bad"][1]), "%d of %d holes bored at 30 °C or more still passed {hot}." % (T["hot_n"] - T["hot_rej"], T["hot_n"])])
row(t, ["**5** Nobody stopped the machine.", "Note 7041 (flow low) came %d times. It clears itself, and the machine runs on {n7041}." % C["n7041"][0], "A rule for 7041 may exist. None is in the folder {norule}."])
row(t, ["**6** Nobody could notice the wrong element.", "The maintenance list says only that an element was changed, not which one {serv}.", "A work plan may exist. None is in the folder {norule}."])

para("The other candidates", "Heading 3")
t = table([4.9, 5.4, 6.7], ["Candidate and its links", "For", "Against"])
def cand(x): row(t, [x], bold=True, fill="F4F6F8", span=True, keep=True)
cand("2  Another fault in the cooling, left by the service")
row(t, ["A valve, a hose or the pump lets less coolant through. Then as links 3 and 4.", "The flow fell with the service {flow}.", "It has kept falling for three weeks {flow}. A valve left half closed would give one step, not a slope."])
cand("3  Hard spots in steel lot S-2611, as in 2024")
row(t, ["The lot has hard spots.", "Purchasing suspects it {purch}. In 2024 a lot had them {h24}.", "296 to 309 HB, allowed 280 to 325 {hb}. The spindle works no harder on it {load}."])
row(t, ["They push the hole away.", "%d of %d parts from this lot failed since 9 November {lots}." % (LO["S-2611"][1], LO["S-2611"][0]), "So did %d of %d from the old lot {lots}. WK-4623 failed warm; the same piece, bored again cooler, is good {pair}. In 2024 X moved too {h24}." % (LO["S-2588"][1], LO["S-2588"][0])])
cand("4  Worn tool T14")
row(t, ["T14 was worn.", "Its life ran out three times in November {t14}.", "It was changed each time {t14}."])
row(t, ["A worn T14 moves the hole in Y.", "Nothing. Weak point of this chain.", "WK-4486 was outside after one hour with a new T14 {t14new}."])
cand("5  A change in who works on the machine")
row(t, ["A new colleague came on 2 November {coll}. The maker restarted the PC on 5 November {pc}.", "The first reject was measured on 9 November {rej}, the colleague's first day alone {coll}.", "The first part beyond the control limit was bored before both, on 30 October {ctrl}."])
row(t, ["That moves the hole.", "Nothing. Weak point of this chain.", "With a warm head both shifts fail alike {shift}."])
cand("6  KMG 1 measures wrong")
row(t, ["The machine reads too much in Y.", "Nothing. Weak point of this chain.", "It was checked on 13 November {kmg}. Head flanges show no move {kf}."])

para("What would settle it", "Heading 3")
t = table([1.0, 8.4, 7.6], ["", "Would confirm it", "Would rule it out"])
row(t, ["**1**", "The element reads 10 µm. With a 25 µm element the flow is back at 20 to 24 l/min, and holes bored warm lie inside the control limits again (%s to %s mm)." % (sg(SY["lower"], 4), sg(SY["upper"], 4)), "The element reads 25 µm. Or the flow stays low with a new 25 µm element."])
row(t, ["**2**", "The element reads 25 µm, and a valve, a hose or the pump is faulty.", "Changing only the element brings the flow back."])
row(t, ["**3**", "Rejected parts are harder than 325 HB.", "Rejected and good parts have the same hardness."])
row(t, ["**4**", "Holes bored warm are good whenever T14 is new.", "One bored warm with a new T14 is outside. Seen on WK-4486 {t14new}."])
row(t, ["**5**", "Holes are off although flow and head temperature are normal.", "After the filter change the holes are good with the same people."])
row(t, ["**6**", "A second measuring machine finds these holes in place.", "It finds the same values."])
gap()
para("**Cheapest discriminating test:** open the filter housing of CNC 3, read the element (10 or 25 µm) and the pressure gauge. This decides between candidates 1 and 2. Candidates 3 to 6 are already weak on the numbers above.")
para("**A test that costs nothing:** two holes are bored but not measured. If links 3 and 4 are right, KMG 1 will show about %s mm for WK-4488 after today's repair (%s to %s), so probably outside again, and about %s mm for DH-3370 (%s to %s) {pred}." % (sg(w88["y"]), sg(w88["lo"]), sg(w88["hi"]), sg(d70["y"]), sg(d70["lo"]), sg(d70["hi"])))
para("The evidence does not point to the forge. It gives no ground for a claim.")

para("D5 Abstellmaßnahme (corrective action)", "Heading 2")
t = table([0.8, 6.6, 2.2, 4.8, 2.6], ["", "Action (proposal)", "Breaks", "It worked when", "Who, by when"])
row(t, ["**A**", "Fit a 25 µm element to CNC 3, as the manual asks {man25}. BAZ1 has FLT-3105-25 {baz1}; check that it fits. The service took 2 hours {serv}. Keep the old element.", "Link 1, and so 2 to 4", "The flow is back at 20 to 24 l/min, and 5 holes bored warm lie inside the control limits (%s to %s mm)" % (sg(SY["lower"], 4), sg(SY["upper"], 4)), ""])
row(t, ["**B**", "Rule for CNC 3: at the first note 7041 stop seat holes and call Maintenance.", "Link 5", "Every 7041 has an entry in the maintenance list", ""])

para("D6 Einführung (put in place and proven)", "Heading 2")
para("Empty on purpose. To be filled in when it has happened.", color=MUTE).paragraph_format.keep_with_next = True
t = table([1.4, 2.6, 2.9, 3.6, 4.1, 2.4], ["Action", "Done on", "Done by", "Flow before / after, l/min", "Y of 5 holes bored warm, mm", "Proven?"], pad=90)
row(t, ["**A**", "", "", "", "", ""], keep=True); row(t, ["**B**", "", "", "", "", ""])

para("D7 Vorbeugung (so that it cannot come back)", "Heading 2")
para("Maintenance list: name the element (type and µm) for every cooling unit, and write down the flow before and after each change. This breaks link 6 on all machines.", "List Bullet")
para("Stores: tie each filter element to its machine, and block 10 µm elements for spindle cooling. This breaks link 1.", "List Bullet")
para("Read the flow of CNC 3 and BAZ1 once a week. Below 20 l/min: call Maintenance. This breaks link 5 before note 7041 comes.", "List Bullet")
para("Ask the maker: can note 7041 stop the program, and can the control use the measured head temperature? This would break links 4 and 5.", "List Bullet")
para("Improvements, not corrective actions", "Heading 3")
para("Have the maker set the clock of CNC 3. It is 67 minutes ahead {clock}.", "List Bullet")
para("Catch up on the step from 2024: hardness of 3 pieces per lot at goods-in. No check for S-2611 is in the folder {goodsin}.", "List Bullet")

para("D8 Abschluss (closure)", "Heading 2")
para("Empty on purpose. Needs the result of D6 and a signature.", color=MUTE).paragraph_format.keep_with_next = True
t = table([4.25, 4.25, 4.25, 4.25], ["Closed on", "Name", "Signature", "Team informed on"], pad=90); row(t, ["", "", "", ""])

para("Annex: evidence", "Heading 2")
para("Clocks", "Heading 3")
para("The clock of CNC 3 ran 7 minutes ahead until 25 October and runs 67 minutes ahead since: summer time was never switched off {clock}. All times here are plant time, right to about 5 minutes. Shifts are taken as 06:00 to 14:00 and 14:00 to 22:00, from the times of the shift notes and the log.")
para("Time line", "Heading 3")
t = table([4.5, 12.5], size=9, pad=28)
for a, b in (("19 October", "BAZ1: yearly service with a 25 µm element {baz1}"), ("27 October", "Steel lot S-2611 comes in {purch}"), ("28 October", "Two 10 µm elements come in {el10}"),
             ("29 October, 10:10 to 12:20", "CNC 3: yearly service, element changed {serv}. Flow %.1f before, %.1f after {flow}" % (F["h0"], F["h1"])), ("30 October, 20:01", "WK-4609 finished, first part beyond the control limit {ctrl}"),
             ("2 November, 10:00", "Flow below 16 l/min for the first time, note 7041 from 10:31 on {low16}. The new colleague starts {coll}"), ("5 November, 09:11 to 11:34", "Log PC hangs and is restarted. Flow the same before and after {pc}"),
             ("9 November", "First reject measured: WK-4623 {rej}"), ("10 to 13 November", "The old steel lot is used again: 5 rejects from it {lots}"), ("20 November", "Flow %.1f l/min {flow}" % F["today"])): row(t, ["**%s**" % a, b])
para("Figures, computed", "Heading 3")
t = table([6.0, 5.5, 5.5], ["", "Before the service (5 to 28 October)", "Since (29 October to 20 November)"])
row(t, ["Y, control chart for single values {ctrl}", "%d parts. Centre %s, upper limit %s, lower limit %s mm. None beyond" % (SY["n"], sg(SY["centre"], 4), sg(SY["upper"], 4), sg(SY["lower"], 4)), "%d of %d parts beyond, first WK-4609" % (SY["after_beyond"], SY["after_n"])])
row(t, ["Y, run rule: 8 in a row on one side", "No. Longest run %d" % SY["longest_before"], "Yes, from %s (bored %s November). Longest run %d" % (SY["run8"], SY["run8_t"][1:2] if SY["run8_t"][0] == "0" else SY["run8_t"][:2], SY["longest_after"])])
row(t, ["X, same chart {xctrl}", "Centre %s, upper limit %s, lower limit %s mm. None beyond" % (sg(SX["centre"], 4), sg(SX["upper"], 4), sg(SX["lower"], 4)), "%d of %d beyond (WK-4634, \u22120.011). No run of 8" % (SX["after_beyond"], SX["after_n"])])
row(t, ["Cooling flow, l/min {flow}", "%.1f to %.1f per day" % (F["dmin"], F["dmax"]), "%.1f right after, %.1f today" % (F["h1"], F["today"])])
row(t, ["Coolant temperature, °C {head}", "%.1f to %.1f" % tuple(F["supply0"]), "%.1f to %.1f" % tuple(F["supply1"])])
row(t, ["Head at the end of a run, °C {head}", "%.1f to %.1f" % tuple(T["t0"]), "%.1f to %.1f" % (min(float(h["head"]) for h in since), T["tmax"])])
row(t, ["Correlation of Y with the head temperature {corr}", "%.2f" % T["r0"], "%.2f (X: %s)" % (T["r1"], sg(T["rx"], 2))])
row(t, ["Holes outside the limit, repairs included", "0 of %d" % T["n0"], "%d of %d {hot}. Repairs: 6 of 15 {repair}" % (T["hot_rej"], T["n1"])])
gap()
para("**Came back clean:** steel lot {lots}, spindle load {load}, tool T14 {t14new}, shift once the heat is counted {shift}, KMG 1 {kf}, coolant temperature {head}.")
para("**Could not be checked:** operator (no names in the files), temperature of the hall (not recorded), pressure at the filter {gauge}, and the exact minute in which the seat hole is bored {runend}.")

para("Sources: each statement, its file, and what stands there", "Heading 2")
p = para("Files that begin with a date are in the folder \u201cMeasuring room\u201d; their numbers stand in the line \u201cPosition Aufnahmebohrung Y\u201d. \u201cCNC 3 log\u201d means the files IT/BAZ3_LOG_2026_KW41 to KW47.csv, quoted with their own clock. \u201c\u2026\u201d marks words left out. ", size=9)
r = p.add_run("Slanted text"); r.italic = True; r.font.size = Pt(9)
A.rich(p, " is computed, counted or searched by program, not quoted. The programs and their printouts are in the folder \u201cscratch\u201d.", 9)
ns, nr = A.sources(ST, [0.85, 5.6, 4.9, 5.65])

cp = doc.core_properties; cp.title = "8D report: seat hole out of position, CNC 3 (draft)"; cp.author = "Draft by Claude for S. Berger, Quality"; cp.last_modified_by = ""; cp.subject = "Seat hole, Y position, CNC 3 (BAZ3)"; cp.comments = ""; cp.keywords = ""; cp.created = cp.modified = dt.datetime(2026, 11, 20, 14, 0)
doc.save(OUT)
print("written:", OUT); print("form taken from:", D8, "| headings kept:", len(heads)); print("statements:", ns, "| lines in the source table:", nr, "| quotes looked up and found:", W.found[0])
