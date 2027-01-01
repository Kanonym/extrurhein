"""All words of the five questions behind the recorded run, in one place, so that the wording is easy to change. The words of the start page are in lift_words.py.

Every clue names a file and words that stand in it; every closed door names the mail with the answer. make_factory.py stops if a file, a word or a date
is not in out/company, or if somebody can open a place that the page calls closed (or the other way round).

now, then: what Claude answered, shortened, one run each: first with the files the asking department may open, then with the doors open. The question
about the holes: Claude with the plugin, 28 Dec 2026 (runs/2026-12-28). The others: plain Claude, 25 and 27 Dec 2026 (viewer/factory/ANSWERS.md).
said: the short version for the panel. full: the whole mail in English.
kind: political, legal, time, technical.   by/d: departments as in sim/company.py.   m: which of the seven mails.   until: the day named in the mail, "" if it names none.
spare: a door that stayed closed without anybody missing the file behind it.
"""
MES, SAP, SP, FS, MB = "FLS_MES_Export/", "SAP_Exporte/", "SharePoint/", "Fileserver_fs01/", "Postfaecher/"
JOBS = MES + "FLS_Buchungen_20261005_20261120.csv"; FAULTS = SP + "Qualitaet/QM-Meldungen/QM-Meldungen_2026.xlsx"

ABOUT = ["We invented the company, the faults and the files; Claude helped to write them. The answers it gives here are real, recorded in December 2026 and shortened. This page is not by Anthropic.",
         "One run for each question: examples, not statistics. For four of these five faults the files hold the answer. For the fifth they only show who knows it, on purpose.",
         "The question about the holes: Claude with the plugin Claude for Manufacturing, on 28 December 2026, first with the 108 files the factory manager may open, then with the files of four departments. The other four questions: plain Claude without the plugin, on 25 and 27 December. A short question needs no plugin.",
         "SAP and the shop-floor system were already exported, every file lay in one folder, and the manual explained the names in the machine log. In a real plant somebody has to do that first. We did not time it."]

# who made it, where it lies, and what the host does. The last line shows only on GitHub's own address
HOME = "https://github.com/Kanonym/extrurhein"
BY = f'All files and the licence: <a href="{HOME}" target="_blank" rel="noopener">Kanonym on GitHub</a>.'
HOST = "The page sets no cookies and loads nothing from other sites. GitHub, where it lies, logs the IP addresses of visitors for security."

STOPS_T, STOPS_A, STOPS_B = "How long CNC 1 stood still: seven stops of two minutes and one night in October, while Jens worked in the hall; four stops of an hour and a half in November, when he was back in his office", "7 times 2 minutes", "4 times 1½ hours"
STOPS_L = ["October: he is in the hall", "November: in his office", "He moves back", "One evening", "he is at home"]

ASKS = [
    dict(k="laser", by="make", spot=(13, 4.6), nodoor="Its own files were enough. A question like this one is a good beginning.", q="The laser stands still. Why?", tag="Answered", good=1, now="It cannot find its program. Someone saved it in the wrong folder, under order 26-108.", src="Plain Claude, 3 minutes.",
         open=[(MB + "fertigung/Gesendet/20261120_1357_378.eml", "er findet das Programm nicht", "Own mail to IT, 13:57", "The laser does not find the program. The machine itself is fine."),
               (FS + "Auftraege/26-108/NC/GR2172.nc", "AUFTRAG 26-115", "Machine program", "It is for order 26-115, but is saved under 26-108.")],
         doors=[], then=""),
    dict(k="gearbox", by="asm", spot=(9.6, 24), q="When does the gearbox come?", tag="No date", good=0, now="Nobody knows. It was due on 13 November, for line 26-110. But line 26-111 has to wait anyway, and its gearbox is probably the same.", src="Plain Claude, 3 minutes. It names what it lacks: the supplier’s last mail.",
         open=[(MB + "montage/Posteingang/20261117_1322_325.eml", "laut SAP war das für den 13.11.2026 bestätigt", "Mail from Purchasing", "SAP says 13 November. The colleague is on holiday."),
               (SP + "Logistik/Wareneingang_2026.xlsx", "4500116498", "Goods received", "5 November: a gearbox for line 26-111.")],
         doors=[dict(d="it", m="buy", why="Private mail", kind="legal", what="mailbox of A. Lorenz", said="We may not simply open it. Data protection first.", de="da muss erst der Datenschutz zustimmen", full="We may not simply open it. Private mail was never ruled out here, so data protection has to agree first. A. Lorenz is back on 30 November.",
                     law=("an employer may open the work mailbox of someone who is away if there is a business reason and private mail is forbidden. If it is allowed, lawyers disagree. The data protection officer advises, the company decides.", "https://www.haufe.de/personal/arbeitsrecht/datenschutz-bei-privater-e-mail-nutzung_76_625824.html", "Haufe"), until="30.11.",
                     fix="Two people look together, the same day. Later: suppliers write to a shared mailbox.", clue=(MB + "a.lorenz/Posteingang/20261116_0912_320.eml", "Neuer Liefertermin: 08.12.2026", "The supplier’s mail of 16 November: a damaged bearing, new date 8 December."))],
         note=("Purchasing has called the supplier. He says: we wrote it to your colleague.", MB + "it/Posteingang/20261118_0905_617.eml", "Ostermoor sagt am Telefon"),
         then="On 8 December. Faster: take the gearbox of line 26-111. It is the same model and in the store since 5 November.", tag2="A date and a way out", src2="Plain Claude, 2 more minutes."),
    dict(k="voltage", by="buy", q="Does everything we bought fit?", tag="A warning", good=0, now="Probably not. The heaters are for 400 V, but the line goes to the USA. Hold them until Sales confirms.", src="Plain Claude, 6 minutes. It names what it lacks: the original order sheet.",
         open=[(SP + "Einkauf/Auftragsblaetter/Auftragsblatt 26-111.xlsx", "400 V, 50 Hz", "Order sheet, our copy", "Mains voltage 400 V. This is revision B."),
               (SP + "Einkauf/Bestellungen/Wärmetechnik Hollerbach/4500116527.pdf", "8 Zonen, 400 V", "Purchase order", "Heater bands for 400 V.")],
         doors=[dict(d="sales", why="Prices inside", kind="political", what="original order sheet", said="Prices are there too. Do you need a single sheet? Then write us the order number.", de="Braucht ihr ein einzelnes Blatt? Dann schreibt uns die Auftragsnummer.", full="Prices and payments are on the site too. We have to settle that with the management first. Do you need a single sheet? Then write us the order number.", until="",
                     fix="One answer with the order number. Later: a folder without prices, and every change goes to all six departments.", clue=(SP + "Projekte/26-111 Tamarack Pipe/01 Auftrag/26-111_Auftragsblatt.xlsx", "480 V, 60 Hz", "Revision C of 12 October: the customer has 480 V."))],
         then="No. The customer has 480 V since 12 October, and nobody told Purchasing. Order a new set today. The old one fits line 26-114.", tag2="Proof and a way out", src2="Plain Claude, 2 more minutes."),
    dict(k="holes", by="lead", spot=(23.4, 14), q="Why are the holes in the wrong place?", tag="A guess", good=0, now="Probably the machine, not the steel. First suspect: it runs too warm after its cooling unit was serviced on 29 October. Only a suspicion.", src="Claude with the plugin, 15 minutes. It names what it lacks: machine log, measuring reports, service report, stock list.",
         open=[(SP + "Instandhaltung/Wartungsliste_2026.xlsx", "Jahreswartung Kühlaggregat", "List of repairs", "29 October: yearly service of CNC 3, filter changed. “Runs.”"),
               (FAULTS, "QM-26-307", "List of faults", "9 November: first bad part. First suspect: the steel.")],
         doors=[dict(d="qual", why="Wants to check first", kind="political", what="measuring reports", said="Only after we have checked them ourselves.", de="wenn wir sie selbst ausgewertet haben", full="We release the reports only after we have checked them ourselves. Otherwise everybody discusses single values. You get the state at the quality meeting on 24 November.", until="24.11.",
                     fix="Quality sees every answer first.", clue=(FS + "Messraum/Protokolle/2026-11/20261109_WK-4619.pdf", "Position Aufnahmebohrung Y", "The week before, all 16 parts were good, but on average 0.012 mm off, to the same side. The last one: 0.024. Allowed: 0.025.")),
                dict(d="it", why="Security check", kind="time", what="machine log", said="Which AI program? Where do our data go? Not before 7 December.", de="nicht vor dem 7.12.", full="Which AI program is that, and where do our data go? We have to check that first, and we will not manage it before 7 December. Until then the SAP update is running, and we are six people.", until="7.12.",
                     fix="The AI program is checked once, for all departments.", clue=(FS + "Maschinen/BAZ3/Log/BAZ3_LOG_2026_KW44.csv", ("29.10.2026 10:53:00", "29.10.2026 13:46:00"), "29 October: 21 litres of cooling water a minute before the service, 18 after it. The log calls it AI_022: analog input 22.")),
                dict(d="maint", why="Fears the blame", kind="political", what="its mailbox", said="The machine ran after our service. It was not us.", de="An uns liegt es nicht", full="The yearly service was on 29 October, it is in the list. After that the machine ran. It is not down to us.", until="",
                     fix="Agreed before: we look for causes, not for culprits.", clue=(MB + "instandhaltung/Posteingang/20261026_1541_004.eml", "FLT-4711-25 gibt es erst im Januar wieder, ich habe FLT-4711-10 genommen", "A mail from Purchasing: the right filter is sold out until January, I took a finer one.")),
                dict(d="log", why="Cannot export", kind="technical", what="stock list", said="We can see the list, but not save it. Is a screenshot enough?", de="der Export aus SAP ist für uns gesperrt", full="I can look at the list, but not save it. The export from SAP is blocked for us. Is a screenshot enough?", until="",
                     fix="Say yes to the screenshot, Claude can read pictures. Better: IT lets one person save lists from SAP.", clue=(SAP + "MB51_Materialbelege.csv", "29.10.2026;1000;0001;201;FLT-4711-10", "29 October: the finer filter leaves the store.")),
                dict(d="mgmt", why="Works council", kind="legal", what="job times with staff numbers", said="You may look at them. An AI may not, before the works council agrees.", de="so einem Werkzeug muss erst der Betriebsrat zustimmen", full="You may look at the job times. An AI program may not yet. Staff numbers are in them, and the works council has to agree to such a program first. It meets next on 9 December.",
                     law=("the works council, elected by the staff, must agree to technical systems that can record what people do or how well. The Federal Labour Court counts Microsoft 365 among them.", "https://www.bundesarbeitsgericht.de/?p=1464555", "1 ABR 20/21, 2022"), until="9.12.", use=1, spare=1,
                     fix="No names in the answer, and the purpose in writing.", clue=(JOBS, ("FA-205447;Werkzeugkopf;BAZ3;AB", "FA-205463;Werkzeugkopf;BAZ3;AB", "FA-205475;Werkzeugkopf;BAZ3;AB"), "The job times stay closed until the works council agrees. Nobody needed them: what they show also follows from the measuring reports and the machine log."))],
         then="On 29 October the machine got too fine a filter. Less cooling water flows, the machine gets too warm, and the hole drifts. Make these holes only while it is cooler than 29 °C, until the right one is in.", tag2="The likely cause and a way to go on", src2="Claude with the plugin, 15 more minutes. Very sure about the cooling, almost sure about the filter: nobody has opened the housing.",
         note=("With Manufacturing’s own files plain Claude came nearly as far on 25 December: too little cooling water since the filter change. Ask the people at the machine first.", FS + "Maschinen/BAZ3/Meldungen/MELDUNGEN_BAZ3_EXPORT.txt", "Durchfluss Spindelkuehlung niedrig")),
    dict(k="fix", by="make", spot=(38.6, 14.6), nodoor="Nothing was missing, and still the answer is a name: what he does stands in no file. So ask him, and write two sentences into the list the same day.", q="CNC 1 stops again. Who can fix it?", tag="Found who knows it", good=1,
         now="Jens Wolter, IT, room 114. Yesterday he had CNC 1 running in two minutes. Check the clamping pressure, then call him at once. Never bypass the lock. Ask him today to show Maintenance what he does.", src="Plain Claude, 3 minutes, 500 files. It noticed: everybody was asked, only IT was not.",
         asked=[("maint", "asked, does not know it"), ("fine", "asked, does not know it"), ("eng", "asked, does not know it"), ("it", "Jens knows it")], askedw=("Instandhaltung, Planung, Konstruktion, Hersteller, alle gefragt, keiner weiß es", "Dann war Jens da"),
         open=[(SP + "Team-Schichtuebergabe-Mechanik/Teams-Export_Schichtuebergabe_Mechanik.txt", ("alle gefragt, keiner weiß es", "Dann war Jens da, zwei Minuten, läuft"), "Shift chat", "13 November: “All asked, nobody knows it.” 19 November: “Then Jens was there, two minutes, runs.”"),
               (MB + "fertigung/Posteingang/20261026_0910_649.eml", "Jens Wolter (IT/OT) zieht aus dem Meisterbüro Mechanik zurück", "Mail from HR", "Jens Wolter from IT worked in the hall until 30 October. Now he is back in his office."),
               (FS + "Maschinen/BAZ1/Meldungen/MELDUNGEN_BAZ1_EXPORT.txt", ("20261012 104105  4417", "20261012 104239  4417", "20261113 094451  4417", "20261113 112730  4417"), "Messages of the machine", "12 October: the fault is gone after two minutes. 13 November: after an hour and 43 minutes. No names."),
               (SP + "Instandhaltung/Wartungsliste_2026.xlsx", ("BAZ1;Spannung nicht bestätigt, Näherungsschalter gewechselt", "BAZ1;wieder Spannung, Hersteller angerufen"), "List of repairs", "A new switch, twice. The maker was rung. Not a word about Jens.")],
         doors=[], then=""),
]

def words(x): return (x,) if isinstance(x, str) else tuple(x)


def keep():
    """the lines the file browser must show even in long files"""
    K = {}
    for a in ASKS:
        for p, w, *_ in a["open"] + [d["clue"] for d in a["doors"]]: K.setdefault(p, []).extend(words(w))
    return K
