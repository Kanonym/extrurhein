# The statements of the document with file, place and the words that stand there.
# Every quote is searched in its file. Missing or ambiguous quotes stop the program.
import json, re, subprocess, openpyxl
B = "/srv/cases/lift/Lift/"
P = {"KW48": "FLS/Transportauftraege_KW48.csv", "KW47": "FLS/Transportauftraege_KW47.csv", "L23": "Lift_Hersteller/LiftControl_20261123.log",
     "L24": "Lift_Hersteller/LiftControl_20261124.log", "L18": "Lift_Hersteller/LiftControl_20261118.log", "LAS": "Stationen/LASER1_KW48.csv", "CHAT": "Schichtchat/Teams-Export_Schichtuebergabe_Blech.txt",
     "NOTE": "Notizen_Jens.md", "MAN": "Lift_Hersteller/Handbuch_LiftControl_Auszug.pdf", "SRV": "Lift_Hersteller/Servicebericht_20261123.pdf",
     "CHG": "IT/Aenderungen_FLS_2026.xlsx", "PCS": "IT/Rechnerliste_Blech.xlsx", "MNT": "Instandhaltung/Wartungsliste_2026_Lift.xlsx"}
name = lambda k: P[k].split("/")[-1]
lines = lambda k: open(B + P[k], encoding="utf-8", newline="").read().splitlines()
pdf = {}
def pdftext(k):
    if k not in pdf: pdf[k] = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-layout", B + P[k], "-"], capture_output=True, text=True).stdout)
    return pdf[k]
OUT = []; sec = None
def section(t):
    global sec; sec = t
def add(st, k, where, words): OUT.append(dict(section=sec, statement=st, file=name(k), where=where, words=words))
def raw(st, k, quote):                      # text line: quote must be in exactly one line
    hit = [i for i, l in enumerate(lines(k), 1) if quote in l]
    assert len(hit) == 1, (k, quote, hit)
    add(st, k, "line %d" % hit[0], quote)
def col(st, k, order, *cols):               # columns of one order in the FLS list
    L = lines(k); head = L[0].split(";"); hit = [(i, l.split(";")) for i, l in enumerate(L, 1) if l.startswith(order + ";")]
    assert len(hit) == 1, (order, hit)
    i, v = hit[0]
    add(st, k, "line %d" % i, order + ", " + "; ".join("%s: %s" % (c, v[head.index(c)] or "(empty)") for c in cols))
def note(st, k, stamp, quote):              # note or chat line with its time
    hit = [l for l in lines(k) if quote in l]
    assert len(hit) == 1, (quote, hit); assert (stamp in hit[0]), (stamp, hit)
    add(st, k, stamp.strip("[]"), quote)
def man(st, k, where, quote, shown=None):   # PDF: quote must be in the text, blanks normalised
    n = pdftext(k).count(quote); assert n == 1, (k, quote, n)
    add(st, k, where, shown or quote)
def xls(st, k, sheet, row, *cells):         # Excel: cell values of one row, joined with their headers
    ws = openpyxl.load_workbook(B + P[k])[sheet]; head = {c.value: c.column for c in ws[1]}
    add(st, k, "row %d" % row, "; ".join("%s: %s" % (h, ws.cell(row, head[h]).value) for h in cells))
    for h in cells: assert ws.cell(row, head[h]).value, (k, row, h)

section("Safety")
man("Green means automatic mode.", "MAN", "2.1", "grün bereit, Automatik", "grün: bereit, Automatik")
raw("The only change of mode in today's log is to automatic, at 07:17 FLS time.", "L24", "24.11.2026 07:13:03;BETRIEBSART;;;Automatik")
note("The light barrier was cleaned again this morning.", "CHAT", "[24.11.2026 08:41]", "Instandhaltung findet nix. Lichtschranke noch mal geputzt")
raw("The lift drove close to that time: start 08:38:40 in FLS time.", "L24", "24.11.2026 08:34:30;FAHRT_START;ID=49541")
note("You noted the check of the mechanics with maintenance at 10:05.", "NOTE", "10:05", "Motor, Kette, Endschalter, Lichtschranken: alles in Ordnung.")
raw("The lift drove close to that time too: start 10:05:10 in FLS time.", "L24", "24.11.2026 10:01:00;FAHRT_START;ID=49572")
xls("Switching off and on changed nothing.", "MNT", "Lift", 7, "Was gemacht", "Bemerkung")

section("The answer")
man("Every order has a start time.", "MAN", "3.1", "Der Auftragsrechner sendet Aufträge mit Quelle, Ziel, Ladungsträger und Startzeit.")
man("The lift drives only when its own clock has reached the start time.", "MAN", "3.2", "Ein Auftrag wird ausgeführt, wenn die Systemzeit die Startzeit erreicht hat, die Quelle belegt und das Ziel frei ist.")
col("Last order before the swap, on the FLS clock.", "KW48", "TA-49355", "Angenommen")
raw("The same order on the lift's clock: no gap.", "L23", "23.11.2026 15:37:58;AUFTRAG_EIN;ID=49355")
col("First order after the swap, on the FLS clock.", "KW48", "TA-49356", "Gesendet", "Angenommen")
raw("The same order on the lift's clock: 4:10 behind, and before the FLS sent it.", "L23", "23.11.2026 17:01:32;AUFTRAG_EIN;ID=49356")
man("The lift's PC was swapped on Monday.", "SRV", "Arbeiten, 2", "PC getauscht, LiftControl 3.2 aufgespielt")
man("The clock was set by hand, by the hall clock.", "SRV", "Arbeiten, 3", "Datum und Uhrzeit nach Hallenuhr eingestellt.")

section("Tray 117 at 9:20")
note("You saw the tray ready at 9:20. The lift came five minutes later.", "NOTE", "09:40", "Kassette 117 stand um 9:20 fertig da, der Lift daneben, Lampe grün. Nach fünf Minuten kam er.")
raw("Tray ready, on the laser's clock.", "LAS", "24.11.2026 09:19:30;LASER1;117;Kassette ausgeschoben")
raw("The same moment on the lift's clock.", "L24", "24.11.2026 09:15:20;PLATZ_BELEGT;;LHM=0117;ST01")
col("Start time and end of the order in the FLS.", "KW48", "TA-49552", "Start ab", "Fertig gemeldet")
raw("By its own clock the lift left exactly on time.", "L24", "24.11.2026 09:20:00;FAHRT_START;ID=49552")
raw("Tray gone, on the laser's clock.", "LAS", "24.11.2026 09:24:36;LASER1;117;Platz frei")
raw("The same moment on the lift's clock.", "L24", "24.11.2026 09:20:26;PLATZ_FREI;;LHM=0117;ST01")
raw("End of the order on the lift's clock.", "L24", "24.11.2026 09:20:55;FERTIG;ID=49552")

section("Not the FLS update")
note("The shift suspected the update.", "CHAT", "[24.11.2026 08:43]", "liegt das vielleicht am update von gestern abend?")
note("You asked about it too.", "NOTE", "10:50", "Gestern Abend kam ein Update, 22:15. Kann es das sein?")
xls("The update came on Monday at 22:15.", "CHG", "FLS", 4, "Datum", "Uhrzeit", "Was", "Neustart")
note("The lift was slow before that, at 19:42.", "CHAT", "[23.11.2026 19:42]", "Lift ist heut irgendwie träge, kantbank wartet dauernd")
col("The first order after the swap was late already.", "KW48", "TA-49356", "Start ab", "Fertig gemeldet")
col("An order after the update, on the FLS clock.", "KW48", "TA-49642", "Angenommen")
raw("The same order on the lift's clock: still 4:10 behind.", "L24", "24.11.2026 13:11:43;AUFTRAG_EIN;ID=49642")

section("Not the mechanics, not the connection, not the new colleague")
xls("The red lamp on 18 November was a crooked tray.", "MNT", "Lift", 4, "Datum", "Was gemacht")
xls("The weak light barrier on 19 November was cleaned.", "MNT", "Lift", 5, "Datum", "Was gemacht", "Bemerkung")
xls("Maintenance found the mechanics in order today.", "MNT", "Lift", 8, "Was gemacht", "Bemerkung")
man("E-131 is the code for a lost connection. The log does not contain it.", "MAN", "6", "E-131 Keine Verbindung zum Auftragsrechner", "E-131: Keine Verbindung zum Auftragsrechner")
note("A new colleague started at the laser on Monday.", "CHAT", "[20.11.2026 13:50]", "ab Montag neuer Kollege am Laser, wird noch eingewiesen")

section("Why nobody saw the cause")
man("The lamp turns red only for a fault.", "MAN", "2.1", "rot Störung, siehe Kapitel 6", "rot: Störung, siehe Kapitel 6")
man("An order before its start time counts as waiting.", "MAN", "3.2", "Vorher hat er den Status \"wartet\".")
note("The FLS alarm comes after 10 minutes.", "NOTE", "10:50", "der kommt erst, wenn etwas 10 Minuten überfällig ist.")
man("The test run was in manual mode.", "SRV", "Arbeiten, 6", "Probelauf mit fünf Fahrten im Handbetrieb, ohne Befund.")
raw("A manual trip has no order and no start time.", "L23", "23.11.2026 16:51:47;FAHRT_HAND;;;nach 1-01")
note("The manufacturer sees no late order.", "NOTE", "13:35", "keine Störung, alle Aufträge pünktlich.")
xls("Before the swap the lift got its time from srv-fls.", "PCS", "Blech", 6, "Platz", "Aufgestellt", "Zeit von")
assert openpyxl.load_workbook(B + P["PCS"])["Blech"]["A7"].value == "Stand: 02.11.2026"
add("That list is from 2 November, before the swap.", "PCS", "row 7", "Stand: 02.11.2026")
man("On a new LiftControl the time sync is off.", "MAN", "8.4", "Option: Abgleich mit einem Zeitserver des Betreibers, ab Werk ausgeschaltet.")
man("The service report names what was loaded back. The time sync is not in it.", "SRV", "Arbeiten, 2", "Fächer, Fahrwege und Protokolle zurückgeladen.")

section("What to do now")
col("This order was still open in the 13:30 list.", "KW48", "TA-49636", "Start ab", "Fertig gemeldet")
col("This one too.", "KW48", "TA-49637", "Start ab", "Fertig gemeldet")
note("Only the manufacturer has the password.", "NOTE", "11:30", "Passwort hat nur der Hersteller.")
note("His technician was nearby at 11:30.", "NOTE", "11:30", "Sein Techniker ist in der Nähe")
man("Yellow means manual or service mode.", "MAN", "2.1", "gelb Handbetrieb oder Service", "gelb: Handbetrieb oder Service")
man("The clock is set on the lift's PC.", "MAN", "8.4", "Die Systemzeit wird am Steuerungs-PC eingestellt.")
_w = openpyxl.load_workbook(B + P["PCS"])["Blech"]
assert [_w.cell(r, 1).value for r in range(2, 6)] == ["Server", "LASER1", "KANT2", "SCHWEISS1"] and all(_w.cell(r, 5).value == "Zeitserver" for r in range(2, 6)) and _w["E1"].value == "Zeit von"
add("The FLS and the three stations get their time from the time server.", "PCS", "rows 2 to 5", "Server, LASER1, KANT2, SCHWEISS1: Zeit von: Zeitserver")
man("Only the connection to the FLS is open.", "SRV", "Bemerkung", "Netzwerk des Kunden: nur die Verbindung zum FLS ist freigegeben.")
json.dump(OUT, open("/srv/cases/lift/scratch/20_evidence.json", "w"), indent=1, ensure_ascii=False)
s = None
for r in OUT:
    if r["section"] != s: s = r["section"]; print("\n##", s)
    print("-", r["statement"], "|", r["file"] + ",", r["where"], "|", r["words"])
print("\nrows:", len(OUT), "- every quote found in its file")
for w in ("Zeitserver", "Abgleich", "Zeitabgleich"): print("service report contains '%s':" % w, w in pdftext("SRV"))
ws = openpyxl.load_workbook(B + P["PCS"])["Blech"]; print("PC list, last row:", ws["A7"].value)
