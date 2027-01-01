"""Builds the defect report (Word) from the case files.
Run: python3 07_build_report.py | tee 07_build_report.txt     (needs 01, 03 and 05 run before)
- every number in the text is computed here from the files, none is typed
- every quote in the source table is looked up in its file; the program stops if one is not there"""
import csv, re, os, subprocess, datetime as dt, collections, json
import openpyxl, docx
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

B = "/srv/cases/holes/CNC3_holes/"; S = "/srv/cases/holes/scratch/"
OUT = "/srv/cases/holes/scratch/Defect-report_CNC3_seat-hole_DRAFT_as_checked.docx"
LIM, ERR = .025, .002                      # limit on every report; error of KMG 1 (What_people_said.md)
E = 1e-7
num = lambda s: float(s.replace(",", "."))
sg = lambda v: ("+%.3f" % v if v > 0 else "0.000" if v == 0 else "\u2212%.3f" % -v)

# ---------------------------------------------------------------- data
rep = list(csv.DictReader(open(S + "measurements.csv", encoding="utf-8")))
for r in rep: r["t"] = dt.datetime.strptime(r["date"], "%d.%m.%Y %H:%M"); r["y"] = num(r["Y"]); r["repair"] = int(r["repair"])
rep.sort(key=lambda r: r["t"])
runs = [u for u in csv.DictReader(open(S + "runs.csv")) if u["prg"]]
pname = lambda prg: prg[:2] + "-" + prg[2:6]
op20 = collections.OrderedDict((pname(u["prg"]), u) for u in runs if u["prg"].endswith("_OP20"))
narun = collections.Counter(pname(u["prg"]) for u in runs if u["prg"].endswith("_NA"))
coois = {c["Zeichnung"]: c for c in csv.DictReader(open(B + "Planning/COOIS_FAUF_EXPORT.csv", encoding="latin-1", newline=""), delimiter=";")}
order = lambda p: coois[p]["Auftrag"].lstrip("0")
mb = list(csv.DictReader(open(B + "Logistics/MB51_Materialbelege.csv", encoding="latin-1", newline=""), delimiter=";"))
lot = {m["Auftrag/Kostenstelle"].lstrip("0"): m["Charge"] for m in mb if m["BwA"] == "261"}
qmrows = [r for r in openpyxl.load_workbook(B + "Quality/QM-Meldungen_2026.xlsx").active.iter_rows(min_row=2, values_only=True)]
qm = {r[3]: r for r in qmrows if "Bohrungslage" in (r[4] or "")}
WRONG = {"DH-3364": "DH-3346", "WK-4682": "WK-4628"}      # two reports carry a wrong number (04_cross_check.txt, part 2)

first = [r for r in rep if not r["repair"]]; again = collections.defaultdict(list)
for r in rep:
    if r["repair"]: again[r["part"]].append(r)
cnc = [r for r in first if WRONG.get(r["part"], r["part"]) in op20]
kf = [r for r in first if r["part"].startswith("KF")]
d1, d2 = dt.datetime(2026, 11, 2), dt.datetime(2026, 11, 9)
octo = [r for r in cnc if r["t"] < d1]; w45 = [r for r in cnc if d1 <= r["t"] < d2]; late = [r for r in cnc if r["t"] >= d2]
omin, omax = min(octo, key=lambda r: r["y"]), max(octo, key=lambda r: r["y"])
w45hi = [r for r in w45 if r["y"] > omax["y"] + E]; w45lo = [r for r in w45 if r not in w45hi]
rej = [r for r in cnc if abs(r["y"]) > LIM + E]; ok_late = [r for r in late if r not in rej]
assert all(r["y"] > 0 for r in rej) and all(r in late for r in rej) and {r["part"] for r in rej} == set(qm)
assert w45hi[0]["part"] == "WK-4609" and cnc.index(w45hi[0]) == len(octo)     # first part above October
rejlo, rejhi = min(rej, key=lambda r: r["y"]), max(rej, key=lambda r: r["y"])
clearly = [r for r in rej if r["y"] - ERR > LIM + E]
nas = [r for r in rep if r["repair"]]; nas_out = [r for r in nas if abs(r["y"]) > LIM + E]

# groups: every part bored on CNC 3 from WK-4609 on
names = list(op20); window = names[names.index("WK-4609"):]
G = collections.OrderedDict((k, []) for k in ("out", "unmeasured_repair", "unmeasured", "number", "near", "near_repair", "repaired", "good"))
byp = {r["part"]: r for r in first}
last_y = {}
for p in window:
    real = {v: k for k, v in WRONG.items()}.get(p, p); r = byp.get(real)
    if r is None: G["unmeasured"].append(p); continue
    seq = [r] + again[p]; last_y[p] = seq[-1]["y"]
    if r in rej:
        if narun[p] > len(again[p]): G["unmeasured_repair"].append(p)
        elif abs(seq[-1]["y"]) > LIM + E: G["out"].append(p)
        elif seq[-1]["y"] > LIM - ERR + E: G["near_repair"].append(p)
        else: G["repaired"].append(p)
    elif real != p: G["number"].append(p)
    elif r["y"] > LIM - ERR + E: G["near"].append(p)
    else: G["good"].append(p)
G["near"].sort(key=lambda p: -last_y[p])
doubt = G["out"] + G["unmeasured_repair"] + G["unmeasured"] + G["number"] + G["near"][:1] + G["near_repair"] + G["near"][1:]
status = {p: {"RÜCK GLFT": "finished", "FREI TRÜC": "open"}[coois[p]["Systemstatus"]] for p in window}
d_open = [p for p in doubt if status[p] == "open"]; d_fin = [p for p in doubt if status[p] == "finished"]
assert len(window) == sum(map(len, G.values())) and len(window) == len(doubt) + len(G["repaired"]) + len(G["good"])
assert all(status[p] == "finished" for p in G["repaired"])
fin14 = d_fin + G["repaired"]
lots = collections.OrderedDict((l, [r["part"] for r in rej if lot[order(r["part"])] == l]) for l in ("S-2611", "S-2588"))
noorder = [r for r in rep if not r["order"]]
near5 = G["near"][:1] + G["near_repair"] + G["near"][1:]

# ---------------------------------------------------------------- quotes: read the file, find the words
nb = lambda x: re.sub(r"\b(WK|DH|KF|FA|S)-(\d{4})", "\\1\u2011\\2", x)      # part number that must not split at the line end
cache = {}
def lines(path):
    if path not in cache:
        p = B + path; e = p.rsplit(".", 1)[-1]
        if e == "pdf": t = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True, check=True).stdout.splitlines()
        elif e == "xlsx": t = [" | ".join("" if c is None else str(c) for c in r) for r in openpyxl.load_workbook(p).active.iter_rows(values_only=True)]
        elif e == "docx": t = [x.text for x in docx.Document(p).paragraphs]
        elif e == "eml":
            import email, email.policy; m = email.message_from_bytes(open(p, "rb").read(), policy=email.policy.default); t = [" ".join(m.get_content().split())]
        else:
            raw = open(p, "rb").read()
            try: t = raw.decode("utf-8").splitlines()
            except UnicodeDecodeError: t = raw.decode("latin-1").splitlines()
        cache[path] = [" ".join(x.split()) for x in t]
    return cache[path]
checked = 0
def quote(path, q, ctx=None):
    """q may hold ' … ' for words left out; all pieces must stand in one line, in this order."""
    global checked
    for l in lines(path):
        if ctx and ctx not in l: continue
        pos = 0
        for piece in q.split(" … "):
            i = l.find(piece, pos)
            if i < 0: break
            pos = i + len(piece)
        else: checked += 1; return q
    raise SystemExit("quote not found: %s | %s" % (path, q))
MR = "Measuring room/"
def Y(r, note=""):                       # one measuring report: the line of the Y position
    return (r["file"], quote(MR + r["file"], "%s %s" % (r["Y"], r["Y_verdict"]), "Position Aufnahmebohrung Y") + note, False)
def full(r, line, ax, note):             # the whole line of another measured feature
    return (r["file"], quote(MR + r["file"], "%s %s %s %s %s" % (line, r[ax + "_nom"], r[ax + "_tol"], r[ax], r[ax + "_verdict"])) + note, False)
def Q(path, *qs, ctx=None): return (path, "; ".join(quote(MR + path if re.match(r"\d{8}_", path) else path, q, ctx) for q in qs), False)
def N(where, words): return (where, words, True)         # counted or searched, not a quote
def reports(rr): return nb(", ".join(r["part"] for r in rr))
def values(rr): return "; ".join(quote(MR + r["file"], "%s %s" % (r["Y"], r["Y_verdict"]), "Position Aufnahmebohrung Y").split()[0] for r in rr)

SAID = "What_people_said.md"; PLAN = "Planning/COOIS_FAUF_EXPORT.csv"; BOOK = "Logistics/MB51_Materialbelege.csv"
QML = "Quality/QM-Meldungen_2026.xlsx"; D8 = "Quality/8D-2024-017_Werkzeugkopf_Bohrungslage.docx"
LOG = lambda kw: "IT/BAZ3_LOG_2026_KW%d.csv" % kw
f = {r["file"]: r for r in rep}
xs = sorted(rep, key=lambda r: num(r["X"])); ds = sorted(rep, key=lambda r: num(r["D"]))
kfs = sorted(kf, key=lambda r: r["y"])
lastlog = lines(LOG(47))[-1]; assert lastlog.startswith("20.11.2026 15:06:00;WK4639_OP20;2;")
for r in first:                                            # the limit is the same on all reports
    assert (r["X_tol"], r["Y_tol"], r["D_tol"]) == ("± 0,025", "± 0,025", "+0,030 / 0")
for p in fin14: quote(PLAN, "%s … RÜCK GLFT" % p)
for p in d_open: quote(PLAN, "%s … FREI TRÜC" % p)
for l, pp in lots.items():
    for p in pp: quote(BOOK, "%s … %s" % (l, order(p)))
for p in window: assert any((";" + p.replace("-", "") + "_OP20;") in x for k in (44, 45, 46, 47) for x in lines(LOG(k)))
assert not any(";KF" in x for k in range(41, 48) for x in lines(LOG(k)))
assert {m["BwA"] for m in mb} == {"101", "201", "261"}
on = lambda pp: ", ".join(order(p) for p in pp)
seq = lambda p: " and ".join(sg(r["y"]) for r in again[p])

plan = lambda *pp: Q(PLAN, *["%s;%s;%s" % (coois[p]["Auftrag"], coois[p]["Materialkurztext"], p) for p in pp])
ST = {}
ST["only"] = ("The measuring reports show only the seat hole: position in X, position in Y, diameter.", lambda: [Q(rej[0]["file"], "Position Aufnahmebohrung X", "Position Aufnahmebohrung Y", "Durchmesser Aufnahmebohrung"), N("Measuring room, all files", "checked: no other measured line on any of the %d reports" % len(rep))])
ST["steel"] = ("Purchasing suspects the new steel lot S-2611.", lambda: [Q(SAID, "It is the steel again, as in 2024. The new lot S-2611 came in just before it began.")])
ST["hole"] = ("The seat hole is 60 mm wide and sits on die heads (WK) and mandrel holders (DH).", lambda: [Q(SAID, "seat hole, 60 mm wide, on die heads (WK) and mandrel holders (DH)")])
ST["machine"] = ("CNC 3 is the machine that the files call BAZ3: note 7041 comes there since the beginning of November.", lambda: [Q(SAID, "CNC 3, late shift … Since the beginning of November note 7041 comes again and again"), Q("IT/MELDUNGEN_BAZ3_EXPORT.txt", "BAZ3 MELDEARCHIV", "20261102 113833 7041 HINWEIS")])
ST["first"] = ("The first reject is WK-4623, measured on 9 November 2026 at 17:18 on KMG 1 by TK.", lambda: [Q(rej[0]["file"], "Messprotokoll KMG 1", "WK-4623 Datum 09.11.2026 17:18", "Prüfer TK", "n.i.O., Teil gesperrt")])
ST["data"] = ("There are %d measuring reports, from 5 October to 20 November: %d first measurements and %d after a repair." % (len(rep), len(first), len(nas)), lambda: [Q(rep[0]["file"], "05.10.2026 06:06"), Q(rep[-1]["file"], "20.11.2026 10:31"), Q(SAID, "A repaired part gets _NA in its file name."), N("Measuring room, all files", "counted: %d files, %d with _NA in the name" % (len(rep), len(nas)))])
ST["fail"] = ("%d parts failed the first measurement since 9 November: %s to %s mm in Y, all on the plus side." % (len(rej), sg(rejlo["y"]), sg(rejhi["y"])), lambda: [Y(rejlo, " (lowest)"), Y(rejhi, " (highest)"), N(QML, "counted: %d lines with \u201cBohrungslage Y außer Tol.\u201d" % len(qm))])
ST["limit"] = ("The seat hole may be 0.025 mm off in X and in Y.", lambda: [Q(rej[0]["file"], "Position Aufnahmebohrung Y 0,000 ± 0,025"), N("Measuring room, all files", "checked: the same limit on all %d reports" % len(rep)), Q(SAID, "The drawing allows 0.025 mm in X and in Y.")])
ST["xd"] = ("X and the diameter were inside their limits in all %d reports." % len(rep), lambda: [full(xs[0], "Position Aufnahmebohrung X", "X", " (lowest)"), full(xs[-1], "Position Aufnahmebohrung X", "X", " (highest)"), full(ds[0], "Durchmesser Aufnahmebohrung", "D", " (smallest)"), full(ds[-1], "Durchmesser Aufnahmebohrung", "D", " (largest)")])
ST["october"] = ("Until 30 October all %d measured parts from CNC 3 lay between %s and %s mm in Y." % (len(octo), sg(omin["y"]), sg(omax["y"])), lambda: [Y(omin, " (lowest)"), Y(omax, " (highest)"), N("Measuring room and the CNC 3 log", "counted: %d parts with a first measurement up to 30.10.2026 and a run in the log; report DH-3364 counted as DH-3346" % len(octo))])
ST["w45"] = ("From 2 to 6 November %d of %d parts lay above %s mm. All %d were inside the limit." % (len(w45hi), len(w45), sg(omax["y"]), len(w45)), lambda: [N("Reports of 2 to 6 November: " + reports(w45hi), values(w45hi)), N("Reports of 2 to 6 November: " + reports(w45lo), values(w45lo))])
ST["late"] = ("Since 9 November %d of %d parts failed the first measurement." % (len(rej), len(late)), lambda: [N("The %d rejected parts" % len(rej), "see their own lines in this table"), N("The %d others: %s" % (len(ok_late), reports(ok_late)), values(ok_late) + "; report WK-4682 counted as WK-4628")])
ST["repair"] = ("Repairs are bored on CNC 3 too. %d of %d measurements after a repair were outside again." % (len(nas_out), len(nas)), lambda: [Q(LOG(46), "10.11.2026 07:12:00;WK4623_NA;2"), N("%d reports with _NA in the name" % len(nas), "%d x n.i.O.: %s" % (len(nas_out), nb(", ".join(r["file"][9:-4] for r in nas_out))))])
ST["kmg"] = ("The measuring room says: KMG 1 was checked on 13 November and is right to within 0.002 mm.", lambda: [Q(SAID, "Our machine KMG 1 was checked on 13 November and is right to within 0.002 mm.")])
ST["clearly"] = ("%d of the %d rejected parts are still outside even if KMG 1 is off by the full 0.002 mm." % (len(clearly), len(rej)), lambda: [Y(min(clearly, key=lambda r: r["y"]), " (lowest of the %d)" % len(clearly))])
ST["kf"] = ("Head flanges (KF) have the same hole and limit but do not run on CNC 3. KMG 1 measured %d of them, none above %s mm in Y." % (len(kf), sg(kfs[-1]["y"])), lambda: [Y(kfs[-1], " (highest)"), Y(kfs[0], " (lowest)"), N("IT/BAZ3_LOG_2026_KW41 to KW47.csv", "searched: no program name that starts with KF")])
for r in rej:
    p = r["part"]; tail = {"out": " Blocked.", "unmeasured_repair": " Repaired today, not measured again.", "near_repair": "", "repaired": ""}[next(k for k, v in G.items() if p in v)]
    text = "%s: %s mm." % (p, sg(r["y"])) + (" After repair %s." % seq(p) if again[p] else "") + tail
    def src(r=r, p=p):
        s = [Y(r)] + [Y(x) for x in again[p]]
        if p == "WK-4488": s += [Q(LOG(47), "20.11.2026 11:42:00;WK4488_NA;2"), N("Measuring room, all files", "searched: no file WK-4488_NA")]
        return s + [Q(QML, "%s | %s | FA-%s | %s … %s%s" % (qm[p][0], qm[p][1], order(p), p, qm[p][5], " | gesperrt, Entscheidung offen" if p in G["out"] else ""))]
    ST[p] = (text, src)
ST["nodraw"] = ("The drawings are not in the folder.", lambda: [N("All folders", "searched: no drawing file, no revision named")])
ST["near"] = ("%s passed with %s and %s mm. That is inside the limit by less than 0.002 mm." % (", ".join(G["near"][:-1]) + " and " + G["near"][-1], ", ".join(sg(last_y[p]) for p in G["near"][:-1]), sg(last_y[G["near"][-1]])), lambda: [Y(byp[p]) for p in G["near"]] + [plan(*G["near"])])
ST["DH-3370"] = ("DH-3370 was bored by this morning. It has no measuring report.", lambda: [Q(LOG(47), "20.11.2026 09:39:00;DH3370_OP20;2"), N("Measuring room, all files", "searched: no report DH-3370"), plan("DH-3370")])
ST["WK-4639"] = ("WK-4639 is on CNC 3 now. It has no measuring report.", lambda: [Q(LOG(47), "20.11.2026 15:06:00;WK4639_OP20;2"), N("Measuring room, all files", "searched: no report WK-4639"), plan("WK-4639")])
ST["WK-4628"] = ("WK-4628 was bored on CNC 3 but has no report. A report of 13 November names WK-4682, has no order number and shows 0.000 mm. Planning has no WK-4682.", lambda: [Q(LOG(46), "13.11.2026 08:47:00;WK4628_OP20;2"), Q("20261113_WK-4682.pdf", "WK-4682 Datum 13.11.2026 13:49", "Werkzeugkopf FA-Nr."), Y(f["20261113_WK-4682.pdf"]), plan("WK-4628"), N(PLAN, "searched: no line with WK-4682")])
ST["bush"] = ("The repair: bore out, set a bushing, bore to size again. No release for it is in the folder.", lambda: [Q(QML, "QM-26-307 … aufbohren, Buchse setzen, neu fertigbohren"), N("All folders", "searched for \u201cFreigabe\u201d and similar words: nothing found")])
good5 = [r for r in ok_late if r["part"] in G["good"]]
ST["good"] = ("%d more parts were measured inside the limit, with more than 0.002 mm to spare." % len(G["good"]), lambda: [N("The %d reports of 2 to 6 November" % len(w45), "highest value " + max(values(w45).split("; "))), N("Reports %s" % reports(good5), values(good5))])
assert len(w45) + len(good5) == len(G["good"])
ST["count"] = ("%d parts were bored on CNC 3 from WK-4609 until now. WK-4609, bored on 30 October and measured on 2 November, is the first above the October values." % len(window), lambda: [Q(LOG(44), "30.10.2026 15:07:00;WK4609_OP20;2"), Q(w45hi[0]["file"], "02.11.2026 10:01"), Y(w45hi[0]), N("IT/BAZ3_LOG_2026_KW44 to KW47.csv", "counted: %d program names from WK4609_OP20 to WK4639_OP20" % len(window))])
ST["assume"] = ("Assumption: whatever moves the hole sits at CNC 3 and can hit every part bored there.", lambda: [N("None", "an assumption, no file says it")])
ST["lots"] = ("%d of the %d rejected parts are from steel lot S-2611, %d from the older lot S-2588." % (len(lots["S-2611"]), len(rej), len(lots["S-2588"])), lambda: [N(BOOK, "S-2611 in the lines of orders " + on(lots["S-2611"])), N(BOOK, "S-2588 in the lines of orders " + on(lots["S-2588"])), Q(BOOK, "17.08.2026 … S-2588;160,000", "27.10.2026 … S-2611;120,000")])
ST["status"] = ("%d parts are booked as finished: %d in doubt and the %d repaired ones. The other %d in doubt are open." % (len(fin14), len(d_fin), len(G["repaired"]), len(d_open)), lambda: [N(PLAN, "RÜCK GLFT in the lines " + ", ".join(fin14)), N(PLAN, "FREI TRÜC in the lines " + ", ".join(d_open))])
ST["nodel"] = ("No delivery papers are in the folder. The booking export shows no goods sent out.", lambda: [N(BOOK, "column BwA holds only 101, 201 and 261"), N("All folders", "searched for \u201cLieferschein\u201d, \u201cVersand\u201d and similar words: nothing found")])
ST["h24"] = ("In April and May 2024 four die heads from BAZ3 had the same hole out of position. It scattered in X and in Y, up to 0.041 mm. The cause given was hard spots in steel lot S-2307: 281 to 352 HB, allowed 280 to 325 HB.", lambda: [Q(D8, "Werkzeugkopf, Position Aufnahmebohrung außer Toleranz (4 Teile). Zeitraum: April bis Mai 2024. Maschine: BAZ3.", "Bohrungslage streut in X und Y, bis 0,041 mm.", "Härte Charge S-2307 zwischen 281 und 352 HB (Spezifikation 280 bis 325 HB)")])
ST["hb"] = ("For lot S-2611 the forge reports 296 to 309 HB, inside that range.", lambda: [Q("Purchasing/20261116_1033_012.eml", "Charge S-2611: 12 Stück geprüft, 296 bis 309 HB.")])
ST["h24d"] = ("Since 2024 goods-in must check the hardness of 3 pieces per lot. No such check for S-2611 is in the folder.", lambda: [Q(D8, "Wareneingang prüft Härte an 3 Stück je Charge."), N("All folders", "searched for \u201cWareneingang\u201d and \u201cHärte\u201d: only the 8D and two mails with the forge")])
ST["form"] = ("No company form for defect reports is in the folder.", lambda: [N("Quality, all files", "searched: only the 8D of 2024 and the quality list of 2026")])
ST["3364"] = ("The report DH-3364 of 16 October belongs to DH-3346: it carries that part's order number.", lambda: [Q("20261016_DH-3364.pdf", "DH-3364 Datum 16.10.2026 18:43", "FA-204590"), Q(PLAN, "000000204590;Dornhalter;DH-3346")])
ST["noord"] = ("%d of the %d reports carry no order number." % (len(noorder), len(rep)), lambda: [N("Measuring room, all files", "counted: field \u201cFA-Nr.\u201d empty on %d reports" % len(noorder)), Q(noorder[0]["file"], "WK-4574 Datum 06.10.2026 20:54") if noorder[0]["part"] == "WK-4574" else N("", "")])
ST["clock"] = ("The clock of CNC 3 is about one hour ahead: its log already ends at 15:06 today.", lambda: [Q(LOG(47), "20.11.2026 15:06:00;WK4639_OP20;2")])

# ---------------------------------------------------------------- Word helpers
INK, MUTE, HEAD, LINE = RGBColor(0x1A, 0x1D, 0x21), RGBColor(0x5A, 0x62, 0x6B), RGBColor(0x1F, 0x3A, 0x5F), "C3C9D0"
doc = Document()
sec = doc.sections[0]; sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2); sec.top_margin, sec.bottom_margin = Cm(2), Cm(1.8)
def style(name, size, bold=False, color=INK, before=0, after=0, keep=False, line=1.1):
    st = doc.styles[name]; st.font.name = "Arial"; st.font.size = Pt(size); st.font.bold = bold; st.font.italic = False; st.font.color.rgb = color
    rf = st.element.get_or_add_rPr().get_or_add_rFonts()
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), "Arial")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"): rf.attrib.pop(qn(a), None)
    pf = st.paragraph_format; pf.space_before, pf.space_after, pf.keep_with_next, pf.line_spacing = Pt(before), Pt(after), keep, line
style("Normal", 10.5, after=5, line=1.15); style("Title", 19, True, HEAD, 0, 3, True, 1.05); style("Heading 1", 13, True, HEAD, 15, 5, True); style("Heading 2", 10.5, True, INK, 9, 3, True)
style("List Bullet", 10.5, after=3.5, line=1.15); style("List Number", 10.5, after=3.5, line=1.15); style("Caption", 9, False, MUTE, 2, 8)
pb = doc.styles["Title"].element.pPr.find(qn("w:pBdr"))
if pb is not None: doc.styles["Title"].element.pPr.remove(pb)

for e in list(doc.styles["Title"].element.rPr):
    if e.tag in (qn("w:spacing"), qn("w:kern")): doc.styles["Title"].element.rPr.remove(e)
se = doc.settings.element
before = {qn("w:" + x) for x in ("writeProtection", "view", "zoom", "removePersonalInformation", "removeDateAndTime", "doNotDisplayPageBoundaries", "displayBackgroundShape", "printPostScriptOverText", "printFractionalCharacterWidth", "printFormsData", "embedTrueTypeFonts", "embedSystemFonts", "saveSubsetFonts", "saveFormsData", "mirrorMargins", "alignBordersAndEdges", "bordersDoNotSurroundHeader", "bordersDoNotSurroundFooter", "gutterAtTop")}
at = max([i for i, e in enumerate(se) if e.tag in before] + [-1]) + 1
for k, tag in enumerate(("w:hideSpellingErrors", "w:hideGrammaticalErrors")): se.insert(at + k, OxmlElement(tag))

nums = collections.OrderedDict()
def ref(p, key, size):
    n = nums.setdefault(key, len(nums) + 1)
    h = OxmlElement("w:hyperlink"); h.set(qn("w:anchor"), "src%d" % n); h.set(qn("w:history"), "1")
    r = p.add_run("[%d]" % n); r.font.size = Pt(size); r.font.color.rgb = MUTE; r.font.bold = False
    p._p.remove(r._r); h.append(r._r); p._p.append(h)
def put(p, text):
    r = p.add_run()
    for i, piece in enumerate(text.split("\u2011")):
        if i: r._r.append(OxmlElement("w:noBreakHyphen"))
        for part in re.split(r"([\t\n])", piece):
            if part in ("\t", "\n"): r._r.append(OxmlElement("w:tab" if part == "\t" else "w:br"))
            elif part: r.add_text(part)
    return r
def rich(p, text, size=None, bold=False, color=None):
    """**bold** and {key} for a source number"""
    for tok in re.split(r"(\*\*.+?\*\*|\{[^}]+\})", text):
        if not tok: continue
        if tok[0] == "{": ref(p, tok[1:-1], (size or 10.5) - 2); continue
        r = put(p, tok.strip("*") if tok.startswith("**") else tok); r.bold = True if (bold or tok.startswith("**")) else None
        if size: r.font.size = Pt(size)
        if color is not None: r.font.color.rgb = color
    return p
para = lambda t, st="Normal", **k: rich(doc.add_paragraph(style=st), t, **k)
def shade(cell, hexcol):
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hexcol); cell._tc.get_or_add_tcPr().append(s)
def table(widths, header=None, size=9, pad=40):
    t = doc.add_table(rows=0, cols=len(widths)); t.alignment = WD_TABLE_ALIGNMENT.LEFT; t.autofit = False
    pr = t._tbl.tblPr
    for tag in ("w:tblW", "w:tblBorders", "w:tblCellMar"):
        e = pr.find(qn(tag))
        if e is not None: pr.remove(e)
    w = OxmlElement("w:tblW"); w.set(qn("w:w"), str(int(sum(widths) * 567))); w.set(qn("w:type"), "dxa")
    b = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        x = OxmlElement("w:" + side); x.set(qn("w:val"), "single" if side not in ("left", "right", "insideV") else "nil"); x.set(qn("w:sz"), "4"); x.set(qn("w:space"), "0"); x.set(qn("w:color"), LINE); b.append(x)
    m = OxmlElement("w:tblCellMar")
    for side, v in (("top", pad), ("left", 70), ("bottom", pad), ("right", 70)):
        x = OxmlElement("w:" + side); x.set(qn("w:w"), str(v)); x.set(qn("w:type"), "dxa"); m.append(x)
    lay = pr.find(qn("w:tblLayout"))
    if lay is None: lay = OxmlElement("w:tblLayout")
    else: pr.remove(lay)
    lay.set(qn("w:type"), "fixed")
    st = pr.find(qn("w:tblStyle")); jc = pr.find(qn("w:jc")); look = pr.find(qn("w:tblLook"))
    for e in list(pr): pr.remove(e)
    for e in (st, w, jc, b, lay, m, look):
        if e is not None: pr.append(e)
    for gc, wd in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths): gc.set(qn("w:w"), str(int(wd * 567)))
    t._w, t._size = widths, size
    if header:
        r = row(t, header, bold=True, fill="E9EDF2"); h = OxmlElement("w:tblHeader"); r._tr.get_or_add_trPr().append(h)
        for c in r.cells: c.paragraphs[0].paragraph_format.keep_with_next = True
    return t
def row(t, cells, bold=False, fill=None, keep=False, italic=()):
    r = t.add_row(); cs = OxmlElement("w:cantSplit"); r._tr.get_or_add_trPr().append(cs)
    for i, (c, text) in enumerate(zip(r.cells, cells)):
        c.width = Cm(t._w[i]); p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.05; p.paragraph_format.keep_with_next = keep
        if text is not None: rich(p, text, t._size, bold)
        if i in italic:
            for run in p.runs: run.italic = True
        if fill: shade(c, fill)
    return r
def gap(pt=6): p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = Pt(pt); return p

# header and footer
hp = sec.header.paragraphs[0]; hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT; rich(hp, "**DRAFT**, not approved", 8.5, color=MUTE)
fp = sec.footer.paragraphs[0]; rich(fp, "Defect report, seat hole, CNC 3. Draft of 20 November 2026. Page ", 8.5, color=MUTE)
def field(p, code):
    for typ, txt in (("begin", None), (None, code), ("separate", None), ("t", "1"), ("end", None)):
        r = p.add_run(); r.font.size = Pt(8.5); r.font.color.rgb = MUTE
        if typ in ("begin", "separate", "end"): x = OxmlElement("w:fldChar"); x.set(qn("w:fldCharType"), typ)
        elif typ == "t": x = OxmlElement("w:t"); x.text = txt
        else: x = OxmlElement("w:instrText"); x.set(qn("xml:space"), "preserve"); x.text = " %s " % txt
        r._r.append(x)
field(fp, "PAGE"); rich(fp, " of ", 8.5, color=MUTE); field(fp, "NUMPAGES")

# ---------------------------------------------------------------- the report
para("Defect report: seat hole out of position, CNC 3", "Title")
para("Draft of 20 November 2026, 14:00, for S. Berger, Quality, to check. Numbers in brackets lead to the source table at the end.", color=MUTE)
t = table([4.1, 12.9], size=9.5)
qn_all = [qm[r["part"]][0] for r in rej]
for a, b_ in (("Report number", "To be given by Quality. Covers " + ", ".join([qn_all[0]] + ["\u2011" + q[-3:] for q in qn_all[1:]]) + " {fail}"),
              ("Parts and hole", "Die heads (WK), mandrel holders (DH); seat hole (Aufnahmebohrung), 60 mm {hole}"),
              ("Machine", "CNC 3, called BAZ3 in the files {machine}"),
              ("First reject", "WK-4623, measured 9 November 2026, 17:18, on KMG 1 by TK {first}"),
              ("Data", "%d measuring reports, 5 October to 20 November 2026 {data}" % len(rep)),
              ("Checked and approved", "Name:\tDate:")):
    row(t, ["**%s**" % a, b_]).cells[1].paragraphs[0].paragraph_format.tab_stops.add_tab_stop(Cm(6.5))

para("In short", "Heading 1")
para("**Measured:** since 9 November %d parts failed the first measurement. The hole sits %.3f to %.3f mm off in Y, always on the plus side {fail}." % (len(rej), rejlo["y"], rejhi["y"]), "List Bullet")
para("**Limit:** the hole may be 0.025 mm off in X and in Y {limit}. Only Y breaks this limit {xd}.", "List Bullet")
para("**In doubt:** %d parts. Order still open: %s. Already booked as finished: %s {status}. Table 2 gives the reasons." % (len(doubt), nb(", ".join(d_open)), nb(", ".join(d_fin))), "List Bullet")
para("**Start:** the holes sat higher in Y from 2 November, a week before the first reject, but still inside the limit {w45}.", "List Bullet")

para("1  What was measured", "Heading 1")
p = doc.add_paragraph(); p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(0)
pic = p.add_run().add_picture(S + "chart_y_position.png", width=Cm(17))
dp = pic._inline.docPr; dp.set("name", "Chart Y position"); dp.set("descr", "Y position of the seat hole for %d parts from CNC 3, 5 October to 20 November 2026. Until 30 October between %s and %s mm, from 2 November higher, from 9 November %d parts above the limit of +0.025 mm." % (len(cnc), sg(omin["y"]), sg(omax["y"]), len(rej)))
para("Figure 1: each point is one part from CNC 3, its first measurement on KMG 1.", "Caption")
para("Until 30 October all %d measured parts from CNC 3 lay between %s and %s mm in Y {october}." % (len(octo), sg(omin["y"]), sg(omax["y"])), "List Bullet")
para("From 2 to 6 November %d of %d parts lay above %s mm. All %d were inside the limit {w45}." % (len(w45hi), len(w45), sg(omax["y"]), len(w45)), "List Bullet")
para("Since 9 November %d of %d parts failed the first measurement {late}." % (len(rej), len(late)), "List Bullet")
para("Repairs are bored on CNC 3 too: %d of %d measurements after a repair were outside again {repair}." % (len(nas_out), len(nas)), "List Bullet")
para("The measuring room says that KMG 1 is right to within 0.002 mm {kmg}. Even if it is off by that much, %d of the %d rejected parts are still outside {clearly}." % (len(clearly), len(rej)), "List Bullet")
para("Head flanges (KF) have the same hole and limit but do not run on CNC 3. KMG 1 measured %d of them, none above %s mm {kf}." % (len(kf), sg(kfs[-1]["y"])), "List Bullet")

para("Table 1: the %d rejected parts. Y in mm, limit ±0.025" % len(rej), "Heading 2")
t = table([1.75, 2.0, 1.65, 2.1, 1.75, 1.4, 2.5, 3.0, 0.85], ["Part", "Order", "Lot {lots}", "QM number", "Measured", "First Y", "After repair", "Today", "No."])
today = {"out": "**outside, blocked**", "unmeasured_repair": "**not measured yet**", "near_repair": "exactly at the limit", "repaired": "inside"}
for r in rej:
    p_ = r["part"]; g = next(k for k, v in G.items() if p_ in v)
    row(t, [p_, "FA-" + order(p_), lot[order(p_)], qm[p_][0], "%d Nov" % r["t"].day, sg(r["y"]), ", ".join(sg(x["y"]) for x in again[p_]) or "repaired today", today[g], "{%s}" % p_])

para("2  Which limit it breaks", "Heading 1")
para("Position of the seat hole in Y, limit ±0.025 mm. It stands on every measuring report (\u201cPosition Aufnahmebohrung Y\u201d) and in the notes of S. Berger {limit}. X and the diameter were inside their limits in all %d reports {xd}." % len(rep))
para("The drawings themselves are not in the folder {nodraw}. So the limit could not be compared with them, and their revision is not known. This gap has to be closed before approval.")

para("3  Which parts are in doubt", "Heading 1")
para("Table 2: the %d parts in doubt. Y in mm" % len(doubt), "Heading 2")
t = table([1.75, 2.0, 1.5, 8.1, 2.8, 0.85], ["Part", "Order", "Last Y", "Why in doubt", "Order status {status}", "No."])
why = {}
for p_ in G["out"]: why[p_] = "Outside after two repairs. Blocked."
for p_ in G["unmeasured_repair"]: why[p_] = "Repaired today. Not measured again yet."
why["DH-3370"] = "Bored by this morning. No measuring report yet."; why["WK-4639"] = "On CNC 3 now. No measuring report yet."
why["WK-4628"] = "No report under this number. Report \u201cWK-4682\u201d (0.000 mm, no order number) is probably this part, with two digits swapped."
for p_ in G["near"]: d_ = round(LIM - last_y[p_], 3); why[p_] = "Passed, exactly at the limit." if d_ == 0 else "Passed, %.3f mm inside the limit." % d_
for p_ in G["near_repair"]: assert round(LIM - last_y[p_], 3) == 0; why[p_] = "Inside after repair, exactly at the limit."
for p_ in doubt:
    row(t, [p_, "FA-" + order(p_), "none" if p_ in G["unmeasured"] else "unclear" if p_ in G["number"] else sg(last_y[p_]), why[p_], status[p_], "{%s}" % ("near" if p_ in G["near"] else p_)])
gap()
para("The last %d are inside by less than 0.002 mm, and KMG 1 may be off by that much {kmg}. So they could be outside." % len(near5))
para("**Repaired and inside again:** %d parts: %s. Their position was measured and is good (table 1). The repair sets a bushing into the hole. No release for that is in the folder {bush}." % (len(G["repaired"]), nb(", ".join(G["repaired"]))))
para("**Not in doubt:** %d more parts from the same weeks. Each was measured inside the limit with more than 0.002 mm to spare {good}." % len(G["good"]))
para("Why these parts and no others", "Heading 2")
para("This report counts all %d parts bored on CNC 3 from WK-4609 until now: %d in doubt, %d repaired, %d not in doubt. WK-4609 was bored on 30 October and is the first part above the October values {count}." % (len(window), len(doubt), len(G["repaired"]), len(G["good"])), "List Bullet")
para("Assumption: whatever moves the hole sits at CNC 3 and can hit every part bored there {assume}. This report does not look for the cause.", "List Bullet")
para("Blocking one steel lot would not catch them all. Purchasing suspects lot S-2611 {steel}, but %d of the %d rejected parts are from the older lot S-2588 {lots}." % (len(lots["S-2588"]), len(rej)), "List Bullet")

para("4  Where the parts are, and first steps", "Heading 1")
t = table([3.1, 5.2, 6.0, 1.2, 1.5], ["Place", "Parts", "First step (proposal)", "When", "Who"])
row(t, ["Built in at a customer", "**Not checked.** No file shows it.", "If a part is with a customer: ask whether it is built in.", "today", ""])
row(t, ["At a customer", "**Not checked.** No delivery papers in the folder {nodel}.", "Ask Shipping: has any of the %d finished parts left the house?" % len(fin14), "today", ""])
row(t, ["On the way", "**Not checked.** Same reason.", "Same question. If yes, stop the delivery.", "today", ""])
row(t, ["In the shop, order open (FREI TRÜC)", "%d: %s {status}" % (len(d_open), nb(", ".join(d_open))), "Keep the first three blocked. Measure the other three before they move on. No more seat holes or repairs on CNC 3 until Quality decides.", "now", ""])
row(t, ["Booked as finished (RÜCK GLFT)", "%d: %d in doubt (table 2) and the %d repaired {status}" % (len(fin14), len(d_fin), len(G["repaired"])), "Find and tag them. None leaves the house.", "today", ""])

para("5  Seen before?", "Heading 1")
para("Yes. In April and May 2024 four die heads from BAZ3 had the same hole out of position {h24}.", "List Bullet")
para("It looked different: in 2024 the hole scattered in X and in Y {h24}. Now X is normal {xd} and Y goes one way only {fail}.", "List Bullet")
para("The cause given in 2024 was hard spots in the steel, up to 352 HB with 325 HB allowed {h24}. For lot S-2611 the forge reports 296 to 309 HB {hb}.", "List Bullet")
para("Whether the 2024 fix held cannot be said yet. It asks goods-in to check the hardness of 3 pieces per lot. No such check for S-2611 is in the folder {h24d}.", "List Bullet")

para("6  Questions before approval", "Heading 1")
para("Do the drawings of these parts say ±0.025 mm, and at which revision?", "List Number")
para("Has any of the %d finished parts left the house? If yes, the customer must be told, and the contract may set a deadline. No customer letter is written yet." % len(fin14), "List Number")
para("Which part did the measuring room measure on 13 November as WK-4682 {WK-4628}?", "List Number")
para("Are the %d parts at the limit accepted or measured again: %s?" % (len(near5), nb(", ".join(near5))), "List Number")
para("Is the repair with a bushing released for these parts?", "List Number")
para("Were other holes or faces machined in the same runs? They may have moved too. The reports show only the seat hole {only}.", "List Number")
para("Is there a company form for defect reports? None is in the folder {form}, so this is a plain layout.", "List Number")
para("To put right in the records", "Heading 2")
para("The report DH-3364 of 16 October belongs to DH-3346: it carries that part\u2019s order number {3364}.", "List Bullet")
para("%d of the %d measuring reports carry no order number {noord}." % (len(noorder), len(rep)), "List Bullet")
para("The clock of CNC 3 is about one hour ahead: its log already ends at 15:06 today {clock}. This report uses the log only for which part ran on which day.", "List Bullet")

para("Sources: each statement, its file, and what stands there", "Heading 1")
p = para("Files that begin with a date are in the folder \u201cMeasuring room\u201d. Their numbers stand in the line \u201cPosition Aufnahmebohrung Y\u201d, columns \u201cIstabweichung\u201d and \u201cBewertung\u201d, unless said otherwise. \u201c\u2026\u201d marks words left out. ", size=9)
r = p.add_run("Slanted text"); r.italic = True; r.font.size = Pt(9)
rich(p, " is counted or searched by program, not quoted. The programs and their printouts are in the folder \u201cscratch\u201d.", 9)
t = table([0.85, 5.0, 5.3, 5.85], ["No.", "Statement", "File", "Words or numbers there"], size=8.5, pad=28)
unused = [k for k in ST if k not in nums]
if unused: raise SystemExit("statements without a place in the text: %s" % unused)
bm = 0; nrows = 0
for key, n in nums.items():
    text, fn = ST[key]; src = fn()
    for i, (path, words, counted) in enumerate(src):
        r = row(t, [str(n) if i == 0 else None, nb(text) if i == 0 else None, path.replace("017_Werkzeugkopf", "017_\nWerkzeugkopf"), nb(words)], keep=i < len(src) - 1, italic=(3,) if counted else ()); nrows += 1
        for c in r.cells[:2]:
            vm = OxmlElement("w:vMerge")
            if len(src) > 1:
                if i == 0: vm.set(qn("w:val"), "restart")
                pr = c._tc.get_or_add_tcPr(); pr.insert(list(pr).index(pr.find(qn("w:tcW"))) + 1, vm)
        if i == 0:
            bs, be = OxmlElement("w:bookmarkStart"), OxmlElement("w:bookmarkEnd"); bm += 1
            for x in (bs, be): x.set(qn("w:id"), str(bm))
            bs.set(qn("w:name"), "src%d" % n); pp = r.cells[0].paragraphs[0]._p; pp.insert(1 if pp.pPr is not None else 0, bs); pp.append(be)

cp = doc.core_properties; cp.title = "Defect report: seat hole out of position on parts from CNC 3 (draft)"; cp.author = "Draft by Claude for S. Berger, Quality"; cp.last_modified_by = ""; cp.subject = "Seat hole, Y position, CNC 3 (BAZ3)"; cp.comments = ""; cp.created = cp.modified = dt.datetime(2026, 11, 20, 13, 0)
os.makedirs(os.path.dirname(OUT), exist_ok=True); doc.save(OUT)

# ---------------------------------------------------------------- what was computed
print("written:", OUT)
print("statements:", len(nums), "| lines in the source table:", nrows, "| quotes looked up and found:", checked)
print("rejected parts:", len(rej), [r["part"] for r in rej]); print("parts bored on CNC 3 from WK-4609 on:", len(window))
for k, v in G.items(): print("  %-18s %2d  %s" % (k, len(v), ", ".join(v)))
print("in doubt:", len(doubt), doubt); print("  open:", d_open); print("  finished:", d_fin); print("finished, in doubt or repaired:", len(fin14), fin14)
print("lots:", {k: len(v) for k, v in lots.items()}, "| reports without order number:", len(noorder), "| outside after repair:", len(nas_out), "of", len(nas))
json.dump(dict(rej=[r["part"] for r in rej], groups=G, doubt=doubt, d_open=d_open, d_fin=d_fin, fin14=fin14, window=window), open(S + "report_data.json", "w"), indent=1)
