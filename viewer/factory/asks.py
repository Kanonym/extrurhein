"""All words of the guided start and of the view "Who must say yes", in one place, so that the wording is easy to change.

Every clue names a file and words that stand in it; every closed door names the mail with the answer. make_factory.py stops if a file, a word or a date
is not in out/company, or if somebody can open a place that the page calls closed (or the other way round).

now, then: what Claude answered, shortened. Asked on 25 Dec 2026, one run each: first with the files the asking department may open, then with the doors open.
The full answers are in viewer/factory/ANSWERS.md.
said: the short version for the panel. full: the whole mail in English.
kind: political, legal, time, technical.   by/d: departments as in sim/company.py.   m: which of the seven mails.   until: the day named in the mail, "" if it names none.
"""
MES, SAP, SP, FS, MB = "FLS_MES_Export/", "SAP_Exporte/", "SharePoint/", "Fileserver_fs01/", "Postfaecher/"
JOBS = MES + "FLS_Buchungen_20261005_20261120.csv"; FAULTS = SP + "Qualitaet/QM-Meldungen/QM-Meldungen_2026.xlsx"

ABOUT = ["We invented the company, the files, the fault and what the departments say. The AI’s answers are real: Claude, one try per question, shortened.",
         "A program wrote the files, with five faults in them. For four the files hold the answer. For the fifth they only show who knows it, on purpose.",
         "The AI got each question with the files one department may open, then again with the closed ones added. The holes were also asked with Manufacturing’s files. All on 25 December 2026, the question about CNC 1 on the 27th.",
         "SAP and the shop-floor system were already exported for it. In a real plant somebody has to do that first."]

# who made it, where it lies, and what the host does. The last line shows only on GitHub's own address
HOME = "https://github.com/Kanonym/extrurhein"
BY = f'All files and the licence: <a href="{HOME}" target="_blank" rel="noopener">Kanonym on GitHub</a>.'
HOST = "The page sets no cookies and loads nothing from other sites. GitHub, where it lies, logs the IP addresses of visitors for security."

# ---- the guided start: headline and text of every screen. What the picture shows is fixed in template.html
TALE = [dict(h="13 parts are wrong. Nobody has found out why.", t=["Five departments each have a piece of the answer. An AI can put the pieces together, if it may read them."]),
        dict(h="On 9 November a hole is in the wrong place", t=["By less than the width of a hair. By 20 November 13 of 22 parts are bad, and a customer’s machine cannot be built. It is promised for 10 December."], v=[.030, .045, .025, "0.030 mm off", "allowed: 0.025"]),
        dict(h="Five departments have a piece of the answer", t=["15 departments keep their own files and pass them on by e-mail or by hand. Nobody has put these pieces together:"]),
        dict(h="The factory manager asks for the files", t=["On 18 November he writes to all five. Two days later none has come."]),
        dict(h="So his AI has to guess", t=[]),
        dict(h="With all files it names the cause", t=["This is our test. In the company the files are still closed, until 9 December at least."]),
        dict(h="The people at the machine could have seen it", t=["From 2 November the machine warned: too little cooling water, 30 times in one week. The shift noted it in its chat. Nobody asked them."]),
        dict(h="And sometimes one man in IT knows it", t=["CNC 1 stops. They ask Maintenance, Planning, R&D and the maker. Nobody knows what to do. After an hour and a half Jens from IT comes by. He needs two minutes."]),
        dict(h="What you can do on Monday", t=[])]
STOPS_T, STOPS_A, STOPS_B = "How long CNC 1 stood still: seven stops of two minutes and one night in October, while Jens worked in the hall; four stops of an hour and a half in November, when he was back in his office", "7 times 2 minutes", "4 times 1½ hours"
STOPS_L = ["October: he is in the hall", "November: in his office", "He moves back", "One evening", "he is at home"]
LACKS = ["it", "qual", "log"]                                        # the three files Claude asked for
CHAIN = [("The wrong filter", ["maint", "log"]), ("Less cooling water", ["it"]), ("The machine gets warm", ["x", "mgmt"]), ("The hole moves", ["qual"])]
# the same clues in few words, for the chain
SHORT = dict(maint="Purchasing: the right one is sold out, I took a finer one.", log="Stock list, 29 October: the finer filter goes out.", it="29 October: 20.7 litres a minute before the service, 18.8 after it.",
             x="12 November: from 21 to 31 °C in five hours. Cooling water 11.8, normal 20 to 24.", mgmt="Late shift: 11 of 14 parts bad. Early shift: 2 of 8.", qual="The week before, 16 good parts, but already 0.012 mm off on average.")
WARM = (FS + "Maschinen/BAZ3/Log/BAZ3_LOG_2026_KW46.csv", ("12.11.2026 07:07:00", "12.11.2026 11:42:00"), "12 November: the head warms from 21 to 31 °C in five hours. Cooling water is down to 11.8 litres, normal is 20 to 24.")
WHO_ASKS = [("Factory manager’s files", "4 minutes", "A guess: heat", 0), ("Manufacturing’s files", "5 minutes", "Too little cooling water since the filter change", 1), ("All files", "9 minutes", "The wrong filter, and a way to go on", 0)]
FOUND = "A wrong filter. Less cooling water flows, the machine gets warm, and the hole moves. Fit the right one. Until then finish these holes before 10:30, while the machine is cool."
PROVEN = "All 17 holes finished that early since the service were good. The last proof is still missing: the right filter in, and the holes good again."        # counted by Claude, checked against the data

ASKS = [
    dict(k="laser", by="make", spot=(13, 4.6), nodoor="No closed door. Once the AI program is allowed, begin with a question like this one.", q="The laser stands still. Why?", tag="Answered", good=1, now="It cannot find its program. Someone saved it in the wrong folder, under order 26-108.", src="The AI (Claude), 3 minutes.",
         open=[(MB + "fertigung/Gesendet/20261120_1357_378.eml", "er findet das Programm nicht", "Own mail to IT, 13:57", "The laser does not find the program. The machine itself is fine."),
               (FS + "Auftraege/26-108/NC/GR2172.nc", "AUFTRAG 26-115", "Machine program", "It is for order 26-115, but is saved under 26-108.")],
         doors=[], then=""),
    dict(k="gearbox", by="asm", spot=(9.6, 24), q="When does the gearbox come?", tag="No date", good=0, now="Nobody knows. It was due on 13 November. But line 26-111 has to wait anyway, and its gearbox is probably the same.", src="The AI (Claude), 3 minutes. It names what it lacks: the supplier’s last mail.",
         open=[(MB + "montage/Posteingang/20261117_1322_325.eml", "laut SAP war das für den 13.11.2026 bestätigt", "Mail from Purchasing", "SAP says 13 November. The colleague is on holiday."),
               (SP + "Logistik/Wareneingang_2026.xlsx", "4500116498", "Goods received", "5 November: a gearbox for line 26-111.")],
         doors=[dict(d="it", m="buy", why="Private mail", kind="legal", what="mailbox of A. Lorenz", said="We may not simply open it. Data protection first.", de="da muss erst der Datenschutz zustimmen", full="We may not simply open it. Private mail was never ruled out here, so data protection has to agree first. A. Lorenz is back on 30 November.",
                     law=("an employer may open the work mailbox of someone who is away if there is a business reason and private mail is forbidden. If it is allowed, lawyers disagree. The data protection officer advises, the company decides.", "https://www.haufe.de/personal/arbeitsrecht/datenschutz-bei-privater-e-mail-nutzung_76_625824.html", "Haufe"), until="30.11.",
                     fix="Two people look together, the same day. Later: suppliers write to a shared mailbox.", clue=(MB + "a.lorenz/Posteingang/20261116_0912_320.eml", "Neuer Liefertermin: 08.12.2026", "The supplier’s mail of 16 November: a damaged bearing, new date 8 December."))],
         note=("Purchasing has called the supplier. He says: we wrote it to your colleague.", MB + "it/Posteingang/20261118_0905_617.eml", "Ostermoor sagt am Telefon"),
         then="On 8 December. Faster: take the gearbox of line 26-111. It is the same model and in the store since 5 November.", tag2="A date and a way out", src2="The AI (Claude), 2 more minutes."),
    dict(k="voltage", by="buy", q="Does everything we bought fit?", tag="A warning", good=0, now="Probably not. The heaters are for 400 V, but the line goes to the USA. Hold them until Sales confirms.", src="The AI (Claude), 6 minutes. It names what it lacks: the original order sheet.",
         open=[(SP + "Einkauf/Auftragsblaetter/Auftragsblatt 26-111.xlsx", "400 V, 50 Hz", "Order sheet, our copy", "Mains voltage 400 V. This is revision B."),
               (SP + "Einkauf/Bestellungen/Wärmetechnik Hollerbach/4500116527.pdf", "8 Zonen, 400 V", "Purchase order", "Heater bands for 400 V.")],
         doors=[dict(d="sales", why="Prices inside", kind="political", what="original order sheet", said="Prices are there too. We must ask the management first.", de="das müssen wir erst mit der Geschäftsführung klären", full="Prices and payments are on the site too. We have to settle that with the management first. Do you need a single sheet? Then write us the order number.", until="",
                     fix="The sheet gets a folder without prices. Every change goes to all six departments.", clue=(SP + "Projekte/26-111 Tamarack Pipe/01 Auftrag/26-111_Auftragsblatt.xlsx", "480 V, 60 Hz", "Revision C of 12 October: the customer has 480 V."))],
         then="No. The customer has 480 V since 12 October, and nobody told Purchasing. Order a new set today. The old one fits line 26-114.", tag2="Proof and a way out", src2="The AI (Claude), 2 more minutes."),
    dict(k="holes", by="lead", spot=(23.4, 14), q="Why are the holes in the wrong place?", tag="A guess", good=0, now="Probably the machine, not the steel. My best guess is heat: the cooling unit was serviced on 29 October. Not proven.", src="The AI (Claude), 4 minutes. It names what it lacks: machine log, measuring reports, stock list.",
         open=[(SP + "Instandhaltung/Wartungsliste_2026.xlsx", "Jahreswartung Kühlaggregat", "List of repairs", "29 October: yearly service of CNC 3, filter changed. “Runs.”"),
               (FAULTS, "QM-26-307", "List of faults", "9 November: first bad part. First suspect: the steel.")],
         doors=[dict(d="qual", why="Wants to check first", kind="political", what="measuring reports", said="Only after we have checked them ourselves.", de="wenn wir sie selbst ausgewertet haben", full="We release the reports only after we have checked them ourselves. Otherwise everybody discusses single values. You get the state at the quality meeting on 24 November.", until="24.11.",
                     fix="Quality sees every answer first.", clue=(FS + "Messraum/Protokolle/2026-11/20261109_WK-4619.pdf", "Position Aufnahmebohrung Y", "The week before, all 16 parts were good, but on average 0.012 mm off, to the same side. The last one: 0.024. Allowed: 0.025.")),
                dict(d="it", why="Security check", kind="time", what="machine log", said="Which AI program? Where do our data go? Not before 7 December.", de="nicht vor dem 7.12.", full="Which AI program is that, and where do our data go? We have to check that first, and we will not manage it before 7 December. Until then the SAP update is running, and we are six people.", until="7.12.",
                     fix="The AI program is checked once, for all departments.", clue=(FS + "Maschinen/BAZ3/Log/BAZ3_LOG_2026_KW44.csv", ("29.10.2026 10:52:00", "29.10.2026 13:47:00"), "29 October: 20.7 litres of cooling water a minute before the service, 18.8 after it.")),
                dict(d="maint", why="Fears the blame", kind="political", what="a mail", said="The machine ran after our service. It was not us.", de="An uns liegt es nicht", full="The yearly service was on 29 October, it is in the list. After that the machine ran. It is not down to us.", until="",
                     fix="Agreed before: we look for causes, not for culprits.", clue=(MB + "instandhaltung/Posteingang/20261026_1541_004.eml", "FLT-4711-25 gibt es erst im Januar wieder, ich habe FLT-4711-10 genommen", "The right filter is sold out until January. Purchasing took a finer one.")),
                dict(d="log", why="Cannot export", kind="technical", what="stock list", said="We can see the list, but not save it. Is a screenshot enough?", de="der Export aus SAP ist für uns gesperrt", full="I can look at the list, but not save it. The export from SAP is blocked for us. Is a screenshot enough?", until="",
                     fix="IT allows one person to save lists from SAP.", clue=(SAP + "MB51_Materialbelege.csv", "29.10.2026;1000;0001;201;FLT-4711-10", "29 October: the finer filter leaves the store.")),
                dict(d="mgmt", why="Works council", kind="legal", what="job times with staff numbers", said="You may look at them. An AI may not, before the works council agrees.", de="so einem Werkzeug muss erst der Betriebsrat zustimmen", full="You may look at the job times. An AI program may not yet. Staff numbers are in them, and the works council has to agree to such a program first. It meets next on 9 December.",
                     law=("the works council, elected by the staff, must agree to technical systems that can record what people do or how well. The Federal Labour Court counts Microsoft 365 among them.", "https://www.bundesarbeitsgericht.de/?p=1464555", "1 ABR 20/21, 2022"), until="9.12.", use=1,
                     fix="No names in the answer, and the purpose in writing.", clue=(JOBS, ("FA-205447;Werkzeugkopf;BAZ3;AB", "FA-205463;Werkzeugkopf;BAZ3;AB", "FA-205475;Werkzeugkopf;BAZ3;AB"), "Late shift: 11 of 14 parts bad. Early shift: 2 of 8, both finished after 10:30."))],
         then="The wrong filter. Less cooling water flows, the machine gets warm, and the hole moves. Until the right one comes: finish these holes before 10:30.", tag2="The cause and a way out", src2="The AI (Claude), 5 more minutes. Since the service all 17 holes finished before 10:30 were good. Of the 40 later ones 19 were bad: 13 new parts and 6 repairs."),
    dict(k="fix", by="make", spot=(38.6, 14.6), nodoor="No closed door. What he does stands in no file, so ask him. Then two sentences and his name go into the list, the same day.", q="CNC 1 stops again. Who can fix it?", tag="Found who knows it", good=1,
         now="Jens Wolter, IT, room 114. Yesterday he had CNC 1 running in two minutes. Check the clamping pressure, then call him at once. Never bypass the lock. Ask him today to show Maintenance what he does.", src="The AI (Claude), 3 minutes, 500 files. It noticed: everybody was asked, only IT was not.",
         asked=[("maint", "asked, does not know it"), ("fine", "asked, does not know it"), ("eng", "asked, does not know it"), ("it", "Jens knows it")], askedw=("Instandhaltung, Planung, Konstruktion, Hersteller, alle gefragt, keiner weiß es", "Dann war Jens da"),
         open=[(SP + "Team-Schichtuebergabe-Mechanik/Teams-Export_Schichtuebergabe_Mechanik.txt", ("alle gefragt, keiner weiß es", "Dann war Jens da, zwei Minuten, läuft"), "Shift chat", "13 November: “All asked, nobody knows it.” 19 November: “Then Jens was there, two minutes, runs.”"),
               (MB + "fertigung/Posteingang/20261026_0910_649.eml", "Jens Wolter (IT/OT) zieht aus dem Meisterbüro Mechanik zurück", "Mail from HR", "Jens Wolter from IT worked in the hall until 30 October. Now he is back in his office."),
               (FS + "Maschinen/BAZ1/Meldungen/MELDUNGEN_BAZ1_EXPORT.txt", ("20261012 104105  4417", "20261012 104239  4417", "20261113 094451  4417", "20261113 112730  4417"), "Messages of the machine", "12 October: the fault is gone after two minutes. 13 November: after an hour and 43 minutes. No names."),
               (SP + "Instandhaltung/Wartungsliste_2026.xlsx", ("BAZ1;Spannung nicht bestätigt, Näherungsschalter gewechselt", "BAZ1;wieder Spannung, Hersteller angerufen"), "List of repairs", "A new switch, twice. The maker was rung. Not a word about Jens.")],
         doors=[], then=""),
]

# ---- what the waiting cost. (day, text, file, words in it, 1 = in orange); a line without a day is a heading
COST_H, COST_T = "Day by day", "The machine warned on 2 November. The factory manager asked on 18 November."
COST = [("", "Before anyone asked", "", "", 0),
        ("29 Oct", "Yearly service. A finer filter leaves the store", SAP + "MB51_Materialbelege.csv", "29.10.2026;1000;0001;201;FLT-4711-10", 0),
        ("2 Nov", "The machine warns: too little cooling water. 30 times in one week", FS + "Maschinen/BAZ3/Meldungen/MELDUNGEN_BAZ3_EXPORT.txt", "Durchfluss Spindelkuehlung niedrig", 1),
        ("9 Nov", "First bad part", FAULTS, "QM-26-307", 0),
        ("10 Nov", "Quality blocks a steel lot. Wrong track", MB + "qualitaet/Gesendet/20261110_0752_005.eml", "ich sperre die Charge", 0),
        ("", "After the factory manager asked", "", "", 0),
        ("18 Nov", "Five departments get his question", MB + "leitung/Gesendet/20261118_0750_620.eml", "KI-Werkzeug", 0),
        ("20 Nov", "13 bad parts. Nothing is open yet", FAULTS, "QM-26-322", 1),
        ("24 Nov", "Quality wants to answer", MB + "leitung/Posteingang/20261118_1035_623.eml", "24.11.", 0),
        ("7 Dec", "IT has time", MB + "leitung/Posteingang/20261118_1320_627.eml", "7.12.", 0),
        ("9 Dec", "The works council meets. Two departments gave no date", MB + "leitung/Posteingang/20261119_0925_639.eml", "9.12.", 1),
        ("10 Dec", "Promised day of shipping", SP + "Projekte/26-111 Tamarack Pipe/01 Auftrag/26-111_Auftragsblatt.xlsx", "10.12.2026", 0)]
FIRST = ["Take one type of fault, not everything. Ask the people at the machine first.", "Let the AI practise on an old case you have solved. Then let it say which files it is missing, and fetch only those.", "Decide who may see them. Name one person and a date.", "IT and the works council check the AI program once, for all departments. It gets copies, not originals.", "Whoever clears a stop leaves two sentences, spoken into a phone. With the name, so that others know whom to ask.", "Say before you start: we look for causes, not for culprits."]


def words(x): return (x,) if isinstance(x, str) else tuple(x)


def keep():
    """the lines the file browser must show even in long files"""
    K = {}
    for a in ASKS:
        for p, w, *_ in a["open"] + [d["clue"] for d in a["doors"]]: K.setdefault(p, []).extend(words(w))
    K.setdefault(WARM[0], []).extend(WARM[1])
    for _, _, p, w, _ in COST:
        if p: K.setdefault(p, []).append(w)
    return K
