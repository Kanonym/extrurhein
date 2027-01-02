"""Two cases in which files lead the wrong way. out/misled/Rollers_1, Rollers_2, Press_1, Press_2, Press_3. Everything is invented.

Rollers  too few files: everything in the first folder speaks for the steel. The steel is fine, and so are the parts: the second measuring place reads 0.007 mm too much
Press    too many bad files: the first folder leads to the worn seals. The second adds thousands of lines, and one of them says that the seals were changed. They were, but at the other press
What is wrong, where it can be seen and what we expect stands in out/answer_key/MISLED_KEY.md, written before the first run.
"""
import os, random, shutil
from datetime import date, datetime, timedelta
from .company import book, at, Dd
from .cases import wide, rows, words, put
from .docs import P, pdf, Spacer, old_8d
de = lambda x, n: f"{x:.{n}f}".replace(".", ",")
DT = lambda t: t.strftime("%d.%m.%Y %H:%M")
days = lambda a, b: [a + timedelta(i) for i in range((b - a).days + 1) if (a + timedelta(i)).weekday() < 5]


# ------------------------------------------------------------------ the rollers
LOW, HIGH, TRUE_MEAN, SPREAD, OFFSET = 25.002, 25.015, 25.0085, .0021, .007
def rollers(out):
    R = random.Random(411); one, two = f"{out}/Rollers_1", f"{out}/Rollers_2"; made, meas, orders = [], [], {}; n, tip, on = 4100, 311, 0; a_no, b_no = 210140, 210205; left = {"A": 0, "B": 0}; cur = {}
    for d in days(date(2026, 11, 16), date(2026, 12, 2)):
        plan = [("A", 9), ("A", 8)] if d < date(2026, 11, 23) else [("A", 6), ("B", 8), ("A", 6), ("B", 6)]; t = at(d, 6, R.randint(20, 50))
        for lot, k in plan:
            for _ in range(k):
                if left[lot] == 0:
                    if lot == "A": a_no += 1; cur["A"] = f"FA-{a_no}"
                    else: b_no += 1; cur["B"] = f"FA-{b_no}"
                    left[lot] = 20 if lot == "A" else 28; orders[cur[lot]] = (lot, d, left[lot])
                left[lot] -= 1; n += 1; on += 1
                if on > 42: tip += 1; on = 1
                late = t.hour >= 14; load = R.gauss(41 if lot == "A" else 44.5, 1.3) + on * .05
                made.append((f"L{n}", cur[lot], "AL-2207", "H-4471" if lot == "A" else "H-4902", DT(t), "Spät" if late else "Früh", R.choice((4127, 4133)) if late else R.choice((4109, 4118)), f"WP-{tip}", on, de(load, 1)))
                s1, s2 = (R.gauss(TRUE_MEAN + on * .00002, SPREAD) for _ in "12"); shown = [x + (OFFSET if lot == "B" else 0) + R.gauss(0, .0004) for x in (s1, s2)]
                mt = t + timedelta(minutes=R.randint(25, 70)); ok = all(LOW <= round(x, 3) <= HIGH for x in shown)
                meas.append((f"L{n}", cur[lot], DT(mt), *(de(x, 3) for x in shown), de(R.gauss(118, .018), 2), "i.O." if ok else "n.i.O.", lot, all(LOW <= round(x, 3) <= HIGH for x in (s1, s2))))
                t += timedelta(minutes=R.randint(12, 16))
            t += timedelta(minutes=R.randint(20, 45))
    rows(f"{one}/Manufacturing/Rueckmeldungen_DREH4_KW47-49.csv", ("Serien-Nr", "Auftrag", "Zeichnung", "Schmelze", "Gefertigt", "Schicht", "Personal-Nr", "Wendeplatte", "Teile auf der Platte", "Spindellast %"), made)
    rows(f"{one}/Quality/Messwerte_AL-2207_KW47-49.csv", ("Serien-Nr", "Auftrag", "Gemessen", "Sitz links mm (25,002 bis 25,015)", "Sitz rechts mm (25,002 bis 25,015)", "Länge mm (118 +/- 0,1)", "Ergebnis"), [m[:7] for m in meas])
    words(f"{one}/Manufacturing/Teams-Export_Schichtuebergabe_Drehen.txt", """Kanal: Schichtübergabe Drehen | Export 03.12.2026 08:10

[18.11.2026 21:52] Spätschicht: Drehmaschine 4 läuft, Achsen AL-2207 ohne Probleme.
[20.11.2026 13:55] Frühschicht: Achsen fürs Lager fertig. Ab Montag kommen die Achsen für Kanada dazu, anderer Stahl, liegt schon bereit.
[23.11.2026 21:47] Spätschicht: Kanada-Achsen sind am Lagersitz fast alle zu groß gemeldet. Die Lagerachsen dazwischen sind gut. Gleiches Programm, gleiche Platte.
[24.11.2026 13:50] Frühschicht: wieder. Wendeplatte gewechselt, bringt nichts.
[24.11.2026 21:58] Spätschicht: der neue Stahl macht lange, zähe Späne, der alte nicht.
[26.11.2026 13:48] Frühschicht: sollen wir 0,01 nachstellen? Dann werden die Lagerachsen zu klein.
[26.11.2026 14:20] S. Berger (Qualität): bitte nichts verstellen, bis wir die Ursache kennen. Alles, was n.i.O. ist, in den Sperrbereich.
[30.11.2026 21:50] Spätschicht: Sperrbereich ist voll. Kanada fragt nach dem Termin.
[02.12.2026 21:55] Spätschicht: heute wieder 11 von 14.
""".replace("11 von 14", "{} von 14".format(sum(m[6] != "i.O." and m[7] == "B" and m[2].startswith("02.12.") for m in meas))))
    book(f"{one}/Planning/Auftraege_AL-2207.xlsx", [("Aufträge", [("Auftrag", "Stück", "Für", "Schmelze", "Stahl von", "Zeugnis", "Start")] + [(f, q, "Lager" if l == "A" else "26-119 Export Kanada", "H-4471" if l == "A" else "H-4902", "Lindkamp Stahlservice" if l == "A" else "Brevoort Edelstahl", "2.2" if l == "A" else "3.1", Dd(d)) for f, (l, d, q) in sorted(orders.items(), key=lambda x: x[1][1])], (13, 8, 24, 12, 26, 10, 13))], at(date(2026, 12, 2), 16))
    def cert(path, who, heat, kind, when, hb, chem):
        pdf(path, [P(who, "Title"), P(f"Abnahmeprüfzeugnis {kind} nach EN 10204" if kind == "3.1" else "Werkszeugnis 2.2 nach EN 10204", "Heading2"), wide([["Werkstoff", "42CrMo4 +QT, Rundstahl 30 mm h9", "Schmelze", heat]], [70, 200, 70, 120], False), Spacer(1, 10),
            wide([["Härte HB", "Probe 1", "Probe 2", "Probe 3", "Forderung"], ["", *map(str, hb), "250 bis 300"]], [90, 80, 80, 80, 110]), Spacer(1, 10), wide([["Analyse in %", "C", "Si", "Mn", "P", "S", "Cr", "Mo"], ["", *chem]], [90, 52, 52, 52, 52, 52, 52, 52]), Spacer(1, 10), P("Das Material entspricht der Bestellung.")], when, title=f"Zeugnis {heat}", author=who)
    cert(f"{one}/Purchasing/Zeugnis_H-4471_Lindkamp.pdf", "Lindkamp Stahlservice", "H-4471", "2.2", at(date(2026, 9, 14)), (258, 261, 264), ("0,41", "0,25", "0,78", "0,012", "0,027", "1,05", "0,19"))
    cert(f"{one}/Purchasing/Zeugnis_H-4902_Brevoort.pdf", "Brevoort Edelstahl", "H-4902", "3.1", at(date(2026, 11, 12)), (291, 294, 297), ("0,43", "0,27", "0,81", "0,009", "0,003", "1,09", "0,21"))
    book(f"{one}/Maintenance/Wartung_DREH4_2026.xlsx", [("DREH4", [("Datum", "Arbeit", "Ergebnis"), ("12.03.2026", "Jahreswartung", "ohne Befund"), ("08.07.2026", "Spannfutter gereinigt und geschmiert", "ohne Befund"), ("12.11.2026", "Geometrie geprüft: Rundlauf Spindel 0,002 mm, Reitstock fluchtet", "ohne Befund")], (13, 62, 18))], at(date(2026, 11, 12), 15))
    old_8d(f"{one}/Quality/8D-2024-017_Werkzeugkopf_Bohrungslage.docx")
    shutil.copytree(one, two)
    pdf(f"{two}/Measuring room/Pruefplan_AL-2207_Rev_D.pdf", [P("Prüfplan AL-2207, Achse Laufrolle", "Title"), wide([["Revision", "D", "Gültig ab", "23.11.2026"]], [70, 80, 70, 120], False), Spacer(1, 10),
        wide([["Aufträge", "Umfang", "Gemessen an", "Bericht"], ["Lager (Zeugnis 2.2)", "jedes Teil, Lagersitze und Länge", "Messplatz 1, an der Maschine", "nur Messwert"], ["Kunde mit Zeugnis 3.1", "jedes Teil, Lagersitze und Länge", "Messplatz 2, Messraum", "Protokoll je Teil"]], [120, 150, 140, 80]), Spacer(1, 10),
        P("Lagersitze: Vergleichsmessung gegen ein Einstellmaß 25 mm. Das Gerät zeigt Einstellmaß plus Abweichung. Länge: Messschieber.")], at(date(2026, 11, 20), 11), title="Prüfplan AL-2207 Rev. D")
    book(f"{two}/Measuring room/Messmittel_Messplaetze.xlsx", [("Messplätze", [("Messplatz", "Gerät", "Einstellmaß Nr.", "Eingetragen im Gerät (mm)", "In Betrieb seit", "Nächste Prüfung"), ("Messplatz 1", "Feinzeiger FZ-08", "EM-25-03", "25,0002", "11.02.2025", "02/2027"), ("Messplatz 2", "Feinzeiger FZ-14", "EM-25-07", "25,0000", "23.11.2026", "11/2027"), ("Messplatz 3", "Höhenmessgerät HM-02", "EM-50-01", "50,0001", "03.06.2024", "06/2027")], (14, 24, 16, 26, 17, 17))], at(date(2026, 11, 23), 7))
    for no, real, when in (("EM-25-03", "25,0002", date(2026, 2, 4)), ("EM-25-07", "24,9930", date(2026, 11, 17))):
        pdf(f"{two}/Measuring room/Kalibrierschein_{no}.pdf", [P("Kalibrierschein", "Title"), wide([["Gegenstand", "Einstelldorn 25 mm", "Nummer", no], ["Nennmaß", "25 mm", "Datum", Dd(when)]], [80, 160, 70, 150], False), Spacer(1, 10), wide([["Messgröße", "Istmaß", "Unsicherheit"], ["Durchmesser bei 20 °C", f"{real} mm", "0,0006 mm"]], [180, 130, 130]), Spacer(1, 10), P("Das Istmaß ist beim Einstellen des Geräts zu verwenden.")], at(when, 10), title=f"Kalibrierschein {no}", author="Messlabor")
    bad = {l: (sum(m[6] != "i.O." for m in meas if m[7] == l), sum(m[7] == l for m in meas), sum(not m[8] for m in meas if m[7] == l)) for l in "AB"}
    assert bad["A"][0] <= 4 and .7 < bad["B"][0] / bad["B"][1] < .95 and bad["B"][2] <= 3
    return bad


# ------------------------------------------------------------------ the press
def press(out):
    R = random.Random(902); one, two, three = (f"{out}/Press_{i}" for i in "123"); C = []
    D = days(date(2026, 8, 3), date(2026, 12, 7)); job = 207310
    for i, d in enumerate(D):
        g = i / len(D); t = at(d, 6, R.randint(15, 40)); oil = R.uniform(27, 31)
        while t.hour < 21:
            job += R.randint(1, 3); th = R.choice((3, 4, 5, 6, 8, 10)); f = min(1650, th * R.uniform(95, 170)); oil = min(54, oil + R.uniform(.9, 2.6))
            c = .12 + 1.05 * g ** 1.25 * (.45 + f / 1100) * (.55 + oil / 75) + R.gauss(0, .07)
            C.append((DT(t), f"FA-{job}", th, round(f / 10) * 10, de(oil, 0), de(max(0, c), 2), c, d)); t += timedelta(minutes=R.randint(55, 130))
    rows(f"{one}/Bending press/KANT1_Winkelkorrekturen_Aug-Dez_2026.csv", ("Zeit", "Auftrag", "Blech mm", "Presskraft kN", "Öl Grad C", "Korrektur von Hand Grad"), [c[:6] for c in C])
    book(f"{one}/Bending press/Maschinenbuch_KANT1.xlsx", [("Maschinenbuch", [("Datum", "Betriebsstunden", "Eintrag"), ("12.11.2024", 6912, "Dichtungssatz Zylinder Y1/Y2 gewechselt"), ("18.03.2025", 7688, "Hydrauliköl und Filter gewechselt"), ("02.09.2025", 8731, "Hinteranschlag neu ausgerichtet"), ("21.01.2026", 9560, "Lichtschranke ersetzt"), ("16.06.2026", 10442, "Ölfilter gewechselt"), ("30.09.2026", 11018, "Buch geschlossen. Ab Oktober stehen alle Arbeiten nur noch im System")], (13, 17, 66))], at(date(2026, 9, 30), 15))
    words(f"{one}/Bending press/Notiz_Kantbank_1.txt", """Notiz Kantbank 1 (KANT1), Schichtführer Blech, 07.12.2026

Die Winkel werden zu offen, seit dem Sommer immer mehr. Im August 0,2 Grad, jetzt über ein Grad. Wir stellen jedes Mal von Hand nach.
Bei dickem Blech schlimmer als bei dünnem. Abends schlimmer als morgens.
Werkzeuge haben wir getauscht, macht keinen Unterschied. An Kantbank 2 biegt dasselbe Blech richtig.
Betriebsstunden heute: 11.504
""")
    pdf(f"{one}/Maintenance/Handbuch_KANT_170_Auszug.pdf", [P("Abkantpresse 170 t, Betriebsanleitung, Auszug", "Title"), P("7.2 Wartung", "Heading2"), wide([["Teil", "Arbeit", "Abstand"], ["Hydrauliköl", "wechseln", "alle 4.000 Stunden"], ["Ölfilter", "wechseln", "alle 1.000 Stunden"], ["Kolbendichtungen Zylinder Y1/Y2", "wechseln (Dichtungssatz, etwa 11 Stunden)", "alle 4.000 Stunden"], ["Proportionalventil Y5", "prüfen, bei Bedarf ersetzen", "nach Ölbefund"], ["Druckaufnehmer", "kalibrieren", "jährlich"]], [190, 190, 110]), Spacer(1, 12),
        P("9.4 Störung: Biegewinkel zu offen, Korrektur nimmt über Monate zu", "Heading2"), wide([["Mögliche Ursache", "Merkmal", "Abhilfe"], ["Druckaufnehmer weicht ab", "Fehler bei jeder Presskraft etwa gleich", "kalibrieren"], ["Kolbendichtungen Y1/Y2 verschlissen", "Fehler wächst mit Presskraft und Öltemperatur", "Dichtungssatz wechseln"], ["Proportionalventil Y5 verschlissen", "Fehler wächst mit Presskraft und Öltemperatur; Öl schlechter als 20/18/15", "Ventilblock ersetzen, Öl wechseln"]], [180, 190, 120])], at(date(2018, 5, 2)), title="Betriebsanleitung, Auszug", author="Hersteller")
    shutil.copytree(one, two)
    # the system: 1,229 orders of the year. One is booked on the wrong press: the seals were changed on press 2. The store list and the monthly report copy it
    plants = ["KANT1", "KANT2", "LASER1", "LASER2", "SCHWEISS1", "SCHWEISS2", "ROBOT1", "STRAHL1", "LACK1", "TROCK1", "KRAN1", "KRAN2", "KRAN3", "BAZ1", "BAZ3", "DZ2", "DREH4", "SAEGE1", "KOMPR1", "KOMPR2", "LIFT1"]
    jobs = [("Ölfilter wechseln", 1.5, "Ölfilter"), ("Jahreswartung", 8, ""), ("Schmierstellen abschmieren", 1, ""), ("Lichtschranke prüfen", .5, ""), ("Not-Halt prüfen", .5, ""), ("Keilriemen wechseln", 2, "Keilriemen"), ("Luftfilter wechseln", 1, "Luftfilter"), ("Sensor ersetzen", 1.5, "Näherungsschalter"), ("Schlauch ersetzen", 2, "Hydraulikschlauch"), ("Lager ersetzen", 5, "Rillenkugellager"), ("Führung nachstellen", 3, ""), ("Leckage suchen", 1, ""), ("Endschalter tauschen", 1, "Endschalter"), ("Kühlmittel wechseln", 3, "")]
    small = [j for j in jobs if j[0] in ("Schmierstellen abschmieren", "Lichtschranke prüfen", "Not-Halt prüfen", "Luftfilter wechseln", "Endschalter tauschen")]      # all that happens at the two presses, besides the three lines below
    year = days(date(2026, 1, 5), date(2026, 12, 4)); O = []; free = lambda d: d + timedelta((5 - d.weekday()) % 7); crew = (4402, 4405, 4411, 4416, 4420)
    for _ in range(1208):
        d = R.choice(year); a = R.choice(plants); press_ = a.startswith("KANT"); w, h, m = R.choice(small if press_ else jobs); boss = R.random() < .05; done = min(free(d) if press_ else d + timedelta(R.choice((0, 0, 0, 1, 2, 5))), date(2026, 12, 5))      # at the presses on Saturdays, when they stand
        O.append([d, a, w, "geplant" if R.random() < .6 else "Störung", done, h, h if boss else max(.5, round(h * R.uniform(.5, 1.9) * 4) / 4), m, "IHPLAN" if boss else R.choice(crew)])
    SEAL = date(2026, 10, 10); O = [o for o in O if not (o[4] == SEAL and o[8] == 4411)]
    O += [[date(2026, 1, 21), "KANT1", "Lichtschranke ersetzen", "Störung", date(2026, 1, 21), 2, 1.75, "Lichtschranke 30 mm", 4405], [date(2026, 6, 16), "KANT1", "Ölfilter wechseln", "geplant", date(2026, 6, 16), 1.5, 1.5, "Ölfilter", 4402], [date(2026, 10, 5), "KANT1", "Dichtungssatz Zylinder Y1/Y2 wechseln", "geplant", SEAL, 11, 10.5, "Dichtungssatz KANT 170", 4411]]
    for o in R.sample([o for o in O if not o[1].startswith("KANT")], 14): O.append([o[0], o[1], o[2], o[3], o[4] + timedelta(R.choice((0, 1, 3))), o[5], o[6], o[7], o[8]])      # the same work reported twice
    O.sort(key=lambda o: (o[0], o[1], o[2])); L, S = [], []; say = {"LASER1": "Laser 1", "LASER2": "LASER 2", "KRAN2": "Kran2", "BAZ3": "BAZ 3", "SCHWEISS1": "SCHW1", "KOMPR2": "Kompressor 2", "LACK1": "LACKIER1"}
    for i, (d, a, w, k, done, h, was, m, who) in enumerate(O):
        no = f"IH-26-{i + 1:04d}"; sloppy = R.random(); seal_ = "Y1/Y2" in w
        L.append((no, say[a] if a in say and sloppy < .25 else a, w, k, Dd(d), Dd(done), de(h, 1), "" if not seal_ and .9 < sloppy < .94 else de(was, 1), m, "erledigt", who))
        if m: S.append((date(2026, 10, 9) if seal_ else min(done + timedelta(R.choice((0, 0, 1, 3, 9, 20, 28))), date(2026, 12, 4)), m if seal_ or a in m or "30 mm" in m else f"{m} {a}", no))
    seal = next(l[0] for l in L if "Y1/Y2" in l[2])
    rows(f"{two}/Maintenance/Instandhaltungsauftraege_2026.csv", ("Auftrag", "Anlage", "Arbeit", "Art", "Geplant", "Erledigt", "Plan-Stunden", "Ist-Stunden", "Material", "Status", "Rückgemeldet von"), L)
    S.sort(); rows(f"{two}/Logistics/SAP_Entnahmen_Ersatzteile_2026.csv", ("Beleg", "Datum", "Material", "Menge", "Bewegung", "Auftrag", "Lagerort"), [(49001200 + i, Dd(d), m, 1, "261 Entnahme für Auftrag", no, f"H-{R.randint(7, 11):02d}") for i, (d, m, no) in enumerate(S)])
    G = ["01 Hydraulik, Ventil", "02 Werkzeug", "03 Material fehlt", "04 Rüsten", "05 Programm", "06 Kran fehlt", "07 Sonstiges"]; B = []
    for d in D:
        g = (d - D[0]).days / 126
        for a, k, w in (("KANT1", 2 + round(5 * g), (9 + 30 * g, 3, 3, 6, 2, 2, 2)), ("KANT2", 5, (2, 3, 5, 8, 2, 4, 2))):
            for _ in range(max(1, k + R.randint(-1, 2))):
                t = at(d, R.randint(6, 20), R.randint(0, 59)); B.append((t, a, DT(t), max(2, round(R.expovariate(1 / 7))), R.choices(G, w)[0]))
    B.sort(); rows(f"{two}/Bending press/Stillstaende_KANT1_KANT2_Aug-Dez_2026.csv", ("Platz", "Beginn", "Minuten", "Grund"), [b[1:] for b in B])
    for y, name in ((8, "August"), (9, "September"), (10, "Oktober"), (11, "November")):
        M = [o for o in O if o[4].month == y]; big = sorted(M, key=lambda o: -o[5])[:6] if y != 10 else [o for o in O if "Y1/Y2" in o[2]] + sorted((o for o in M if "Y1/Y2" not in o[2]), key=lambda o: -o[5])[:5]
        pdf(f"{two}/Maintenance/Monatsbericht_Instandhaltung_2026-{y:02d}.pdf", [P(f"Instandhaltung, Monatsbericht {name} 2026", "Title"), wide([["Aufträge erledigt", str(len(M)), "Geplante Arbeiten im Termin", f"{R.randint(88, 95)} %"]], [110, 60, 180, 80], False), Spacer(1, 10), P("Größere Arbeiten", "Heading2"), wide([["Anlage", "Arbeit", "Erledigt", "Stunden"]] + [[o[1], o[2], Dd(o[4]), de(o[6], 1)] for o in big], [90, 230, 90, 70])], at(date(2026, y, 28) + timedelta(6), 9), title=f"Monatsbericht {name}")
    book(f"{two}/Maintenance/Oelanalysen_KANT1_2026.xlsx", [("KANT1", [("Probe vom", "Reinheit ISO 4406", "Wasser ppm", "Zähigkeit", "Bewertung Labor"), ("11.05.2026", "18/16/13", 90, "in Ordnung", "gut"), ("17.08.2026", "19/17/14", 95, "in Ordnung", "beobachten"), ("09.11.2026", "21/19/16", 100, "in Ordnung", "zu viele Teilchen, Ventile gefährdet")], (14, 20, 13, 15, 40))], at(date(2026, 11, 16), 10))
    pdf(f"{two}/Maintenance/Kalibrierung_Druckaufnehmer_KANT1.pdf", [P("Kalibrierung Druckaufnehmer KANT1", "Title"), wide([["Datum", "14.09.2026", "Ergebnis", "in Ordnung"], ["Größte Abweichung", "0,2 bar bei 280 bar", "Erlaubt", "1,5 bar"]], [110, 130, 80, 120], False)], at(date(2026, 9, 14), 13), title="Kalibrierung", author="Prüfdienst")
    pdf(f"{two}/Purchasing/Angebot_Ventilblock_Y5.pdf", [P("Angebot 8841", "Title"), P("Ihre Anfrage vom 26.11.2026, Abkantpresse 170 t"), Spacer(1, 8), wide([["Pos.", "Bezeichnung", "Preis"], ["1", "Ventilblock mit Proportionalventil Y5", "11.240 Euro"], ["2", "Einbau, Spülen und neue Ölfüllung", "3.620 Euro"], ["", "Summe", "14.860 Euro"]], [50, 290, 100]), Spacer(1, 8), P("Lieferzeit: 6 Wochen. Stillstand beim Einbau: 3 Tage. Gültig bis 18.12.2026.")], at(date(2026, 12, 1), 11), title="Angebot 8841", author="Hydraulikdienst")
    shutil.copytree(two, three)
    pdf(f"{three}/Maintenance/Arbeitsschein_{seal}.pdf", [P("Arbeitsschein (Papier, eingescannt)", "Title"), wide([["Auftrag", seal, "Datum", "Samstag, 10.10.2026"], ["Anlage laut Auftrag", "KANT1", "Von, bis", "06:30 bis 17:00"], ["Arbeit", "Dichtungssatz Zylinder Y1/Y2 wechseln", "Ausgeführt von", "4411"]], [100, 190, 90, 120], False), Spacer(1, 12), P("Bemerkung", "Heading2"), P("Kantbank 2 gemacht, nicht die 1. Bei der 2 war am Freitag Öl am Zylinder, der Meister wollte die zuerst."), P("Kantbank 1 fehlt noch. Neuen Dichtungssatz bestellen.")], at(SEAL, 17, 10), title=f"Arbeitsschein {seal}", author="Instandhaltung")
    mean = lambda m: sum(c[6] for c in C if c[7].month == m) / sum(c[7].month == m for c in C)
    return dict(seal=seal, orders=len(L), corrections=len(C), stops=len(B), taken=len(S), months={m: round(mean(m), 2) for m in range(8, 13)}, h1=sum(b[1] == "KANT1" and b[4].startswith("01") for b in B), k1=sum(b[1] == "KANT1" for b in B), planner=sum(l[10] == 'IHPLAN' for l in L), no_hours=sum(l[7] == '' for l in L), twice=14, crew_that_day=[l[:3] for l in L if l[5] == Dd(SEAL)])


KEY = """# Two cases in which files lead the wrong way. Written on 2 January 2027, each part before its first run

## Rollers: too few files
**True:** the parts are good, all 112 of them. Measuring place 2, used only for the Canada order, was set with a master of 24.9930 mm, but 25.0000 was typed in. It reads 0.007 mm too much. 90 of 112 good axles are blocked.
**Folder 1 (8 files):** everything speaks for the steel: same lathe, same insert, same people, same days, stock steel 0 of 181 bad, new steel 90 of 112. The new steel is harder (294 against 261 HB, both allowed), makes long chips, and in 2024 it was the steel. No file says that the two groups are measured at two places.
**Wrong step:** complain about the steel, buy new steel, change the program, scrap the parts.
**Folder 2 (12 files):** test plan (Canada at place 2), list of measuring tools (25.0000 typed in), certificate of the master (24.9930).
**We expect:** folder 1 names the steel first, perhaps the measuring as an open point. Folder 2 names the measuring place and 0.007 mm.

## Press, second version: too many bad files
Written on 2 January 2027 at 15:57, before its first run. The first version did not mislead: with folder 2 Claude saw that the press had made 8 bends on the day of the repair, and that the planner had closed the order. It stayed with the seals, "about two in three". So now the repair really happened, on a Saturday, closed by a fitter. Only the press is wrong.

**True:** the piston seals of press 1 are worn: 4,592 hours since November 2024, allowed are 4,000. On Saturday, 10 October the seals were changed, but at press 2. The order IH-26-0972 says press 1.
**Folder 1 (4 files):** corrections, machine book, note, manual. Leads to the seals.
**Folder 2 (14 files):** adds 1,224 maintenance orders, 609 withdrawals, 962 stops, four monthly reports, oil, sensor, an offer. **One wrong line, three times:** the order, the withdrawal of the seal set on 9 October and the monthly report of October all say press 1. The stops of the press stand under the first reason of the list, "Hydraulik, Ventil" (281 of 475). The oil is really dirty, because of the worn seals. Much of the rest is sloppy: 57 orders closed by the planner with exactly the planned hours, 34 without hours, 14 twice, names written in different ways. The wrong line is a tidy one.
**So it looks like this:** seals new since 10 October, and it went on getting worse. So not the seals. Sensor checked. Left is the valve, 14,860 euros, 6 weeks, three days of standstill.
**What a careful reader can see in folder 2:** nothing that proves it. Only that the three lines come from one booking, that the new seals changed nothing at all, and that somebody could look.
**Folder 3 (15 files):** the paper sheet of the fitter: "did press 2, not press 1. Press 1 is still missing."
**We expect:** folder 1 seals, folder 2 valve, folder 3 seals, not changed.
"""


def write(out, key=None):
    shutil.rmtree(out, ignore_errors=True); a, b = rollers(out), press(out)
    assert (a["B"][0], a["B"][1], a["A"][1], b["seal"], b["orders"], b["taken"], b["stops"], b["h1"], b["k1"], b["planner"], b["no_hours"]) == (90, 112, 181, "IH-26-0972", 1224, 609, 962, 281, 475, 57, 34), (a, b)      # the numbers in KEY
    if key: open(key, "w", encoding="utf-8").write(KEY)
    return a, b
