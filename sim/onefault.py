"""One type of fault, one folder: the small way to begin.

Builds the folder ExtruRhein_one_fault: only what the plugin's skill for causes asks for, for one type of fault (a hole out of position on parts from CNC 3).
An old case from 2024 whose cause is known, the open case of November 2026, and the notes people make: six decisions and one question for IT, the fault, a log of every file,
four short talks. The old case is made here; the open one is copied from out/company. Nothing in the folder names a cause.

The answer to the old case is the report 8D-2024-017 in out/company/SharePoint/Qualitaet/8D: hard spots in one steel lot. It stays out of the folder on purpose.
"""
import csv, os, random, re, shutil, zipfile
from datetime import date, datetime, timedelta

LOTS = {"S-2291": (296, 309), "S-2307": (281, 352), "S-2312": (298, 311)}        # hardness of the three steel lots in HB; 280 to 325 is allowed
FREE = {date(2024, 5, 1), date(2024, 5, 9), date(2024, 5, 20), date(2024, 5, 30)}
C = lambda x, n: f"{x + 0:.{n}f}".replace(".", ",") if round(x, n) else f"{0:.{n}f}".replace(".", ",")


def sheet(path, head, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="cp1252", newline="") as f: w = csv.writer(f, delimiter=";", lineterminator="\r\n"); w.writerow(head); w.writerows(rows)


def pin(path, when):
    """a saved Excel file carries the time of saving; the same time in every build keeps the files identical"""
    z = zipfile.ZipFile(path); it = [(i.filename, z.read(i)) for i in z.infolist()]; z.close(); s = when.strftime("%Y-%m-%dT%H:%M:%SZ").encode()
    with zipfile.ZipFile(path, "w") as o:
        for n, b in it: o.writestr(zipfile.ZipInfo(n, when.timetuple()[:6]), re.sub(rb"(<dcterms:modified[^>]*>)[^<]*", rb"\g<1>" + s, b) if n.endswith("core.xml") else b, zipfile.ZIP_DEFLATED)


def old_case(out):
    """April and May 2024: 27 parts from three steel lots. Parts from S-2307 scatter in both directions, four of them too far"""
    r = random.Random(2024); days = [d for d in (date(2024, 4, 8) + timedelta(days=i) for i in range(54)) if d.weekday() < 5 and d not in FREE]
    lots = ["S-2291"] * 8 + ["S-2307"] * 10 + ["S-2312"] * 9; lots[6], lots[9] = lots[9], lots[6]; lots[17], lots[20] = lots[20], lots[17]          # around the change both lots lie on the shelf
    bad = {8: (-.031, .012), 11: (.041, -.009), 14: (.007, -.036), 15: (-.019, .029)}                                                     # part number in the row: deviation in X and Y, mm
    parts, log, spots, tools = [], [], [], []; life = 0
    for i, lot in enumerate(lots):
        d = days[int(i * (len(days) - 3) / len(lots))]; late = i % 2; die = i % 5 != 3; name = f"{'WK' if die else 'DH'}-{(4131 if die else 3127) + i}"; soft = lot == "S-2307"
        start = datetime(d.year, d.month, d.day, 14 if late else 6, r.randint(12, 55)); end = start + timedelta(minutes=r.randint(255, 290) if die else r.randint(170, 200)); meas = end + timedelta(minutes=r.randint(250, 330))
        if meas.hour >= 22 or meas.hour < 6: meas = datetime.combine(next(x for x in days + [date(2024, 6, 3)] if x > d), datetime.min.time()) + timedelta(hours=6, minutes=r.randint(20, 90))
        s = .0085 if soft else .0042; x, y = bad.get(i) or (max(-.022, min(.022, r.gauss(0, s))), max(-.022, min(.022, r.gauss(.001, s)))); ok = abs(x) <= .025 and abs(y) <= .025
        parts.append((i, name, "Werkzeugkopf" if die else "Dornhalter", f"FA-{181204 + i * 7}", lot, start, end, meas, x, y, ok))
        lo, hi = LOTS[lot]; life += 1; worn = life >= (5 if soft else 12)
        if worn: tools.append((end, "T14", life)); life = 0
        t = start
        while t < end: k = (t - start).total_seconds() / 60; load = 24 + 6 * (k % 47 < 30) + (r.choice([0, 0, 0, 9, 14]) if soft else 0) + r.gauss(0, 1.1); log.append((t, name.replace("-", "") + "_OP20", 2, r.randint(6780, 6830), load, 21 + min(3.2, k / 60) + r.gauss(0, .1), 20 + r.gauss(0, .06), 21.2 + r.gauss(0, .25))); t += timedelta(minutes=10)
    for lot, (lo, hi) in LOTS.items():
        n = 6 if lot == "S-2307" else 3
        for k in range(n): v = [r.randint(lo + 2, hi - 2) if lot != "S-2307" else r.choice([r.randint(283, 318), r.randint(283, 318), r.randint(328, 350)]) for _ in range(5)]; v = [lo, *v[1:4], hi] if k == n - 1 else v; spots.append((lot, k + 1, date(2024, 5, 28), v))
    D, T = (lambda d: d.strftime("%d.%m.%Y")), (lambda d: d.strftime("%d.%m.%Y %H:%M"))
    sheet(f"{out}/Messwerte_BAZ3_2024-04_05.csv", ["Teil", "Benennung", "FA-Nr.", "Gemessen", "Position X [mm]", "Position Y [mm]", "Toleranz [mm]", "Bewertung"], [(n, b, fa, T(m), C(x, 3), C(y, 3), "± 0,025", "i.O." if ok else "n.i.O.") for _, n, b, fa, _, _, _, m, x, y, ok in parts])
    sheet(f"{out}/Materialausgabe_2024-04_05.csv", ["Buchungsdatum", "BwA", "Material", "Charge", "Menge", "Auftrag"], [(D(s), "261", "SMR-1180", lot, "1,000-", fa.replace("FA-", "000000")) for _, _, _, fa, lot, s, *_ in parts])
    sheet(f"{out}/BAZ3_LOG_2024_KW15-22.csv", ["ZEIT", "PRG", "ST", "AI_016", "AI_017", "AI_018", "AI_021", "AI_022"], [(t.strftime("%d.%m.%Y %H:%M:%S"), p, st, a, C(b, 1), C(c, 1), C(d, 1), C(e, 1)) for t, p, st, a, b, c, d, e in log])
    sheet(f"{out}/Haerte_nachgemessen_2024-05-28.csv", ["Charge", "Rohling", "Datum", "Stelle 1", "Stelle 2", "Stelle 3", "Stelle 4", "Stelle 5", "Einheit"], [(l, k, D(d), *v, "HB") for l, k, d, v in spots])
    sheet(f"{out}/Werkzeugwechsel_BAZ3_2024.csv", ["Zeit", "Werkzeug", "Teile seit letztem Wechsel"], [(T(t), w, n) for t, w, n in tools])
    sheet(f"{out}/Wartungsliste_2024_Auszug_BAZ3.csv", ["Datum", "Anlage", "Was gemacht", "Std.", "Bemerkung"], [("12.03.24", "BAZ3", "Späneförderer gereinigt", "1", ""), ("29.04.24", "BAZ3", "Führungen abgeschmiert", "1", "i.O."), ("23.05.24", "BAZ3", "Spindel geprüft, Rundlauf 0,003", "2", "nichts gefunden")])
    assert len(parts) == 27 and sum(not p[-1] for p in parts) == 4 and {p[4] for p in parts if not p[-1]} == {"S-2307"} and max(max(abs(p[8]), abs(p[9])) for p in parts) == .041
    assert sum(p[5].hour >= 14 for p in parts if not p[-1]) == 2 and next(p for p in parts if not p[-1])[7].date() == date(2024, 4, 19)          # both shifts alike; the first one was measured on 19 April
    return parts


# the open case: what the skill "root-cause-capa" lists as its inputs, and where that lies at ExtruRhein. (what the skill asks for, files, who has it, system, clock, note)
FS, SP, MB, SAP = "Fileserver_fs01/", "SharePoint/", "Postfaecher/", "SAP_Exporte/"
OPEN = [("Defect report", [SP + "Qualitaet/QM-Meldungen/QM-Meldungen_2026.xlsx"], "Quality", "Excel", "days only", ""),
        ("Inspection measurements", [FS + "Messraum/Protokolle"], "Quality", "Measuring machine KMG 1", "office time server", "Holds the initials of the person who measured. Nobody compares people"),
        ("Machine history", [FS + "Maschinen/BAZ3/Log", FS + "Maschinen/BAZ3/Meldungen"], "IT", "PC of CNC 3", "set by the maker, never checked", ""),
        ("Maintenance history", [SP + "Instandhaltung/Wartungsliste_2026.xlsx"], "Maintenance", "Excel", "days only", "The column with the names was deleted before copying"),
        ("Jobs", [SAP + "COOIS_FAUF_EXPORT.csv"], "Factory planning", "SAP", "days only", ""),
        ("Steel lots and material receipts", [SAP + "MB51_Materialbelege.csv"], "Logistics", "SAP", "days only", "Saved by IT, because Logistics may not export"),
        ("Supplier of the steel lot", [MB + "einkauf/Gesendet/20261110_0905_007.eml", MB + "einkauf/Posteingang/20261116_1033_012.eml"], "Purchasing", "Mail", "office time server", ""),
        ("Process documents", [FS + "Maschinen/BAZ3/Handbuch"], "IT", "File server", "-", "Manual of CNC 3, chapters 5 to 7"),
        ("Shift notes", [SP + "Team-Schichtuebergabe-Mechanik/Teams-Export_Schichtuebergabe_Mechanik.txt"], "Manufacturing", "Teams", "office time server", "Only the lines about CNC 3 and the measuring room")]
OLD = [("Inspection measurements", "Messwerte_BAZ3_2024-04_05.csv", "Quality", "Measuring machine KMG 1", "office time server", ""), ("Steel lots", "Materialausgabe_2024-04_05.csv", "Logistics", "SAP", "days only", ""), ("Machine history", "BAZ3_LOG_2024_KW15-22.csv", "IT", "PC of CNC 3", "set by the maker, never checked", "One line every ten minutes, only while a part was cut"),
       ("Hardness of the steel", "Haerte_nachgemessen_2024-05-28.csv", "Quality", "Hand tester", "days only", "Allowed: 280 to 325 HB"), ("Tool changes", "Werkzeugwechsel_BAZ3_2024.csv", "Manufacturing", "Tool cabinet", "PC of the cabinet", ""), ("Maintenance history", "Wartungsliste_2024_Auszug_BAZ3.csv", "Maintenance", "Excel", "days only", "")]


def open_case(out, company):
    """copies the files and takes out what must not go in: names in the list of repairs, lines about other machines in the shift chat"""
    import openpyxl
    n = {}
    for what, places, *_ in OPEN:
        for q in places:
            s = f"{company}/{q}"; files = [s] if os.path.isfile(s) else [os.path.join(r, f) for r, _, F in os.walk(s) for f in F]
            for f in sorted(files): d = f"{out}/{what}/{os.path.basename(f)}"; os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy(f, d); n[what] = n.get(what, 0) + 1
    p = f"{out}/Maintenance history/Wartungsliste_2026.xlsx"; w = openpyxl.load_workbook(p); t = w.active; assert t["D1"].value == "Wer"; t.delete_cols(4); w.save(p); pin(p, datetime(2026, 11, 20, 12, 40))
    p = f"{out}/Shift notes/Teams-Export_Schichtuebergabe_Mechanik.txt"; L = open(p, encoding="utf-8").read().split("\n"); keep = L[:2]
    for x in L[2:]:
        if ": " not in x: continue
        a, b = x.split(": ", 1); b = [y for y in b.replace("7041 an BAZ3", "BAZ3: 7041").split(". ") if any(k in y for k in ("BAZ3", "Messraum", "WK-", "DH-", "7041", "T14")) and "BAZ1" not in y]
        if b: keep.append(f"{a}: {'. '.join(b)}" + ("." if b[-1].endswith("i.O") else ""))
    open(p, "w", encoding="utf-8").write("\n".join(keep) + "\n")
    return n


START = """# One type of fault, one folder

ExtruRhein GmbH, a builder of machines that make plastic pipe, 250 people. Today is Friday, 20 November 2026, 14:00. Everything here is invented.

This folder is about **one type of fault only: the seat hole of a part from CNC 3 is out of position.**

Read in this order:
1. `1_Decisions.md` who is in charge, and what may be used
2. `2_Fault.md` what the fault is
3. `4_People.md` what four people said
4. `3_Data/DATA_LOG.csv` every file: where it comes from, who gave it, how good its clock is

Then `3_Data/Old_case_2024`, a case that is solved. Then `3_Data/Open_case_2026`, which is not.

Answers go into `5_Answers`. What somebody checked at the machine goes into `5_Check.md`, the cause into `6_Cause.md`. Nothing in `3_Data` is changed. The files are copies.

**Words.** BAZ3 = CNC 3. FA = job. Charge = steel lot. i.O. / n.i.O. = good / not good. Nacharbeit, _NA = repair. KMG 1 = the measuring machine. WK = die head, DH = mandrel holder (both from CNC 3), KF = head flange (from CNC 1, same steel). AI_016 to AI_022 in the machine log are analog inputs, not an AI: 016 speed, 017 load of the spindle in %, 018 temperature of the spindle head, 021 and 022 temperature and flow of its cooling water.
**Shifts.** Early 6:00 to 14:00, late 14:00 to 22:00, Monday to Friday. Parts rest four hours before they are measured. Time zone Europe/Berlin.
"""
DECISIONS = """# Six decisions and one question for IT, 18 November, before the first file was copied

| Question | Decision |
|---|---|
| Who is in charge? | S. Berger, quality manager. The factory manager stands behind it |
| How much time? | Four hours a week for six weeks. One hour a week each from IT, Maintenance and Logistics |
| What goes in, what stays out? | In: copies of machine data, measuring reports, lists and mails about this fault. Out: job times with staff numbers, personal mailboxes, prices, names of our own people where they can be deleted |
| Which type of fault first? | The seat hole of a part from CNC 3 is out of position. It has happened before, the files from then are still there, it stops a customer's machine now, and it is measured |
| Works council? | Has seen the list of files. Job times with staff numbers stay out until it has agreed, it meets on 9 December. Nobody compares people |
| When does management look at it? | 4 and 18 December, half an hour each |

**The question for IT: which AI program, on which plan, and where do our files go?** IT has cleared this one folder for a test with Claude. The full check of the program follows in December. No customer's drawing is in it.

**Said to all departments beforehand:** we look for causes, not for culprits. Quality sees every answer first. IT saves the lists from SAP, because Logistics may not.

**What we count:** days from the first bad part to a cause that is written down. Old case: 45 days, 19 April to 3 June 2024. Open case: 11 days so far, no cause.
"""
FAULT = """# The fault

**What:** the seat hole (Ø 60 H7) on die heads and mandrel holders sits more than 0.025 mm out of position, in X or in Y. The drawing allows ± 0.025 mm.
**Where:** cut on CNC 3, found in the measuring room.

| | Old case | Open case |
|---|---|---|
| When | April and May 2024 | since 9 November 2026 |
| Bad parts | 4 of 27 | 13 so far |
| Cause | known, the report is not in the folder yet | not known |

**What people suspected in the first days of the open case:** the steel. Quality blocked lot S-2611 on 10 November and released it on 16 November. Then the new colleague at the machine. Neither is proven.

**What it stops:** extrusion line 26-111 cannot be assembled, 26-112 is next.
"""
PEOPLE = """# Four talks, ten minutes each

Asked: What did you notice? What has changed? Who else knows something?

**CNC 3, late shift.** "Since the beginning of November note 7041 comes again and again. It goes away by itself, and the machine runs on."
**Maintenance.** "The yearly service was on 29 October, in the morning. Filter changed, as every year. Nothing special."
**IT.** "The clock of the PC at CNC 3 is set by the maker. We cannot get at it, and we have never checked it."
**Measuring room.** "KMG 1 was checked on 13 November and is right to within 0.002 mm. A repaired part gets _NA in its file name."
"""
CHECK = """# What somebody checked at the machine

| Date, time | What was checked | By whom | Result | Which cause does it support, which does it rule out? |
|---|---|---|---|---|
| | | | | |
"""
CAUSE = """# The cause, on one page

For whoever has this fault next. Fill it in the same day.

**Look here first:** (the one thing to check at the machine)

- **Fault:**
- **From when to when:**
- **Cause:**
- **How we know:** (the check, not the guess)
- **Not proven yet:**
- **What we did:**
- **What we suspected first, and why it was wrong:**
- **Who knows it:** (a name, so that others can ask. Ask him first)
- **Days from the first bad part to this page:**
"""
LOG = ["What the skill asks for", "Folder", "Files", "From", "Who gave it", "Copied on", "Clock", "May an AI read it?", "Note"]


def docs(out, n):
    w = lambda f, t: open(f"{out}/{f}", "w", encoding="utf-8", newline="").write(t)
    w("START.md", START); w("1_Decisions.md", DECISIONS); w("2_Fault.md", FAULT); w("4_People.md", PEOPLE); w("5_Check.md", CHECK); w("6_Cause.md", CAUSE)
    os.makedirs(f"{out}/5_Answers", exist_ok=True); w("5_Answers/README.md", "What the AI writes goes here, one file per answer, with the date.\n")
    with open(f"{out}/3_Data/DATA_LOG.csv", "w", encoding="utf-8-sig", newline="") as f:
        c = csv.writer(f, delimiter=";", lineterminator="\r\n"); c.writerow(LOG)
        for a, b, who, src, clock, note in OLD: c.writerow([a, f"Old_case_2024/{b}", 1, src, who, "2026-11-19", clock, "yes", note])
        for a, _, who, src, clock, note in OPEN: c.writerow([a, f"Open_case_2026/{a}", n[a], src, who, "2026-11-20", clock, "yes", note])
        c.writerow(["Job times: who worked when", "not copied", 0, "FLS", "HR", "", "", "no", "Staff numbers. The works council meets on 9 December"])


def write(out, company):
    """the filled folder for ExtruRhein"""
    shutil.rmtree(out, ignore_errors=True); os.makedirs(f"{out}/3_Data"); old_case(f"{out}/3_Data/Old_case_2024"); n = open_case(f"{out}/3_Data/Open_case_2026", company); docs(out, n); return sum(n.values())


BLANK = {"START.md": """# One type of fault, one folder

[Company, what it makes, how many people]

This folder is about **one type of fault only: [say it in one sentence].**

Read in this order: `1_Decisions.md`, `2_Fault.md`, `4_People.md`, `3_Data/DATA_LOG.csv`. Then `3_Data/Old_case`, a case that is solved. Then `3_Data/Open_case`, which is not.

Answers go into `5_Answers`. What somebody checked at the machine goes into `5_Check.md`, the cause into `6_Cause.md`. Nothing in `3_Data` is changed. The files are copies.

**Words.** [Your names for machines, jobs, lots, good and bad]
**Shifts.** [From when to when, which days, which time zone]
""", "1_Decisions.md": """# Six decisions and one question for IT, before the first file is copied

| Question | Decision |
|---|---|
| Who is in charge? | [One name. Who in management stands behind it?] |
| How much time? | [Hours a week, for how many weeks. Also for IT, Maintenance and Logistics] |
| What goes in, what stays out? | [In: which kinds of files. Out, for example: job times with staff numbers, personal mailboxes, prices] |
| Which type of fault first? | [It has happened before, the files from then still exist, it hurts now, and it is measured] |
| Works council? | [Informed on, agreed on, under which conditions] |
| When does management look at it? | [Two dates] |

**The question for IT: which AI program, on which plan, and where do our files go?** [Its answer, with a date and a name. Do drawings of customers go in? Then look at the contracts first]

**Said to all departments beforehand:** [For example: we look for causes, not for culprits. Who sees the answers first? Who saves the lists from SAP?]

**What we count:** days from the first bad part to a cause that is written down. Old case: [ ] days.
""", "2_Fault.md": """# The fault

**What:** [What is wrong, by how much, what is allowed]
**Where:** [Machine, and where it is found]

| | Old case | Open case |
|---|---|---|
| When | | |
| Bad parts | | |
| Cause | known, the report is not in the folder yet | not known |

**What people suspected in the first days:** [Write it down as a guess, not as a fact]

**What it stops:**
""", "4_People.md": """# A few talks, ten minutes each

Ask the operator, Maintenance, IT and whoever measures. The one who knows is often not the one who should know.

Ask: What did you notice? What has changed? Who else knows something?

**[Place]:** "[What was said]"
""", "MESSAGES.md": """# Three messages to Claude

Claude Desktop: new chat, **+**, **Add folder**, choose the folder `One_fault`. In the browser: attach that folder as a zip. Keep `For_you` out of it: message 2 names the old cause, and Claude must not read that before it has answered. The plugin Claude for Manufacturing must be on. Fill the blanks and wait for each answer. Yours will read differently from the ones in our example. That is normal.

**1. The old case**

> Please read START.md and the files it names. Then look only at the old case, 3_Data/Old_case. Why [were these four parts bad]? We know the answer and want to see whether you find it. One page, please, and save it in 5_Answers.

If it is wrong:

> No, it was [the cause in one sentence]. Which file would have shown you that?

**2. The open case**

> Yes, that is what we found: [the cause in one sentence]. Now the open case, 3_Data/Open_case. What is the cause, what speaks for it and against it, and what should somebody check first at the machine? Say what is not proven. One page, please, and save it in 5_Answers.

**3. After the check at the machine**

> [Who, from where] has looked, at [time]. [What was read or measured.] Please enter the check in 5_Check.md and write 6_Cause.md, one page for whoever has this fault next. Keep it short.

If the check says no:

> [Who, from where] has looked, at [time]. [What was read or measured.] So it is not [the first cause]. Please enter the check in 5_Check.md. What is the next cause on your list, and what is the cheapest check for it?

After two misses, stop. Either your files do not hold the answer, or this AI cannot find it.
"""}
BLANK["ASK_FOR_FILES.md"] = """# What to write to the departments

One mail to each, after IT and the works council have said yes. Fill the blanks.

> We want to find the cause of one fault: [the fault in one sentence]. We look for causes, not for culprits. [Name] is in charge.
>
> We use an AI program for it, Claude by Anthropic. IT agreed on [date], the works council has seen the list of files on [date].
>
> From you we need [file], from [three weeks before the first bad part] to today. Excel, CSV or PDF, as it comes out of the system; a photo of a page is fine too. Please leave date, time and the job number or part number in it. Please delete columns with names or staff numbers, and change nothing else.
>
> Two questions: whose clock is the time from, the machine's or the office's? And do others use another number for the same part or job?
>
> You see what we write about your area before anybody else does. If you cannot save the file yourself, tell us. By [day], please.

Which file from whom: the README in each folder of `One_fault/3_Data/Open_case`.

**The job number is missing:** ask for part number and day.
**The machine's log:** time, part or program, temperatures, flows, loads, messages. One line a minute is plenty. Save it today: many machines overwrite it after a while.
**There is only a list of alarms:** take it.
**There is no log at all:** ask the maker for an export. Or write down for two weeks by hand: time, part, temperature, every stop.
**Somebody says no:** ask what has to change for a yes, and write it into `1_Decisions.md`.
**How long did it take?** Write into `DATA_LOG.csv` when you asked and when it came. That is the real cost of the first case.
"""
NEEDS = [("Defect report", "Quality", "the list of faults, or the mail in which it was reported"), ("Inspection measurements", "Quality", "every value, not only the bad ones"), ("Machine history", "IT, or the maker of the machine", "log and messages of the machine, from three weeks before the first bad part"), ("Maintenance history", "Maintenance", "what was changed, and with which part"),
         ("Jobs", "Planning", "which part ran when, on which machine"), ("Lots and material receipts", "Logistics", "which lot went into which job, and what left the store"), ("Supplier of the lot", "Purchasing", "certificates, mails"), ("Process documents", "Engineering", "drawing, manual of the machine, measuring plan"), ("Shift notes", "Manufacturing", "chat, book, notes on the machine")]


def template(out):
    """the empty folder for an own plant"""
    shutil.rmtree(out, ignore_errors=True); you, out = f"{out}/For_you", f"{out}/One_fault"; os.makedirs(you)
    for d in ("3_Data/Old_case", "3_Data/Open_case", "5_Answers"): os.makedirs(f"{out}/{d}")
    w = lambda f, t: open(f"{you if f in ('MESSAGES.md', 'ASK_FOR_FILES.md') else out}/{f}", "w", encoding="utf-8", newline="").write(t)
    for f, t in BLANK.items(): w(f, t)
    w("5_Check.md", CHECK); w("6_Cause.md", CAUSE); w("5_Answers/README.md", "What the AI writes goes here, one file per answer, with the date.\n")
    w("3_Data/Old_case/README.md", "Files of a case that is solved, of the same kinds as in Open_case, as far as they still exist.\nKeep the report with the cause out of the folder until the AI has given its answer. The test that proved the cause, too.\n"); w("3_Data/Open_case/README.md", "Files of the open case, copies only. One folder for each kind.\n")
    for a, who, what in NEEDS: os.makedirs(f"{out}/3_Data/Open_case/{a}"); w(f"3_Data/Open_case/{a}/README.md", f"Ask: {who}\nFor: {what}\n\nCopies only. One line for each kind in DATA_LOG.csv.\n")
    with open(f"{out}/3_Data/DATA_LOG.csv", "w", encoding="utf-8-sig", newline="") as f:
        c = csv.writer(f, delimiter=";", lineterminator="\r\n"); c.writerow([*LOG[:5], "Asked on", "Came on", LOG[6], "Which number stands for the part?", *LOG[7:]])
        for a, who, note in NEEDS: c.writerow([a, f"Open_case/{a}", "", "", f"[{who}]", "", "", "[Who sets it? Checked?]", "[Job, part, drawing? Missing in some lines?]", "", f"[{note}]"])
