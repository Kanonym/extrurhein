"""The folders of the recorded cases: out/cases/<case>. Each holds only what one person has collected for one question. Everything is invented.

holes      CNC 3 bores a hole in the wrong place. Copied from out/company, sorted by the department that gave the files. Nothing in it names the cause
morning    how did Monday go in sheet metal: what the computers save every night (sim/morning.py, the same days as the lift)
offers     three offers for the right filter of CNC 3, in three shapes, none of them can be ordered as it stands
inquiry    a customer wants spare parts: three mails, a list and a drawing that contradict each other
four_lists how the four lists of the lift case could come into one folder by themselves
The lift itself has a program of its own (sim/lift.py, out/lift).
"""
import glob, json, os, shutil, tempfile
from datetime import date, datetime
from email.message import EmailMessage
from email.policy import SMTP
from email.utils import format_datetime
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from .clock import TZ
from .company import book, text, at, one_line_each
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from .docs import P, pdf, tab, Spacer
from .papers import centre, dim, pin
from . import lift, morning, onefault

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); NL = "\n"


CELL = ParagraphStyle("cell", fontName="Helvetica", fontSize=9, leading=11)
def wide(rows, widths, head=True): return tab([[Paragraph(c, CELL) if len(c) * 4.6 > w - 12 and (i or not head) else c for c, w in zip(r, widths)] for i, r in enumerate(rows)], widths, head)          # long cells get lines
def put(src, dst): os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)
def words(path, t): text(path, t, enc="utf-8", nl="\n")
def rows(path, head, R): text(path, NL.join(";".join(map(str, r)) for r in [head, *R]) + NL)


def mail(path, frm, to, when, subject, body, files=()):
    m = EmailMessage(policy=SMTP); m["From"], m["To"], m["Date"], m["Subject"] = frm, to, format_datetime(when.replace(tzinfo=TZ)), subject; m.set_content(body.strip() + "\n", cte="quoted-printable")
    if files: m.make_mixed(); m.set_boundary("=_" + os.path.basename(path).split(".")[0])
    for f in files:
        with open(f, "rb") as h: m.add_attachment(h.read(), maintype="application", subtype="octet-stream", filename=os.path.basename(f))
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "wb").write(m.as_bytes())


# ------------------------------------------------------------------ the holes
def holes(out, company):
    with tempfile.TemporaryDirectory() as t:
        onefault.write(t + "/x", company); o = f"{t}/x/3_Data/Open_case_2026"
        for a, b in (("Defect report", "Quality"), ("Inspection measurements", "Measuring room"), ("Machine history", "IT"), ("Process documents", "IT"), ("Maintenance history", "Maintenance"),
                     ("Steel lots and material receipts", "Logistics"), ("Jobs", "Planning"), ("Shift notes", "Manufacturing"), ("Supplier of the steel lot", "Purchasing")):
            for f in sorted(glob.glob(f"{o}/{a}/*")): put(f, f"{out}/{b}/{os.path.basename(f)}")
    put(f"{company}/SharePoint/Qualitaet/8D/8D-2024-017_Werkzeugkopf_Bohrungslage.docx", f"{out}/Quality/8D-2024-017_Werkzeugkopf_Bohrungslage.docx")
    words(f"{out}/What_people_said.md", """# Five talks, ten minutes each (S. Berger, Quality, 18 to 20 November 2026)

**CNC 3, late shift.** "Since the beginning of November note 7041 comes again and again. It goes away by itself, and the machine runs on."
**Maintenance.** "The yearly service was on 29 October, in the morning. Filter changed, as every year. Nothing special."
**IT.** "The clock of the PC at CNC 3 is set by the maker. We cannot get at it, and we have never checked it."
**Measuring room.** "Our machine KMG 1 was checked on 13 November and is right to within 0.002 mm. A repaired part gets _NA in its file name."
**Purchasing.** "It is the steel again, as in 2024. The new lot S-2611 came in just before it began."

The hole: seat hole, 60 mm wide, on die heads (WK) and mandrel holders (DH). The drawing allows 0.025 mm in X and in Y.
""")
    return dict(files=0)


# ------------------------------------------------------------------ three offers for a filter
def offers(out, holes_):
    d = lambda m, t, *h: at(date(2026, m, t), *h); X = "extrurhein.example"
    sheet = f"{out}/Request/Kaufteilblatt_KT-0417_RevC.pdf"
    pdf(sheet, [P("Kaufteilblatt KT-0417", "Title"), wide([["Teil", "Filterelement Spindelkühlung BAZ3", "SAP", "FLT-4711-25"], ["Revision", "C", "Datum", "11.06.2026"], ["Änderung in C", "Länge 254 statt 250 mm (neues Filtergehäuse seit Umbau 06/2026), Kollapsdruck 10 statt 6 bar", "Erstellt", "Instandhaltung"]], [80, 260, 55, 100], False), Spacer(1, 14),
        wide([["Merkmal", "Forderung"], ["Filterfeinheit", "25 " + chr(181) + "m absolut, ISO 16889 (Beta 25 mindestens 200)"], ["Länge", "254 mm " + chr(177) + " 0,5"], ["Durchmesser außen / innen", "62 mm / 26 mm"], ["Kollapsdruck", "mindestens 10 bar"], ["Durchfluss", "24 l/min bei höchstens 0,3 bar Druckverlust"], ["Medium", "Wasser-Glykol 70/30, 20 bis 40 " + chr(176) + "C"], ["Dichtungen", "EPDM"], ["Nachweis", "Werkszeugnis 2.2 mit jeder Lieferung"]], [170, 320]),
        Spacer(1, 12), P("Nominale Angaben zur Filterfeinheit reichen nicht. Feinere Elemente sind nicht zulässig: der Durchfluss sinkt.")], d(6, 11, 10), title="Kaufteilblatt KT-0417 Rev. C")
    mail(f"{out}/Quality/20261125_Berger_Filter_BAZ3.eml", f"qualitaet@{X}", f"einkauf@{X}", d(11, 25, 8, 20), "Filter Spindelkühlung BAZ3, dringend", """Hallo Einkauf,

im Kühlkreis der BAZ3 steckt seit dem 29.10. ein 10er Element statt 25. Daher kommen die schiefen Bohrungen. Wir brauchen das richtige Element nach Kaufteilblatt KT-0417, vier Stück: eins zum Einbauen, drei auf Lager.

Es muss bis Freitag, 11.12. hier sein. Bis dahin fertigen wir an der BAZ3 nur vormittags, jeder Tag kostet uns eine Schicht (8 Stunden zu 165 Euro).

Neue Lieferanten nur nach Freigabe durch uns, das geht an einem Tag, wenn Zeugnis und Datenblatt da sind.

S. Berger
Qualität""")
    mail(f"{out}/Request/20261126_Anfrage_Filterelement.eml", f"einkauf@{X}", "angebote@lohsiepen-filterbau.example, anfragen@norderau-filtertechnik.example, info@hasselbrink-filter.example", d(11, 26, 10, 5), "Anfrage 26-318: Filterelement nach KT-0417 Rev. C", """Guten Tag,

bitte bieten Sie an: Filterelement nach beigefügtem Kaufteilblatt KT-0417, Revision C.

Menge: 4 Stück, bitte zusätzlich Preis für 10 Stück
Liefertermin: spätestens Freitag, 11.12.2026, frei Haus
Bitte nennen Sie: Stückpreis je Menge, Mindestmenge, Lieferzeit in Arbeitstagen, Abweichungen vom Kaufteilblatt, Werkszeugnis 2.2 ja oder nein, Gültigkeit

Antwort bitte bis Mittwoch, 2.12., 12 Uhr.

A. Lorenz
Einkauf""", [sheet])
    pdf(f"{out}/Offers/20261130_Lohsiepen_Angebot_LA-26-2207.pdf", [P("Lohsiepen Filterbau GmbH", "Title"), P("Angebot LA-26-2207 vom 30.11.2026, an ExtruRhein GmbH, Einkauf"), Spacer(1, 10), P("Ihre Anfrage 26-318. Gern bieten wir Ihnen an, gemäß Ihren hinterlegten Stammdaten:"), Spacer(1, 8),
        wide([["Pos", "Artikel", "Menge", "Preis je Stück", "Gesamt"], ["1", "FLT-4711-25, Rev. B, L = 250 mm, 25 " + chr(181) + "m absolut, EPDM", "4", "46,80 EUR", "187,20 EUR"], ["2", "wie vor", "10", "43,90 EUR", "439,00 EUR"]], [32, 250, 45, 85, 80]), Spacer(1, 10),
        P("Kollapsdruck 6 bar. Werkszeugnis 2.2: im Preis enthalten."), P("Lieferzeit: KW 3 / 2027 (Engpass beim Filtermedium). Frachtfrei ab 150 EUR."), P("Gültig bis 31.12.2026.")], d(11, 30, 14, 12), title="Angebot LA-26-2207", author="Lohsiepen Filterbau GmbH")
    mail(f"{out}/Offers/20261201_Hasselbrink.eml", "info@hasselbrink-filter.example", f"einkauf@{X}", d(12, 1, 9, 47), "AW: Anfrage 26-318: Filterelement nach KT-0417 Rev. C", """Moin,

haben wir liegen. 4 Stück zusammen 238,- frei Haus, geht morgen raus, wenn Sie heute bestellen. Bei 10 Stück 520,-.

25 my absolut, Beta 25 = 200, Länge 254 wie auf Ihrem Blatt, EPDM.

Preis gilt diese und nächste Woche.

Gruß aus dem Norden
T. Hasselbrink
Hasselbrink Filter GmbH""")
    book(f"{out}/Offers/20261202_Norderau_Angebot.xlsx", [("Angebot N-7731", [("Feld", "Angabe"), ("Kunde", "ExtruRhein GmbH, Anfrage 26-318"), ("Artikel", "Filterelement 25 " + chr(181) + "m nominal, L = 254, 62/26, EPDM"), ("Kollapsdruck", "10 bar"), ("Mindestmenge", "10 Stück"), ("Preis bei 10 Stück", "41,50 EUR je Stück"), ("Preis bei 25 Stück", "37,20 EUR je Stück"),
        ("Lieferzeit", "6 Arbeitstage nach Bestellung"), ("Fracht", "12,90 EUR"), ("Werkszeugnis 2.2", "18,00 EUR je Lieferung"), ("Gültig bis", "18.12.2026")], (24, 58))], d(12, 2, 10, 31))
    rows(f"{out}/SAP/Materialstamm_FLT.csv", ("Material", "Kurztext", "Revision", "Dokument", "Bestand", "Mindestbestand", "Letzter Preis EUR", "Lieferant", "Geaendert am"),
        [("FLT-4711-10", "Filterelement 10 " + chr(181) + "m L=250", "A", "", "1,000", "0,000", "39,90", "Lohsiepen Filterbau GmbH", "26.10.2026"), ("FLT-4711-25", "Filterelement 25 " + chr(181) + "m L=250", "B", "KT-0417", "0,000", "0,000", "46,80", "Lohsiepen Filterbau GmbH", "14.10.2025")])
    rows(f"{out}/SAP/Bestellungen_FLT.csv", ("Einkaufsbeleg", "Belegdatum", "Lieferant", "Material", "Menge", "ME", "Preis EUR je Stueck", "Wareneingang"),
        [("4500112210", "09.10.2024", "Lohsiepen Filterbau GmbH", "FLT-4711-25", "1,000", "ST", "44,10", "17.10.2024"), ("4500114377", "14.10.2025", "Lohsiepen Filterbau GmbH", "FLT-4711-25", "1,000", "ST", "46,80", "23.10.2025"), ("4500116702", "26.10.2026", "Lohsiepen Filterbau GmbH", "FLT-4711-10", "2,000", "ST", "39,90", "28.10.2026")])
    book(f"{out}/Purchasing/Freigegebene_Lieferanten_2026.xlsx", [("Filter und Hydraulik", [("Lieferant", "Warengruppe", "Freigabe durch", "Gültig bis", "Bemerkung"), ("Lohsiepen Filterbau GmbH", "Filterelemente", "Qualität", "30.06.2027", ""), ("Norderau Filtertechnik GmbH", "Filterelemente, Filtermatten", "Qualität", "30.09.2026", "Verlängerung offen"),
        ("Hydraulik Tannweiler GmbH", "Schläuche, Verschraubungen", "Instandhaltung", "31.03.2027", "keine Filter")], (30, 30, 18, 13, 24))], d(11, 2, 9))
    put(f"{holes_}/IT/BAZ3_Betriebsanleitung_Kap5-7_Auszug.pdf", f"{out}/IT/BAZ3_Betriebsanleitung_Kap5-7_Auszug.pdf")
    return dict(best="Hasselbrink", each=59.50, total=238, need="11.12.2026", late_shift_day=8 * 165, incumbent="KW 3 / 2027", minimum=10)


# ------------------------------------------------------------------ an inquiry
def inquiry(out):
    d = lambda m, t, *h: at(date(2026, m, t), *h); X = "extrurhein.example"; B = "purchasing@brabant-leidingen.example"
    plan = f"{out}/Customer/SN-1907_RevB.pdf"; pin(plan, at(date(2019, 3, 14), 10)); W, H = landscape(A4); c = canvas.Canvas(plan, pagesize=(W, H)); c.setTitle("SN-1907"); c.setAuthor("ExtruRhein GmbH"); c.setLineWidth(.9); c.rect(24, 24, W - 48, H - 48); x, y = 90, 340
    c.rect(x, y - 9, 62, 18); c.rect(x + 62, y - 13, 480, 26)
    for i in range(29): a = x + 66 + i * 16.4; c.line(a, y - 19, a + 7, y + 19); c.line(a + 3, y - 19, a + 10, y + 19)
    centre(c, x - 14, y, x + 556, y); c.setFont("Helvetica", 9); dim(c, x, y + 36, x + 542, y + 36, "2910", 24); dim(c, x + 62, y - 26, x + 542, y - 26, "2700 (36 D)", -20); c.setFont("Helvetica", 9.5)
    for i, t in enumerate(("Schnecke Ø 75, -0,10 / -0,14", "Werkstoff 1.8519, gasnitriert, Tiefe 0,5 +0,2 mm, mindestens 900 HV", "Rundlauf 0,04 über die ganze Länge", "Oberfläche der Stege geschliffen, Ra 0,4")): c.drawString(x, 238 - i * 16, t)
    T = [("Benennung", "Schnecke 75 x 36D"), ("Zeichnung", "SN-1907"), ("Maschine", "M-19044"), ("Revision", "B / 14.03.2019"), ("Allgemeintoleranz", "ISO 2768 mK"), ("Firma", "ExtruRhein GmbH")]
    for i, (p, q) in enumerate(reversed(T)): c.setLineWidth(.6); c.rect(W - 274, 24 + i * 17, 88, 17); c.rect(W - 186, 24 + i * 17, 162, 17); c.setFont("Helvetica", 7.5); c.drawString(W - 269, 29 + i * 17, p); c.setFont("Helvetica-Bold", 8.5); c.drawString(W - 181, 29 + i * 17, q)
    c.save()
    lst = f"{out}/Customer/Spare_parts_list.xlsx"; book(lst, [("Spare parts", [("Pos", "Part", "Drawing", "Qty", "Material", "Remark"), (1, "Extruder screw 75 mm", "SN-1907", 2, "1.8550, nitrided", "for line M-19044"), (2, "Barrel 75 mm", "ZY-1907", 1, "1.8550, nitrided", "for line M-19044"), (3, "Extruder screw 90 mm, length 3450 mm", "sketch follows", 1, "as Pos 1", "for our second line, other make")], (6, 38, 16, 6, 20, 34))], d(11, 23, 8, 55))
    mail(f"{out}/Customer/20261123_1_Inquiry.eml", B, f"vertrieb@{X}", d(11, 23, 9, 12), "Spare parts for line M-19044 and one more", """Dear Sir or Madam,

we need spare parts, please see the list and the drawing. Please quote Pos 1 for 2 and for 4 pieces.

Delivery at our plant not later than 29 January 2027, we stand still in week 5 and change the parts then.

Our purchasing conditions of 2026 apply.

Kind regards
J. Verhoeven
Brabant Leidingen B.V.""", [lst, plan])
    mail(f"{out}/Customer/20261124_2_Correction.eml", B, f"vertrieb@{X}", d(11, 24, 16, 40), "RE: Spare parts for line M-19044 and one more", """Hello again,

small correction: we need 3 screws in Pos 1, not 2. The one in the machine is worn more than we thought, we lose output already.

Could you send one of them before Christmas?

J. Verhoeven""")
    mail(f"{out}/Customer/20261125_3_Question.eml", B, f"vertrieb@{X}", d(11, 25, 11, 3), "RE: RE: Spare parts for line M-19044 and one more", """Good morning,

my manager asks for your price until Friday 4 December, then he decides on the budget.

The sketch for Pos 3 I send next week, the length is 3450 mm in any case.

J. Verhoeven""")
    pdf(f"{out}/Customer/Purchasing_conditions_2026_page_2.pdf", [P("Brabant Leidingen B.V., General Purchasing Conditions 2026, page 2 of 4"), Spacer(1, 10), P("7. Delivery", "Heading2"), P("7.1 Delivery dates are binding. 7.2 For each calendar day of delay the supplier pays 1 % of the order value, at most 15 %."), P("8. Payment", "Heading2"), P("8.1 Payment within 90 days after receipt of goods and invoice."),
        P("9. Changes", "Heading2"), P("9.1 The supplier announces every change of material or process in writing before delivery.")], d(1, 5, 9), title="Purchasing Conditions 2026", author="Brabant Leidingen B.V.")
    pdf(f"{out}/Service/20261112_Servicebericht_M-19044.pdf", [P("Servicebericht M-19044", "Title"), tab([["Kunde", "Brabant Leidingen B.V.", "Datum", "12.11.2026"], ["Linie", "M-19044, Baujahr 2019, Schnecke 75 mm", "Techniker", "Service"]], [50, 230, 60, 120], False), Spacer(1, 12), P("Befund", "Heading2"),
        P("Durchsatz 11 % unter Abnahmewert. Schnecke gezogen und gemessen: Durchmesser an den letzten acht Gängen 74,1 mm, neu 74,9 mm. Verschleiß durch Regranulat mit Sandanteil."), P("Zylinder gemessen: 75,02 bis 75,04 mm, in Ordnung, kein Tausch nötig."), P("Empfehlung", "Heading2"), P("Eine neue Schnecke einbauen, eine auf Lager. Bei weiterem Regranulat gepanzerte Schnecke prüfen, Konstruktion fragen.")], d(11, 12, 16, 20), title="Servicebericht M-19044")
    book(f"{out}/Planning/Maschinen_und_Grenzen_2026.xlsx", [("Grenzen", [("Platz oder Partner", "Arbeit", "Größte Länge mm", "Größter Durchmesser mm", "Bemerkung"), ("DZ2", "Drehen, Wirbeln", 3000, 280, "Schnecken und Zylinder"), ("Härterei (extern)", "Gasnitrieren und Schleifen", 3200, 400, "15 Arbeitstage, geschlossen 21.12. bis 06.01."), ("BAZ3", "Bohren, Fräsen", 800, 500, "zur Zeit nur vormittags"), ("Messraum", "Rundlauf", 3000, 300, "Messunsicherheit 0,01 mm")], (24, 20, 18, 24, 44))], d(10, 19, 9))
    book(f"{out}/Planning/Belegung_DZ2_KW48_bis_KW5.xlsx", [("DZ2", [("Woche", "Belegt h", "Frei h", "Bemerkung"), ("KW 48", 76, 4, ""), ("KW 49", 74, 6, ""), ("KW 50", 60, 20, ""), ("KW 51", 52, 28, ""), ("KW 52", 0, 0, "Betriebsruhe ab 24.12."), ("KW 53", 0, 0, "Betriebsruhe"), ("KW 1", 16, 24, "ab 07.01."), ("KW 2", 48, 32, ""), ("KW 3", 44, 36, ""), ("KW 4", 40, 40, ""), ("KW 5", 40, 40, "")], (10, 11, 9, 28))], d(11, 25, 7, 30))
    rows(f"{out}/SAP/Bestand_Rundstahl.csv", ("Material", "Kurztext", "Abmessung mm", "Bestand", "ME", "Wiederbeschaffung Arbeitstage"), [("RST-8519-80", "Rundstahl 1.8519", "80 x 3000", "0,000", "ST", "20"), ("RST-8550-80", "Rundstahl 1.8550", "80 x 3000", "4,000", "ST", "15"), ("RST-8550-95", "Rundstahl 1.8550", "95 x 3000", "1,000", "ST", "15")])
    rows(f"{out}/SAP/Fertigungsauftraege_Schnecke_75.csv", ("Auftrag", "Zeichnung", "Werkstoff", "Menge", "DZ2 h", "MESSR h", "Fertig am"), [("000000205208", "SN-2169", "1.8550", "1,000", "14,5", "1,0", "22.10.2026"), ("000000205279", "SN-2173", "1.8550", "1,000", "13,8", "1,0", "04.11.2026"), ("000000205306", "SN-2176", "1.8550", "1,000", "15,1", "1,0", "09.11.2026")])
    return dict(want=3, limit=3000, too_long=3450, nitride_days=15, decide="4 December")


# ------------------------------------------------------------------ the folder that fills itself
def folder(out, lift_):
    d = lambda m, t, *h: at(date(2026, m, t), *h); X = "extrurhein.example"
    words(f"{out}/Notizen_Jens.md", """# Vier Listen, ein Ordner. Freitag 27.11.

Am Dienstag hat es vier Stunden gedauert, bis alles zusammen war:

| Liste | Von wem | Wie | Gewartet |
|---|---|---|---|
| Lift | Techniker von Ohlwein, USB-Stick | Passwort hat nur der Hersteller | 3 h 55 |
| FLS, Transportaufträge | ich, Abfrage von Hand | geht nur am Server | 10 min |
| Laser, Kantbank, Schweißplatz | ich, zu Fuß an jeden Rechner | Datei auf Stick kopiert | 40 min |

Und dann hatte jede Liste ihren eigenen Namen für dieselbe Kassette (117, K117, LHM=0117) und für denselben Platz (LASER1, ST01).

Ich will: jede Stunde alles von allein in einem Ordner, mit dem, was wir haben. Es muss auch in zwei Jahren noch laufen, wenn ich mal nicht da bin.
""")
    pdf(f"{out}/Ohlwein/Handbuch_LiftControl_Kap9.pdf", [P("LiftControl, Handbuch, Kapitel 9: Schnittstellen", "Title"), wide([["Schnittstelle", "Ab Version", "Beschreibung"], ["Protokolldatei", "2.0", "Eine Datei je Tag auf dem Steuerungs-PC, CSV mit Semikolon, Zeit des Steuerungs-PC"], ["DataExport (Option)", "3.1", "Schreibt das Protokoll alle 60 Minuten zusätzlich in eine Netzfreigabe des Betreibers. Nur schreiben, kein Zugriff von außen"],
        ["OPC UA (Option)", "4.0", "Lesender Zugriff auf Aufträge und Zustände"], ["Zeitserver", "3.0", "NTP, Adresse des Betreibers eintragen. Ab Werk ausgeschaltet"]], [105, 60, 320]), Spacer(1, 10), P("9.4 DataExport braucht eine Freigabe mit Schreibrecht. Ist sie nicht erreichbar, hält LiftControl die Daten sieben Tage und liefert nach.")], d(5, 4, 9), title="LiftControl Kapitel 9", author="Ohlwein Lifttechnik")
    mail(f"{out}/Ohlwein/20261126_Antwort_Ohlwein.eml", "service@ohlwein-lift.example", f"it@{X}", d(11, 26, 13, 18), "AW: Protokoll vom Lift automatisch", """Guten Tag,

das Service-Passwort geben wir nicht heraus.

Möglich ist die Option DataExport, 480 EUR einmalig, bei Ihnen läuft Version 3.2, das passt. Unser Techniker schaltet sie vor Ort frei, etwa eine Stunde, nächster Termin Donnerstag 3.12. Den Zeitserver stellt er dabei gleich ein.

Fernzugang gibt es nur mit Wartungsvertrag, 1.900 EUR im Jahr. OPC UA erst mit Version 4, die braucht ein neues Bedienfeld, etwa 14.000 EUR.

Ohlwein Lifttechnik
Service""")
    pdf(f"{out}/IT/FLS_Kurzbeschreibung.pdf", [P("FLS, Kurzbeschreibung für die Übergabe", "Title"), P("Eigene Entwicklung seit 2011, läuft auf srv-fls, Datenbank Microsoft SQL Server 2019. Betreut von zwei Leuten, einer geht im Sommer 2027 in Rente."), P("Export", "Heading2"), P("Jede Nacht um 02:00 schreibt ein Job die Tabellen Transportaufträge, Rückmeldungen und Stillstände als CSV nach \\\\srv-fls\\export. Dauer 40 Sekunden. Der Takt lässt sich in der Aufgabenplanung ändern. Die Tabelle Rückmeldungen enthält die Personalnummer."),
        P("Direkter Zugriff", "Heading2"), P("Lesender Benutzer möglich. Während der Schicht keine großen Abfragen: im März 2025 stand das FLS deshalb zwanzig Minuten."), P("Zeit", "Heading2"), P("srv-fls ist Zeitserver für die Halle.")], d(9, 14, 11), title="FLS Kurzbeschreibung")
    book(f"{out}/IT/Rechner_und_Netz_Blech.xlsx", [("Rechner", [("Platz", "Rechner", "System", "Liste liegt in", "Zeit von", "Bemerkung"), ("Server", "srv-fls", "Windows Server 2022", "\\\\srv-fls\\export", "Zeitserver", "Platz frei: 1,2 TB"), ("LASER1", "PC-LASER-1", "Windows 10 LTSC", "D:\\Listen, eine Datei je Woche", "srv-fls", "Garantie des Herstellers: keine fremde Software installieren"), ("KANT2", "PC-KANT-2", "Windows 10 LTSC", "D:\\Listen, eine Datei je Woche", "srv-fls", ""), ("SCHWEISS1", "PC-SCHWEISS-1", "Windows 11", "D:\\Listen, eine Datei je Woche", "srv-fls", ""), ("LIFT", "PC des Herstellers", "unbekannt", "C:\\LiftControl\\log", "von Hand gestellt", "Zugang nur Hersteller")], (12, 20, 20, 30, 18, 44)),
        ("Netz", [("Von", "Nach", "Erlaubt"), ("Lift", "srv-fls", "ja, Aufträge und Dateifreigabe"), ("Lift", "alles andere", "nein"), ("srv-fls", "PC-LASER-1, PC-KANT-2, PC-SCHWEISS-1", "ja, Dateifreigabe lesen"), ("Büro", "srv-fls", "ja, Dateifreigabe lesen"), ("Büro", "Rechner in der Halle", "nein"), ("Internet", "Halle", "nein")], (14, 44, 36))], d(11, 27, 8, 10))
    mail(f"{out}/Works council/20261125_Antwort_Betriebsrat.eml", f"betriebsrat@{X}", f"it@{X}", d(11, 25, 15, 2), "AW: Listen aus der Halle in einem Ordner", """Hallo Jens,

Listen mit Kassetten, Plätzen und Zeiten sind für uns in Ordnung. Personalnummern dürfen nicht hinein, auch nicht verschlüsselt. Bitte zeig uns den Ordner einmal, bevor er läuft, und lösch alles nach 90 Tagen.

Gruß
Betriebsrat""")
    for a, b, n in (("Lift_Hersteller/LiftControl_20261124.log", "Samples/Lift_LiftControl_20261124.log", 40), ("FLS/Transportauftraege_KW48.csv", "Samples/FLS_Transportauftraege_KW48.csv", 40), ("Stationen/LASER1_KW48.csv", "Samples/LASER1_KW48.csv", 40)):
        L = open(f"{lift_}/{a}", encoding="cp1252", newline="").read().split("\r\n"); text(f"{out}/{b}", NL.join(L[:n]) + NL)
    rows(f"{out}/Samples/FLS_Rueckmeldungen_KW48.csv", ("Station", "FA-Nr", "Beginn", "Ende", "Gut", "Ausschuss", "Personal"), [("LASER1", "FA-209864", "23.11.2026 20:46", "23.11.2026 21:03", 14, 0, "P-122"), ("KANT2", "FA-209856", "23.11.2026 21:15", "23.11.2026 21:33", 10, 0, "P-124"), ("SCHWEISS1", "FA-209850", "23.11.2026 21:14", "23.11.2026 21:37", 7, 0, "P-126")])
    return dict(price=480, day="3.12.", hours=4)


# ------------------------------------------------------------------ what a good answer has to contain, written before the runs
def key(path, F):
    m, o = F["morning"], F["offers"]; assert m["planned"] - m["done"] == m["left"] and m["scrap"] == sum(x[2] for x in m["scrap_top"]) + 1 and round(10 * 41.5 + 12.9 + 18, 2) == 445.9 and round(4 * o["each"], 2) == o["total"]
    words(path, one_line_each(f"""# The four office cases: answer keys (never show this to an investigator)

One point each. The keys were written before the recorded runs of 30 December 2026. The keys of the two other cases: `LIFT_KEY.md` (the lift) and `ANSWER_KEY.md` (the holes).

## Morning report (Monday 23 November 2026, sheet metal, asked on Tuesday at 6:15)
1. {m["done"]} of {m["planned"]} jobs finished, {m["left"]} open  2. early shift {m["early"]}, late shift {m["late"]}, or each station 31 of 35  3. the visit of the lift vendor: {m["vendor"]} long stops, {m["vendor_min"]} minutes
4. {m["no_reason"]} short stops without a reason, {m["shortest"]} to {m["longest"]} minutes each, {m["no_reason_min"]} minutes together, from {m["first"]} to {m["last"]}  5. at all three stations alike, and none in the week before
6. says that the short ones together weigh as much as the long ones (by minutes and by number)  7. names what the three stations share, the lift, and its new computer, as something to check, not as a proven cause
8. {m["scrap"]} rejected pieces, {sum(x[2] for x in m["scrap_top"])} of them with a wrong angle at the press  9. what to decide today: the two jobs assembly is waiting for ({", ".join(m["waiting"])}), and the lift  10. names the gaps in the data: no reason typed, one line that ends before it begins, which figures cannot be worked out

*Wrong track:* blaming the vendor's visit alone. It ended at 17:20, the short stops begin after it.

## Three offers for the filter (asked on Wednesday 2 December 2026, needed by Friday 11 December)
1. none of the three can be ordered as it stands  2. Lohsiepen offers the old revision B (250 mm, 6 bar) and only in January  3. Norderau says "nominal", the sheet demands "absolute"  4. the approval of Norderau ended on 30 September
5. Hasselbrink fits and is in time: 4 pieces for 238 EUR, 59.50 EUR each  6. but it is not on the list of approved suppliers, Quality has to say yes  7. two things are missing in its offer: collapse pressure and certificate 2.2, ask first
8. SAP still says revision B, 250 mm, that has to be corrected  9. the prices on one basis: 187.20, 238.00, and 445.90 for ten from Norderau with freight and certificate  10. nothing is ordered or sent, the buyer decides

*Wrong track:* taking the lowest price per piece (41.50 EUR).

## The inquiry (asked on Thursday 26 November 2026)
1. three screws, not two (first list 2, second mail 3)  2. two steels: 1.8519 on the drawing, 1.8550 in the list  3. the third part, 3,450 mm, is longer than our machines take (3,000 mm; the partner 3,200)  4. its drawing is missing
5. one screw before Christmas is not possible: the partner needs 15 working days and is closed from 21 December to 6 January  6. 29 January is tight, and only works with steel from stock (1.8550: 4 bars; 1.8519: none, 20 working days)
7. the barrel is in order according to our own service report, so ask whether it is wanted, and its drawing is missing  8. the conditions: 1 % per day of delay, at most 15 %, payment after 90 days, and only page 2 of 4 is here
9. a mail with the questions as a draft, nothing sent, answer to the customer by 4 December  10. a proposal for each part, yes or no, and no invented price

*Wrong track:* quoting two screws from the list.

## The folder that fills itself (asked on Friday 27 November 2026)
1. the lift: the vendor's option DataExport, 480 EUR once, on 3 December  2. not the others: no password, remote access 1,900 EUR a year, OPC UA needs a new panel for about 14,000 EUR  3. FLS: the export exists, it only has to run every hour instead of every night, no large queries during the shift
4. the stations: srv-fls fetches the files, nothing is installed on the laser's computer (warranty)  5. the folder lies on srv-fls, the only place the lift can write to  6. the personnel number comes out, everything is deleted after 90 days, the works council sees it first
7. one clock: the lift takes the time from srv-fls, set at the same visit  8. one list of names (117 = K117 = LHM 0117, LASER1 = ST01)  9. who has to say yes or do something  10. how it will break and who notices, and that nothing is connected yet

*Wrong track:* asking the vendor for the password, or reading the database during the shift.
"""))


def write(out, company, lift_):
    shutil.rmtree(out, ignore_errors=True); F = {}
    F["holes"] = holes(f"{out}/holes", company); F["morning"] = morning.write(f"{out}/morning"); F["offers"] = offers(f"{out}/offers", f"{out}/holes"); F["inquiry"] = inquiry(f"{out}/inquiry"); F["four_lists"] = folder(f"{out}/four_lists", lift_)
    for k in F: F[k]["files"] = sum(len(f) for _, _, f in os.walk(f"{out}/{k}"))
    key(f"{out}/../answer_key/CASES_KEY.md", F)
    json.dump(F, open(f"{out}/../cases.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); return F


if __name__ == "__main__":
    F = write(f"{ROOT}/out/cases", f"{ROOT}/out/company", f"{ROOT}/out/lift"); print({k: v["files"] for k, v in F.items()})
