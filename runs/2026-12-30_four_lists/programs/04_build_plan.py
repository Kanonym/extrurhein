"""Builds results/connection-plan.html from the text below.

Every statement that comes from a file has a key, e.g. {offer}. The program
  1. looks up each quoted phrase in the named file and stops if it is not there word for word
     (an ellipsis in a quote splits it; every part has to be there),
  2. numbers the statements in the order in which the plan uses them,
  3. writes the table at the end of the plan from the same list.
Run:  python3 04_build_plan.py | tee 04_build_plan.txt
"""
import email
import html
import pathlib
import re
import subprocess
import sys
from email import policy

import openpyxl

ROOT = pathlib.Path("/srv/cases/folder/One_folder")
OUT = ROOT / "results/connection-plan.html"

# ---------------------------------------------------------------- the sources
NET = "Rechner_und_Netz_Blech.xlsx"
FLS = "FLS_Kurzbeschreibung.pdf"
MAN = "Handbuch_LiftControl_Kap9.pdf"
OHL = "20261126_Antwort_Ohlwein.eml"
WCO = "20261125_Antwort_Betriebsrat.eml"
NOTE = "Notizen_Jens.md"
S_FB = "FLS_Rueckmeldungen_KW48.csv"
S_TA = "FLS_Transportauftraege_KW48.csv"
S_LI = "Lift_LiftControl_20261124.log"
SAMPLES = "Samples (folder)"


def squeeze(s):
    return re.sub(r"\s+", " ", s).strip()


def load():
    """text of each file; for the workbook also 'Sheet!Cell' -> value"""
    text, cell = {}, {}
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or "results" in p.parts:
            continue
        if p.suffix == ".pdf":
            t = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True, check=True).stdout
        elif p.suffix == ".eml":
            t = email.message_from_bytes(p.read_bytes(), policy=policy.default).get_body().get_content()
        elif p.suffix == ".xlsx":
            t = ""
            for ws in openpyxl.load_workbook(p):
                for row in ws.iter_rows():
                    for c in row:
                        if c.value is not None:
                            cell[f"{ws.title}!{c.coordinate}"] = str(c.value)
        else:
            t = p.read_text(encoding="utf-8")
        text[p.name] = squeeze(t)
    return text, cell


TEXT, CELL = load()

# ---------- the statements: key -> (statement, [(file, [(place, quote), ...]), ...])
# place: 'Sheet!C2' or 'Sheet!C2-C5' in the workbook, 'line TA-49126' in a list, else a word for the reader or ""
E = {
    "council": ("What the works council accepts, and its conditions",
                [(WCO, [("", "Kassetten, Plätzen und Zeiten … in Ordnung"),
                        ("", "Personalnummern dürfen nicht hinein, auch nicht verschlüsselt"),
                        ("", "zeig uns den Ordner einmal, bevor er läuft, und lösch alles nach 90 Tagen")])]),
    "offer": ("DataExport: 480 EUR once, visit 3 December",
              [(OHL, [("", "480 EUR einmalig"), ("", "nächster Termin Donnerstag 3.12.")])]),
    "net_lift": ("The lift reaches only srv-fls: orders and files",
                 [(NET, [("Netz!C2", "ja, Aufträge und Dateifreigabe"), ("Netz!C3", "nein")])]),
    "net_pcs": ("srv-fls may read files on the three PCs",
                [(NET, [("Netz!C4", "ja, Dateifreigabe lesen")])]),
    "net_office": ("The office may read files on srv-fls",
                   [(NET, [("Netz!C5", "ja, Dateifreigabe lesen")])]),
    "hourly": ("DataExport writes to you every 60 minutes",
               [(MAN, [("", "alle 60 Minuten zusätzlich in eine Netzfreigabe des Betreibers")])]),
    "version": ("Your version 3.2 is new enough",
                [(OHL, [("", "bei Ihnen läuft Version 3.2, das passt")])]),
    "seven": ("The lift keeps seven days, sends them later",
              [(MAN, [("9.4", "hält LiftControl die Daten sieben Tage und liefert nach")])]),
    "job": ("Export at 02:00, 40 seconds, can be changed",
            [(FLS, [("", "Jede Nacht um 02:00"), ("", "40 Sekunden"), ("", "Takt lässt sich … ändern")])]),
    "march": ("A big query stopped the FLS for 20 minutes",
              [(FLS, [("", "im März 2025 stand das FLS deshalb zwanzig Minuten")])]),
    "weekfile": ("Each PC keeps one file a week in D:\\Listen",
                 [(NET, [("Rechner!D3-D5", "D:\\Listen, eine Datei je Woche")])]),
    "warranty": ("The laser's warranty forbids other software",
                 [(NET, [("Rechner!F3", "Garantie … keine fremde Software installieren")])]),
    "others": ("Password refused, other ways cost more",
               [(OHL, [("", "geben wir nicht heraus"), ("", "1.900 EUR im Jahr"), ("", "etwa 14.000 EUR")])]),
    "noname": ("The files name roles, no people",
               [("Both mails, " + FLS, [("", "Betriebsrat"), ("", "Service"), ("", "zwei Leuten")])]),
    "personal": ("Rückmeldungen holds personnel numbers, and good and scrap counts",
                 [(FLS, [("", "Die Tabelle Rückmeldungen enthält die Personalnummer")]), (S_FB, [("first line", "Gut;Ausschuss;Personal")])]),
    "nosample": ("No sample from KANT2 and SCHWEISS1",
                 [(SAMPLES, [])]),
    "names": ("One cassette, three names; one place, two; ST02 and ST03 stand only in the lift's log",
              [(NOTE, [("", "(117, K117, LHM=0117)"), ("", "(LASER1, ST01)")]), (S_LI, [("", "ST01"), ("", "ST02"), ("", "ST03")])]),
    "clock": ("Lift clock set by hand, the PCs follow srv-fls",
              [(NET, [("Rechner!E6", "von Hand gestellt"), ("Rechner!E3-E5", "srv-fls")])]),
    "ntp": ("The technician sets the time server",
            [(OHL, [("", "Den Zeitserver stellt er dabei gleich ein")])]),
    "slow": ("Lift about 4 minutes slow: order sent 58 s before start (FLS), received 300 s before (lift)",
             [(S_TA, [("23.11., TA-49126:", "=Gesendet 06:28:32"), ("", "=Start ab 06:29:30")]), (S_LI, [("24.11., ID=49474:", "=AUFTRAG_EIN 06:01:30"), ("", "=START 06:06:30")])]),
    "wait": ("On Tuesday the lift's list took 3 h 55",
             [(NOTE, [("", "Am Dienstag hat es vier Stunden gedauert"), ("", "3 h 55")])]),
    "years": ("It has to run in two years, and without you",
              [(NOTE, [("", "auch in zwei Jahren noch laufen, wenn ich mal nicht da bin")])]),
    "retire": ("One of the two FLS people retires in 2027",
               [(FLS, [("", "Betreut von zwei Leuten, einer geht im Sommer 2027 in Rente")])]),
}

# ---------------------------------------------------------------- the plan
TITLE = "One folder for all hall lists, every hour"
SUB = "Plan by Claude for Jens, IT, ExtruRhein. Friday, 27 November 2026"
PILL = "Nothing is set up yet"

LEAD = ("Every hour, all lists land in one new folder on the server srv-fls. After 90 days they are deleted{council}. You buy one thing for it: an option "
        "for the lift, 480 EUR once{offer}. The rest runs with what you have. <b>Earliest start with all lists: Thursday, 3 December</b>, if "
        "everyone below has said yes. It has to be srv-fls: the lift may reach nothing else{net_lift}, srv-fls may read the three hall PCs{net_pcs}, "
        "and the office may read srv-fls{net_office}.")

LISTS = [
    ("Lift", "Ohlwein's option DataExport writes the log to srv-fls every 60 minutes{hourly}. Your version is new enough{version}. If srv-fls is out "
             "of reach, the lift keeps the data for seven days and sends it later{seven}."),
    ("FLS", "The nightly export job, 40 seconds long, runs every hour instead{job}. Test it by day first: a big query stopped the FLS for "
            "20 minutes in March 2025{march}. If the FLS gets slow, export only the transport orders."),
    ("The three PCs", "A new scheduled task on srv-fls fetches this week's file from D:\\Listen at the laser, press brake and welding "
                      "station{weekfile}. Nothing gets installed on the PCs; the laser's warranty forbids it{warranty}."),
    ("Not chosen", "Ohlwein keeps the lift's password. Remote access costs 1,900 EUR a year, OPC UA about 14,000 EUR{others}. Queries on the FLS database "
                   "by day are too risky{march}. Not checked: ready-made connectors; this session has no web search."),
]

YES_NOTE = "Your files name roles, no people{noname}. Please fill in the names."
YES = [
    ("Budget holder", 1, "480 EUR for DataExport{offer}. Without it, the lift's list took 3 h 55 on Tuesday{wait}."),
    ("Works council", 1, "The folder, shown once before it runs. Cassettes, places and times are fine. Personnel numbers are not, even if "
                         "encrypted{council}. Ask about good and scrap counts too{personal}."),
    ("The two FLS people", 2, "The hourly job in the shift, after a test they watch. The files hold no answer yet."),
    ("Your deputy", 1, "Taking over when you are away."),
]

RULES = [
    ("No personnel numbers", "The export holds them, in Rückmeldungen{personal}. So use a new folder, not \\\\srv-fls\\export, and drop the column "
                             "Personal. Check who in the office can open the export{net_office}. I have no sample from KANT2 and SCHWEISS1{nosample}: look into both."),
    ("One name", "Write K117 and LASER1, as the FLS does, beside the original. Are ST02 and ST03 your KANT2 and SCHWEISS1{names}?"),
    ("One clock", "The lift's clock is set by hand{clock}. The technician connects it to your time server{ntp}, but the network lets only orders and "
                  "files through{net_lift}: open NTP as well. By my estimate it was about 4 minutes slow on Tuesday{slow}."),
    ("In two years", "It has to run without you{years}. So the task has its own account, and an office PC checks the folder every hour. If a list is "
                     "over two hours old, it mails you and your deputy."),
]

STEPS = [
    ("Today", "Get the 480 EUR approved, order, book 3 December. Ask Ohlwein if the visit is included and if the lift must stop."),
    ("By Wed 2 Dec", "Set up folder, rights, time service and alarm. Test the FLS job. Show the works council the folder with Tuesday's lists."),
    ("Thu 3 Dec", "The technician notes how far off the clock is, sets it and switches on DataExport. The hourly run starts."),
    ("By summer 2027", "One of the two FLS people retires{retire}. Hand over the export job before that."),
]

COUNT = {10: "ten"}[len(TEXT)]
NOTE_EV = f"What has no number is my proposal. I read all {COUNT} files."


# ---------------------------------------------------------------- 1. look up every quote
def cells(place):
    """'Netz!C2-C5' -> ['Netz!C2', ..., 'Netz!C5']"""
    sheet, ref = place.split("!")
    if "-" not in ref:
        return [place]
    a, b = ref.split("-")
    return [f"{sheet}!{a[0]}{i}" for i in range(int(a[1:]), int(b[1:]) + 1)]


def check():
    bad = 0

    def say(ok, *what):
        nonlocal bad
        bad += not ok
        print("ok  " if ok else "MISS", "|", " | ".join(what))

    for key, (_, src) in E.items():
        for name, quotes in src:
            if name == SAMPLES:
                files = sorted(p.name for p in (ROOT / "Samples").iterdir())
                say(len(files) == 4 and not any("KANT2" in f or "SCHWEISS1" in f for f in files), key, "the folder holds " + ", ".join(files))
                continue
            line = ""
            for place, q in quotes:
                if name == NET:
                    for c in cells(place):
                        say(all(part.strip() in CELL[c] for part in q.split("…")), key, c, q)
                elif key == "slow":
                    if place:
                        lines = (ROOT / "Samples" / name).read_text().splitlines()
                        line = next(l for l in lines if place.rstrip(":").split()[-1] in l and l.count(place[:6]) and (name == S_TA or "AUFTRAG_EIN" in l))
                    say(q.split()[-1] in line, key, q, line)
                elif place == "first line":
                    say(q in (ROOT / "Samples" / name).read_text().splitlines()[0], key, name, q)
                elif key == "noname":
                    say(any(q in TEXT[n] for n in (WCO, OHL, FLS)), key, q)
                else:
                    say(all(part.strip() in TEXT[name] for part in q.split("…")), key, name, q)
    return bad


# ---------------------------------------------------------------- 2. number the statements
ORDER = []


def num(text):
    def one(m):
        k = m.group(1)
        if k not in E:
            sys.exit(f"unknown statement {k}")
        if k not in ORDER:
            ORDER.append(k)
        return f"<sup>{ORDER.index(k) + 1}</sup>"
    return re.sub(r"\{(\w+)\}", one, text)


def esc(s):
    return html.escape(s, quote=False)


# ---------------------------------------------------------------- 3. the table at the end
def evidence():
    out = []
    for i, k in enumerate(ORDER, 1):
        statement, src = E[k]
        files, words = [], []
        for name, quotes in src:
            files.append(esc(name))
            if name == SAMPLES:
                words.append("Four files: two from the FLS, one from LASER1, one from the lift")
            else:
                words.append(" · ".join((esc(p.replace("!", " ").replace("-", "–", 1) if name == NET else p) + " " if p else "") + (esc(q[1:]) if q[0] == "=" else f"“{esc(q)}”") for p, q in quotes))
        out.append(f'<tr><td class="n">{i}</td><td>{esc(statement)}</td><td>{"<br>".join(files)}</td><td>{"<br>".join(words)}</td></tr>')
    return "\n".join(out)


CSS = """
/* House look of the plugin. No web fonts: the page must print the same on a PC without internet. */
:root{--ink:#1A1D21;--paper:#F2F3F5;--paper-raised:#FFFFFF;--line:#D6D9DD;--accent:#1F5C8B;--warn:#8F5312;--warn-soft:#F7EBDA;
--font-body:Arial,"Liberation Sans",Helvetica,sans-serif}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#3A4149;--accent:#6BA8D4;--warn:#D9A15C;--warn-soft:#33271A}}
:root[data-theme="dark"]{--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#3A4149;--accent:#6BA8D4;--warn:#D9A15C;--warn-soft:#33271A}
@page{size:A4 portrait;margin:0}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:8.5pt/1.27 var(--font-body)}
.sheet{width:210mm;min-height:297mm;margin:6mm auto;padding:8mm 10mm 4mm;background:var(--paper-raised);border:1px solid var(--line)}
header{display:flex;justify-content:space-between;align-items:flex-start;gap:6mm;border-bottom:1.5pt solid var(--accent);padding-bottom:1.3mm;margin-bottom:1.6mm}
h1{font-size:14.5pt;line-height:1.15;margin:0 0 .4mm}
.pill{white-space:nowrap;background:var(--warn-soft);color:var(--warn);font-weight:700;padding:.8mm 2.2mm;border-radius:2px}
h2{font-size:9.4pt;line-height:1.2;margin:1.7mm 0 .4mm;color:var(--accent)}
h2 span{font-weight:400;font-size:8.5pt;color:var(--ink);padding-left:1mm}
p{margin:0}
table{border-collapse:collapse;width:100%}
td,th{text-align:left;vertical-align:top;padding:.44mm 1.6mm .44mm 0;border-top:.5pt solid var(--line)}
td:last-child,th:last-child{padding-right:0}
td.k{font-weight:700;width:31mm}
td.name{width:36mm;padding-right:4mm;white-space:nowrap}
td.name i{display:inline-block;height:3.5mm;width:32mm;border-bottom:.7pt solid var(--ink)}
td.name i:not(:only-child){width:15mm}
td.name i+i{margin-left:2mm}
sup{font-size:6.2pt;line-height:0;color:var(--accent);font-weight:700;padding-left:.2mm}
.ev{font-size:7.4pt;line-height:1.2}
.ev td,.ev th{padding:.26mm 1.6mm .26mm 0}
.ev .n{width:5.5mm;color:var(--accent);font-weight:700}
.ev td:nth-child(2){width:55mm}
.ev td:nth-child(3){width:47mm;white-space:nowrap}
@media print{:root,:root[data-theme="dark"],:root:not([data-theme="light"]){--ink:#000;--paper:#fff;--paper-raised:#fff;--line:#BFC4CA;--accent:#1F5C8B;--warn:#8F5312;--warn-soft:#F7EBDA}
body{background:#fff;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.sheet{margin:0;border:0;min-height:0}}
@media screen and (max-width:820px){.sheet{width:auto;min-height:0;margin:0;padding:16px;border:0}header{display:block}.pill{display:inline-block;margin-top:6px}
.scroll{overflow-x:auto}.ev{min-width:640px}body{font-size:11pt}.ev{font-size:9pt}h1{font-size:17pt}h2,h2 span{font-size:12pt}sup{font-size:8pt}td.k{width:26%}td.name{width:24%}}
"""


def rows(items):
    return "\n".join(f'<tr><td class="k">{esc(a)}</td><td>{num(b)}</td></tr>' for a, b in items)


def page():
    parts = [f'<header><div><h1>{esc(TITLE)}</h1><p>{esc(SUB)}</p></div><div class="pill">{esc(PILL)}</div></header>',
             f"<p>{num(LEAD)}</p>",
             f"<h2>How each list gets there</h2>\n<table>\n{rows(LISTS)}\n</table>",
             f"<h2>Who has to say yes, and to what <span>{num(YES_NOTE)}</span></h2>\n<table>"]
    for who, lines, what in YES:
        parts.append(f'<tr><td class="k">{esc(who)}</td><td class="name">{"<i></i>" * lines}</td><td>{num(what)}</td></tr>')
    parts += ["</table>",
              f"<h2>What the folder needs</h2>\n<table>\n{rows(RULES)}\n</table>",
              f"<h2>Steps</h2>\n<table>\n{rows(STEPS)}\n</table>"]
    unused = [k for k in E if k not in ORDER]
    if unused:
        sys.exit(f"statements without a place in the plan: {unused}")
    parts += [f'<h2>Where each statement comes from <span>{esc(NOTE_EV)}</span></h2>\n<div class="scroll"><table class="ev">',
              "<tr><th>No.</th><th>Statement</th><th>File</th><th>What stands there</th></tr>", evidence(), "</table></div>"]
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f"<title>{esc(TITLE)}</title>\n<style>{CSS}</style>\n</head>\n<body>\n<main class=\"sheet\">\n" + "\n".join(parts) + "\n</main>\n</body>\n</html>\n")


def words(s):
    return len(re.sub(r"<[^>]+>", " ", re.sub(r"<sup>.*?</sup>", "", s)).split())


if __name__ == "__main__":
    missing = check()
    print("quotes not found:", missing)
    if missing:
        sys.exit(1)
    doc = page()
    OUT.write_text(doc, encoding="utf-8")
    before, after = re.sub(r"<style>.*?</style>", " ", doc, flags=re.S).split("Where each statement comes from")
    print("statements with a source:", len(ORDER), "| words in the plan:", words(before), "| words in the table:", words(after))
    print("written:", OUT)
