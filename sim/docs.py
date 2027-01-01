"""Documents: measuring protocols, manual, routing slips, lists, chat, e-mails, the old 8D, the weekly slides.
Every number and every shop-floor remark about CNC 3 is taken from the simulated run."""
import os, random, zipfile
from collections import Counter
from datetime import datetime, timedelta, date
from email.message import EmailMessage
from email.utils import format_datetime
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart
from openpyxl import Workbook
from openpyxl.styles import Font
import docx
from .clock import *
from .plant import *
from . import unwritten
ST = getSampleStyleSheet(); LO = from_date(SHOW_FROM); MUE = "\u00b5"
de = lambda x, n=1: f"{x:.{n}f}".replace(".", ",")
P = lambda s, st="BodyText": Paragraph(s, ST[st])
def bores(p): return [x for x in p.meas if x["wo"].kind != "gear" and LO <= x["t"] < END]
def late_cut(x): return (x["wo"].ops[x["try_"]][1] - 1) % DAY >= 480
def pdf(path, story, when, size=A4, title="", author="ExtruRhein GmbH"):
    os.makedirs(os.path.dirname(path), exist_ok=True); os.environ["SOURCE_DATE_EPOCH"] = str(int((when if when.tzinfo else when.replace(tzinfo=TZ)).timestamp()))   # plant time, whatever the computer's own zone
    SimpleDocTemplate(path, pagesize=size, leftMargin=50, rightMargin=50, topMargin=46, bottomMargin=46, title=title, author=author).build(story)
def tab(rows, widths=None, head=True):
    t = Table(rows, colWidths=widths, hAlign="LEFT")
    t.setStyle(TableStyle([("GRID",(0,0),(-1,-1),.4,colors.grey),("FONTSIZE",(0,0),(-1,-1),9),("VALIGN",(0,0),(-1,-1),"TOP")] + ([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#e9ecf1")),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold")] if head else [])))
    return t
def fixzip(path, when):
    """Office files carry the time they were written; pin it so that every build is identical"""
    z = zipfile.ZipFile(path); it = [(i.filename, z.read(i)) for i in z.infolist()]; z.close()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as o:
        for n, b in it: o.writestr(zipfile.ZipInfo(n, when.timetuple()[:6]), b, zipfile.ZIP_DEFLATED)
def sheet(path, title, rows, widths, when):
    os.makedirs(os.path.dirname(path), exist_ok=True); wb = Workbook(); ws = wb.active; ws.title = title
    for r in rows: ws.append(r)
    for c in ws[1]: c.font = Font(bold=True)
    for c, w in zip("ABCDEFGHIJ", widths): ws.column_dimensions[c].width = w
    wb.properties.creator = "ExtruRhein"; wb.properties.created = wb.properties.modified = when; wb.save(path); fixzip(path, when)
    import re
    z = zipfile.ZipFile(path); it = [(i.filename, z.read(i)) for i in z.infolist()]; z.close(); s = when.strftime("%Y-%m-%dT%H:%M:%SZ").encode()
    with zipfile.ZipFile(path, "w") as o:
        for n, b in it: o.writestr(zipfile.ZipInfo(n, when.timetuple()[:6]), re.sub(rb"(<dcterms:modified[^>]*>)[^<]*", rb"\g<1>" + s, b) if n.endswith("core.xml") else b, zipfile.ZIP_DEFLATED)

def measuring(p, out, r):
    ms = [x for x in p.meas if LO <= x["t"] < END]; b = [x for x in ms if x["wo"].kind != "gear"]; typo = {id(b[25]), id(b[-22])}
    for x in ms:
        w = x["wo"]; t = to_local(x["t"]); dr = w.drawing; k = x["try_"]
        if id(x) in typo: dr = dr[:-2] + dr[-1] + dr[-2]                               # two digits swapped at the keyboard
        ok = lambda v: "i.O." if abs(v) <= 25 else "n.i.O."
        rows = [["Merkmal","Nennmaß","Toleranz","Istabweichung","Bewertung"],["Position Aufnahmebohrung X","0,000","± 0,025",de(x["x"]/1000,3),ok(x["x"])],["Position Aufnahmebohrung Y","0,000","± 0,025",de(x["y"]/1000,3),ok(x["y"])],
                ["Durchmesser Aufnahmebohrung","Ø 60 H7","+0,030 / 0",de(min(.028, max(.002, .012 + x["dia"]/1500)),3),"i.O."]]
        pdf(f"{out}/{t:%Y-%m}/{t:%Y%m%d}_{dr}{'_NA' + (str(k) if k > 1 else '') if k else ''}.pdf",
            [P("Messprotokoll KMG 1", "Title"), tab([["Teil / Zeichnung", dr, "Datum", t.strftime("%d.%m.%Y %H:%M")],["Benennung", w.de, "FA-Nr.", f"FA-{w.no}" if r.random() > .25 else ""],["Raumtemperatur", de(20 + r.gauss(0,.15)) + " °C", "Prüfer", r.choice(["MB","TK"])]], [105,140,70,140], False),
             Spacer(1,14), tab(rows, [165,65,75,90,70]), Spacer(1,10), P("Maße in mm. Gesamtbewertung: <b>" + ("i.O." if x["ok"] else "n.i.O., Teil gesperrt") + "</b>")], t, title=f"Messprotokoll {dr}")

def manual(path):
    pdf(path, [P("Bearbeitungszentrum 5-Achs, Betriebsanleitung (Auszug)", "Title"),
        P("Kapitel 5: Zentralschmierung der Führungen", "Heading2"), P("5.1 Die Führungen werden taktweise mit Gleitbahnöl versorgt. Verbrauch etwa 0,8 l je 100 Betriebsstunden. Bei Meldung 3310 nachfüllen. Leitungen jährlich auf Dichtheit prüfen."),
        tab([["Kenngröße","Wert"],["Öl","CGLP 68"],["Behälter","4 l"],["Druck","25 bis 30 bar"],["Taktzeit","8 min"]], [230,230]),
        P("Kapitel 6: Späneförderer und Kühlschmierstoff", "Heading2"), P("6.1 Bei Meldung 3204 Behälter leeren. 6.2 Kühlschmierstoff im Haupttank wöchentlich prüfen, Konzentration 7 bis 9 %, pH 8,8 bis 9,4. Der Haupttank versorgt nur die Zerspanung und ist vom Kreislauf der Spindelkühlung getrennt."),
        tab([["Nr.","Art","Text"],["3204","Hinweis","Späneförderer Füllstand"],["3207","Hinweis","Kühlschmierstoff Füllstand Haupttank"],["3310","Hinweis","Schmierstoff Führungen nachfüllen"],["5110","Hinweis","Tür Beladeplatz offen"],["5204","Hinweis","Palette nicht verriegelt, Vorgang wiederholt"],["6002","Warnung","Werkzeugstandzeit abgelaufen"]], [50,80,330]),
        PageBreak(), P("Kapitel 7: Spindelkühlung", "Heading2"), P("7.1 Der Spindelkopf wird über ein geschlossenes Kühlaggregat temperiert. Der Kreislauf enthält ein Filterelement im Rücklauf. Eine Differenzdruckanzeige sitzt am Filtergehäuse, sie ist nicht mit der Steuerung verbunden."),
        tab([["Kenngröße","Wert"],["Durchfluss für volle Kompensationsgenauigkeit","20 bis 24 l/min"],["Kleinster Durchfluss für die Kompensation","16 l/min (darunter Meldung 7041)"],["Abschaltgrenze","8 l/min (Meldung 7042, Maschine stoppt)"],["Vorlauftemperatur","20 °C ± 0,5"],["Filterelement",f"25 {MUE}m, Wechsel jährlich"]], [230,230]),
        Spacer(1,10), P("7.2 Thermische Kompensation: Die Steuerung gleicht die thermische Verlagerung des auskragenden Spindelkopfs in Y über ein Kennfeld aus Drehzahl und Laufzeit aus. Die gemessene Kopftemperatur geht nicht ein. Z wird mit dem Werkstücktaster vor dem Schlichten neu gesetzt."),
        P("7.3 Meldungen", "Heading3"), tab([["Nr.","Art","Text"],["7041","Hinweis","Durchfluss Spindelkühlung niedrig. Selbstquittierend."],["7042","Störung","Durchfluss Spindelkühlung unter Abschaltgrenze"]], [50,80,330]),
        P("Anhang C: Signalliste Protokollausgabe", "Heading3"), tab([["Kanal","Signal","Einheit"],["AI_016","Spindeldrehzahl","1/min"],["AI_017","Spindellast","%"],["AI_018","Temperatur Spindelkopf","°C"],["AI_021","Temperatur Vorlauf Spindelkühlung","°C"],["AI_022","Durchfluss Spindelkühlung","l/min"],["ST","1 = bereit, 2 = Programm läuft, 9 = Service","-"]], [70,280,70]),
        Spacer(1,8), P("Die Uhr des Maschinen-PC wird im Servicemenü durch den Hersteller gestellt.")], datetime(2017,3,14), title="BAZ3 Betriebsanleitung, Auszug")

def manual1(path):
    pdf(path, [P("Portalfräsmaschine, Betriebsanleitung (Auszug)", "Title"), P("Kapitel 9: Meldungen", "Heading2"),
        tab([["Nr.","Art","Text","Abhilfe"],["2108","Hinweis","Werkzeugstandzeit abgelaufen","Werkzeug wechseln"],["3204","Hinweis","Späneförderer Füllstand","Behälter leeren"],["3207","Hinweis","Kühlschmierstoff Füllstand Haupttank","nachfüllen"],["3310","Hinweis","Schmierstoff Führungen nachfüllen","Öl CGLP 68"],
             ["4417","Störung","Werkstückspannung nicht bestätigt, Vorschub gesperrt",P("Spanndruck prüfen (120 bis 140 bar). Näherungsschalter der Spannung prüfen, bei Bedarf tauschen. Bleibt die Störung, Service rufen.")],["5110","Hinweis","Tür Beladeplatz offen","schließen"]], [40,55,220,170]),
        Spacer(1,10), P("9.1 Der Vorschub bleibt gesperrt, solange die Spannung nicht bestätigt ist. Die Sperre schützt den Bediener. Sie darf nicht überbrückt werden.")], datetime(2012,5,8), title="BAZ1 Betriebsanleitung, Auszug")

def slips(p, out):
    for w in p.wos:
        if w.kind not in ("die","mandrel") or not w.ops or w.ops[0][0] < from_date(date(2026,10,26)) or w.ops[0][0] >= END: continue
        pdf(f"{out}/{w.order}/Laufkarte_FA-{w.no}.pdf", [P("Laufkarte", "Title"), tab([["FA-Nr.", f"FA-{w.no}", "Kundenauftrag", w.order],["Benennung", w.de, "Zeichnung", w.drawing],["Rohling", "SMR-1180", "Charge", w.lot]], [70,150,90,120], False), Spacer(1,12),
            tab([["AG","Platz","Tätigkeit"],["0010","WE","Rohling bereitstellen"],["0020","BAZ3","5-Achs-Bearbeitung, Programm OP20"],["0030","MESSR","KMG-Messung, vorher mind. 4 h temperieren"]], [60,80,300])], to_local(w.log[0][1]), title=f"Laufkarte FA-{w.no}")

def maintenance(path):
    L = [["Datum","Anlage","Was gemacht","Wer","Std.","Bemerkung"],["02.09.26","Laser","Düse gewechselt","Kö","0,5",""],["07.09.26","BAZ1","Führungen abgeschmiert","Ha","1",""],["10.09.26","Kantbank 2","Hydraulik undicht, Schlauch neu","Kö","3","Schlauch auf Lager"],["16.09.26","BAZ3","Späneförderer klemmt","Ha","1,5",""],
         ["22.09.26","Robi-Zelle","Brenner getauscht","Kö","1",""],["28.09.26","DZ2","Spannzylinder verliert Druck","Ha","2","Dichtsatz bestellt"],["05.10.26","Laser","Optik gereinigt","Kö","1",""],["8.10.","Schaltschränke Halle 2","Filtermatten","Ha","2",""],["14.10.26","DZ2","Dichtsatz Spannzylinder eingebaut","Ha","2,5",""],
         ["19.10.26","BAZ1","Jahreswartung Kühlaggregat, Filterelement gew.","Ha","2","i.O."],["22.10.26","Lackierkabine","Zuluft Filter","Kö","1",""],["29.10.26","BAZ3","Jahreswartung Kühlaggregat, Filterelement gew.","Ha","2","läuft"],["30.10.26","Kran Halle 1","UVV Prüfung","extern","4","Plakette bis 10/27"],
         ["03.11.26","Kantbank 1","Öl nachgefüllt","Kö","0,5",""],["5.11.","BAZ3","Log-PC hängt, Hersteller hat per Fernwartung neu gestartet","Ha","","läuft wieder"],["10.11.26","Schaltschränke Halle 1","Filtermatten","Ha","1",""],["12.11.26","Robi-Zelle","Drahtvorschub","Kö","1,5",""],["17.11.26","Laser","Düse gewechselt","Kö","0,5",""]]
    sheet(path, "2026", unwritten.add_to_list(L), (11,24,54,9,7,26), datetime(2026,11,20,12,40))

def ncr_list(p, path):
    r = random.Random(12); E = []
    pool = {"RW":[("Schweißnaht porös","nachgeschweißt","Gasdüse"),("Verzug Rahmen 2 mm","gerichtet","Schweißfolge")],"OT":[("Läufer im Lack","geschliffen, neu lackiert","zu dick aufgetragen"),("Farbton falsch","neu lackiert","Auftrag falsch gelesen"),("Kratzer","ausgebessert","Transport")],"PB":[("Kantwinkel 1,5° daneben","nachgekantet","Blechcharge")],"LA":[("Grat an Schnittkante","entgratet","Düse verschlissen")],"M2":[("Oberfläche Rz zu hoch","nachgedreht","Werkzeug")],"M1":[("Gewinde zu flach","nachgeschnitten","Bohrer")]}
    c = [(l[3], w, l[0]) for w in p.wos for l in w.log if l[0] in pool and l[3] and from_date(date(2026,9,7)) <= l[3] < END]
    for t, w, s in r.sample(c, 24): f, m, u = r.choice(pool[s]); E.append((t, w, f, "", m, u, "erledigt" if t < END - 2 * DAY else "offen"))
    bad = {}
    for x in bores(p):
        if not x["ok"]: bad.setdefault(x["wo"].no, []).append(x)
    for v in bad.values():
        w = v[0]["wo"]; n = len(v); again = [y for y in p.meas if y["wo"] is w and y["t"] < END]
        lot = to_local(v[0]["t"]).date() < date(2026,11,16) and w.lot == "S-2611"
        E.append((v[0]["t"], w, "Bohrungslage Y außer Tol." + (f", nach Nacharbeit {n - 1}x wieder n.i.O." if n > 1 else ""), de(v[0]["y"]/1000,3), "gesperrt, Entscheidung offen" if w.held else "aufbohren, Buchse setzen, neu fertigbohren", "Charge S-2611 ?" if lot else "offen", "erledigt" if again[-1]["ok"] else "offen"))
    E.sort(key=lambda e: e[0])
    sheet(path, "QM-Meldungen", [["Meldung","Datum","FA","Zeichnung","Fehlerbild","Abw. Y [mm]","Maßnahme","Vermutete Ursache","Status"]] + [[f"QM-26-{287 + i}", to_local(t).strftime("%d.%m.%Y"), f"FA-{w.no}", w.drawing, f, y, m, u, s] for i, (t, w, f, y, m, u, s) in enumerate(E)], (12,12,12,12,46,12,40,24,10), datetime(2026,11,20,11,30))

def old_8d(path):
    os.makedirs(os.path.dirname(path), exist_ok=True); d = docx.Document(); t = datetime(2024,6,3,15,10); c = d.core_properties; c.author = c.last_modified_by = "Qualität"; c.created = c.modified = t; c.comments = ""; c.title = "8D-2024-017"
    d.add_heading("8D-Report 8D-2024-017", 1); d.add_paragraph("Bauteil: Werkzeugkopf, Position Aufnahmebohrung außer Toleranz (4 Teile). Zeitraum: April bis Mai 2024. Maschine: BAZ3.")
    for h, x in [("D1 Team","Qualität, Fertigung Mechanik, Einkauf, Messraum"),("D2 Problem","Bohrungslage streut in X und Y, bis 0,041 mm. Früh- und Spätschicht gleichermaßen betroffen."),("D3 Sofortmaßnahme","Charge S-2307 gesperrt."),("D4 Ursache","Harte Stellen im Schmiederohling 1.2311. Härte Charge S-2307 zwischen 281 und 352 HB (Spezifikation 280 bis 325 HB). Werkzeug wurde abgedrängt, Werkzeugverschleiß deutlich erhöht."),
                 ("D5 Abstellmaßnahme","Lieferant prüft Härte je Schmelze und legt die Werte dem Zeugnis 3.1 bei."),("D6 Einführung","ab Lieferung Juni 2024"),("D7 Vorbeugung","Wareneingang prüft Härte an 3 Stück je Charge."),("D8 Abschluss","03.06.2024")]:
        d.add_heading(h, 2); d.add_paragraph(x)
    d.save(path); fixzip(path, t)

def slides(p, path):
    ms = [x for x in bores(p) if from_date(date(2026,11,2)) <= x["t"] < from_date(date(2026,11,17), 9) and not x["try_"]]; bad = [x for x in ms if not x["ok"]]
    n = {l: [sum(1 for x in ms if x["wo"].lot == l and x["ok"] == k) for k in (True, False)] for l in ("S-2588","S-2611")}
    s = Drawing(480, 210); b = VerticalBarChart(); b.x, b.y, b.width, b.height = 40, 30, 400, 160
    b.data = [[n["S-2588"][0], n["S-2611"][0]], [n["S-2588"][1], n["S-2611"][1]]]; b.categoryAxis.categoryNames = ["Charge S-2588","Charge S-2611"]; b.valueAxis.valueMin = 0; b.valueAxis.valueStep = 5
    b.bars[0].fillColor = colors.HexColor("#8a94a6"); b.bars[1].fillColor = colors.HexColor("#c0392b"); b.barLabelFormat = "%d"; b.barLabels.nudge = 8; s.add(b); L = sum(map(late_cut, bad))
    pdf(path, [P("Qualitätsrunde KW 47, Dienstag 17.11.2026, 10 Uhr", "Title"), P("Bohrungslage BAZ3: Werkzeugköpfe und Dornhalter", "Heading2"), P("Erstmessungen seit 02.11., grau = i.O., rot = n.i.O."), s, PageBreak(), P("Stand und nächste Schritte", "Heading2"),
        P(f"• Teile außer Toleranz seit 09.11., Fehlerbild ähnlich 2024 (8D-2024-017).<br/>• {len(bad)} von {len(ms)} Neuteilen n.i.O., davon {L} in der Spätschicht fertig geworden, {len(bad) - L} in der Frühschicht.<br/>• Neuer Kollege seit 09.11. allein an der Maschine, Einweisung prüfen.<br/>• Härte Charge S-2611 laut Lieferant in Ordnung, Sperre seit gestern aufgehoben.<br/>• Reklamation Kunde: keine, gesperrte Teile sind alle noch im Haus."), P("Nächste Runde: Dienstag 24.11.2026")], datetime(2026,11,17,9,20), landscape(A4), "Qualitätsrunde KW 47")

FILL = ["Laser läuft, Tafeln für morgen liegen bereit","Robi-Zelle: Rahmen fertig, Tank angefangen","nichts Besonderes","Kran Halle 1 ist wieder frei","Stapler 2 lädt nicht richtig, Instandhaltung weiß Bescheid","Kantbank 2 wieder ok","zwei Mann krank, Lackierung nur halb besetzt","DZ2: Schnecke bleibt über Nacht gespannt","Putzkübel Halle 2 leeren!","Bitte Laufkarten nicht mit nach Hause nehmen","Besuch in der Halle um 10, Wege frei halten","Wareneingang war voll, ist jetzt abgearbeitet","Lackierung: RAL 7035 ist nachbestellt","KANT: Oberwerkzeug 88° ist stumpf","Strom Halle 1 kurz weg, alles wieder hochgefahren",
        "Endmontage braucht morgen den großen Kran","Messraum hat Rückstau, bitte nur Eiliges bringen","Abzugsrahmen steht noch auf dem Wagen vor Halle 2","Druckluft war heute schwach, Kompressor beobachtet","Laser: Schrottkiste voll, getauscht","Robi-Zelle: Spritzer am Tank, wird verputzt","Testlinie läuft, bitte Gehörschutz tragen","FLS war 10 min nicht erreichbar, IT hat neu gestartet","Zylinder auf DZ2 fertig, geht morgen zum Messen","Schutzverkleidungen warten auf Lack","Tor 3 in Halle 2 schließt nicht ganz","Inventurliste Werkzeuge liegt beim Meister","Vormontage fragt nach Schrauben M12x60","Versand holt morgen um 7 ab","Kantbank 1 verliert etwas Öl",
        "Handschuhe Größe 10 sind bald aus","Pausenraum: Kaffeemaschine defekt","BAZ1: großer Rahmen gespannt, läuft morgen weiter","Endmontage: Kabelschlepp fehlt noch","Rohlinge für BAZ3 stehen am Platz","Laserfilter zeigt gelb, noch ok","Palettenwagen 4 quietscht","Schweißrauchabsaugung geprüft, ok","Späne BAZ1 abgeholt","Sicherheitsrundgang war, zwei Feuerlöscher zugestellt","Tank dichtgeprüft, ok","Lehrling ist diese Woche beim Messen","Gabel vom Stapler 1 verbogen, ausgetauscht","Halle 1 ist kalt, Heizung läuft an","Etikettendrucker WE hängt","Bitte Terminals abmelden","Im Werkstattwagen 2 fehlt der 24er Schlüssel","Ruhige Schicht","Kunde war zur Abnahme an der Testlinie","Alle Laufkarten für morgen gedruckt"]
def teams(p, al, path):
    os.makedirs(os.path.dirname(path), exist_ok=True); r = random.Random(3); pool = FILL[:]; r.shuffle(pool); L = []; seen = LO - 1; ms = bores(p)
    fix = {(date(2026,10,29),0):"BAZ3 war bis Mittag bei der Wartung, läuft wieder",(date(2026,10,30),0):"Ab Montag ist ein neuer Kollege an BAZ3 dabei, eine Woche Einweisung, danach allein",(date(2026,11,5),0):"Log-PC BAZ3 hing, Hersteller hat aus der Ferne neu gestartet"}
    for m0 in range(LO, END, DAY):
        for sh in (0, 1):
            a, b = m0 + sh * 480, m0 + sh * 480 + 480
            if a >= END: continue
            c = b - 10 + r.randint(-9, 4); t = to_local(c); T = []; f = fix.get((t.date(), sh)); T += [f] if f else []
            n = sum(1 for m, k, *_ in al if k == "7041" and a <= m < b); w = [x for x in ms if seen < x["t"] <= c]; seen = c
            for x in w:
                if not x["ok"]: T.append(f"Messraum: {x['wo'].drawing} {'nach Nacharbeit wieder ' if x['try_'] else ''}n.i.O., Bohrung Y {de(x['y']/1000,3)}")
                elif x["try_"]: T.append(f"{x['wo'].drawing} nach Nacharbeit i.O.")
            if n >= 3 and r.random() < .6: T.append(r.choice([f"BAZ3 bringt Hinweis 7041 ({n}x), quittiert sich selbst, läuft durch", f"7041 an BAZ3 {n}x in der Schicht", f"BAZ3: Hinweis 7041 kommt immer wieder ({n}x). Maschine läuft"]))
            if any(k == "6002" and a <= m < b for m, k, *_ in al): T.append("T14 an BAZ3 gewechselt")
            if not T or r.random() < .35: T += [pool.pop()] if pool else [] if T else ["nichts Besonderes"]
            L.append(f"[{t:%d.%m.%Y %H:%M}] {('Schichtltg. Früh','Schichtltg. Spät')[sh]}: " + ". ".join(T).replace("..", "."))
    open(path, "w", encoding="utf-8").write("Teams > Fertigung Mechanik > Schichtübergabe (Export)\n\n" + "\n".join(unwritten.add_to_chat(L)) + "\n")

def mails(p, out):
    os.makedirs(out, exist_ok=True); D = "extrurhein.example"; first = next(x for x in bores(p) if not x["ok"]); stuck = [w for w in p.orders["26-111"]["parts"] if w.held][0]
    nxt, hold = [next(w for w in p.orders["26-112"]["parts"] if w.kind == k and w.log[-1][0] == "MR") for k in ("die", "mandrel")]
    y = de(first["y"]/1000,3)
    A = [((2026,10,26,8,14),"it@","fertigung@","Zeitumstellung am Wochenende","Moin zusammen,\n\ndie Stations-PCs und FLS haben die Winterzeit übernommen, haben wir heute früh geprüft. An die PCs der Maschinenhersteller (BAZ3, Robi-Zelle, Lackierkabine) kommen wir nicht ran. Falls da eine Uhr falsch geht, bitte melden.\n\nIT/OT"),
         ((2026,10,26,15,41),"einkauf@","instandhaltung@","Kleinteile KW44","Hallo,\n\nHydrauliköl kommt Donnerstag, der Schweißdraht ist da. Die Laserdüsen 1,4 sind auf Rückstand, 1,7 hätten wir noch. Das Filterelement FLT-4711-25 gibt es erst im Januar wieder, ich habe FLT-4711-10 genommen, gleicher Anschluss, 2 Stück, kommen am 28. Handschuhe Größe 10 sind bestellt.\n\nGruß\nEinkauf"),
         ((2026,11,10,7,52),"qualitaet@","fertigung@","Bohrungslage Werkzeugkopf n.i.O.",f"Morgen,\n\ngestern Abend ein Werkzeugkopf ({first['wo'].drawing}) mit Bohrung Y {y}, erlaubt sind 0,025. Sieht aus wie 2024. Das Teil ist aus der neuen Charge S-2611. Unsere Stichprobe im Wareneingang war zwar in Ordnung (3 Stück, 298 bis 306 HB), aber ich sperre die Charge ab 08:30, bis der Lieferant Werte schickt. Angefangene und schon bereitgestellte Teile laufen weiter, für neue bitte S-2588 nehmen, davon liegen hinten im Regal noch genug.\n\nQualität"),
         ((2026,11,10,9,5),"einkauf@","vertrieb@schmiede-bergfeld.example","Charge S-2611, bitte Härtewerte","Sehr geehrte Damen und Herren,\n\nbitte senden Sie uns die Härtewerte zur Charge S-2611 (Lieferung vom 27.10.2026, 120 Stück).\n\nMit freundlichen Grüßen\nEinkauf\nExtruRhein GmbH"),
         ((2026,11,12,11,20),"qualitaet@","leitung@","Auswertung Bohrungslage","Hallo,\n\ndie Frage kam, ob wir die Fehler nach Bediener auswerten können. Das geht nur mit dem Betriebsrat, bis dahin bitte höchstens nach Schicht.\n\nQualität"),
         ((2026,11,13,13,8),"messraum@","qualitaet@","KMG Kontrolle","Hi,\n\nKMG 1 mit dem Prüfkörper kontrolliert, Abweichung unter 2 "+MUE+"m in allen Achsen. An uns liegt es nicht. Die Kopfflansche von BAZ1 sind auch alle gut, das ist der gleiche Rohling.\n\nMessraum"),
         ((2026,11,16,10,33),"vertrieb@schmiede-bergfeld.example","einkauf@","AW: Charge S-2611, bitte Härtewerte","Sehr geehrte Damen und Herren,\n\nCharge S-2611: 12 Stück geprüft, 296 bis 309 HB. Die Werte liegen innerhalb der Spezifikation (280 bis 325 HB). Das Zeugnis 3.1 kommt separat.\n\nMit freundlichen Grüßen\nVertrieb Schmiede Bergfeld"),
         ((2026,11,16,11,47),"qualitaet@","fertigung@","Charge S-2611 wieder frei","Hallo zusammen,\n\ndie Härte ist in Ordnung, und Teile aus der alten Charge waren auch n.i.O. Die Sperre S-2611 ist ab 12:00 aufgehoben. Ursache weiter offen.\n\nQualität"),
         ((2026,11,20,11,2),"planung@","leitung@","Linien 26-111 und 26-112",f"Hallo,\n\nfür 26-111 fehlt nur noch der Werkzeugkopf {stuck.drawing}. Der ist seit Montag gesperrt, zweimal nachgearbeitet und wieder n.i.O. Alles andere liegt im Supermarkt, die Vormontage kann nicht anfangen. Bei 26-112 ist der Werkzeugkopf {nxt.drawing} heute früh auch durchgefallen. Er ist nachgearbeitet und wird heute Nachmittag gemessen, der Dornhalter {hold.drawing} liegt auch noch im Messraum. Wir brauchen eine Ursache, bevor wir noch einen Kopf auf die Maschine legen.\n\nFertigungsplanung")]
    A.append(unwritten.MAIL); f = lambda a: a if "." in a.split("@")[1] else a + D
    for i, (t, a, b, s, body) in enumerate(A, 1):
        m = EmailMessage(); m["From"] = f(a); m["To"] = f(b); m["Subject"] = s; m["Date"] = format_datetime(datetime(*t, tzinfo=TZ)); m.set_content(body + "\n")
        open(f"{out}/{t[0]}{t[1]:02d}{t[2]:02d}_{t[3]:02d}{t[4]:02d}_{i:02d}.eml", "wb").write(bytes(m))
