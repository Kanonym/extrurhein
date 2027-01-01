#!/usr/bin/env python3
"""The shared part of steps 3 to 5: reads the five files and holds the matching.

- entries(): every entry of every file, word for word, with its line or row.
- EN:        my English version of every German text, keyed by the exact text.
- EVENTS:    my matching: which entries belong to one line of the list.
- check():   stops if a text is not word for word in the file, if an entry has
             no place, or if a line says "fits" with only one file behind it.

It changes nothing in the files.
"""
import datetime as dt
import pathlib
import re

import openpyxl
import pdfplumber

ROOT = pathlib.Path("/srv/desk/n/Factory_files")
RESULTS = ROOT / "results"
NOW = dt.datetime(2026, 11, 24, 13, 40)   # said by the person
START = dt.date(2026, 11, 16)             # said by the person

FILES = {
    "chat": ROOT / "Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt",
    "maint": ROOT / "Maintenance/Wartungsliste_2026_Lift.xlsx",
    "report": ROOT / "Maintenance/Servicebericht_20261123.pdf",
    "fls": ROOT / "IT/Aenderungen_FLS_2026.xlsx",
    "pcs": ROOT / "IT/Rechnerliste_Blech.xlsx",
}
FILE_TITLE = {
    "chat": "Chat of the shift leaders",
    "maint": "Maintenance list",
    "report": "Service report (Ohlwein)",
    "fls": "List of FLS changes",
    "pcs": "Computer list",
}

# English for every German text, keyed by the exact wording in the file.
EN = {
    # chat
    "Laser läuft, Tafeln für morgen liegen bereit": "Laser is running, sheets for tomorrow are ready",
    "kantbank 2 hat neues werkzeug drin, passt": "Bending press 2 has a new tool in, fits",
    "Lift rot!! Kassette hängt schief. Instandhaltung kommt": "Lift on red!! Tray hangs at an angle. Maintenance is coming",
    "geht wieder": "Works again",
    "Lichtschranke am Laser war dreckig, ist geputzt": "Light barrier at the laser was dirty, has been cleaned",
    "ab Montag neuer Kollege am Laser, wird noch eingewiesen": "New colleague at the laser from Monday, still being trained",
    "heute Nachmittag kommt der Hersteller vom Lift, neuer Rechner": "The manufacturer of the lift comes this afternoon, new computer",
    "Lift ist gesperrt bis ca 17 uhr, Kassetten bleiben solange liegen": "Lift is closed until about 5 pm, trays stay where they are until then",
    "lift läuft wieder, Techniker ist weg": "Lift is running again, technician has left",
    "Lift ist heut irgendwie träge, kantbank wartet dauernd": "Lift is somehow slow today, bending press keeps waiting",
    "rote Lampe?": "Red lamp?",
    "ne, grün": "No, green",
    "Rückstand am Schweißplatz, laser kam auch nicht hinterher. schaut morgen mal bitte": "Backlog at the welding place, the laser could not keep up either. Please have a look tomorrow",
    "Lift steht und die Kassette liegt am Laser. Lampe grün. Nach paar Minuten fährt er dann doch??": "Lift stands still and the tray lies at the laser. Lamp green. After a few minutes it runs after all??",
    "hersteller angerufen, keiner da. rufen zurück": "Called the manufacturer, nobody there. They will call back",
    "Lift mal aus und ein gemacht": "Switched the lift off and on",
    "hat nix gebracht, schon wieder": "Did not help, same again",
    "Instandhaltung findet nix. Lichtschranke noch mal geputzt": "Maintenance finds nothing. Light barrier cleaned again",
    "liegt das vielleicht am update von gestern abend?": "Could it be last night's update?",
    "Lift steht wieder, alle warten. IT angerufen, Jens kommt": "Lift stands still again, everyone is waiting. Called IT, Jens is coming",
    "update von gestern abend": "last night's update",
    # maintenance list
    "Kette nachgespannt, Führungen geschmiert": "Chain tightened, guides greased",
    "Schaltschrank: Filtermatte neu": "Control cabinet: new filter mat",
    "Rote Lampe, E-117: Kassette lag schief auf der Gabel, ausgerichtet": "Red lamp, E-117: tray lay at an angle on the fork, straightened",
    "Anschlag am Fach 2-11 gerichtet": "End stop at compartment 2-11 put right",
    "Lichtschranke am Laser schwach, Reflektor geputzt": "Light barrier at the laser weak, reflector cleaned",
    "Signal wieder gut": "Signal good again",
    "Steuerungs-PC getauscht": "Control computer replaced",
    "Probelauf gut, Bericht liegt bei": "Test run good, report is enclosed",
    "Steht zeitweise, keine Störung. Aus- und wieder eingeschaltet": "Stands still at times, no fault. Switched off and on again",
    "Steht zeitweise, keine Störung.": "Stands still at times, no fault.",
    "Aus- und wieder eingeschaltet": "Switched off and on again",
    "keine Änderung": "No change",
    "Motor, Kette, Endschalter, Lichtschranken angesehen: in Ordnung": "Motor, chain, limit switches, light barriers looked at: in order",
    "Ursache nicht gefunden": "Cause not found",
    "Lift Pufferlager": "Lift Pufferlager",
    "Ha": "Ha", "Kö": "Kö", "Fa. Ohlwein": "Ohlwein company",
    "1,5": "1.5", "0,5": "0.5", "0,1": "0.1",
    # FLS changes
    "FLS 4.18.0, Rückmeldungen Lackierung": "FLS 4.18.0, confirmations from the paint shop",
    "Etiketten Wareneingang, neues Format": "Labels for incoming goods, new format",
    "FLS 4.18.2, Transportmodul: Anzeige der Kassettennummer dreistellig": "FLS 4.18.2, transport module: tray number shown with three digits",
    "ja": "yes", "nein": "no", "ja, 22:31": "yes, 22:31",
    "vorher getestet": "tested before",
    # computer list
    "Server": "Server", "LASER1": "LASER1", "KANT2": "KANT2", "SCHWEISS1": "SCHWEISS1", "LIFT": "LIFT",
    "srv-fls": "srv-fls", "PC-LASER-1": "PC-LASER-1", "PC-KANT-2": "PC-KANT-2",
    "PC-SCHWEISS-1": "PC-SCHWEISS-1", "PC des Herstellers": "the manufacturer's computer",
    "FLS (Aufträge, Rückmeldungen)": "FLS (orders, confirmations)", "Laser laden": "load the laser",
    "Biegeplan": "bending plan", "Schweißplan": "welding plan", "LiftControl": "LiftControl",
    "2021": "2021", "2022": "2022", "2023": "2023", "2024": "2024",
    "Zeitserver": "time server", "IT/OT": "IT/OT", "nur Hersteller": "manufacturer only",
    # service report
    "ExtruRhein GmbH": "ExtruRhein GmbH",
    "Pufferlager Blech, PLB-21-0447, Baujahr 2021": "Pufferlager Blech, PLB-21-0447, built 2021",
    "23.11.2026": "23 November 2026", "15:42 bis 17:20": "15:42 to 17:20",
    "Vorbeugender Tausch des Steuerungs-PC, Festplatte meldet Lesefehler.": "Control computer replaced as a precaution, its hard disk reports read errors.",
    "Einstellungen und Protokolle gesichert.": "Settings and logs backed up.",
    "PC getauscht, LiftControl 3.2 aufgespielt, Fächer, Fahrwege und Protokolle zurückgeladen.": "Computer replaced, LiftControl 3.2 installed, compartments, routes and logs loaded back.",
    "Datum und Uhrzeit nach Hallenuhr eingestellt.": "Date and time set by the hall clock.",
    "Verbindung zum Auftragsrechner (FLS) geprüft: steht.": "Connection to the order computer (FLS) checked: it is up.",
    "Lichtschranken und Endschalter einzeln geprüft.": "Light barriers and limit switches checked one by one.",
    "Probelauf mit fünf Fahrten im Handbetrieb, ohne Befund.": "Test run with five runs by hand, nothing found.",
    "Anlage läuft, Lampe grün, keine Störung im Protokoll.": "Lift is running, lamp green, no fault in the log.",
    "Netzwerk des Kunden: nur die Verbindung zum FLS ist freigegeben.": "Customer's network: only the connection to FLS is open.",
}
# English for the column headings and field names of the files.
LABEL_EN = {
    "Anlage": "Machine", "Was gemacht": "What was done", "Wer": "Who", "Std.": "Hours", "Bemerkung": "Remark",
    "Was": "What", "Neustart": "Restart", "Platz": "Place", "Rechner": "Computer", "Programm": "Program",
    "Aufgestellt": "Set up in", "Zeit von": "Time from", "Zugang": "Access",
    "Kunde": "Customer", "Gerät": "Device", "Datum": "Date", "Zeit": "Time", "Anlass": "Reason", "Arbeiten": "Work",
}


def _day(s):
    for f in ("%d.%m.%Y", "%d.%m.%y"):
        try:
            return dt.datetime.strptime(s, f).date()
        except ValueError:
            pass
    raise ValueError("no date: %r" % s)


def entries():
    """Every entry of the five files, in file order. 'parts' holds (label, text) as written."""
    out = []

    def add(fk, place, parts, who=None, date_written=None, time_written=None, day=None, lift=None, ref=None):
        out.append(dict(no=len(out) + 1, file=fk, place=place, key="%s:%s" % (fk, ref), parts=parts, who=who,
                        date_written=date_written, time_written=time_written, day=day, lift=lift))

    for n, line in enumerate(FILES["chat"].read_text(encoding="utf-8").splitlines(), 1):
        m = re.match(r"^\[(\d\d\.\d\d\.\d{4}) (\d\d:\d\d)\] ([^:]+): (.*)$", line)
        if not m:
            continue
        name = re.search(r"\bLift\b", m.group(4), re.I)
        add("chat", "line %d" % n, [("", m.group(4))], who=m.group(3), date_written=m.group(1),
            time_written=m.group(2), day=_day(m.group(1)), lift=name.group(0) if name else None, ref=n)

    ws = openpyxl.load_workbook(FILES["maint"]).active
    head = [c.value for c in ws[1]]
    for r in range(2, ws.max_row + 1):
        v = dict(zip(head, [c.value for c in ws[r]]))
        parts = [(h, v[h]) for h in ("Was gemacht", "Bemerkung", "Wer", "Std.", "Anlage") if v[h]]
        add("maint", "row %d" % r, parts, who=v["Wer"], date_written=v["Datum"], day=_day(v["Datum"]),
            lift=v["Anlage"], ref=r)

    with pdfplumber.open(str(FILES["report"])) as pdf:
        text = "\n".join(p.extract_text() or "" for p in pdf.pages)
    flat = re.sub(r"\s+", " ", text)
    head = re.search(r"Kunde (.+?) Datum (\S+) Gerät (.+?) Zeit (\d\d:\d\d bis \d\d:\d\d) Anlass (.+?) Arbeiten (.+?) "
                     r"Bemerkung (.+)$", flat)
    customer, date, device, time, reason, work, remark = [g.strip() for g in head.groups()]
    day = _day(date)
    add("report", "head", [("Kunde", customer), ("Gerät", device), ("Datum", date), ("Zeit", time)], who="Ohlwein",
        date_written=date, time_written=time, day=day, lift=re.sub(r", Baujahr.*", "", device), ref="head")
    add("report", "reason", [("Anlass", reason)], who="Ohlwein", date_written=date, day=day, ref="reason")
    for num, t in re.findall(r"(\d)\. (.+?)(?= \d\. |$)", work):
        add("report", "item %s" % num, [("", t.strip())], who="Ohlwein", date_written=date, day=day, ref=num)
    for i, t in enumerate(re.findall(r".+?\.(?= |$)", remark), 1):
        add("report", "remark, sentence %d" % i, [("", t.strip())], who="Ohlwein", date_written=date, day=day,
            ref="r%d" % i)

    ws = openpyxl.load_workbook(FILES["fls"]).active
    head = [c.value for c in ws[1]]
    for r in range(2, ws.max_row + 1):
        v = dict(zip(head, [c.value for c in ws[r]]))
        add("fls", "row %d" % r, [(h, v[h]) for h in ("Was", "Neustart", "Bemerkung") if v[h]],
            date_written=v["Datum"], time_written=v["Uhrzeit"], day=_day(v["Datum"]), ref=r)

    ws = openpyxl.load_workbook(FILES["pcs"]).active
    head = [c.value for c in ws[1]]
    for r in range(2, ws.max_row + 1):
        vals = [c.value for c in ws[r]]
        if vals[0].startswith("Stand:"):
            continue
        v = dict(zip(head, vals))
        add("pcs", "row %d" % r, [(h, v[h]) for h in head if v[h]], lift=v["Platz"] if v["Platz"] == "LIFT" else None,
            ref=r)
    return out


def pcs_as_of():
    ws = openpyxl.load_workbook(FILES["pcs"]).active
    for r in range(2, ws.max_row + 1):
        m = re.match(r"Stand: (\S+)", str(ws.cell(r, 1).value))
        if m:
            return _day(m.group(1)), "row %d" % r
    raise ValueError("no date on the computer list")


# ---------------------------------------------------------------- the matching
# 'home' = the line an entry belongs to. 'also' = shown a second time, with the words that bear on that line.
# Each reference is (key, [texts to show]); None shows the whole entry.
FITS, NOT, ONE = "fits", "does not fit", "one file only"
EVENTS = [
    dict(day="2026-11-16", t0="13:46", what="Laser is running, sheets for the next day are ready.",
         home=[("chat:3", None)], result=ONE, remark="Not about the lift."),
    dict(day="2026-11-17", t0="21:51", what="Bending press 2 has a new tool.",
         home=[("chat:4", None)], result=ONE, remark="Not about the lift."),
    dict(day="2026-11-18", t0="10:14", t1="10:35",
         what="Lift stops with a red lamp: a tray hangs at an angle. Maintenance straightens it.",
         home=[("chat:5", None), ("chat:6", None),
               ("maint:4", ["Rote Lampe, E-117: Kassette lag schief auf der Gabel, ausgerichtet",
                            "Anschlag am Fach 2-11 gerichtet"])],
         result=FITS,
         remark="Same day, same fault. {m18} minutes in the chat, 0.5 h in the maintenance list. Fault code E-117 and "
                "compartment 2-11 are only in the maintenance list. Neither file gives the tray number."),
    dict(day="2026-11-19", t0="13:44", what="Light barrier at the laser is dirty and gets cleaned.",
         home=[("chat:7", None), ("maint:5", ["Lichtschranke am Laser schwach, Reflektor geputzt", "Signal wieder gut"])],
         result=FITS, remark="Same day, same place."),
    dict(day="2026-11-20", t0="13:50", what="Announcement: a new colleague starts at the laser on Monday, 23 November.",
         home=[("chat:8", None)], result=ONE,
         remark="Not about the lift, but a change on the same day as the new computer. No file says whether the "
                "colleague has started."),
    dict(day="2026-11-23", t0="15:42", t1="17:20", what="Ohlwein replaces the lift's computer. The lift is closed.",
         home=[("chat:9", None), ("chat:10", None), ("chat:11", None), ("maint:6", ["Steuerungs-PC getauscht"]),
               ("report:head", ["Pufferlager Blech, PLB-21-0447, Baujahr 2021", "15:42 bis 17:20"]),
               ("report:reason", None), ("report:1", None), ("report:2", None)],
         also=[("pcs:6", ["PC des Herstellers", "LiftControl", "2021", "nur Hersteller"])],
         result=FITS,
         remark="Three files agree. {swap} minutes in the report, 1.5 h in the maintenance list. The computer list is "
                "from 2 November, so it still shows the old computer."),
    dict(day="2026-11-23", t0="15:42", t1="17:20", what="The clock of the new computer is set.",
         home=[("report:3", None), ("report:r2", None), ("pcs:6", ["LIFT", "srv-fls"])],
         result=NOT,
         remark="Computer list: time from srv-fls. Service report: set by the hall clock. No file says whether the new "
                "computer has taken its time from srv-fls since then. Exact time not given."),
    dict(day="2026-11-23", t0="15:42", t1="17:20", what="Checks and test run after the change.",
         home=[("report:4", None), ("report:5", None), ("report:6", None), ("report:r1", None)],
         also=[("maint:6", ["Probelauf gut, Bericht liegt bei"])],
         result=FITS,
         remark="Both call the test run good. But it was five runs by hand. The report names no run that FLS ordered. "
                "Exact time not given."),
    dict(day="2026-11-23", t0="19:42", t1="19:44",
         what="First complaint: the lift is slow, the bending press keeps waiting. The lamp is green.",
         home=[("chat:12", None), ("chat:13", None), ("chat:14", None)], result=ONE,
         remark="{after_swap} after the end of the computer change, {before_update} before the FLS update. The "
                "maintenance list has no entry for it."),
    dict(day="2026-11-23", t0="21:49", what="Backlog at the welding place. The laser did not keep up either.",
         home=[("chat:15", None)], result=ONE,
         remark="The lift had been closed for {swap} minutes that afternoon. Part of the backlog can come from that."),
    dict(day="2026-11-23", t0="22:15", t1="22:31", what="FLS is updated to 4.18.2, restart at 22:31.",
         home=[("fls:4", None)], also=[("chat:21", ["update von gestern abend"])], result=FITS,
         remark="By its description the update only changes how tray numbers are shown. \"Tested before\": there is no "
                "test record in the folder."),
    dict(day="2026-11-24", t0="06:38",
         what="Lift stands still, a tray lies at the laser, the lamp is green. After a few minutes the lift runs after all.",
         home=[("chat:16", None)], also=[("maint:7", ["Steht zeitweise, keine Störung."])], result=FITS,
         remark="First clear report of this kind. It comes after the new computer and after the FLS update. The "
                "maintenance list gives the day, but no time."),
    dict(day="2026-11-24", t0="07:10", what="Manufacturer called, nobody there.",
         home=[("chat:17", None)], result=ONE, remark="No file says whether Ohlwein has called back."),
    dict(day="2026-11-24", t0="07:19", what="Maintenance switches the lift off and on.",
         home=[("chat:18", None), ("maint:7", ["Aus- und wieder eingeschaltet"])], result=FITS,
         remark="Same action in both files."),
    dict(day="2026-11-24", t0="07:52", what="It did not help: the lift stands still again.",
         home=[("chat:19", None)], also=[("maint:7", ["keine Änderung"])], result=FITS, remark="Same result in both files."),
    dict(day="2026-11-24", t0="08:41", what="Maintenance checks the lift and finds no cause.",
         home=[("chat:20", None), ("maint:8", ["Motor, Kette, Endschalter, Lichtschranken angesehen: in Ordnung",
                                              "Ursache nicht gefunden"])],
         result=FITS, remark="Same result in both files. That the light barrier was cleaned again is only in the chat."),
    dict(day="2026-11-24", t0="08:43", what="The shift leader asks whether the FLS update is the cause.",
         home=[("chat:21", None)], also=[("fls:4", ["FLS 4.18.2, Transportmodul: Anzeige der Kassettennummer dreistellig"])],
         result=NOT,
         remark="The first complaint (line 9, 19:42) came before the update (line 11, 22:15). So the update cannot "
                "explain that one. It can still play a part in today's stops."),
    dict(day="2026-11-24", t0="09:31", what="Lift stands still again, everyone waits. IT is called.",
         home=[("chat:22", None)], result=ONE,
         remark="Last entry in the chat. The folder says nothing about the time from 09:31 to 13:40."),
]
for _i, _e in enumerate(EVENTS, 1):
    _e["n"] = _i
    _e.setdefault("t1", None)
    _e.setdefault("also", [])

# Places where the files speak of a transport or a tray, and what would identify it.
LOG, ORD = "Run log of the lift (LiftControl)", "Transport orders from FLS"
MENTIONS = [
    dict(line=3, keys=["chat:5", "maint:4"], known="One tray hangs at an angle on the fork. Compartment 2-11 is named only "
         "for the end stop that was put right.", unknown="Tray number, from where, to where", missing=LOG + ", fault E-117; " + ORD,
         window="18 Nov, 10:00 to 10:35"),
    dict(line=6, keys=["chat:10"], known="Trays stay where they are while the lift is closed.",
         unknown="Which trays, how many, where", missing=ORD, window="23 Nov, 15:42 to 17:20"),
    dict(line=8, keys=["report:6"], known="Five test runs by hand.", unknown="Times, trays, from where, to where",
         missing=LOG, window="23 Nov, 15:42 to 17:20"),
    dict(line=9, keys=["chat:12"], known="The bending press keeps waiting for the lift.",
         unknown="Which trays, since when, how long", missing=ORD + "; " + LOG, window="23 Nov, 17:20 to 19:44"),
    dict(line=10, keys=["chat:15"], known="Backlog at the welding place.", unknown="Which trays, how many",
         missing=ORD + "; " + LOG, window="23 Nov, 17:20 to 21:49"),
    dict(line=12, keys=["chat:16"], known="One tray lies at the laser. The lift stands still and runs after \"a few minutes\".",
         unknown="Tray number, to where, how many minutes", missing=ORD + "; " + LOG, window="24 Nov, 06:00 to 07:00"),
    dict(line=15, keys=["chat:19"], known="The lift stands still again after the restart.",
         unknown="Which tray, since when, how long", missing=ORD + "; " + LOG, window="24 Nov, 07:19 to 07:52"),
    dict(line=18, keys=["chat:22"], known="The lift stands still again, everyone waits.",
         unknown="Which tray, since when, until when", missing=ORD + "; " + LOG + "; newer export of the chat",
         window="24 Nov, 08:41 to now"),
]


def minutes(a, b):
    """Minutes from a to b, both 'YYYY-MM-DD HH:MM'."""
    f = "%Y-%m-%d %H:%M"
    return int((dt.datetime.strptime(b, f) - dt.datetime.strptime(a, f)).total_seconds() // 60)


def hm(m):
    return "%d h %02d min" % divmod(m, 60)


def times(ents):
    """Every time span the report uses, from the times in the files."""
    by = {e["key"]: e for e in ents}

    def at(key, which=0):
        e = by[key]
        t = re.findall(r"\d\d:\d\d", e["time_written"])[which]
        return "%s %s" % (e["day"].isoformat(), t)
    now = NOW.strftime("%Y-%m-%d %H:%M")
    restart = "%s %s" % (by["fls:4"]["day"].isoformat(), re.search(r"\d\d:\d\d", dict(by["fls:4"]["parts"])["Neustart"]).group(0))
    asof, _ = pcs_as_of()
    return {
        "m18": minutes(at("chat:5"), at("chat:6")),
        "swap": minutes(at("report:head", 0), at("report:head", 1)),
        "after_swap": hm(minutes(at("report:head", 1), at("chat:12"))),
        "before_update": hm(minutes(at("chat:12"), at("fls:4"))),
        "update": minutes(at("fls:4"), restart),
        "chat_gap": hm(minutes(at("chat:22"), now)),
        "pcs_age": (NOW.date() - asof).days,
        "pcs_before_swap": (by["report:head"]["day"] - asof).days,
    }


def check(ents):
    """Stops the run when something does not add up. Returns the counts."""
    by = {e["key"]: e for e in ents}
    assert len(by) == len(ents), "two entries with one key"
    for e in ents:
        for _, t in e["parts"]:
            assert t in EN, "no English for %r (%s)" % (t, e["key"])
    home = {}
    shown = {e["key"]: set() for e in ents}
    for ev in EVENTS:
        files = set()
        for role in ("home", "also"):
            for key, texts in ev[role]:
                e = by[key]
                files.add(e["file"])
                assert e["day"] is None or e["day"].isoformat() == ev["day"] or role == "also", (ev["n"], key)
                whole = [t for _, t in e["parts"]]
                for t in (texts or whole):
                    assert any(t in w for w in whole), "not word for word: %r in %s" % (t, key)
                    assert t in EN, "no English for %r" % t
                    shown[key].add(t)
                if role == "home":
                    assert key not in home, "%s has two lines" % key
                    home[key] = ev["n"]
        assert (ev["result"] == ONE) == (len(files) == 1), "line %d: %s with files %s" % (ev["n"], ev["result"], files)
    status = {}
    for e in ents:
        if e["key"] in home:
            status[e["key"]] = "line"
        elif e["day"] and e["day"] < START:
            status[e["key"]] = "before"
        elif e["file"] == "pcs":
            status[e["key"]] = "general"
        else:
            raise AssertionError("entry without a place: %s" % e["key"])
    order = [(ev["day"], ev["t0"]) for ev in EVENTS]
    assert order == sorted(order), "lines not in time order"
    for m in MENTIONS:
        ev = EVENTS[m["line"] - 1]
        assert all(k in [x[0] for x in ev["home"] + ev["also"]] for k in m["keys"]), m
    for e in ents:
        if e["day"]:
            t = re.findall(r"\d\d:\d\d", e["time_written"] or "") or ["00:00"]
            assert dt.datetime.fromisoformat("%s %s" % (e["day"], t[-1])) <= NOW, "entry after now: %s" % e["key"]
    return home, status


if __name__ == "__main__":
    E = entries()
    home, status = check(E)
    for e in E:
        print("%3d  %-14s %-20s %-10s %-15s lift=%-32r line=%s" % (
            e["no"], e["key"], e["place"], e["day"], e["time_written"], e["lift"], home.get(e["key"], status[e["key"]])))
        for lab, t in e["parts"]:
            print("       %-12s %s  =  %s" % (lab, t, EN[t]))
    print("\ntime spans:", times(E))
    print("all checks passed: %d entries, %d lines" % (len(E), len(EVENTS)))
