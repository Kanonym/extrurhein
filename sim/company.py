"""The office around the shop floor: 15 departments, their SharePoint sites, mailboxes, plans and order sheets.

Everything hangs on the same simulated run as the plant files, so an order has one history: ordered, planned, bought,
released, made, late. Snapshot: Friday 20 Nov 2026, 14:00. Three differences are planted (see KEY at the end).
Names of people and companies are invented. Mail addresses end in .example, which nobody can own."""
import json, os, random, re, shutil, zipfile
from datetime import datetime, timedelta, date, timezone
from email.message import EmailMessage
from email.utils import format_datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import docx
from .clock import *
from .plant import *
from .docs import pdf, tab, P, fixzip, Spacer
from .papers import letter, drawing, form
from .records import CODE, wcsv
from . import unwritten
TO_ALL = "10"                                   # number of the mail to everybody among the mails of the plant export

DOM = "extrurhein.example"; SNAP = datetime(2026, 11, 20, 14, 0); LO = from_date(SHOW_FROM)
# key: English name, SharePoint sites, mailboxes, people, what they use besides SharePoint and mail
DEPTS = {
    "sales":   ("Sales", ["Vertrieb", "Projekte"], ["vertrieb", "t.vogt", "s.adler", "m.reuter"], 20, ["Quote tool", "SAP"]),
    "eng":     ("R&D and engineering", ["Konstruktion"], ["konstruktion"], 36, ["CAD store", "TIA Portal", "SAP"]),
    "rough":   ("Rough planning", ["Auftragsplanung"], ["auftragsplanung"], 3, ["SAP"]),
    "buy":     ("Purchasing", ["Einkauf"], ["einkauf", "a.lorenz"], 6, ["SAP"]),
    "fin":     ("Finance", ["Finanzen"], ["finanzen"], 7, ["SAP"]),
    "fine":    ("Factory planning", ["Werksplanung"], ["planung"], 9, ["SAP", "MES", "File server"]),
    "it":      ("IT and OT", ["IT"], ["it"], 6, ["MES", "File server", "SAP"]),
    "log":     ("Logistics", ["Logistik"], ["lager"], 14, ["SAP", "MES"]),
    "make":    ("Manufacturing", ["Fertigung", "Team-Schichtuebergabe-Mechanik"], ["fertigung"], 68, ["MES", "File server"]),
    "qual":    ("Quality", ["Qualitaet"], ["qualitaet", "messraum"], 8, ["Measuring software", "MES", "SAP"]),
    "asm":     ("Assembly and test", ["Montage"], ["montage"], 42, ["MES"]),
    "service": ("Service", ["Service", "Team-Inbetriebnahme"], ["service"], 13, ["SAP"]),
    "maint":   ("Maintenance", ["Instandhaltung"], ["instandhaltung"], 7, []),
    "lead":    ("Factory management", ["Werkleitung"], ["leitung"], 4, ["MES"]),
    "mgmt":    ("Management and HR", ["Geschaeftsfuehrung", "Personal"], ["gf", "personal"], 7, ["SAP"])}
assert sum(d[3] for d in DEPTS.values()) == 250
CUST = {"weser": ("Weserland Rohrtechnik GmbH", "Deutschland", "Deutsch", "weserland.example"), "halden": ("Halden Rør AS", "Norwegen", "Englisch", "halden-ror.example"), "brabant": ("Brabant Leidingen B.V.", "Niederlande", "Niederländisch", "brabant-leidingen.example"),
        "alcarria": ("Tubos Alcarria S.L.", "Spanien", "Spanisch", "tubos-alcarria.example"), "moravia": ("Moravia Potrubí s.r.o.", "Tschechien", "Tschechisch", "moravia-potrubi.example"), "fenland": ("Fenland Pipe Systems Ltd", "Vereinigtes Königreich", "Englisch", "fenland-pipe.example"),
        "tamarack": ("Tamarack Pipe Works Inc.", "USA", "Englisch", "tamarack-pipe.example")}
# order: customer, screw diameter, smallest and largest pipe
SPEC = {101: ("weser", 60, 20, 75), 102: ("brabant", 75, 32, 110), 103: ("moravia", 45, 16, 50), 104: ("halden", 75, 32, 110), 105: ("alcarria", 60, 20, 75), 106: ("fenland", 90, 75, 250), 107: ("moravia", 60, 20, 75), 108: ("weser", 75, 32, 110),
        109: ("brabant", 45, 16, 50), 110: ("halden", 75, 32, 125), 111: ("tamarack", 75, 32, 110), 112: ("alcarria", 90, 75, 250), 113: ("weser", 60, 20, 63), 114: ("fenland", 75, 40, 125), 115: ("moravia", 60, 20, 75), 116: ("halden", 90, 90, 250)}
KGH = {45: 280, 60: 470, 75: 650, 90: 900}; PRICE = {45: 690, 60: 880, 75: 1180, 90: 1520}; KW_ = {45: 75, 60: 110, 75: 160, 90: 250}
RAL = ["RAL 5015", "RAL 7035", "RAL 5010", "RAL 6018"]
MORE = [("Rohrwerk Tannau GmbH", "Deutschland"), ("Nørreby Rør A/S", "Dänemark"), ("Vallmora Tubi S.r.l.", "Italien"), ("Korpela Putki Oy", "Finnland"), ("Aubrelle Tubes SAS", "Frankreich"), ("Karpatia Rury Sp. z o.o.", "Polen"), ("Dravina Cevi d.o.o.", "Slowenien")]
# what a customer changed after ordering (order: kind, working days earlier or later than usual)
CHANGE = {108: ("dia", 3), 109: ("ral", -6), 111: ("dia", 0), 112: ("lang", 5), 114: ("ral", -9), 115: ("dia", 8)}
SUPP = {"getriebe": ("Getriebebau Ostermoor GmbH", "getriebebau-ostermoor.example"), "motor": ("Nordmark Antriebe GmbH", "nordmark-antriebe.example"), "heizung": ("Wärmetechnik Hollerbach GmbH", "hollerbach.example"),
        "vakuum": ("Vakuumtechnik Selbach GmbH", "selbach-vakuum.example"), "steuerung": ("Elektrohandel Rheinkamp GmbH", "rheinkamp.example")}
PM = {"weser": "S. Adler", "brabant": "S. Adler", "moravia": "M. Reuter", "alcarria": "M. Reuter"}; box = lambda name: name.lower().replace(" ", "")     # everyone else: T. Vogt
GROUP = {"frame": "10", "barrel": "10", "screw": "10", "guard": "10", "gear": "20", "die": "20", "mandrel": "20", "tank": "30", "haul": "40"}
GNAME = {"10": "Extruder", "20": "Werkzeugkopf", "30": "Kühlung", "40": "Abzug", "50": "Säge", "60": "Steuerung"}
FULL = range(107, 117)                                        # orders with a complete set of files; older ones only stand in the lists

def wd(n):
    """working day number -> date; nothing is planned into the closed weeks around New Year"""
    d = workday(n); return d + timedelta(days=14) if d >= date(2026, 12, 24) else d
later = lambda d, n: next(x for x in (d + timedelta(days=n + i) for i in range(4)) if x.weekday() < 5)          # n days on, never at a weekend
Dd = lambda d: d.strftime("%d.%m.%Y"); KW = lambda d: f"KW {d.isocalendar()[1]}"; iso = lambda d: d.strftime("%Y%m%d")
at = lambda d, h=9, m=0: datetime(d.year, d.month, d.day, h, m)

# ------------------------------------------------------------------ writers
ARIAL = "Arial"; NAVY = PatternFill("solid", fgColor="1C2742"); GREY = PatternFill("solid", fgColor="E9ECF1"); YEL = PatternFill("solid", fgColor="FFF6CC"); ORA = PatternFill("solid", fgColor="FFE0C7")
THIN = Border(bottom=Side(style="thin", color="C9CFDA"))
def onepage(ws, way="landscape"): ws.page_setup.paperSize = 9; ws.page_setup.orientation = way; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
def book(path, tabs, when, top=1):
    """tabs: (title, rows, column widths). Row `top` is the heading."""
    os.makedirs(os.path.dirname(path), exist_ok=True); wb = Workbook(); wb.remove(wb.active)
    for title, rows, widths in tabs:
        ws = wb.create_sheet(title)
        for r in rows: ws.append(list(r))
        for row in ws.iter_rows():
            for c in row: c.font = Font(name=ARIAL, size=10); c.alignment = Alignment(vertical="top", wrap_text=True); c.border = THIN
        for c in ws[top]: c.font = Font(name=ARIAL, size=10, bold=True, color="FFFFFF"); c.fill = NAVY
        for i, w in enumerate(widths): ws.column_dimensions["ABCDEFGHIJKLMNOP"[i]].width = w
        ws.freeze_panes = f"A{top + 1}"; onepage(ws)
    save(wb, path, when); return path
utc = lambda t: t.replace(tzinfo=TZ).astimezone(timezone.utc).replace(tzinfo=None)
def save(wb, path, when):
    os.makedirs(os.path.dirname(path), exist_ok=True); u = utc(when); wb.properties.creator = "ExtruRhein"; wb.properties.created = wb.properties.modified = u; wb.save(path)
    z = zipfile.ZipFile(path); it = [(i.filename, z.read(i)) for i in z.infolist()]; z.close(); s = u.strftime("%Y-%m-%dT%H:%M:%SZ").encode()
    with zipfile.ZipFile(path, "w") as o:                     # same bytes at every build
        for n, b in it: o.writestr(zipfile.ZipInfo(n, when.timetuple()[:6]), re.sub(rb"(<dcterms:modified[^>]*>)[^<]*", rb"\g<1>" + s, b) if n.endswith("core.xml") else b, zipfile.ZIP_DEFLATED)
def one_line_each(t):
    """ "1. a  2. b" becomes a list with one line for each point"""
    return re.sub(r"  (\d{1,2}\. )", r"\n\1", t)


def text(path, s, enc="cp1252", nl="\r\n"):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "w", encoding=enc, newline="").write(s.replace("\n", nl))
def word(path, title, paras, when):
    os.makedirs(os.path.dirname(path), exist_ok=True); d = docx.Document(); c = d.core_properties; c.author = c.last_modified_by = "ExtruRhein"; c.created = c.modified = utc(when); c.comments = ""; c.title = title
    for s in ("Normal", "Heading 1", "Heading 2"):
        d.styles[s].font.name = ARIAL; f = d.styles[s].element.rPr.rFonts
        for a in list(f.attrib):
            if "Theme" in a: del f.attrib[a]
        if s != "Normal": d.styles[s].font.color.rgb = docx.shared.RGBColor(0x1C, 0x27, 0x42)
    d.add_heading(title, 1)
    for x in paras: d.add_heading(x[1:], 2) if x.startswith("#") else d.add_paragraph(x)
    d.save(path); fixzip(path, when)

class Company:
    def __init__(self, p, out, raw):
        self.p, self.out, self.r = p, out, random.Random(2026); self.sp, self.fs, self.sap, self.afs = (f"{out}/{x}" for x in ("SharePoint", "Fileserver_fs01", "SAP_Exporte", "FLS_MES_Export"))
        self.n = 0; self.place(raw)
        self.o = {int(k[3:]): self.order(int(k[3:]), v) for k, v in p.orders.items()}; self.all = list(self.o.values()) + self.later_orders(); self.jr = random.Random(7)
        n = 4500116072; R = random.Random(5)
        for *_, x in sorted((x["od"], o["k"], i, x) for o in self.all for i, x in enumerate(o["buys"])): n += R.randint(2, 17); x["no"] = str(n)
        self.sapfix()
    def j(self, d, h, spread=1):
        """about this hour, never at the same minute"""
        return at(d, h + self.jr.randint(-spread, spread), self.jr.randint(0, 59))
    def sapfix(self):
        """the plant export knows only jobs that have started. Here every released job is in the list, and the end dates follow the rough plan"""
        f = f"{self.sap}/COOIS_FAUF_EXPORT.csv"; L = open(f, encoding="cp1252").read().splitlines(); rows = [x.split(";") for x in L[1:]]; have = {x[0] for x in rows}
        begin = lambda o, de: Dd(wd(o["r"] + {"Grundrahmen": 0, "Kalibriertank": 1, "Zylinder": 2, "Schnecke": 3, "Abzugsrahmen": 4, "Kopfflansch": 6, "Schutzverkleidung": 7, "Dornhalter": 8, "Werkzeugkopf": 9}[de]))
        for x in rows:
            if x[3].startswith("26-"): o = self.o[int(x[3][3:])]; x[6], x[7] = (Dd(o["d"]["assy"]), Dd(o["d"]["ship"])) if x[1] == "Extrusionslinie" else (begin(o, x[1]), Dd(o["d"]["assy"]))
        for k in FULL:
            o = self.o[k]
            for w in o["parts"]:
                if f"{w.no:012d}" not in have: rows.append([f"{w.no:012d}", w.de, w.drawing, w.order, "1,000", "ST", begin(o, w.de), Dd(o["d"]["assy"]), "FREI"])
            if f"{208800 + k:012d}" not in have: rows.append([f"{208800 + k:012d}", "Extrusionslinie", o["el"], o["no"], "1,000", "ST", Dd(o["d"]["assy"]), Dd(o["d"]["ship"]), "EROF"])
        wcsv(f, L[0].split(";"), sorted(rows))
    # ---- the plant files go where a plant keeps them
    def place(self, raw):
        for a, b in [("Fileserver_fs01", "Fileserver_fs01"), ("SAP_Exporte", "SAP_Exporte"), ("FLS_MES_Export", "FLS_MES_Export"), ("SharePoint_Qualitaet", "SharePoint/Qualitaet"), ("SharePoint_Instandhaltung", "SharePoint/Instandhaltung"), ("Teams_Schichtuebergabe", "SharePoint/Team-Schichtuebergabe-Mechanik")]:
            shutil.copytree(f"{raw}/{a}", f"{self.out}/{b}")
        for f in sorted(os.listdir(f"{raw}/E-Mails")):
            if f.endswith(f"_{TO_ALL}.eml"): continue                 # sent to everybody at the end of everyday()
            b = open(f"{raw}/E-Mails/{f}", "rb").read().replace(b"Fertigungsplanung", b"Werksplanung"); h = b.decode("utf-8", "replace")
            who = lambda k: re.search(rf"^{k}: (\S+)", h, re.M).group(1)
            for box, sub in ((who("From"), "Gesendet"), (who("To"), "Posteingang")):
                if box.endswith("@" + DOM): self.drop(box.split("@")[0], sub, f[:13], b)
    def drop(self, box, sub, stamp, b):
        d = f"{self.out}/Postfaecher/{box}/{sub}"; os.makedirs(d, exist_ok=True); self.n += 1
        open(f"{d}/{stamp}_{self.n:03d}.eml", "wb").write(b)
    def mail(self, when, a, to, subject, body, files=(), auto=False):
        f = lambda x: x if "@" in x else f"{x}@{DOM}"; to = [to] if isinstance(to, str) else to
        m = EmailMessage(); m["From"] = f(a); m["To"] = ", ".join(map(f, to)); m["Subject"] = subject; m["Date"] = format_datetime(when.replace(tzinfo=TZ))
        if auto: m["Auto-Submitted"] = "auto-replied"
        m.set_content(body + "\n")
        for x in files:
            m.add_attachment(open(x, "rb").read(), maintype="application", subtype="pdf" if x.endswith("pdf") else "vnd.openxmlformats-officedocument.spreadsheetml.sheet", filename=os.path.basename(x))
        if files: m.set_boundary(f"==extrurhein-{when:%Y%m%d%H%M}==")
        b = bytes(m); st = f"{when:%Y%m%d_%H%M}"
        if "@" not in a: self.drop(a, "Gesendet", st, b)
        for x in to:
            if "@" not in x: self.drop(x, "Posteingang", st, b)

    # ---- one order: all its numbers and dates in one place
    def order(self, k, v):
        c, dia, lo, hi = SPEC[k]; r = v["release"] // DAY; R = random.Random(k); us = c == "tamarack"
        o = dict(k=k, no=f"26-{k}", cust=c, name=CUST[c][0], country=CUST[c][1], lang=CUST[c][2], dom=CUST[c][3], dia=dia, lo=lo, hi=hi, kgh=KGH[dia], ral=RAL[k % 4], volt="480 V, 60 Hz" if us else "400 V, 50 Hz",
                 quote=f"AN-26-0{3 * k - 102}", po=self.pono(c, k), custno=str(10200 + list(CUST).index(c) * 9 + 2), pm=PM.get(c, "T. Vogt"),
                 psp=f"P-26{k}", el=f"EL-{k}", fa=f"FA-{208800 + k}", ordf=f"26{k}.ORD", mno=f"M-26{k}", tia=f"EL{k}_V{8 + k % 7}.ap18", r=r, parts=v["parts"], assy=v.get("assy"), ship=v["ship"], d=self.days(r, CHANGE.get(k, ("", 0))[1]))
        ch = CHANGE.get(k, ("", 0))[0]; o["change"] = ch; o["oldhi"] = {110: 90, 125: 110, 250: 225, 75: 63, 50: 40, 63: 50}[hi] if ch == "dia" else hi; o["oldral"] = RAL[(k + 1) % 4] if ch == "ral" else o["ral"]; o["oldlang"] = "Englisch" if ch == "lang" else o["lang"]
        o["revs"] = [("A", o["d"]["A"], "Erste Ausgabe", ["konstruktion", "auftragsplanung", "einkauf", "finanzen", "montage", "planung"])]
        if ch: o["revs"].append(("B", o["d"]["B"], {"dia": f"Rohrdurchmesser bis {hi} mm statt {o['oldhi']} mm", "ral": f"Farbe {o['ral']} statt {o['oldral']}", "lang": f"Bedienung auf {o['lang']} statt Englisch"}[ch], ["konstruktion", "auftragsplanung", "einkauf", "montage", "planung"]))
        if us: o["revs"].append(("C", o["d"]["C"], "Netz 480 V, 60 Hz statt 400 V, 50 Hz (Angabe des Kunden)", ["konstruktion", "auftragsplanung", "planung"]))
        o["rev"] = o["revs"][-1][0]; o["proj"] = f"Projekte/{o['no']} {o['name'].split()[0]} {o['name'].split()[1]}"
        o["paid"] = later(o["d"]["inv"], random.Random(k * 7).randint(17, 39)); o["buys"] = self.buys(o, R); return o
    def pono(self, c, k):
        return {"tamarack": f"PO-{70016 + k * 64}", "fenland": f"FPS/{70016 + k * 64}", "weser": f"WR-26-{300 + k * 7}", "brabant": f"IO-{24000 + k * 13}", "moravia": f"OBJ-2026-{k * 5 - 300}", "halden": f"H{30000 + k * 37}", "alcarria": f"PED-{880 + k * 3}",
                0: f"B 26/{k * 3 + 112}", 1: f"NR{k * 41 + 2200}", 2: f"OV-{k * 2 + 650}/26", 3: f"KP{7000 + k * 9}", 4: f"CDE26{k * 4 + 10}", 5: f"ZAM/{k * 5 - 200}/2026", 6: f"N-{k * 6 + 1300}"}[c]
    def days(self, r, b=0):
        """all dates of an order, counted in working days from the day the first part starts"""
        R = random.Random(r * 31 + 5); A = -77 + R.choice([0, 0, 1]); rough = -72 + R.choice([-1, 0, 1, 2]); conf = rough + R.choice([1, 2, 3])
        return dict(quote=wd(r - 92 + R.randint(-5, 5)), po=wd(r - 78), A=wd(r + A), hand=wd(r - 74 + R.choice([0, 0, 1])), rough=wd(r + rough), conf=wd(r + conf), inv=wd(r + conf + 1), pre=wd(r - 66 + R.choice([-1, 0, 0, 1])), buy=wd(r - 64), ask=wd(r - 46 + b), B=wd(r - 44 + b), eng=wd(r - 4), C=wd(r - 8), free=wd(r - 1), start=wd(r), assy=wd(r + 15), test=wd(r + 30), ship=wd(r + 35))
    def later_orders(self):
        """what was ordered after 26-116, up to the snapshot: only for the lists"""
        out = []; R = random.Random(117); k = 117; r0 = self.o[116]["r"]; K = [c for c in CUST if c != "tamarack"]; a = b = 0
        while True:
            r = r0 + round((k - 116) * 4.33); d = self.days(r)
            if d["po"] > SNAP.date(): return out
            new = (k - 117) % 5 in (0, 2, 3); n, land = MORE[a % 7] if new else CUST[K[(b * 5 + 1) % 6]][:2]; no = str(10265 + 9 * (a % 7)) if new else str(10202 + 9 * list(CUST).index(K[(b * 5 + 1) % 6])); pm = ("T. Vogt", "S. Adler", "M. Reuter")[a % 3] if new else PM.get(K[(b * 5 + 1) % 6], "T. Vogt"); who = self.pono(a % 7 if new else K[(b * 5 + 1) % 6], k); a += new; b += not new; dia, lo, hi = R.choice([(60, 20, 75), (75, 32, 110), (45, 16, 50), (90, 75, 250), (75, 40, 125), (60, 20, 63)])
            o = dict(k=k, no=f"26-{k}", cust="", name=n, country=land, dia=dia, lo=lo, hi=hi, po=who, custno=no, pm=pm, psp=f"P-26{k}", el=f"EL-{k}", r=r, ship=None, assy=None, d=d)
            o["paid"] = later(d["inv"], random.Random(k * 7).randint(17, 39)); o["buys"] = self.buys(o, R); out.append(o); k += 1
    def buys(self, o, R):
        """bought parts of one line: supplier, text, ordered, wanted, confirmed, received. The numbers come later, in the order of the dates"""
        r, dia, out = o["r"], o["dia"], []        # bought early, from revision A or B of the sheet: 400 V for everyone
        L = [("getriebe", f"Extrudergetriebe GX-{dia}", 0, 12, 62), ("motor", f"Hauptmotor {KW_[dia]} kW, am Umrichter", 1, 14, 24), ("heizung", f"Heizbandsatz ER {dia}-36, 8 Zonen, 400 V", 2, 15, 9), ("vakuum", "Vakuumpumpensatz, 2 x 5,5 kW, 400/480 V, 50/60 Hz", 4, 13, 11),
             ("steuerung", "Steuerungspaket S7-1500 mit Bedienpult, " + ("UL 508A" if o["cust"] == "tamarack" else "CE"), 5, 10, 48)]
        Q = random.Random(r * 17 + 3)
        for i, (s, t, a, b, e) in enumerate(L):
            od, want = wd(r - 64 + a + (Q.randint(0, 3) if i else 0)), wd(r + b); got = wd(r + b + R.choice([-4, -3, -2, -2, -1, 0, 0, 1])); conf = want
            if Q.random() < .24 and (o["k"], s) not in ((110, "getriebe"), (111, "heizung"), (113, "motor")): x = b + Q.choice([2, 3, 4, 6]); conf, got = wd(r + x), wd(r + x + Q.choice([-1, 0, 0, 1]))     # about one in five confirms a later day
            if od > SNAP.date(): continue
            if o["k"] == 110 and s == "getriebe": got = None; conf = date(2026, 11, 13)     # planted: late, and only one mailbox knows
            out.append(dict(s=s, text=t, od=od, want=want, conf=conf, got=got if got and got <= date(2026, 11, 19) and got > od else None, eur=e * dia / 75, typ={"getriebe": f"GX-{dia}", "motor": f"NA-{KW_[dia]}", "heizung": f"HB-{dia}-8-400", "vakuum": "VP-55", "steuerung": "SP-1500-UL" if o["cust"] == "tamarack" else "SP-1500"}[s]))
        return out
    def have(self, k): return self.o[k]

    # ------------------------------------------------------------------ the order sheet
    def fields(self, o, rev, when=SNAP.date()):
        """every line of the order sheet as (block, German, English, value, who, source, highlighted). A field stays empty until the day someone knows it"""
        src = lambda k: f"Änderung vom {Dd(d['ask'])}" if o["change"] == k and not old else "Angebot"; d = o["d"]; us = o["cust"] == "tamarack"; L = lambda x, day="free": x if d[day] <= when else ""; f = lambda x: L(Dd(x), "rough") if x != d["po"] else Dd(x); old = rev == "A"; volt = o["volt"] if rev == "C" or o["cust"] != "tamarack" else "400 V, 50 Hz"; hi = o["oldhi"] if old else o["hi"]
        return [("Auftrag", "Auftragsnummer", "Order number", o["no"], "Vertrieb", "SAP", 0), ("Auftrag", "Bezeichnung", "Machine", f"PE-Rohrlinie {o['lo']} bis {hi} mm", "Vertrieb", "Angebot", 0), ("Auftrag", "Kunde", "Customer", o["name"], "Vertrieb", "SAP", 0), ("Auftrag", "Kundennummer", "Customer no.", o["custno"], "Vertrieb", "SAP", 0),
            ("Auftrag", "Bestellung des Kunden", "Customer's order", f"{o['po']} vom {f(d['po'])}", "Vertrieb", "E-Mail des Kunden", 0), ("Auftrag", "Aufstellort", "Goes to", o["country"], "Vertrieb", "E-Mail des Kunden", 0), ("Auftrag", "Angebot", "Quote", o["quote"] + ", Rev 2", "Vertrieb", "Angebotsprogramm (PDF)", 0), ("Auftrag", "Zahlung", "Payment", "3 Raten: 30 / 60 / 10 %", "Vertrieb", "Angebot", 0), ("Auftrag", "Lieferung", "Delivery", "FCA Werk" if o["cust"] in ("tamarack", "fenland", "halden") else "DAP Kunde", "Vertrieb", "Angebot", 0), ("Auftrag", "Projektleitung", "Project manager", o["pm"], "Vertrieb", "", 0),
            ("Technik", "Rohrwerkstoff", "Pipe material", "PE 100", "Vertrieb", "Angebot", 0), ("Technik", "Rohrdurchmesser", "Pipe diameter", f"{o['lo']} bis {hi} mm", "Vertrieb", src("dia"), 0), ("Technik", "Ausstoß", "Output", f"max. {o['kgh']} kg/h", "Vertrieb", "Angebot", 0), ("Technik", "Extruder", "Extruder", f"ER {o['dia']}-36", "Konstruktion", "", 0),
            ("Technik", "Netzspannung", "Mains voltage", volt, "Konstruktion", "E-Mail des Kunden vom 08.10.2026" if rev == "C" else "Vorgabe im Angebotsprogramm", rev == "C"), ("Technik", "Vorschriften Elektrik", "Electrical rules", "UL 508A, NFPA 79" if us else "CE", "Konstruktion", "", 0), ("Technik", "Steuerung", "Control", "S7-1500, TIA V18", "Konstruktion", "", 0), ("Technik", "Farbe", "Colour", o["oldral"] if old else o["ral"], "Vertrieb", src("ral"), 0), ("Technik", "Sprache der Bedienung", "Screen language", o["oldlang"] if old else o["lang"], "Vertrieb", src("lang") if o["change"] == "lang" and not old else "", 0),
            ("Termine", "Auftragseingang", "Order received", f(d["po"]), "Vertrieb", "", 0), ("Termine", "Konstruktion fertig", "Drawings ready", f(d["eng"]), "Auftragsplanung", "Grobplan", 0), ("Termine", "Teilestart", "Parts start", f(d["start"]), "Auftragsplanung", "Grobplan", 0), ("Termine", "Montagestart", "Assembly starts", f(d["assy"]), "Auftragsplanung", "Grobplan", 0),
            ("Termine", "Probelauf", "Test run", f(d["test"]), "Auftragsplanung", "Grobplan", 0), ("Termine", "Versand zugesagt", "Promised to ship", f(d["ship"]), "Vertrieb", "Grobplan", 0),
            ("Nummern", "SAP-Projekt", "SAP project", o["psp"], "Vertrieb", "SAP", 0), ("Nummern", "Zeichnungssatz", "Drawing set", L(o["el"], "hand"), "Konstruktion", "CAD-Ablage", 0), ("Nummern", "Fertigungsauftrag Linie", "Assembly job", L(o["fa"]), "Werksplanung", "SAP", 0), ("Nummern", "Stationsdatei", "Station file", L(o["ordf"]), "Werksplanung", "fs01", 0),
            ("Nummern", "Maschinennummer", "Machine number", L(o["mno"]), "Service", "", 0), ("Nummern", "Steuerungsprogramm", "Control program", L(o["tia"]), "Konstruktion", L("liegt lokal auf PC KON-E04"), 0)]
    def sheet(self, path, o, rev, blank=False, late=False, t=None):
        """the one sheet that opens an order: metadata first, then assemblies, changes, places. A copy holds what was known on its date."""
        rv = [x for x in o["revs"] if x[0] <= rev]; day = SNAP.date() if late else rv[-1][1]; when = at(o["d"]["free"], 14, 5) if late else (t or o.get("sent", {}).get(rev) or at(rv[-1][1], 9, 20)) - timedelta(minutes=6); wb = Workbook(); ws = wb.active; ws.title = "Kopfdaten"; F = lambda **k: Font(name=ARIAL, **k)
        ws["A1"] = "Auftragsblatt" + ("" if blank else " " + o["no"]); ws["A1"].font = F(size=16, bold=True, color="1C2742")
        ws["A2"] = "Revision, Datum, Status" if blank else f"Revision {rev}, {Dd(rv[-1][1])}. Status: " + ("freigegeben" if late and o["d"]["free"] <= SNAP.date() else "in Konstruktion"); ws["A2"].font = F(size=11)
        ws["A3"] = "Gelbe Felder ausfüllen. Spalte C sagt, wer. Danach an den Verteiler schicken (Blatt Änderungen)."; ws["A3"].font = F(size=9, italic=True, color="59647A")
        n = 5; last = ""
        for i, h in enumerate(["Feld", "Wert", "Wer füllt aus", "Quelle"]): c = ws.cell(n, i + 1, h); c.font = F(size=10, bold=True, color="FFFFFF"); c.fill = NAVY
        for b, de, en, v, who, src, hot in self.fields(o, rev, day):
            if b != last: n += 1; ws.cell(n, 1, b).font = F(size=10, bold=True, color="1C2742"); last = b; [setattr(ws.cell(n, i), "fill", GREY) for i in (1, 2, 3, 4)]
            n += 1
            for i, x in enumerate([de, "" if blank else v, who, src]): c = ws.cell(n, i + 1, x); c.font = F(size=10, bold=i == 1); c.border = THIN; c.alignment = Alignment(vertical="top", wrap_text=True)
            ws.cell(n, 2).fill = ORA if hot and not blank else YEL
        for c, w in zip("ABCD", (27, 32, 18, 30)): ws.column_dimensions[c].width = w
        ws.freeze_panes = "A6"; onepage(ws, "portrait")
        def table(title, rows, widths):
            t = wb.create_sheet(title)
            for r in rows: t.append(list(r))
            for row in t.iter_rows():
                for c in row: c.font = F(size=10); c.border = THIN; c.alignment = Alignment(vertical="top", wrap_text=True)
            for c in t[1]: c.font = F(size=10, bold=True, color="FFFFFF"); c.fill = NAVY
            for i, w in enumerate(widths): t.column_dimensions["ABCDEFG"[i]].width = w
            onepage(t)
        g = lambda k: ", ".join(w.drawing for w in o["parts"] if GROUP[w.kind] == k) if o["d"]["eng"] <= day else ""
        table("Baugruppen", [("Gruppe", "Baugruppe", "Eigene Teile (Zeichnung)", "Kaufteile", "Wer")] + ([(k, GNAME[k], "", "", "") for k in GNAME] if blank else [("10", "Extruder", g("10"), "Getriebe, Hauptmotor, Heizbandsatz", "Konstruktion"), ("20", "Werkzeugkopf", g("20"), "", "Konstruktion"), ("30", "Kühlung", g("30"), "Vakuumpumpen", "Konstruktion"), ("40", "Abzug", g("40"), "", "Konstruktion"), ("50", "Säge", "", "Antrieb im Steuerungspaket", "Konstruktion"), ("60", "Steuerung", "Schaltschrank", "Steuerungspaket", "Elektro")]), (9, 18, 44, 34, 16))
        table("Änderungen", [("Revision", "Datum", "Was", "Wer", "Geschickt an")] + ([] if blank else [(a, Dd(b), c, o["pm"], ", ".join(e)) for a, b, c, e in rv]), (10, 13, 52, 12, 52))
        table("Ablage", [("Abteilung", "Wo liegt der Auftrag", "Name dort")] + ([] if blank else [(a, b, c) for a, b, c in self.names(o, day)]), (18, 58, 34)); save(wb, path, when)
    def names(self, o, when=SNAP.date()):
        """the same order under every department's own name, as far as it is known on that day"""
        L = [("A", "Vertrieb", "SharePoint/" + o["proj"], o["no"]), ("A", "Vertrieb, Angebot", f"SharePoint/Vertrieb/Angebote 2026/{o['quote']} {o['name'].split()[0]}", o["quote"]), ("hand", "Konstruktion", f"SharePoint/Konstruktion/Auftraege/{o['el']}", o["el"]), ("rough", "Auftragsplanung", "SharePoint/Auftragsplanung/Grobplan_2026.xlsx", o["no"]), ("buy", "Einkauf", "SharePoint/Einkauf/Bestellungen", o["buys"][0]["no"] + " und weitere"), ("A", "Finanzen", "SAP, Projekt", o["psp"]),
             ("free", "Werksplanung", "Fileserver_fs01/Auftraege/" + o["no"], o["fa"]), ("free", "Fertigung", "Fileserver_fs01/Auftraege/" + o["no"], o["ordf"]), ("A", "Montage", "SharePoint/Montage/Auftraege/" + o["no"], o["no"]), ("free", "Service", "SharePoint/Service/Maschinenakten (nach dem Versand)", o["mno"]), ("A", "Kunde", "", o["po"])]
        return [x[1:] for x in L if o["d"][x[0]] <= when]

    # ------------------------------------------------------------------ departments
    def sales(self):
        sp = self.sp; T = at(date(2026, 11, 20), 9, 10); de_ = lambda o: o["cust"] == "weser"; terms = ("30 % bei Auftrag, 60 % vor Versand, 10 % nach Abnahme", "30 % with the order, 60 % before shipping, 10 % after acceptance")
        book(f"{sp}/Vertrieb/Auftragsliste_Vertrieb_2026.xlsx", [("2026", [("Auftrag", "Kunde", "Land", "Linie", "Eingang", "Zugesagt", "Projektleitung", "Stand")] + [(o["no"], o["name"], o["country"], f"PE {o['lo']} bis {o['hi']} mm", Dd(o["d"]["po"]), KW(o["d"]["ship"]) if o["d"]["rough"] <= SNAP.date() else "", o["pm"], "geliefert" if o["ship"] else "läuft") for o in self.all], (10, 30, 24, 20, 12, 12, 16, 12))], T)
        self.sheet(f"{sp}/Projekte/_Vorlagen/Auftragsblatt_Vorlage.xlsx", self.o[111], "A", True)
        for k in FULL:
            o = self.o[k]; d = o["d"]; pr = f"{sp}/{o['proj']}"; q = f"{sp}/Vertrieb/Angebote 2026/{o['quote']} {o['name'].split()[0]}"; en = not de_(o); by = f"purchasing@{o['dom']}"; us_ = f"projects@{o['dom']}"; to = [o["name"], {"Vereinigtes Königreich": "United Kingdom", "Tschechien": "Czech Republic", "Norwegen": "Norway", "Niederlande": "Netherlands", "Spanien": "Spain"}.get(o["country"], o["country"]) if en else o["country"]]; o["sent"] = {}; money = PRICE[o["dia"]] * 1000
            rows = [("Subject", f"Extrusion line for PE pipe, {o['lo']} to {o['oldhi']} mm"), ("Output", f"max. {o['kgh']} kg/h"), ("Power supply", "400 V, 50 Hz"), ("Colour", o["oldral"]), ("Delivery time", "about 25 weeks from order"), ("Delivery", "FCA factory" if o["cust"] in ("tamarack", "fenland", "halden") else "DAP your plant"), ("Price", f"EUR {money:,}"), ("Payment", terms[1])] if en else \
                   [("Gegenstand", f"Extrusionslinie für PE-Rohre {o['lo']} bis {o['oldhi']} mm"), ("Ausstoß", f"max. {o['kgh']} kg/h"), ("Netzspannung", "400 V, 50 Hz"), ("Farbe", o["oldral"]), ("Lieferzeit", "etwa 25 Wochen ab Bestellung"), ("Lieferung", "DAP Ihr Werk"), ("Preis", f"{money:,} EUR".replace(",", ".")), ("Zahlung", terms[0])]
            letter(f"{q}/Angebot_{o['quote']}_Rev2.pdf", f"{'Quotation' if en else 'Angebot'} {o['quote']}, revision 2" if en else f"Angebot {o['quote']}, Revision 2", to, at(d["quote"], 14), rows, [f"Valid until {Dd(d['quote'] + timedelta(days=60))}." if en else f"Gültig bis {Dd(d['quote'] + timedelta(days=60))}.", o["pm"]], o["quote"], en)
            form(f"{q}/Anforderungsblatt_{o['quote']}.pdf", f"Anforderungsblatt {o['quote']}", "aus dem Angebotsprogramm", [["Kunde", o["name"], "Datum", Dd(d["quote"])]], [["Feld", "Wert", "Woher"], ["Rohrwerkstoff", "PE 100", "Kunde"], ["Rohrdurchmesser", f"{o['lo']} bis {o['oldhi']} mm", "Kunde"], ["Ausstoß", f"{o['kgh']} kg/h", "Kunde"], ["Netzspannung", "400 V, 50 Hz", "Vorgabe, Kunde hat nichts angegeben"], ["Farbe", o["oldral"], "Kunde"], ["Sprache", o["oldlang"], "Kunde"], ["Aufstellort", o["country"], "Kunde"]], [130, 150, 210], [], at(d["quote"], 13, 40))
            self.sheet(f"{pr}/01 Auftrag/{o['no']}_Auftragsblatt.xlsx", o, o["rev"], late=True)
            word(f"{pr}/02 Protokolle/Auftragsuebergabe_{o['no']}.docx", f"Auftragsübergabe {o['no']}", [f"Datum: {Dd(d['hand'])}. Teilnehmer: Vertrieb, Konstruktion, Auftragsplanung.", "#Besprochen", f"Linie für {o['name']}, PE-Rohre bis {o['oldhi']} mm, Ausstoß max. {o['kgh']} kg/h.", "Langläufer (Getriebe, Motor, Heizung, Steuerung) werden vorab freigegeben, bevor die Konstruktion fertig ist.", "#Offen", "Netzspannung beim Kunden bestätigen lassen (Vertrieb)." if o["cust"] == "tamarack" else "Fundamentplan an den Kunden schicken (Konstruktion).", f"Grobtermin bis {Dd(d['rough'])} (Auftragsplanung)."], at(d["hand"], 16))
            self.mail(self.j(d["po"], 11), by, "vertrieb", f"Order {o['po']}" if en else f"Bestellung {o['po']}", f"Dear Sir or Madam,\n\nwe hereby order one pipe extrusion line according to your quotation {o['quote']}, revision 2.\nOur order number: {o['po']}. Please use it on all documents.\n\nKind regards\n{o['name']}" if en else f"Sehr geehrte Damen und Herren,\n\nhiermit bestellen wir eine Extrusionslinie nach Ihrem Angebot {o['quote']}, Revision 2.\nUnsere Bestellnummer: {o['po']}. Bitte auf allen Papieren angeben.\n\nMit freundlichen Grüßen\n{o['name']}")
            # the confirmation goes out as soon as rough planning has named a week
            f = f"{pr}/01 Auftrag/Auftragsbestaetigung_{o['no']}.pdf"; w = d["ship"].isocalendar()[1]
            letter(f, f"Order confirmation {o['no']}" if en else f"Auftragsbestätigung {o['no']}", to, at(d["conf"], 10), [(("Your order", "Ihre Bestellung")[not en], o["po"]), (("Our quotation", "Unser Angebot")[not en], o["quote"])] + rows[:4] + [(("Ready to ship", "Versandbereit")[not en], f"{('week', 'KW')[not en]} {w}, {d['ship'].year}")] + rows[5:], [("Please check all data and tell us at once if something is wrong.", "Bitte prüfen Sie alle Angaben und melden Sie sich sofort, wenn etwas nicht stimmt.")[not en], o["pm"]], o["no"], en)
            self.mail(self.j(d["conf"], 11), box(o["pm"]), by, f"Order confirmation {o['po']}" if en else f"Auftragsbestätigung {o['po']}", f"Hello,\n\nattached is our order confirmation. The line will be ready to ship in week {w}.\n\nKind regards\n{o['pm']}" if en else f"Guten Tag,\n\nanbei unsere Auftragsbestätigung. Die Linie ist in {KW(d['ship'])} versandbereit.\n\nMit freundlichen Grüßen\n{o['pm']}", [f])
            if o["change"]:
                x = {"dia": (f"we need pipe up to {o['hi']} mm, not {o['oldhi']} mm. Please change the line and confirm.", f"wir brauchen Rohre bis {o['hi']} mm statt bis {o['oldhi']} mm. Bitte ändern Sie die Linie und bestätigen Sie das."), "ral": (f"please paint the line in {o['ral']}, not in {o['oldral']}.", f"bitte lackieren Sie die Linie in {o['ral']} statt in {o['oldral']}."), "lang": (f"our operators need the screens in Spanish, not in English.", "unsere Bediener brauchen die Anzeigen auf Spanisch.")}[o["change"]][not en]
                self.mail(self.j(d["ask"], 13, 3), by, box(o["pm"]), f"{('Order', 'Bestellung')[not en]} {o['po']}: {('change', 'Änderung')[not en]}", f"Hello,\n\n{x}\n\nKind regards\n{o['name']}" if en else f"Guten Tag,\n\n{x}\n\nMit freundlichen Grüßen\n{o['name']}")
            for rev, day, what, to_ in o["revs"]:
                t = at(day, 10, 31) if rev == "C" else self.j(day, 10); o["sent"][rev] = t
                f = f"{self.out}/_tmp/{o['no']}_Auftragsblatt_Rev{rev}.xlsx"; self.sheet(f, o, rev, t=t)
                body = (f"Hallo zusammen,\n\nneuer Auftrag {o['no']} von {o['name']}: Das Auftragsblatt hängt an, bitte bei euch ablegen.\nÜbergabe am {Dd(d['hand'])}." if rev == "A" else f"Hallo,\n\nAuftragsblatt {o['no']} ist jetzt Revision {rev}. Neu: {what}.\nBitte die alte Fassung ersetzen.")
                self.mail(t, box(o["pm"]), to_, f"{o['no']} Auftragsblatt Rev {rev}", body + f"\n\n{o['pm']}\nProjektleitung", [f])
                if rev == "A": continue
                # the customer gets the change in writing, with its price
                kind = "volt" if rev == "C" else o["change"]; n = "BC".index(rev) + 1; more = {"dia": 14, "ral": 0, "lang": 2, "volt": 9}[kind] * 1000 + (o["dia"] * 40 if kind == "dia" else 0)
                new = {"dia": (f"Pipe up to {o['hi']} mm instead of {o['oldhi']} mm", f"Rohre bis {o['hi']} mm statt {o['oldhi']} mm"), "ral": (f"Colour {o['ral']} instead of {o['oldral']}", f"Farbe {o['ral']} statt {o['oldral']}"), "lang": ("Screens in Spanish instead of English", "Bedienung auf Spanisch"), "volt": ("Power supply 480 V, 60 Hz instead of 400 V, 50 Hz", "Netzspannung 480 V, 60 Hz")}[kind][not en]
                g = f"{pr}/01 Auftrag/Auftragsbestaetigung_{o['no']}_Aenderung{n}.pdf"; u = t + timedelta(minutes=19 if rev == "C" else self.jr.randint(4, 55))
                letter(g, f"Change {n} to order confirmation {o['no']}" if en else f"Änderung {n} zur Auftragsbestätigung {o['no']}", to, u - timedelta(minutes=2), [(("Your order", "Ihre Bestellung")[not en], o["po"]), (("Change", "Änderung")[not en], new), (("Extra price", "Mehrpreis")[not en], (f"EUR {more:,}" if en else f"{more:,} EUR".replace(",", ".")) if more else ("none", "keiner")[not en]), (("Ready to ship", "Versandbereit")[not en], f"{('week', 'KW')[not en]} {w}, {d['ship'].year}, {('unchanged', 'unverändert')[not en]}")], [o["pm"]], o["no"], en)
                self.mail(u, box(o["pm"]), us_ if rev == "C" else by, "RE: PO-77120: electrical data" if rev == "C" else f"RE: Order {o['po']}: change" if en else f"AW: Bestellung {o['po']}: Änderung", (f"Hello,\n\nwe confirm {'480 V, 60 Hz' if rev == 'C' else 'the change'}. Our papers are changed as of today, the confirmation is attached.\n\nKind regards\n{o['pm']}" if en else f"Guten Tag,\n\nwir bestätigen die Änderung, die Bestätigung hängt an.\n\nMit freundlichen Grüßen\n{o['pm']}"), [g])
    def eng(self):
        for k in FULL:
            o = self.o[k]; d = o["d"]; b = f"{self.sp}/Konstruktion/Auftraege/{o['el']}"; done = d["eng"] <= SNAP.date(); vz = o["volt"].split(",")[0]
            self.sheet(f"{b}/{o['el']}_Auftragsblatt_Kopie.xlsx", o, o["rev"])
            rows = [("Pos", "Gruppe", "Zeichnung / Typ", "Benennung", "Menge", "Art", "Rev")]; n = 0
            for g in GNAME:
                for w in sorted((w for w in o["parts"] if GROUP[w.kind] == g), key=lambda w: w.drawing): n += 10; rows.append((n, f"{g} {GNAME[g]}", w.drawing, w.de, 1, "Eigen", "A"))
                for x in o["buys"]:
                    if {"getriebe": "10", "motor": "10", "heizung": "10", "vakuum": "30", "steuerung": "60"}.get(x["s"]) == g: n += 10; rows.append((n, f"{g} {GNAME[g]}", x["typ"].replace("400", vz[:3]) if x["s"] == "heizung" else x["typ"], x["text"].replace("400 V", vz) if x["s"] == "heizung" else x["text"], 1, "Kauf", "C" if x["s"] == "heizung" and vz != "400 V" else "A"))
            when = at(d["eng"] if done else date(2026, 11, 18), 15, 12); book(f"{b}/E-Stueckliste_{o['el']}.xlsx", [("E-Stückliste", rows, (7, 18, 18, 48, 8, 9, 7))], when)
            if done: pdf(f"{b}/Elektro/Stromlaufplan_{o['el']}_V3.pdf", [P(f"Stromlaufplan {o['el']}, Version 3", "Title"), tab([["Blatt", "Inhalt"], ["1", "Deckblatt"], ["2 bis 6", f"Einspeisung {o['volt']}"], ["7 bis 19", f"Heizzonen 1 bis 8, {vz}"], ["20 bis 41", "Antriebe und Umrichter"], ["42 bis 77", "Ein- und Ausgänge S7-1500"]], [90, 330]), Spacer(1, 10), P("Auszug, nur Inhaltsverzeichnis.")], at(d["eng"], 11), title=f"Stromlaufplan {o['el']}")
            self.mail(self.j(d["pre"], 13), "konstruktion", "einkauf", f"{o['no']} / {o['el']} Vorabfreigabe Langläufer", f"Hallo,\n\nfür {o['el']} ({o['no']}) könnt ihr vorab bestellen, die Konstruktion läuft noch:\n\n" + "\n".join("- " + x["text"] for x in o["buys"][:5]) + f"\n\nGrundlage ist das Auftragsblatt Rev A.\n\nKonstruktion")
    def rough(self):
        O = [o for o in self.all if o["d"]["rough"] <= date(2026, 11, 17)]; d = lambda o, x: KW(o["d"][x])
        book(f"{self.sp}/Auftragsplanung/Grobplan_2026.xlsx", [("Grobplan", [("Auftrag", "Kunde", "Konstruktion bis", "Teile ab", "Montage ab", "Probelauf ab", "Versand", "Zusage an Kunden am", "Bemerkung")] + [(o["no"], o["name"], d(o, "eng"), d(o, "start"), d(o, "assy"), d(o, "test"), d(o, "ship"), Dd(o["d"]["rough"]), "") for o in O], (10, 30, 16, 12, 12, 14, 12, 20, 30))], at(date(2026, 11, 17), 16, 20))
        for k in FULL:
            o = self.o[k]; self.sheet(f"{self.sp}/Auftragsplanung/Auftragsblaetter/{o['no']}_Auftragsblatt_Rev{o['rev']}.xlsx", o, o["rev"])
            self.mail(self.j(o["d"]["rough"], 14), "auftragsplanung", [box(o["pm"]), "planung", "einkauf"], f"{o['no']} Grobtermin", f"Hallo,\n\n{o['no']} ist im Grobplan:\nTeile ab {KW(o['d']['start'])}, Montage ab {KW(o['d']['assy'])} ({Dd(o['d']['assy'])}), Versand {KW(o['d']['ship'])}.\nProjektleitung: Ihr könnt dem Kunden {KW(o['d']['ship'])} zusagen. Einkauf: Kaufteile bitte bis zum Montagestart.\n\nAuftragsplanung")
    def buy(self):
        sp = self.sp; L = [("Auftrag", "Bestellung", "Lieferant", "Was", "Bestellt", "Wunschtermin", "Bestätigt", "Geliefert")]; M = []; last = date(2026, 11, 13)        # A. Lorenz keeps the list, last on Friday 13 Nov
        for o in self.all:
            for x in o["buys"]:
                if x["od"] > SNAP.date(): continue
                n, _ = SUPP[x["s"]]; M.append((x["no"], "00010", n, x["text"], o["psp"], "1,000", "ST", Dd(x["od"]), Dd(x["want"]), Dd(x["conf"]), Dd(x["got"]) if x["got"] else ""))
                if x["s"] in ("getriebe", "motor", "steuerung") and x["od"] <= last: L.append((o["no"], x["no"], n, x["text"], Dd(x["od"]), Dd(x["want"]), Dd(x["conf"]), Dd(x["got"]) if x["got"] and x["got"] <= last else ""))
                if o["k"] in FULL: letter(f"{sp}/Einkauf/Bestellungen/{n.replace(' GmbH', '')}/{x['no']}.pdf", f"Bestellung {x['no']}", [n, "Deutschland"], at(x["od"], 11), [("Position 10", x["text"]), ("Unsere Materialnummer", x["typ"]), ("Menge", "1 Stück"), ("Liefertermin", Dd(x["want"])), ("Preis", "nach Ihrem Angebot"), ("Lieferung", "frei Werk, Wareneingang Tor 1")], [f"Bitte bestätigen Sie den Termin an a.lorenz@{DOM}.", "Einkauf, A. Lorenz"], o["psp"])
        book(f"{sp}/Einkauf/Langlaeufer_2026.xlsx", [("Langläufer", L, (10, 14, 30, 42, 12, 14, 12, 12))], at(last, 11, 40))
        wcsv(f"{self.sap}/ME2M_Bestellungen.csv", ["Einkaufsbeleg", "Position", "Lieferant", "Kurztext", "Projekt", "Bestellmenge", "ME", "Belegdatum", "Lieferdatum", "Bestaetigt", "Wareneingang"], sorted(M))
        for k in FULL: o = self.o[k]; self.sheet(f"{sp}/Einkauf/Auftragsblaetter/Auftragsblatt {o['no']}.xlsx", o, min(o["rev"], "B"))       # revision C never reached purchasing
        a = self.o[110]["buys"][0]; g = "info@" + SUPP["getriebe"][1]; every = [(o, x) for k in FULL for o in (self.o[k],) for x in o["buys"]]
        for o, x in sorted(every, key=lambda y: y[1]["no"]):
            n, dom = SUPP[x["s"]]; to = g if x["s"] == "getriebe" else f"auftrag@{dom}"; late = x["conf"] != x["want"]
            self.mail(self.j(x["od"], 12), "a.lorenz", to, f"Bestellung {x['no']}", f"Guten Tag,\n\nanbei unsere Bestellung {x['no']}, {x['text']}. Wunschtermin {Dd(x['want'])}.\n\nMit freundlichen Grüßen\nA. Lorenz\nExtruRhein GmbH, Einkauf", [f"{sp}/Einkauf/Bestellungen/{n.replace(' GmbH', '')}/{x['no']}.pdf"])
            self.mail(self.j(later(x["od"], self.jr.randint(2, 6)), 10, 2), to, "a.lorenz", f"Auftragsbestätigung {x['no']}", f"Guten Tag,\n\nwir bestätigen Ihre Bestellung {x['no']}, {x['text']}, zum {Dd(x['conf'])}." + (f" Der gewünschte Termin {Dd(x['want'])} ist leider nicht möglich." if late else "") + f"\n\nMit freundlichen Grüßen\n{n}")
        self.mail(datetime(2026, 11, 16, 9, 12), g, "a.lorenz", f"Bestellung {a['no']}: neuer Liefertermin", f"Sehr geehrte Damen und Herren,\n\nbeim Prüflauf Ihres Getriebes {a['text'].split()[-1]} (Bestellung {a['no']}) ist ein Lagerschaden aufgetreten. Wir müssen das Getriebe noch einmal öffnen.\nNeuer Liefertermin: 08.12.2026.\n\nWir bitten um Entschuldigung.\n\nMit freundlichen Grüßen\nGetriebebau Ostermoor GmbH")
        self.mail(datetime(2026, 11, 16, 9, 12), "a.lorenz", g, "Abwesenheit", "Ich bin bis 27.11.2026 nicht im Haus. Ihre Nachricht wird nicht weitergeleitet. In dringenden Fällen: einkauf@" + DOM + "\n\nA. Lorenz", auto=True)
        self.mail(datetime(2026, 11, 17, 10, 40), "montage", "einkauf", "Getriebe für 26-110 fehlt", "Hallo,\n\nfür 26-110 fehlt uns das Getriebe, ohne das geht es an der Linie nicht weiter. Wann kommt das?\n\nMontage")
        self.mail(datetime(2026, 11, 17, 13, 22), "einkauf", ["montage", "lager"], "AW: Getriebe für 26-110 fehlt", f"Hallo,\n\nlaut SAP war das für den {Dd(a['conf'])} bestätigt, Bestellung {a['no']}. Müsste also da sein. Lager, könnt ihr bitte nachsehen? Der Kollege, der das bestellt hat, ist im Urlaub.\n\nEinkauf")
        self.mail(datetime(2026, 11, 18, 8, 5), "lager", ["einkauf", "montage"], "AW: AW: Getriebe für 26-110 fehlt", "Morgen,\n\nhier ist kein Getriebe angekommen, auch kein Lieferschein.\n\nLager")
    def fin(self):
        rows = [("Auftrag", "Projekt", "Kunde", "Wert T€", "30 % bei Auftrag", "Rechnung am", "Bezahlt am", "60 % bei Versand", "10 % nach Abnahme")]
        for o in self.all:
            if o["d"]["inv"] > SNAP.date(): continue
            v = PRICE[o["dia"]]; paid = o["paid"]; rows.append((o["no"], o["psp"], o["name"], v, round(v * .3), Dd(o["d"]["inv"]), Dd(paid) if paid <= SNAP.date() else "", round(v * .6) if o["ship"] else "", ""))
        book(f"{self.sp}/Finanzen/Anzahlungen_2026.xlsx", [("Zahlungsplan", rows, (10, 12, 30, 10, 14, 13, 13, 14, 16))], at(date(2026, 11, 19), 17))
        o = self.o[107]; v = PRICE[o["dia"]]; plan = [("Material", .17), ("Kaufteile", .16), ("Konstruktion", .15), ("Fertigung", .17), ("Montage und Probelauf", .15), ("Fracht und Inbetriebnahme", .05)]; f = [1.03, 1.06, 1.18, 1.04, 1.11, .36]
        T = [("Kostenblock", "Plan T€", "Ist T€", "Abweichung T€", "Bemerkung")] + [(a, round(v * b), round(v * b * c), round(v * b * c) - round(v * b), "Inbetriebnahme in KW 50 fehlt noch" if a[0] == "F" and c < 1 else "") for (a, b), c in zip(plan, f)]
        T.append(("Summe", *(sum(x[i] for x in T[1:]) for i in (1, 2, 3)), "vorläufig")); book(f"{self.sp}/Finanzen/Nachkalkulation/Nachkalkulation_26-107.xlsx", [("26-107", T, (30, 12, 12, 16, 34))], at(date(2026, 11, 20), 10, 15))
        end = date(2026, 10, 31); Q = [("Auftrag", "Projekt", "Plan T€", "Ist bis 31.10. T€")]; R = random.Random(10)
        for o in self.all:
            if o["d"]["po"] > end or o["ship"] and to_local(o["ship"]).date() < date(2026, 10, 1): continue
            v = round(PRICE[o["dia"]] * .85); done = 1 if o["ship"] and to_local(o["ship"]).date() <= end else .82 if o["d"]["assy"] <= end else .5 if o["d"]["start"] <= end else .01 + .2 * min(1, (end - o["d"]["po"]).days / (o["d"]["eng"] - o["d"]["po"]).days); Q.append((o["no"], o["psp"], v, round(v * done * R.uniform(.97, 1.08))))
        Q.append(("ohne Projekt", "", "", 61)); book(f"{self.sp}/Finanzen/Nachkalkulation/Auftragskosten_2026-10.xlsx", [("Oktober", Q, (16, 12, 12, 20))], at(date(2026, 11, 4), 16, 30))
        for k in FULL:
            o = self.o[k]; self.mail(self.j(o["d"]["inv"], 9), "finanzen", f"accounts@{o['dom']}", f"Down payment {o['no']}", f"Dear Sir or Madam,\n\nour invoice for 30 % of your order {o['po']} went out to you today.\n\nKind regards\nFinance\nExtruRhein GmbH") if self.o[k]["cust"] != "weser" else self.mail(self.j(self.o[k]["d"]["inv"], 9), "finanzen", f"accounts@{self.o[k]['dom']}", f"Anzahlungsrechnung {self.o[k]['no']}", f"Sehr geehrte Damen und Herren,\n\ndie Anzahlungsrechnung über 30 % zu Ihrer Bestellung {o['po']} ist heute an Sie rausgegangen.\n\nMit freundlichen Grüßen\nFinanzen\nExtruRhein GmbH")
        self.mail(datetime(2026, 11, 5, 8, 30), "finanzen", ["leitung", "gf"], "Oktober: Auftragskosten", "Hallo,\n\ndie Zahlen für Oktober liegen in Finanzen/Nachkalkulation. Bei der Konstruktion sind wieder viele Stunden ohne Projektnummer gebucht. Bitte in den Abteilungen darauf hinweisen: immer auf P-26..., nicht auf EL-...\n\nFinanzen")
    def fine(self):
        fs, p = self.fs, self.p; prog = lambda w, s: w.drawing.replace("-", "") + {"M3": "_OP20", "M1": "_F"}.get(s, "") + ".nc"
        wrong = next(w for w in self.o[115]["parts"] if any(l[0] == "LA" and l[2] and to_local(l[2]).date() == date(2026, 11, 20) for l in w.log)); self.wrong = wrong
        head = []; pack = []
        for o in self.o.values():
            if o["d"]["free"] > SNAP.date(): continue
            head.append((o["no"], o["rev"], o["el"], o["custno"], Dd(o["d"]["start"]), Dd(o["d"]["ship"]), "ERLEDIGT" if o["ship"] else "AKTIV", o["ordf"]))
            if o["k"] not in FULL: continue
            b = f"{fs}/Auftraege/{o['no']}"; L = [f"[KOPF]", f"AUFTRAG={o['no']}", f"REVISION={o['rev']}", f"MASCHINE={o['el']}", f"KUNDE={o['custno']}", f"NETZ={o['volt'].replace(' V, ', '/').replace(' Hz', '')}", f"LINIE={o['fa'][3:]}", f"ZEILEN={len(o['parts'])}", "[TEILE]"]
            for i, w in enumerate(o["parts"]):
                r = [s for s, m in w.route if s not in ("SM",)]; seen = list(dict.fromkeys(CODE[s] for s in r)); L.append(f"{w.no};{w.drawing};{w.de[:18]:<18};{'>'.join(seen)}")
                for j, c in enumerate(seen): pack.append((o["no"], f"FA-{w.no}", w.drawing, f"{(j + 1) * 10:04d}", c))
                for s in dict.fromkeys(r):
                    if s in ("LA", "M1", "M2", "M3"):
                        d = f"{fs}/Auftraege/26-108" if w is wrong and s == "LA" else b                          # planted: saved under another order
                        text(f"{d}/NC/{prog(w, s)}", f"%\nO{w.no}\n(AUFTRAG {o['no']})\n(TEIL {w.de.upper()} {w.drawing})\n(STATION {CODE[s]})\n(AUSZUG, PROGRAMM GEKUERZT)\nM30\n%\n")
                drawing(f"{b}/ZNG/{w.drawing}.pdf", w.drawing, w.de, w.kind, o["no"], o["dia"], at(o["d"]["eng"], 9 + i % 6, i * 3 % 60), console=o["k"] == 114 and i == 0)
                if w.kind in ("die", "mandrel"): form(f"{b}/MESS/Messplan_{w.drawing}.pdf", f"Messplan {w.drawing}", "F-52", [["Benennung", w.de, "Auftrag", o["no"]]], [["Merkmal", "Nennmaß", "Toleranz", "Messmittel"], ["Position Aufnahmebohrung X", "0,000", "± 0,025", "KMG 1"], ["Position Aufnahmebohrung Y", "0,000", "± 0,025", "KMG 1"], ["Durchmesser Aufnahmebohrung", "Ø 60 H7", "+0,030 / 0", "KMG 1"]], [190, 90, 90, 90], ["Teil vor dem Messen vier Stunden im Messraum lagern, 20 °C."], at(o["d"]["eng"], 15, i))
            text(f"{b}/{o['ordf']}", "\n".join(L) + "\n")
            form(f"{b}/MONT/Montageanleitung_ER{o['dia']}.pdf", f"Montageanleitung Extruder ER {o['dia']}-36", "F-30", [["Auftrag", o["no"], "Station", "VORM, ENDM"]], [["Schritt", "Was", "Wert"], ["1", "Zylinder auf den Rahmen setzen, ausrichten", "0,1 mm auf 1 m"], ["2", "Schnecke einbauen, von Hand drehen", "läuft leicht"], ["3", "Kopfflansch anschrauben, über Kreuz", "85 Nm"], ["4", "Werkzeugkopf und Dornhalter montieren", "Bohrung Ø 60 H7"], ["5", "Heizbänder anlegen, Nennspannung mit dem Auftragsblatt vergleichen", o["volt"].split(",")[0]], ["6", "Getriebe und Motor kuppeln, ausrichten", "0,05 mm"], ["7", "Kühltank, Abzug und Säge in Flucht stellen", "0,5 mm auf 10 m"], ["8", "Schaltschrank anschließen, Programm laden", o["tia"]]], [50, 300, 120], [], at(o["d"]["eng"], 16))
            self.sheet(f"{self.sp}/Werksplanung/Auftragsblaetter/{o['no']}_Auftragsblatt.xlsx", o, o["rev"], late=True)
            self.mail(self.j(o["d"]["free"], 14), "planung", ["fertigung", "lager"], f"{o['no']} freigegeben", f"Hallo,\n\n{o['no']} ({o['el']}) ist freigegeben, der erste Teil startet am {Dd(o['d']['start'])}.\nDer Ordner liegt auf fs01 unter Auftraege\\{o['no']}. Heute Nacht wird FLS geladen.\n\nWerksplanung")
        wcsv(f"{self.afs}/FLS_Auftragskopf.csv", ["Auftrag", "Rev", "Maschine", "Kunde", "Start", "Ende", "Status", "Datei"], head); wcsv(f"{self.afs}/FLS_Arbeitspakete.csv", ["Auftrag", "FA-Nr", "Zeichnung", "AG", "Platz"], pack)
        days = [date(2026, 11, 16 + i) for i in range(5)]; G = [("Platz", *[f"{'Mo Di Mi Do Fr'.split()[i]} {Dd(x)[:6]}" for i, x in enumerate(days)])]
        for s in CODE:
            if s == "SM": continue
            G.append((CODE[s], *["\n".join(f"FA-{w.no} ({w.order})" for b, w in sorted((l[2], w) for w in p.wos for l in w.log if l[0] == s and l[2] is not None and to_local(l[2]).date() == x))[:400] for x in days]))
        G.append(("VORM offen", "26-111 wartet auf WK-4486", "", "", "", "")); book(f"{self.sp}/Werksplanung/Feinplan_KW47.xlsx", [("KW 47", G, (12, 24, 24, 24, 24, 24))], at(date(2026, 11, 20), 12, 30))
    def it(self):
        apps = [("WE", 2, "Wareneingang"), ("LASER", 2, "Laser laden"), ("KANT", 3, "Biegeplan"), ("ROBSW", 1, "Schweißzelle"), ("SCHWEISS", 4, "Schweißplan"), ("BAZ1", 1, "NC laden"), ("DZ2", 3, "NC laden"), ("BAZ3", 2, "NC laden"), ("MESSR", 2, "Messplan"), ("LACK", 2, "Lackierplan"), ("SUMA", 2, "Stellplatz"), ("VORM", 3, "Montageanleitung"), ("ENDM", 4, "Montageanleitung"), ("PROBE", 1, "Probelauf"), ("VERS", 2, "Packliste")]
        ven = {"ROBSW", "BAZ3", "LACK"}; A = [("Nr", "Platz", "PC", "Station-App", "Holt sich", "Aus", "Uhr", "Wer kommt ran")]
        for c, n, a in apps:
            for i in range(n): A.append((len(A), c, f"PC-{c}-{i + 1}", a, "Auftragsdatei, Programm, Anleitung", "fs01, Ordner nach Auftragsnummer", "Hersteller" if c in ven and i == 0 else "Zeitserver", "nur Hersteller" if c in ven and i == 0 else "IT/OT"))
        mach = [("Flachbettlaser", 2, 2019), ("Kantbank", 3, 2008), ("Tafelschere", 1, 1998), ("Schweißplatz", 8, 2011), ("Robi-Zelle", 1, 2018), ("Strahlkabine", 1, 2006), ("Grundierkabine", 1, 2006), ("Portalfräse BAZ1", 1, 2012), ("Drehmaschine", 5, 2004), ("Bearbeitungszentrum", 4, 2014), ("Tieflochbohrmaschine", 1, 2001), ("Rundschleifmaschine", 2, 1999), ("Säge", 3, 2009), ("Lackierkabine", 2, 2016), ("Trockner", 1, 2016), ("Messmaschine KMG", 1, 2017), ("Lift mit Pufferlager Blech, Steuerung vom Hersteller", 1, 2021), ("Kran", 8, 2003), ("Montageplatz mit Hubtisch", 4, 2013), ("Teststand", 1, 2015), ("Kompressor", 2, 2010), ("Stapler", 3, 2020)]
        B = [("Nr", "Anlage", "Baujahr", "Daten")]; [B.append((len(B), f"{m} {i + 1}" if n > 1 else m, y + i, "Protokoll auf fs01" if m in ("Bearbeitungszentrum", "Messmaschine KMG") else "keine" if y < 2012 else "nur am Gerät")) for m, n, y in mach for i in range(n)]
        assert len(A) == 35 and len(B) == 57; book(f"{self.sp}/IT/Stationen_und_Anlagen_2026.xlsx", [("Stationen", A, (6, 11, 16, 20, 34, 34, 12, 16)), ("Anlagen", B, (6, 66, 10, 22))], at(date(2026, 11, 2), 9))
        for o in self.o.values():
            n = o["d"]["start"]; L = [f"{n:%d.%m.%Y} 02:00:01 START Import SAP-Aufträge und .ORD-Dateien > FLS", f"{n:%d.%m.%Y} 02:00:03 {o['no']} Kopf gelesen, Revision {o['rev']}"]
            if n < date(2026, 10, 5) or n > SNAP.date(): continue
            if o["k"] == 113: L += [f"{n:%d.%m.%Y} 02:00:04 FEHLER {o['ordf']} Zeile 14: Feld 3 hat 19 statt 18 Zeichen", f"{n:%d.%m.%Y} 02:00:04 ABBRUCH, {o['no']} nicht geladen", f"{n:%d.%m.%Y} 07:42:10 START Import von Hand", f"{n:%d.%m.%Y} 07:42:12 {o['no']} Kopf gelesen, Revision {o['rev']}"]
            L += [f"{n:%d.%m.%Y} {'07:42:13' if o['k'] == 113 else '02:00:06'} {len(o['parts'])} Arbeitspakete angelegt", f"{n:%d.%m.%Y} {'07:42:13' if o['k'] == 113 else '02:00:07'} ENDE"]
            text(f"{self.fs}/FLS_Import/Protokoll/Import_{iso(n)}.log", "\n".join(L) + "\n")
        n = self.o[113]["d"]["start"]; w = self.wrong; t = next(datetime.strptime(x.split(";")[0], "%d.%m.%Y %H:%M") for x in open(f"{self.afs}/FLS_Buchungen_20261005_20261120.csv", encoding="cp1252") if f"FA-{w.no};" in x and ";LASER;AN;" in x); self.tw = t
        self.mail(at(n, 6, 25), "fertigung", "it", "26-113 ist nicht in FLS", "Moin,\n\n26-113 sollte heute starten, die Stationen finden den Auftrag nicht. Könnt ihr bitte schauen?\n\nFertigung")
        self.mail(at(n, 7, 48), "it", ["fertigung", "planung"], "AW: 26-113 ist nicht in FLS", "Hallo,\n\nerledigt, der Auftrag ist geladen. In der Datei 26113.ORD stand in Zeile 14 ein Leerzeichen zu viel, daran ist der Import heute Nacht abgebrochen. Bitte beim Anlegen darauf achten.\n\nIT/OT")
        self.mail(t + timedelta(minutes=6), "fertigung", "it", f"Laser findet Programm {w.drawing.replace('-', '')} nicht", f"Hallo,\n\nFA-{w.no} ({w.drawing}, Auftrag {w.order}) ist am Laser angemeldet, aber er findet das Programm nicht. In FLS steht der Auftrag schon auf läuft, der Laser steht. Keine Störung am Gerät.\n\nFertigung")
    def log(self):
        rows = [("Stellplatz", "Auftrag", "Teile da", "Es fehlt")]; k_ = 1
        for o in self.o.values():
            if o["assy"] or o["d"]["start"] > SNAP.date(): continue
            here = [w for w in o["parts"] if w.log and w.log[-1][0] == "SM"]; miss = [w for w in o["parts"] if w not in here]
            rows.append((f"T{k_:02d}", o["no"], f"{len(here)} von {len(o['parts'])}", ", ".join(w.drawing + (" (gesperrt)" if w.held else "") for w in miss) if len(miss) < 6 else f"{len(miss)} Teile")); k_ += 1
        self.squares = rows; book(f"{self.sp}/Logistik/Stellplaetze_Teilelager.xlsx", [("Stand 20.11.", rows, (12, 11, 14, 60))], at(date(2026, 11, 20), 13, 20))
        W = sorted((x["got"], x["no"], SUPP[x["s"]][0], x["text"], o["psp"]) for o in self.o.values() for x in o["buys"] if x["got"] and x["got"] >= SHOW_FROM)
        book(f"{self.sp}/Logistik/Wareneingang_2026.xlsx", [("Kaufteile", [("Datum", "Bestellung", "Lieferant", "Was", "Projekt", "Fach")] + [(Dd(a), b, c, t, q, f"R{3 + i % 6}-{1 + i % 4}") for i, (a, b, c, t, q) in enumerate(W)], (12, 14, 32, 44, 12, 9))], at(date(2026, 11, 20), 13, 5))
        o = self.o[107]; book(f"{self.sp}/Logistik/Versand/{o['no']}/Packliste_{o['no']}.xlsx", [("Packliste", [("Kiste", "Inhalt", "Gewicht kg", "Geladen")] + [(1, "Extruder ohne Trichter", 4850, "16.11.2026"), (2, "Werkzeugkopf, Trichter, Heizbänder", 920, "16.11.2026"), (3, "Kühltank 1 und 2", 2100, "16.11.2026"), (4, "Abzug und Säge", 1750, "17.11.2026"), (5, "Schaltschrank, Bedienpult", 780, "17.11.2026")], (8, 40, 12, 12))], at(date(2026, 11, 17), 6, 20))
    def asm(self):
        S = self.sp; todo = {108: [("Kabelschlepp am Abzug zu kurz", "Elektro", "erledigt"), ("Tank 2: Deckel klemmt", "Montage", "offen"), ("Farbe am Rahmen ausbessern", "Montage", "offen"), ("Heizzone 5 zeigt 3 °C zu viel", "Elektro", "offen"), ("Schild Hauptschalter fehlt", "Montage", "offen"), ("Trichterdeckel fehlt, bestellt", "Einkauf", "offen"), ("Not-Halt am Abzug prüfen", "Elektro", "offen"), ("Zeichnung Schutzhaube stimmt nicht", "Konstruktion", "offen")],
              109: [("Vakuumleitung undicht", "Montage", "offen"), ("Kabelplan Blatt 23 falsch", "Konstruktion", "offen"), ("Rolle am Abzug fehlt", "Lager", "erledigt")], 110: [("Getriebe fehlt, Einkauf klärt", "Einkauf", "offen"), ("Kran erst ab Montag frei", "Montage", "erledigt"), ("Schaltschrank steht noch in der Verdrahtung", "Elektro", "offen")]}
        for k, L in todo.items(): book(f"{S}/Montage/Offene Punkte/OPL_26-{k}.xlsx", [("Offene Punkte", [("Nr", "Punkt", "Wer", "Stand")] + [(i + 1, *x) for i, x in enumerate(L)], (6, 48, 16, 12))], at(date(2026, 11, 19), 15, 20))
        for k in FULL: o = self.o[k]; self.sheet(f"{S}/Montage/Auftraege/{o['no']}/Auftragsblatt.xlsx", o, min(o["rev"], "B"))
        form(f"{S}/Montage/Probelauf/Probelaufprotokoll_26-107.pdf", "Probelaufprotokoll 26-107", "F-41", [["Kunde", self.o[107]["name"], "Maschine", self.o[107]["mno"]]], [["Messpunkt", "Soll", "Ist"], ["Massetemperatur", "205 bis 220 °C", "212 °C"], ["Ausstoß", "min. 350 kg/h", "380 kg/h"], ["Rohrdurchmesser", "63,0 bis 63,4 mm", "63,2 mm"], ["Dauer", "8 h", "8 h 10 min"], ["Abnahme durch Kunden", "", "ja, 13.11.2026"]], [170, 150, 150], ["Unterschrift: K. Brandt"], datetime(2026, 11, 13, 15, 40))
        form(f"{S}/Montage/Checklisten/Vormontage_26-110_Scan.pdf", "Checkliste Vormontage 26-110", "F-27", [["Auftrag", "26-110", "Station", "VORM"]], [["Schritt", "Soll", "Ist", "Zeichen"], ["Schnecke in Zylinder eingebaut", "", "ok", "Bu"], ["Flanschschrauben", "85 Nm", "85 Nm", "Bu"], ["Drehprobe von Hand", "leicht", "ok", "Bu"]], [190, 90, 90, 90], ["Unterschrift: W. Busch, 10.11.2026"], datetime(2026, 11, 10, 19, 50))
    def others(self):
        S = self.sp; p = self.p; k7 = self.o[107]
        book(f"{S}/Fertigung/Schichtplan_KW47.xlsx", [("KW 47", [("Bereich", "Früh", "Spät")] + [("Blech und Schweißen", 14, 11), ("Mechanik", 12, 10), ("Lackierung", 5, 4), ("Springer, Ausbildung", 8, 4)], (26, 10, 10))], at(date(2026, 11, 13), 14))
        for k in range(101, 108):
            o = self.o[k]; f = f"{S}/Service/Maschinenakten/{o['mno']} {o['name'].split()[0]}"
            book(f"{f}/Maschinenakte_{o['mno']}.xlsx", [("Akte", [("Feld", "Wert")] + [("Maschinennummer", o["mno"]), ("Auftrag", o["no"]), ("Kunde", o["name"]), ("Extruder", f"ER {o['dia']}-36"), ("Netz", o["volt"]), ("Versand", Dd(to_local(o["ship"]).date())), ("Inbetriebnahme", KW(to_local(o["ship"]).date() + timedelta(days=24)))], (24, 40))], to_local(o["ship"]).replace(tzinfo=None) + timedelta(days=2))
        spare = next(w for w in reversed(p.wos) if w.kind == "die" and w.order.startswith("E-") and w.release < from_date(date(2026, 11, 18)))
        n0 = spare.release // DAY; br = "technik@" + CUST["brabant"][3]; close = "\n\nMit freundlichen Grüßen\n"
        self.mail(at(workday(n0 - 24), 6, 22), br, "service", "Neuer Werkzeugkopf", "Goedendag,\n\nfür unsere Linie (Baujahr 2019) brauchen wir einen neuen Werkzeugkopf. Die Auftragsnummer kennen wir nicht, auf dem Schild steht M-19044.\n\nTechnische dienst\nBrabant Leidingen B.V.")
        self.mail(at(workday(n0 - 21), 10, 48), "service", br, "AW: Neuer Werkzeugkopf", f"Guten Tag,\n\nder Werkzeugkopf zu M-19044 kostet 14.800 EUR, Lieferzeit etwa sechs Wochen ab Bestellung.{close}Service\nExtruRhein GmbH")
        self.mail(at(workday(n0 - 9), 8, 37), br, "service", "Bestellung Werkzeugkopf M-19044", "Goedendag,\n\nwir bestellen den Werkzeugkopf zu M-19044 zum Preis von 14.800 EUR.\n\nTechnische dienst\nBrabant Leidingen B.V.")
        self.mail(at(workday(n0 - 7), 10, 22), "service", ["planung", "konstruktion"], f"Ersatzteil {spare.order}: Werkzeugkopf zu M-19044", f"Hallo,\n\nbitte Werkzeugkopf wie M-19044 fertigen, Ersatzteilauftrag {spare.order}. Welche Zeichnung das ist, müsst ihr in der alten Ablage nachsehen, wir haben nur die Maschinennummer.\n\nService")
        text(f"{S}/Team-Inbetriebnahme/Notizen.txt", "Teams > Inbetriebnahme > Notizen (Export)\n\n[17.11.2026 11:20] 26-107 ist raus, Fundamentplan hat der Kunde.\n[18.11.2026 09:05] Wer hat die letzte Fassung vom Stromlaufplan EL-107?\n[18.11.2026 09:41] Liegt bei Konstruktion/Auftraege. Ich habe V2 ausgedruckt dabei, V3 schicke ich dir per Mail.\n", "utf-8", "\n")
        blk = [w for w in p.wos if w.held]; inas = [o["no"] for o in self.o.values() if o["assy"] and not o["ship"]]; ready = next(r for r in self.squares if r[1] == "26-111")
        pdf(f"{S}/Werkleitung/Shopfloor_KW47.pdf", [P("Shopfloor-Runde KW 47, Freitag 20.11.2026", "Title"), tab([["Thema", "Stand"], ["Versand", "26-107 am 17.11. raus"], ["In Montage und Test", ", ".join(inas)], ["Nächste Linie 26-111", f"{ready[2]} Teilen da, es fehlt {ready[3]}"], ["Gesperrte Teile", str(len(blk))], ["Aufgabe", "Ursache Bohrungslage BAZ3 klären (Qualität)"]], [170, 290]), Spacer(1, 8), P("Zahlen von Hand aus FLS und den Listen der Abteilungen übernommen.")], datetime(2026, 11, 20, 13, 30), title="Shopfloor KW 47")
        for s in ("Geschaeftsfuehrung", "Personal"): text(f"{S}/{s}/KEIN_ZUGRIFF.txt", "Diese Seite ist nur für einen kleinen Kreis freigegeben. In der Simulation liegt hier nichts.\n", "utf-8", "\n")
        # who may open which site: W = write, R = read, empty = no access
        sites = [s for d in DEPTS.values() for s in d[1]]; R = {"Vertrieb": "", "Projekte": "lead mgmt it", "Konstruktion": "sales fine service qual it", "Auftragsplanung": "sales eng fine lead it", "Einkauf": "log it", "Finanzen": "lead mgmt", "Werksplanung": "make asm log lead rough it", "IT": "", "Logistik": "asm buy it", "Fertigung": "lead fine it", "Team-Schichtuebergabe-Mechanik": "fine maint it", "Qualitaet": "make lead eng it", "Montage": "lead service it", "Service": "sales eng it", "Team-Inbetriebnahme": "it", "Instandhaltung": "make lead it", "Werkleitung": "mgmt fine it", "Geschaeftsfuehrung": "", "Personal": ""}; both = {"Projekte": "eng rough fine service"}      # these fill in their part of the order sheet
        self.access = {s: {k: "W" if s in DEPTS[k][1] or k in both.get(s, "").split() else "R" if k in R[s].split() else "" for k in DEPTS} for s in sites}
        book(f"{S}/IT/Zugriffe_SharePoint.xlsx", [("Zugriffe", [("Seite", *[DEPTS[k][1][0] for k in DEPTS])] + [(s, *self.access[s].values()) for s in sites], (32, *[12] * 15))], at(date(2026, 10, 1), 9))
        # the same for everything that is not SharePoint
        two = lambda w, r: {k: "W" if k in w.split() else "R" if k in r.split() else "" for k in DEPTS}
        self.systems = {"Fileserver": {"Fileserver_fs01/Auftraege": two("fine it", "make asm qual"), "Fileserver_fs01/Maschinen": two("it", "make"), "Fileserver_fs01/Messraum": two("qual", "it"), "Fileserver_fs01/FLS_Import": two("fine it", "")},
                        "SAP-Listen": {"SAP_Exporte/VA05_Kundenauftraege.csv": two("sales", "rough fin fine mgmt it"), "SAP_Exporte/CS12_M-Stuecklisten.csv": two("eng", "buy fine it"), "SAP_Exporte/COOIS_FAUF_EXPORT.csv": two("fine", "log qual it"), "SAP_Exporte/MB51_Materialbelege.csv": two("log", "buy fin it"), "SAP_Exporte/ME2M_Bestellungen.csv": two("buy", "fin log it"), "SAP_Exporte/CO_Rueckmeldungen.csv": two("fin", "fine it")},
                        "FLS": {"FLS_MES_Export": two("it", "fine log make qual asm lead")},
                        "Postfaecher": {f"Postfaecher/{b}": two(k if b == d[2][0] or k in ("qual", "mgmt") else "", "") for k, d in DEPTS.items() for b in d[2]}}
        name = [DEPTS[k][1][0] for k in DEPTS]
        book(f"{S}/IT/Zugriffe_Systeme.xlsx", [(t, [("Ablage" if t != "Postfaecher" else "Postfach", *name)] + [(a.split("/", 1)[-1], *v.values()) for a, v in L.items()] + ([("Persönliche Postfächer öffnet nur, wem sie gehören.",)] if t == "Postfaecher" else []), (34, *[12] * 15)) for t, L in self.systems.items()], at(date(2026, 10, 1), 9, 20))
    def everyday(self):
        """the mails around the snapshot that fill every mailbox: questions, dates, notices. None of them names the filter or the coolant at CNC 3."""
        self.n0 = self.n
        t = lambda d, m, h, mi: datetime(2026, m, d, h, mi); M = self.mail; S = "\n\n"; C = lambda k, a: f"{a}@{CUST[k][3]}"; O = self.o; every = [d[2][0] for d in DEPTS.values()]; hall = ["fertigung", "montage", "lager"]
        de = lambda x, sign: f"Hallo,\n\n{x}\n\n{sign}"; gt = lambda x, sign: f"Guten Tag,\n\n{x}\n\nMit freundlichen Grüßen\n{sign}"; enl = lambda x, sign: f"Hello,\n\n{x}\n\nKind regards\n{sign}"
        # to everyone
        M(t(28, 10, 10, 15), "personal", every, "Ersthelfer gesucht", de("wir brauchen zwei neue Ersthelfer, einen je Schicht. Der Kurs dauert einen Tag. Bitte bis 13.11. melden.", "Personal"))
        M(t(3, 11, 9, 5), "personal", every, "Betriebsruhe 24.12. bis 6.1.", de("das Werk ist vom 24.12.2026 bis 06.01.2027 geschlossen. Bitte den Urlaub bis 20.11. eintragen.", "Personal"))
        M(t(10, 11, 8, 20), "it", every, "Neue Teams und SharePoint", de("wer in Teams ein neues Team anlegt, legt damit auch eine SharePoint-Seite an. Wir haben inzwischen 19 Seiten. Bitte vorher kurz bei uns melden.", "IT/OT"))
        M(t(12, 11, 7, 30), "it", hall + ["planung", "qualitaet"], "FLS gestern Abend", de("FLS war gestern in der Spätschicht etwa 10 Minuten nicht erreichbar, wir haben neu gestartet. Wer in der Zeit gebucht hat, bitte die Buchung prüfen.", "IT/OT"))
        M(t(19, 11, 10, 40), "leitung", hall + ["qualitaet"], "Besuch am 25.11.", de("am 25.11. um 10 Uhr kommt Besuch in die Halle. Bitte die Wege frei halten.", "Werkleitung"))
        for i in range(7): d = date(2026, 10, 5) + timedelta(days=7 * i); M(at(d, 6, 31 + i * 11 % 29), "planung", hall, f"Feinplan {KW(d)}", de(f"der Feinplan für {KW(d)} liegt in Werksplanung. Er ändert sich jeden Mittag, bitte immer dort nachsehen und nicht ausdrucken.", "Werksplanung"))
        # customers and sales
        us, ha, we, mo = C("tamarack", "projects"), C("halden", "logistics"), C("weser", "technik"), C("moravia", "technik")
        M(t(8, 10, 16, 20), us, "t.vogt", "PO-77120: electrical data", enl("our electrician has seen 400 V, 50 Hz in your data sheet. Our plant has 480 V, 60 Hz. Please confirm that the line is built for it.", "Tamarack Pipe Works Inc."))
        M(t(17, 11, 15, 5), us, "t.vogt", "PO-77120: test run on 3 December", enl("two of us will come for the test run on 3 December and want to book the flights this week. Is the date firm?", "Tamarack Pipe Works Inc."))
        M(t(18, 11, 8, 40), "t.vogt", "montage", "26-111: Probelauf am 3.12.?", de("der Kunde will diese Woche Flüge für den Probelauf am 3.12. buchen. Hält der Termin?", "T. Vogt"))
        M(t(19, 11, 7, 20), "montage", "t.vogt", "AW: 26-111: Probelauf am 3.12.?", de("uns fehlt noch der Werkzeugkopf. Ohne den fangen wir mit der Vormontage nicht an. Frag bitte die Planung.", "Montage"))
        M(t(19, 11, 8, 5), "t.vogt", "planung", "WG: 26-111: Probelauf am 3.12.?", de("könnt ihr mir heute einen Termin sagen? Der Kunde wartet.", "T. Vogt"))
        M(t(17, 11, 11, 30), ha, "t.vogt", f"Order {O[110]['po']}: loading date", enl(f"our carrier needs the loading date for order {O[110]['po']}. Is week {O[110]['d']['ship'].isocalendar()[1]} still right?", "Halden Rør AS"))
        M(t(18, 11, 9, 30), "t.vogt", ha, f"RE: Order {O[110]['po']}: loading date", enl(f"yes, week {O[110]['d']['ship'].isocalendar()[1]}, as planned.", "T. Vogt"))
        M(t(12, 11, 14, 35), we, "s.adler", "Probelauf 26-108", gt("wir kommen am 20.11. zu dritt zum Probelauf. Treffpunkt um 9 Uhr am Empfang?", "Weserland Rohrtechnik GmbH"))
        M(t(13, 11, 8, 15), "s.adler", we, "AW: Probelauf 26-108", gt("ja, 9 Uhr am Empfang. Bitte Sicherheitsschuhe mitbringen.", "S. Adler"))
        M(t(4, 11, 10, 12), C("weser", "purchasing"), "vertrieb", "Anfrage: weitere Linie", gt("wir planen noch eine Linie für PE-Rohre bis 160 mm. Können Sie uns bis Ende November ein Angebot machen?", "Weserland Rohrtechnik GmbH"))
        M(t(13, 11, 9, 48), C("brabant", "purchasing"), "vertrieb", "Price for a spare screw", enl("please send us a price for a spare screw, diameter 45 mm, for order 26-109.", "Brabant Leidingen B.V."))
        M(t(19, 11, 13, 25), C("alcarria", "purchasing"), "vertrieb", f"Order {O[112]['po']}: colour", enl(f"is it still possible to change the colour of our line (order {O[112]['po']}) to RAL 7035?", "Tubos Alcarria S.L."))
        M(t(11, 11, 13, 30), "s.adler", "auftragsplanung", "Anfrage Weserland: Versand KW 20?", de("Weserland fragt noch eine Linie bis 160 mm an. Geht Versand in KW 20?", "S. Adler"))
        M(t(12, 11, 10, 5), "auftragsplanung", "s.adler", "AW: Anfrage Weserland: Versand KW 20?", de("frühestens KW 22. Bis KW 17 ist alles vergeben, und bis Weihnachten kommt noch mehr dazu.", "Auftragsplanung"))
        # money
        for k in FULL: o = O[k]; M(self.j(o["paid"], 11), "finanzen", box(o["pm"]), f"Zahlungseingang {o['no']}", de(f"die 30 % zu {o['no']} sind heute eingegangen.", "Finanzen"))
        M(t(13, 11, 10, 20), "finanzen", ["m.reuter", "lager"], "26-107 darf verladen werden", de("die zweite Rate zu 26-107 ist da. Die Linie darf raus.", "Finanzen"))
        M(t(20, 11, 9, 20), "finanzen", ["s.adler", "lager"], "26-108: zweite Rate fehlt noch", de("die Rechnung über 60 % ist beim Kunden, das Geld ist noch nicht da. Bitte erst verladen, wenn wir Bescheid geben.", "Finanzen"))
        for o in O.values():
            for x in o["buys"]:
                if not x["got"] or x["got"] < date(2026, 10, 12): continue
                n, dom = SUPP[x["s"]]; b, i = later(x["got"], -1) if later(x["got"], -1) < x["got"] else x["got"], later(x["got"], 3)
                if x["got"] >= date(2026, 11, 2): M(at(b, 7 if b == x["got"] else 14 + int(x["no"]) % 3, int(x["no"]) * 7 % 59), f"versand@{dom}", "einkauf", f"Versandanzeige {x['no']}", gt(f"Ihre Bestellung {x['no']}, {x['text']}, ist unterwegs. Ankunft bei Ihnen am {Dd(x['got'])}.", n))
                if i < SNAP.date(): M(at(i, 8 + int(x["no"]) % 5, int(x["no"]) * 13 % 59), f"rechnung@{dom}", "finanzen", f"Rechnung zu Bestellung {x['no']}", gt(f"heute ist unsere Rechnung zu Ihrer Bestellung {x['no']} an Sie rausgegangen.", n))
        # suppliers
        w = O[113]["buys"][1]; assert not w["got"] and Dd(w["want"]) == "23.11.2026"
        M(t(19, 11, 10, 55), "versand@" + SUPP["motor"][1], "einkauf", f"Versandanzeige {w['no']}", gt(f"Ihre Bestellung {w['no']}, {w['text']}, ist unterwegs. Ankunft bei Ihnen am {Dd(w['want'])}.", SUPP["motor"][0]))
        M(t(4, 11, 11, 15), "vertrieb@schmiede-bergfeld.example", "einkauf", "Preise ab 01.01.2027", gt("ab dem 01.01.2027 steigen unsere Preise um 3,5 %. Bestellungen bis 11.12. rechnen wir noch zum alten Preis ab.", "Schmiede Bergfeld"))
        M(t(12, 11, 14, 10), "info@" + SUPP["vakuum"][1], "einkauf", "Betriebsferien", gt("wir haben vom 23.12. bis 08.01. geschlossen. Bitte bestellen Sie rechtzeitig.", SUPP["vakuum"][0]))
        M(t(16, 11, 13, 15), "einkauf", "it", "Zugriff auf Projekte", de("wir kommen nicht auf die Seite Projekte. Können wir Leserechte bekommen?", "Einkauf"))
        M(t(17, 11, 8, 10), "it", "einkauf", "AW: Zugriff auf Projekte", de("die Rechte vergibt der Vertrieb. Bitte dort melden.", "IT/OT"))
        # engineering
        g = next(w for w in O[114]["parts"] if w.kind == "frame").drawing
        M(t(10, 11, 9, 35), "fertigung", "konstruktion", f"Zeichnung {g}: Maß fehlt", de(f"auf {g} fehlt das Maß für die linke Konsole. Wir haben den Rahmen zurückgestellt.", "Fertigung"))
        M(t(10, 11, 13, 50), "konstruktion", "fertigung", f"AW: Zeichnung {g}: Maß fehlt", de("es sind 240 mm. Wir tragen es nach.", "Konstruktion"))
        M(t(18, 11, 10, 20), "montage", "konstruktion", "26-108: Schutzhaube", de("die Schutzhaube passt nicht zur Zeichnung, die Bohrungen sitzen woanders. Wir haben sie von Hand angepasst. Bitte die Zeichnung ändern.", "Montage"))
        M(t(19, 11, 14, 30), "montage", "konstruktion", "26-109: Kabelplan Blatt 23", de("auf Blatt 23 sind zwei Klemmen vertauscht. Bitte prüfen.", "Montage"))
        M(t(6, 11, 7, 55), "konstruktion", "it", "Programm EL-111 liegt nur auf KON-E04", de("das Steuerungsprogramm für EL-111 liegt nur lokal auf dem PC KON-E04. Wo können wir das sichern?", "Konstruktion, Elektro"))
        M(t(9, 11, 8, 30), "it", "konstruktion", "AW: Programm EL-111 liegt nur auf KON-E04", de("dafür gibt es noch keinen Ordner auf fs01. Wir melden uns.", "IT/OT"))
        M(t(18, 11, 10, 5), "konstruktion", "service", "Stromlaufplan EL-107 V3", de("hier die letzte Fassung. V2 bitte wegwerfen.", "Konstruktion"), [f"{self.sp}/Konstruktion/Auftraege/EL-107/Elektro/Stromlaufplan_EL-107_V3.pdf"])
        # hall, stores, service
        M(t(12, 11, 15, 20), "dispo@spedition-auermann.example", "lager", "Abholung 26-107", gt("der erste LKW kommt am 16.11. um 13 Uhr, der zweite am 17.11. um 6 Uhr.", "Spedition Auermann"))
        M(t(19, 11, 8, 30), "montage", "qualitaet", "WK-4486: wann frei?", de("wann bekommen wir den Werkzeugkopf WK-4486 für 26-111?", "Montage"))
        M(t(19, 11, 11, 10), "qualitaet", "montage", "AW: WK-4486: wann frei?", de("noch nicht. Er ist gesperrt, auch nach zwei Nacharbeiten. Wir suchen die Ursache.", "Qualität"))
        M(t(16, 11, 8, 5), "qualitaet", ["leitung", "fertigung", "konstruktion"], "Qualitätsrunde morgen, 10 Uhr", de("die Folien liegen in Qualitaet/Runden.", "Qualität"))
        M(t(28, 10, 6, 20), "fertigung", "instandhaltung", "Druckluft schwach", de("gestern Abend war die Druckluft in Halle 1 schwach. Bitte den Kompressor ansehen.", "Fertigung"))
        M(t(28, 10, 11, 40), "instandhaltung", "fertigung", "AW: Druckluft schwach", de("läuft wieder, wir beobachten es.", "Instandhaltung"))
        M(t(18, 11, 14, 20), "fertigung", "instandhaltung", "Tor 3 in Halle 2", de("Tor 3 schließt nicht ganz, es zieht. Könnt ihr bitte schauen?", "Fertigung"))
        M(t(19, 11, 9, 10), "instandhaltung", "fertigung", "AW: Tor 3 in Halle 2", de("die Laufrolle ist bestellt und kommt Montag. Bis dahin bitte von Hand zuschieben.", "Instandhaltung"))
        M(t(9, 11, 8, 15), we, "service", "M-26101: Temperatur in Zone 3 schwankt", gt("an unserer neuen Linie schwankt die Temperatur in Zone 3 um etwa 6 °C. Was können wir tun?", "Weserland Rohrtechnik GmbH"))
        M(t(9, 11, 13, 30), "service", we, "AW: M-26101: Temperatur in Zone 3 schwankt", gt("bitte zuerst prüfen, ob der Fühler in Zone 3 fest sitzt. Wir rufen morgen an.", "Service"))
        M(t(17, 11, 16, 5), mo, "service", "M-26107: start-up", enl("the machine has left your plant. When does your crew arrive?", "Moravia Potrubí s.r.o."))
        M(t(18, 11, 10, 15), "service", mo, "RE: M-26107: start-up", enl(f"in week {(to_local(O[107]['ship']).date() + timedelta(days=24)).isocalendar()[1]}. The foundation has to be ready by then.", "Service"))
        # management and HR
        M(t(12, 11, 9, 20), "fertigung", "personal", "AW: Ersthelfer gesucht", de("aus der Frühschicht meldet sich einer.", "Fertigung"))
        M(t(17, 11, 10, 0), "personal", ["gf", "leitung"], "Stellen 2027", de("bitte bis 04.12. die Stellen für 2027 melden.", "Personal"))
        M(t(20, 11, 7, 30), "gf", "leitung", "Zahlen für den Beirat", de("ich brauche bis nächsten Freitag die Liefertreue und die offenen Linien.", "Geschäftsführung"))
        # seven times somebody asks for access. Nobody says no, and on 20 Nov nobody has it
        self.doors = {}
        def door(k, a, b, t1, s1, x1, sign1, t2, x2, sign2):
            M(t1, a, b, s1, de(x1, sign1)); n = self.n; M(t2, b, a, f"AW: {s1}", de(x2, sign2)); self.doors[k] = f"{self.out}/Postfaecher/{a}/Posteingang/{t2:%Y%m%d_%H%M}"
        WL = "Werkleitung"; ki = "wir wollen die Ursache an BAZ3 mit einem KI-Werkzeug suchen. "
        door("sales", "einkauf", "vertrieb", t(17, 11, 9, 20), "Leserechte auf Projekte", "IT schickt uns zu euch. Können wir die Seite Projekte lesen? Wir arbeiten sonst mit alten Auftragsblättern.", "Einkauf", t(18, 11, 16, 5), "auf der Seite liegen auch Preise und Zahlungen, das müssen wir erst mit der Geschäftsführung klären. Braucht ihr ein einzelnes Blatt? Dann schreibt uns die Auftragsnummer.", "Vertrieb")
        door("buy", "einkauf", "it", t(18, 11, 9, 5), "Postfach A. Lorenz", "könnt ihr in das Postfach von A. Lorenz schauen? Ostermoor sagt am Telefon, die Nachricht zum Getriebe für 26-110 ging am Montag an ihn. Mehr weiß dort heute keiner.", "Einkauf", t(18, 11, 11, 15), "das dürfen wir nicht einfach öffnen. Private Mails sind bei uns nie geregelt worden, da muss erst der Datenschutz zustimmen. A. Lorenz ist am 30.11. wieder da.", "IT/OT")
        door("qual", "leitung", "qualitaet", t(18, 11, 7, 50), "BAZ3: Messprotokolle", ki + "Dafür brauchen wir alle Messprotokolle seit Oktober. Könnt ihr uns den Ordner freigeben?", WL, t(18, 11, 10, 35), "die Protokolle geben wir erst frei, wenn wir sie selbst ausgewertet haben. Sonst diskutiert jeder über einzelne Werte. Der Stand kommt in der Qualitätsrunde am 24.11.", "Qualität")
        door("it", "leitung", "it", t(18, 11, 7, 52), "BAZ3: Maschinenlog", ki + "Dafür brauchen wir das Log der Maschine seit Oktober.", WL, t(18, 11, 13, 20), "welches Werkzeug ist das, und wo gehen unsere Daten hin? Das müssen wir erst prüfen, und das schaffen wir nicht vor dem 7.12. Bis dahin läuft das SAP-Update, und wir sind zu sechst.", "IT/OT")
        door("maint", "leitung", "instandhaltung", t(18, 11, 7, 55), "BAZ3: war da etwas?", ki + "Ist euch im Oktober oder November etwas aufgefallen?", WL, t(18, 11, 12, 5), "Jahreswartung war am 29.10., steht in der Liste. Danach lief die Maschine. An uns liegt es nicht.", "Instandhaltung")
        door("log", "leitung", "lager", t(18, 11, 7, 57), "BAZ3: Materialbewegungen", ki + "Dafür brauchen wir die Materialbewegungen aus SAP.", WL, t(18, 11, 9, 40), "ich kann mir die Liste ansehen, aber nicht speichern, der Export aus SAP ist für uns gesperrt. Reicht euch ein Bildschirmfoto?", "Lager")
        door("mgmt", "leitung", "personal", t(18, 11, 8, 1), "BAZ3: Buchungen der Schichten", ki + "Dafür brauchen wir die Buchungen aus FLS seit Oktober.", WL, t(19, 11, 9, 25), "die Buchungen dürft ihr ansehen, ein KI-Werkzeug darf das noch nicht. Da stehen Personalnummern drin, und so einem Werkzeug muss erst der Betriebsrat zustimmen. Die nächste Sitzung ist am 9.12.", "Personal")
        w, a, _, subj, body = unwritten.MAIL; M(datetime(*w), "personal", every, subj, body)
    def sapx(self):
        wcsv(f"{self.sap}/VA05_Kundenauftraege.csv", ["Verkaufsbeleg", "Auftraggeber", "Name", "Bestellnummer", "Belegdatum", "Projekt", "Material", "Menge", "ME", "Wunschlieferdatum"], [(o["no"], o["custno"], o["name"], o["po"], Dd(o["d"]["po"]), o["psp"], o["el"], "1,000", "ST", Dd(o["d"]["ship"])) for o in self.all])
        rows = []
        for k in FULL:
            o = self.o[k]
            for w in o["parts"]: rows.append((o["el"], "VORM" if w.kind in ("barrel", "screw", "die", "mandrel", "gear") else "ENDM", w.drawing, w.de, "1,000", "ST", "E"))
            for x in o["buys"][:5]: rows.append((o["el"], "ENDM", x["typ"], x["text"], "1,000", "ST", "F"))        # typed in when the part was ordered
        wcsv(f"{self.sap}/CS12_M-Stuecklisten.csv", ["Material", "Verwendung", "Komponente", "Kurztext", "Menge", "ME", "Beschaffung"], sorted(rows))
    # ------------------------------------------------------------------
    def write(self):
        for f in (self.sales, self.eng, self.rough, self.buy, self.fin, self.fine, self.it, self.log, self.asm, self.others, self.sapx, self.everyday): f()
        shutil.rmtree(f"{self.out}/_tmp"); return self

HOW = {"hand": "by hand", "mail": "by e-mail", "night": "at night", "auto": "by itself"}
# from, to, what, how, a file that shows it, and which system if one end is a system. srv = SAP, MES and file server; out = customers and suppliers
ST_ = "SharePoint/IT/Stationen_und_Anlagen_2026.xlsx"; MES_ = "FLS_MES_Export/FLS_Buchungen_20261005_20261120.csv"; IN = lambda b: f"Postfaecher/{b}/Posteingang"; OUT = lambda b: f"Postfaecher/{b}/Gesendet"
FLOWS = [("out", "sales", "Order", "mail", IN("vertrieb")), ("sales", "out", "Order confirmation", "mail", OUT("t.vogt")), ("sales", "srv", "Customer order and project", "hand", "SAP_Exporte/VA05_Kundenauftraege.csv", "SAP"),
    ("sales", "eng", "Order sheet", "mail", IN("konstruktion")), ("sales", "rough", "Order sheet", "mail", IN("auftragsplanung")), ("sales", "buy", "Order sheet", "mail", IN("einkauf")), ("sales", "fine", "Order sheet", "mail", IN("planung")), ("sales", "asm", "Order sheet", "mail", IN("montage")), ("sales", "fin", "Order sheet", "mail", IN("finanzen")),
    ("eng", "buy", "Parts to order early", "mail", OUT("konstruktion")), ("eng", "srv", "Parts list", "hand", "SAP_Exporte/CS12_M-Stuecklisten.csv", "SAP"), ("eng", "service", "Wiring plan", "mail", OUT("konstruktion")), ("rough", "sales", "Delivery week", "mail", IN("t.vogt")), ("rough", "fine", "Dates of the rough plan", "mail", IN("planung")), ("rough", "buy", "Dates of the rough plan", "mail", IN("einkauf")),
    ("buy", "out", "Purchase order", "mail", "SharePoint/Einkauf/Bestellungen"), ("out", "buy", "Date of delivery", "mail", IN("a.lorenz")), ("buy", "srv", "Date of delivery", "hand", "SAP_Exporte/ME2M_Bestellungen.csv", "SAP"),
    ("fin", "out", "Invoice", "mail", OUT("finanzen")), ("out", "fin", "Supplier's invoice", "mail", IN("finanzen")), ("srv", "fin", "Costs per project", "night", "SharePoint/Finanzen/Nachkalkulation", "SAP"), ("fin", "sales", "Money has arrived", "mail", IN("t.vogt")), ("fin", "mgmt", "Monthly figures", "mail", IN("gf")),
    ("srv", "fine", "New jobs", "night", "SAP_Exporte/COOIS_FAUF_EXPORT.csv", "SAP"), ("fine", "srv", "Folder for the stations", "hand", "Fileserver_fs01/Auftraege", "File server"), ("fine", "make", "Order released", "mail", IN("fertigung")), ("fine", "log", "Order released", "mail", IN("lager")), ("fine", "make", "Week plan", "mail", IN("fertigung")), ("fine", "asm", "Week plan", "mail", IN("montage")), ("fine", "log", "Week plan", "mail", IN("lager")),
    ("it", "srv", "Orders from SAP to the MES", "night", "Fileserver_fs01/FLS_Import/Protokoll", "SAP, MES"), ("make", "it", "Question: a file does not load", "mail", IN("it")), ("it", "make", "Answer: it loads again", "mail", OUT("it")),
    ("srv", "make", "Program and drawing", "auto", "Fileserver_fs01/Auftraege", "File server"), ("srv", "asm", "Assembly instruction", "auto", ST_, "File server"), ("srv", "qual", "Measuring plan", "auto", ST_, "File server"), ("qual", "srv", "Measuring report", "auto", "Fileserver_fs01/Messraum/Protokolle", "File server"),
    ("make", "srv", "Start and end of a job", "hand", MES_, "MES"), ("asm", "srv", "Start and end of a job", "hand", MES_, "MES"), ("log", "srv", "Start and end of a job", "hand", MES_, "MES"), ("qual", "srv", "Start and end of a job", "hand", MES_, "MES"),
    ("log", "srv", "Goods received", "hand", "SharePoint/Logistik/Wareneingang_2026.xlsx", "SAP"), ("log", "asm", "List of ready parts", "hand", "SharePoint/Logistik/Stellplaetze_Teilelager.xlsx"), ("qual", "make", "Part blocked or free", "mail", OUT("qualitaet")), ("asm", "buy", "Missing parts", "mail", IN("einkauf")), ("asm", "service", "Test report", "hand", "SharePoint/Montage/Probelauf"),
    ("out", "service", "Spare part wanted", "mail", IN("service")), ("service", "fine", "Spare part order", "mail", OUT("service")), ("make", "maint", "Machine is down", "mail", IN("instandhaltung")), ("srv", "lead", "Bookings of the week", "hand", "SharePoint/Werkleitung", "MES"), ("lead", "mgmt", "Weekly board", "hand", "SharePoint/Werkleitung")]

KEY = """# Planted differences in out/company (not for the investigator)

Snapshot: Friday 20 Nov 2026, 14:00. The fault at CNC 3 is described in the main answer key. These four are new:

1. **Old order sheet, order 26-111.** Purchasing ordered the heater bands on {od} (purchase order {heat}) from the sheet of that time: 400 V, a default of the quote tool that nobody had checked. The customer named 480 V, 60 Hz on 8 Oct (mailbox `t.vogt`). Revision C of 12 Oct went to three departments only: R&D, rough planning, factory planning. Purchasing and Assembly still hold revision B with 400 V and cannot open the site `Projekte`; on 16 Nov Purchasing asked IT for access and was sent on to Sales; on 18 Nov Sales wanted to ask the management first and offered to send single sheets. So nobody changed the order, and the 400 V bands are {got}. SAP parts list and purchase order say 400 V, engineering parts list, assembly instruction and wiring plan say 480 V. No system reports a problem. At 480 V the bands give about 44 % more heat than they are built for. The other bought parts are fine: motor on a converter, pumps for 400/480 V, control package to UL 508A.
2. **Late gearbox, order 26-110.** Wanted for 02.11.2026, confirmed for 13.11.2026 (purchase order {gear}). On 16 Nov the supplier wrote that it comes on 08.12.2026. That mail sits only in the personal mailbox `a.lorenz`, whose owner is away until 27 Nov. Assembly, purchasing and stores ask each other without finding it; the supplier says on the phone that it wrote to A. Lorenz; IT may not open the mailbox without data protection (18 Nov). On 18 Nov Sales still promises the customer week 49, before the gearbox is even there. A right extra answer: the same gearbox GX-75 for 26-111 (purchase order {swap}) is in the stores since {swapgot}, and that line cannot start anyway because WK-4486 is blocked.
3. **Program in the wrong folder, job FA-{fa}.** `{nc}` for order {order} was saved under `Fileserver_fs01/Auftraege/26-108/NC`. The laser job was booked in at {t}, the MES shows it as running, the laser stands still. The answer from IT is still open at the snapshot.

Doors: on 18 Nov factory management asks five departments for the CNC 3 records (mailbox `leitung`). Nobody says no, nobody delivers by 20 Nov: quality after its own check (24 Nov), IT has to check the tool first and has no time before 7 Dec, HR needs the works council (9 Dec), stores can see the list in SAP but may not save it, maintenance says it is not them. Factory management may look at the MES bookings itself; the AI may not yet. None of the five answers names the filter.

4. **The fix only one man knows, CNC 1, fault 4417.** Described at the end of the main answer key. Manufacturing can open the messages of the machine, the shift chat, the list of repairs and its own copy of the mail from HR: enough to find Jens Wolter in IT. No file says what he does.

Already solved within the data: on {imp} the night import of 26-113 stopped because of one blank too many in line 14 of `26113.ORD`.
"""
README = """# ExtruRhein, the whole company on Friday 20 Nov 2026, 14:00

Fictional. People, customers and suppliers are invented; any match with a real one is chance. Mail addresses end in `.example`. Files are German, as in a German plant.

| Department | People | SharePoint sites | Mailboxes | Also uses |
|---|---|---|---|---|
{rows}

`SharePoint/` one folder per site. `Postfaecher/` one folder per mailbox. `Fileserver_fs01/` what stations and machines read and write. `SAP_Exporte/`, `FLS_MES_Export/` lists exported from SAP and from the MES (called FLS).

The order sheet (`SharePoint/Projekte/<order>/01 Auftrag/`) opens every order; the other departments keep copies, and a copy holds what was known on its date.

Complete files exist for orders 26-107 to 26-116. Older and newer orders stand only in the lists. Drawings are simple outlines. For spare part orders (`E-...`) only routing slips are here; their programs and drawings are left out. Headcounts, prices and habits are assumptions, not statistics.
"""

def order_sheet(path):
    """reads an order sheet back: order, revision, all fields"""
    from openpyxl import load_workbook
    ws = load_workbook(path)["Kopfdaten"]; m = re.match(r"Revision (\w), (\S+)\.", ws["A2"].value or ""); return dict(no=(ws["A1"].value or "").split()[-1], rev=m and m.group(1), f={r[0]: r[1] for r in ws.iter_rows(min_row=6, values_only=True) if r[2]})

def check(c, out):
    """the story must hold in the files themselves, not only in this program"""
    import csv, glob
    S = {f: order_sheet(f) for f in glob.glob(f"{out}/SharePoint/**/*uftragsblatt*.xlsx", recursive=True) if "Vorlage" not in f}; old = []
    for f, s in S.items():
        o = next(x for x in c.o.values() if x["no"] == s["no"])
        if s["rev"] != o["rev"]: old.append(f[len(out) + 1:])
        assert s["f"]["SAP-Projekt"] == o["psp"] and s["f"]["Auftragsnummer"] == o["no"]
        if s["rev"] == o["rev"]: assert s["f"]["Netzspannung"] == o["volt"], f
    assert sorted(old) == ["SharePoint/Einkauf/Auftragsblaetter/Auftragsblatt 26-111.xlsx", "SharePoint/Montage/Auftraege/26-111/Auftragsblatt.xlsx"], old
    rd = lambda f: list(csv.DictReader(open(f"{out}/{f}", encoding="cp1252"), delimiter=";"))
    va, me, kopf, afs = rd("SAP_Exporte/VA05_Kundenauftraege.csv"), rd("SAP_Exporte/ME2M_Bestellungen.csv"), rd("FLS_MES_Export/FLS_Auftragskopf.csv"), rd("FLS_MES_Export/FLS_Buchungen_20261005_20261120.csv")
    assert len(va) == len(c.all) and all(k["Rev"] == c.o[int(k["Auftrag"][3:])]["rev"] for k in kopf)
    g = next(x for x in me if x["Einkaufsbeleg"] == c.o[110]["buys"][0]["no"]); assert (g["Lieferdatum"], g["Bestaetigt"], g["Wareneingang"]) == ("02.11.2026", "13.11.2026", "")
    late = [x for x in me if not x["Wareneingang"] and datetime.strptime(x["Bestaetigt"], "%d.%m.%Y") < datetime(2026, 11, 19)]; assert late == [g], late
    nc = f"{c.wrong.drawing.replace('-', '')}.nc"; hit = glob.glob(f"{out}/Fileserver_fs01/Auftraege/*/NC/{nc}"); assert len(hit) == 1 and "/26-108/" in hit[0]
    bk = [b for b in afs if b["FA-Nr"] == f"FA-{c.wrong.no}" and b["Platz"] == "LASER"]; assert len(bk) == 1 and bk[0]["Art"] == "AN", bk
    for x in FLOWS: assert os.path.exists(f"{out}/{x[4]}") and ("srv" in x[:2]) == (len(x) == 6), x
    for k in FULL:
        for a, f, n in c.names(c.o[k]): assert f in ("", "SAP, Projekt") or os.path.exists(f"{out}/{f.split(' (')[0]}"), f
        assert c.o[k]["d"]["ship"] < date(2026, 12, 24) or c.o[k]["d"]["ship"] > date(2027, 1, 6)
    heat = [x for x in me if x["Projekt"] == "P-26111" and "Heizband" in x["Kurztext"]][0]; assert "400 V" in heat["Kurztext"]
    hits = [f for f in glob.glob(f"{out}/Postfaecher/**/*.eml", recursive=True) if b"08.12.2026" in open(f, "rb").read()]; assert len(hits) == 1 and "/a.lorenz/" in hits[0], hits
    # no sheet knows the future: dates of the rough plan, drawings, purchase orders and shop numbers only once they exist
    from openpyxl import load_workbook
    for f, x in S.items():
        o = next(y for y in c.o.values() if y["no"] == x["no"]); day = SNAP.date() if "/01 Auftrag/" in f or "/Werksplanung/" in f else next(d for a, d, *_ in o["revs"] if a == x["rev"]); w = load_workbook(f)
        assert bool(x["f"]["Montagestart"]) == (o["d"]["rough"] <= day) and bool(x["f"]["Stationsdatei"]) == (o["d"]["free"] <= day), f
        assert any(y[2] and "WK-" in y[2] for y in w["Baugruppen"].iter_rows(values_only=True)) == (o["d"]["eng"] <= day) and any(y[0] == "Einkauf" for y in w["Ablage"].iter_rows(values_only=True)) == (o["d"]["buy"] <= day), f
    # released orders have a complete folder; nothing is due while the plant is closed; the visitors come after the test run has started
    for k in FULL:
        b = f"{out}/Fileserver_fs01/Auftraege/26-{k}"; assert len(os.listdir(f"{b}/ZNG")) == len(c.o[k]["parts"]) and os.path.exists(f"{b}/{c.o[k]['ordf']}"); assert not date(2026, 12, 24) <= c.o[k]["d"]["ship"] <= date(2027, 1, 6)
    t108 = next(datetime.strptime(b["Buchung"], "%d.%m.%Y %H:%M") for b in afs if b["FA-Nr"] == "FA-208908" and b["Platz"] == "PROBE"); assert t108 < datetime(2026, 11, 20, 9), t108
    box_ = {b: k for k, d in DEPTS.items() for b in d[2]}
    from email import message_from_bytes, policy
    seen = {}
    for f in glob.glob(f"{out}/Postfaecher/**/*.eml", recursive=True):
        m = message_from_bytes(open(f, "rb").read(), policy=policy.default); d = m["Date"].datetime.replace(tzinfo=None); assert d <= SNAP and d.weekday() < 5 and 5 <= d.hour < 18, (f, d)
        body = m.get_body().get_content()
        for site in c.access:                                  # a mail only sends people to sites they can open
            if re.search(rf"\b(liegt|liegen) in {site}\b", body):
                for a in m["To"].addresses: assert a.domain != DOM or c.access[site][box_[a.username]], (f, site, a.username)
        n = int(f[-7:-4]); seen[n] = f
        if n > c.n0: assert not re.search("ilter|ühlmittel|7041", m.get_body().get_content()) and ("BAZ3" not in m.get_body().get_content() or "BAZ3:" in str(m["Subject"])), f
    assert all(len(os.listdir(f"{out}/Postfaecher/{b}/Posteingang")) for d in DEPTS.values() for b in d[2] if b != "messraum")
    return S, old, heat, nc

def write(p, raw, out, key):
    c = Company(p, out, raw).write(); S, old, heat, nc = check(c, out); D = DEPTS
    open(f"{out}/README.md", "w", encoding="utf-8").write(README.format(rows="\n".join(f"| {d[0]} | {d[3]} | {', '.join(d[1])} | {', '.join(d[2])} | {', '.join(d[4]) or 'nothing else'} |" for d in D.values())))
    open(f"{key}/company_key.md", "w", encoding="utf-8").write(KEY.format(od=heat["Belegdatum"], heat=heat["Einkaufsbeleg"], got=f"in the stores since {heat['Wareneingang']}" if heat["Wareneingang"] else f"due on {heat['Lieferdatum']}", gear=c.o[110]["buys"][0]["no"], swap=c.o[111]["buys"][0]["no"], swapgot=Dd(c.o[111]["buys"][0]["got"]), fa=c.wrong.no, nc=nc, order=c.wrong.order, t=f"{c.tw:%H:%M}", imp=Dd(c.o[113]["d"]["start"])))
    count = lambda d: sum(len(f) for _, _, f in os.walk(d)); o = c.o[111]; own = [f[len(out) + 1:] for f, s in S.items() if s["no"] == "26-111"]
    json.dump(dict(depts=[dict(k=k, n=d[0], people=d[3], sites=[dict(n=s, files=count(f"{out}/SharePoint/{s}"), open=sum(1 for v in c.access[s].values() if v)) for s in d[1]], boxes=[dict(n=b, mails=count(f"{out}/Postfaecher/{b}")) for b in d[2]], tools=d[4], opens=sum(1 for s in c.access.values() if s[k])) for k, d in D.items()],
                   flows=[dict(a=x[0], b=x[1], w=x[2], h=x[3], f=x[4], **(dict(s=x[5]) if len(x) > 5 else {})) for x in FLOWS], how=HOW, rights={f"SharePoint/{a}": v for a, v in c.access.items()} | {a: v for L in c.systems.values() for a, v in L.items()}, doors={k: next(f"{f[:-len(os.path.basename(f))]}{x}"[len(out) + 1:] for x in os.listdir(os.path.dirname(f)) if x.startswith(os.path.basename(f))) for k, f in c.doors.items()}, sites=len(c.access), files=count(out), mails=count(f"{out}/Postfaecher"), firms={v[-1]: v[0] for v in CUST.values()} | {v[1]: v[0] for v in SUPP.values()} | {"schmiede-bergfeld.example": "Schmiede Bergfeld", "spedition-auermann.example": "Spedition Auermann"},
                   sheet=dict(no=o["no"], rev=o["rev"], date=Dd(o["revs"][-1][1]), rows=[dict(b=b, de=a, en=e, v=v, who=w, src=s, hot=bool(h)) for b, a, e, v, w, s, h in c.fields(o, o["rev"])], copies=sorted(own), old=sorted(old)), names=c.names(o),
                   facts=dict(gear=c.o[110]["buys"][0]["no"], heat=heat["Kurztext"], heatpo=heat["Einkaufsbeleg"], heatgot=heat["Wareneingang"], nc=nc, ncorder=c.wrong.order, ncjob=c.wrong.no, nctime=f"{c.tw:%H:%M}", squares=c.squares)), open(f"{os.path.dirname(out)}/company.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return c
