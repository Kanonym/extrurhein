#!/usr/bin/env python3
"""Step 2: one timeline from the three files, the checks, and the figures block.

Run:  python3 02_timeline_and_figures.py | tee 02_timeline_and_figures.txt
Reads the three files, changes nothing. Also writes 02_timeline_and_figures.json,
which the report program (03) reads, so that no number is typed by hand there.
"""
import collections
import datetime as dt
import json
import pathlib
import re
import sys
from zoneinfo import ZoneInfo

import openpyxl
import pypdf

BASE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/srv/desk/u/Factory_files")
HERE = pathlib.Path(__file__).resolve().parent
TZ = ZoneInfo("Europe/Berlin")      # assumption: plant in Germany, no file names a time zone
NOW = dt.datetime(2026, 11, 24, 13, 40, tzinfo=TZ)   # from the person's message

XLSX = BASE / "Maintenance" / "Wartungsliste_2026_Lift.xlsx"
PDF = BASE / "Maintenance" / "Servicebericht_20261123.pdf"
CHAT = BASE / "Shift leaders" / "Teams-Export_Schichtuebergabe_Blech.txt"


def mins(a, b):
    return int((b - a).total_seconds() // 60)


def hm(m):
    return "%d h %02d min" % (m // 60, m % 60)


def head(t):
    print("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


figures = []


def fig(name, value, source, query):
    figures.append({"figure": name, "value": str(value), "source": source, "query": query})


# ---------------------------------------------------------------- read the chat
chat_text = CHAT.read_text(encoding="utf-8")
chat = []
for m in re.finditer(r"^\[(\d\d\.\d\d\.\d{4}) (\d\d:\d\d)\] ([^:]+): (.*?)\r?$", chat_text, re.M):
    t = dt.datetime.strptime(m.group(1) + " " + m.group(2), "%d.%m.%Y %H:%M").replace(tzinfo=TZ)
    chat.append({"t": t, "who": m.group(3), "text": m.group(4).strip()})
raw_lines = len(re.findall(r"^\[", chat_text, re.M))
assert raw_lines == len(chat), "a chat line was not parsed"

# ------------------------------------------------- read the service report (PDF)
rd = pypdf.PdfReader(str(PDF))
pdf_text = re.sub(r"\s+", " ", " ".join(p.extract_text() for p in rd.pages))
day = re.search(r"Datum (\d\d\.\d\d\.\d{4})", pdf_text).group(1)
a, b = re.search(r"Zeit (\d\d:\d\d) bis (\d\d:\d\d)", pdf_text).groups()
swap_start = dt.datetime.strptime(day + " " + a, "%d.%m.%Y %H:%M").replace(tzinfo=TZ)
swap_end = dt.datetime.strptime(day + " " + b, "%d.%m.%Y %H:%M").replace(tzinfo=TZ)
stamp = re.match(r"D:(\d{14})", rd.metadata["/CreationDate"]).group(1)
pdf_made = dt.datetime.strptime(stamp, "%Y%m%d%H%M%S").replace(tzinfo=dt.timezone.utc).astimezone(TZ)

# --------------------------------------------------------- read the maintenance list
ws = openpyxl.load_workbook(XLSX)["Lift"]
rows = []
it = ws.iter_rows(values_only=True)
hdr = next(it)
for n, r in enumerate(it, 2):
    rec = dict(zip(hdr, r))
    rec["row"] = n
    rec["d"] = dt.datetime.strptime(rec["Datum"], "%d.%m.%y").date()
    rows.append(rec)

# ------------------------------------------------------------------- the timeline
head("TIMELINE (three sources on one clock, Europe/Berlin)")
tl = [(c["t"], "chat", c["who"] + ": " + c["text"]) for c in chat]
tl += [(swap_start, "report", "Ohlwein starts: control PC is exchanged"),
       (swap_end, "report", "Ohlwein ends")]
for r in rows:
    tl.append((dt.datetime.combine(r["d"], dt.time(0, 0), TZ), "list row %d (no time)" % r["row"],
               "%s [%s, %s h] %s" % (r["Was gemacht"], r["Wer"], r["Std."], r["Bemerkung"] or "")))
for t, s, x in sorted(tl, key=lambda e: e[0]):
    print(t.strftime("%a %d.%m.%y %H:%M") if "no time" not in s else t.strftime("%a %d.%m.%y  --  "), "|", s, "|", x)

# ------------------------------------------ check 0: do the clocks of the sources agree
head("CHECK 0: do the sources agree on the time?")
c_lock = next(c for c in chat if "gesperrt" in c["text"])
c_free = next(c for c in chat if "läuft wieder" in c["text"] and c["t"] > swap_start)
print("lift locked : report %s, chat %s  -> %d min apart" % (swap_start.strftime("%H:%M"), c_lock["t"].strftime("%H:%M"), mins(swap_start, c_lock["t"])))
print("lift free   : report %s, chat %s  -> %d min apart" % (swap_end.strftime("%H:%M"), c_free["t"].strftime("%H:%M"), mins(swap_end, c_free["t"])))
print("PDF made    : %s local (from its own UTC stamp)" % pdf_made.strftime("%H:%M"))
print("-> good enough to put events in order. It does NOT test the hall clock:")
print("   nobody wrote down from which clock the technician took 15:42 and 17:20.")
fig("Difference between service report and chat, same two events", "%d and %d min" % (mins(swap_start, c_lock["t"]), mins(swap_end, c_free["t"])), "service report, chat", "start 15:42 / 'gesperrt' 15:47; end 17:20 / 'läuft wieder' 17:22")

# --------------------------------------------- check 1: stops before and after the swap
head("CHECK 1: reports of standing still or being slow, with no red lamp")
Q = re.compile(r"steht|träge|schon wieder", re.I)
RED = re.compile(r"\brot", re.I)
hits = [c for c in chat if Q.search(c["text"]) and not RED.search(c["text"])]
before = [c for c in hits if c["t"] < swap_start]
after = [c for c in hits if c["t"] >= swap_end]
print("filter: text has 'steht' or 'träge' or 'schon wieder', and not 'rot'")
for c in hits:
    print("  ", c["t"].strftime("%d.%m. %H:%M"), c["who"], "|", c["text"])
print("before the PC exchange:", len(before), "  after:", len(after))
first = after[0]
per = collections.Counter("Spät" if "Spät" in c["who"] else "Früh" for c in after)
print("per shift after:", dict(per))
fig("Chat messages read", "%d (%s to %s)" % (len(chat), chat[0]["t"].strftime("%d.%m. %H:%M"), chat[-1]["t"].strftime("%d.%m. %H:%M")), "chat", "every line that starts with [date time]")
fig("Reports of standing or slow with no red lamp, before the PC exchange", "%d (not mentioned in the chat)" % len(before), "chat", "'steht' or 'träge' or 'schon wieder', not 'rot', before 23.11. 15:42")
fig("Same reports after it", "%d (%s)" % (len(after), ", ".join(c["t"].strftime("%d.%m. %H:%M") for c in after)), "chat", "same filter, after 23.11. 17:20")
fig("Same reports by shift", ", ".join("%s %d" % kv for kv in per.items()), "chat", "writer of the message")
fig("PC exchange", "%s to %s, %s" % (swap_start.strftime("%H:%M"), swap_end.strftime("%H:%M"), hm(mins(swap_start, swap_end))), "service report", "field 'Zeit'")
fig("From 'lift runs again' to the first report", hm(mins(c_free["t"], first["t"])), "chat", "%s to %s" % (c_free["t"].strftime("%H:%M"), first["t"].strftime("%H:%M")))

# ------------------------------------------------ check 2: did the fixes change anything
head("CHECK 2: did anything that was tried help?")


def nxt(t):
    return next((c for c in hits if c["t"] > t), None)


sw = next(c for c in chat if "aus und ein" in c["text"])
cl = next(c for c in chat if "noch mal geputzt" in c["text"])
for label, c in (("switched off and on", sw), ("light barrier cleaned again", cl)):
    n = nxt(c["t"])
    print("%-28s %s  -> next report %s, %d min later" % (label, c["t"].strftime("%H:%M"), n["t"].strftime("%H:%M"), mins(c["t"], n["t"])))
    fig("Next report after: " + label, "%d min (%s to %s)" % (mins(c["t"], n["t"]), c["t"].strftime("%H:%M"), n["t"].strftime("%H:%M")), "chat", "first hit of the filter after that message")

# ------------------------------------------------------- check 3: the maintenance list
head("CHECK 3: maintenance list: this lift, sister machines, template text")
assets = collections.Counter(r["Anlage"] for r in rows)
print("rows:", len(rows), " machines in the list:", dict(assets))
print("sister machines of the same model in the list: %d (the file is for this lift only)" % (len(assets) - 1))
groups = collections.defaultdict(set)
for r in rows:
    groups[(r["Was gemacht"] or "").strip()].add(r["Anlage"])
dup = {k: v for k, v in groups.items() if sum(1 for r in rows if (r["Was gemacht"] or "").strip() == k) > 1}
print("different texts: %d of %d rows; texts used more than once: %d -> no template text" % (len(groups), len(rows), len(dup)))
with_note = [r for r in rows if r["Bemerkung"]]
print("rows with a remark: %d of %d" % (len(with_note), len(rows)))
lb = [r for r in rows if "Lichtschranke" in r["Was gemacht"]]
print("rows that name a light barrier:", [(r["Datum"], r["Was gemacht"], r["Bemerkung"]) for r in lb])
stand_before = [r for r in rows if re.search(r"steht", r["Was gemacht"], re.I) and r["d"] < swap_start.date()]
print("rows with 'steht' before the PC exchange:", len(stand_before))
fig("Maintenance entries for this lift in 2026", "%d (%s to %s)" % (len(rows), rows[0]["Datum"], rows[-1]["Datum"]), "maintenance list", "Anlage = 'Lift Pufferlager'")
fig("Entries with a remark", "%d of %d" % (len(with_note), len(rows)), "maintenance list", "column Bemerkung not empty")
fig("Same text on other machines (template check)", "%d" % len(dup), "maintenance list", "grouped by exact text of 'Was gemacht'")
fig("Sister machines of the same model", "0, not in the file", "maintenance list", "the list holds only this lift")
fig("Entries with 'steht' before the PC exchange", "%d" % len(stand_before), "maintenance list", "'steht' in 'Was gemacht', date before 23.11.26")

# ----------------------------------------------------- check 4: the red lamp on 18.11.
head("CHECK 4: the red lamp of 18 November is another fault")
r0 = next(c for c in chat if "Lift rot" in c["text"])
r1 = next(c for c in chat if c["t"] > r0["t"] and "geht wieder" in c["text"])
e117 = [r for r in rows if "E-117" in r["Was gemacht"]]
print("red from %s to %s = %d min; list: %s" % (r0["t"].strftime("%d.%m. %H:%M"), r1["t"].strftime("%H:%M"), mins(r0["t"], r1["t"]), e117[0]["Was gemacht"]))
fig("Red lamp E-117 on 18.11.", "%d min (%s to %s)" % (mins(r0["t"], r1["t"]), r0["t"].strftime("%H:%M"), r1["t"].strftime("%H:%M")), "chat, maintenance list", "'Lift rot' to 'geht wieder'")

# ------------------------------------ check 5: what the files say, and do not say, on clocks
head("CHECK 5: words searched in all three files")
list_text = " ".join(str(v) for r in rows for v in (r["Was gemacht"], r["Bemerkung"]) if v)
alltext = {"service report": pdf_text, "chat": chat_text, "maintenance list": list_text}
for label, rx, words in (
        ("clock / time setting", r"Hallenuhr|Uhrzeit|Zeitserver|NTP|synchron|Zeitzone", "Hallenuhr, Uhrzeit, Zeitserver, NTP, synchron, Zeitzone"),
        ("a measured clock difference", r"Minuten? (?:vor|nach)\b|geht (?:vor|nach)|Abweichung", "Abweichung, geht vor, geht nach, Minuten vor, Minuten nach"),
        ("manual mode", r"Handbetrieb", "Handbetrieb"),
        ("automatic mode", r"Automatik", "Automatik"),
        ("software version", r"LiftControl [\d.]+|Version", "LiftControl, Version"),
        ("only the FLS is released", r"nur die Verbindung zum FLS", "nur die Verbindung zum FLS"),
        ("an order with a time in it", r"Auftragszeit|Startzeit|Zeitstempel|Sollzeit", "Auftragszeit, Startzeit, Zeitstempel, Sollzeit")):
    found = [(k, m.group(0)) for k, t in alltext.items() for m in re.finditer(rx, t, re.I)]
    print("%-28s /%s/ -> %s" % (label, rx, found or "nothing"))
    if not found:
        fig("In the files about " + label, "nothing found", "all three files", "words searched: " + words)
saved_ = re.search(r"1\. (.*?)\. 2\.", pdf_text).group(1)
back_ = re.search(r"aufgespielt, (.*?)\. 3\.", pdf_text).group(1)
print("saved on Monday :", saved_)
print("loaded back     :", back_)

# ------------------------------------------------------------------ check 6: freshness
head("CHECK 6: how fresh are the files?")
gap = mins(chat[-1]["t"], NOW)
print("last chat message %s; now %s -> %s not covered" % (chat[-1]["t"].strftime("%d.%m. %H:%M"), NOW.strftime("%H:%M"), hm(gap)))
call = next(c for c in chat if "hersteller angerufen" in c["text"])
back = [c for c in chat if c["t"] > call["t"] and re.search(r"hersteller|ohlwein", c["text"], re.I)]
print("call to the manufacturer %s; later messages that name them: %d" % (call["t"].strftime("%H:%M"), len(back)))
fig("Time not covered by the files", "%s (%s to %s)" % (hm(gap), chat[-1]["t"].strftime("%H:%M"), NOW.strftime("%H:%M")), "chat", "last message to the time of the question")
fig("Call back from Ohlwein after 07:10", "none found", "chat", "'hersteller' or 'ohlwein' after 24.11. 07:10")
written = [c for c in hits if re.search(r"\d+\s*(min|minuten)", c["text"], re.I)]
print("reports that give the length of a stop in numbers:", len(written))
fig("Stops with a written start and end", "%d" % len(written), "chat", "a number of minutes in any of the reports")

# ------------------------------------------------------------------- the figures block
head("FIGURES BLOCK (everything the reply and the report quote)")
for f in figures:
    print("- %s: %s   [%s | %s]" % (f["figure"], f["value"], f["source"], f["query"]))

(HERE / "02_timeline_and_figures.json").write_text(json.dumps({
    "figures": figures,
    "first_report": first["t"].isoformat(), "first_text": first["text"],
    "first_shift": "Spät" if "Spät" in first["who"] else "Früh",
    "swap_start": swap_start.isoformat(), "swap_end": swap_end.isoformat(),
    "values": {
        "swap": "%s to %s" % (swap_start.strftime("%H:%M"), swap_end.strftime("%H:%M")),
        "reports_before": len(before), "reports_after": len(after),
        "report_times": [c["t"].strftime("%d.%m. %H:%M") for c in after],
        "first_gap": hm(mins(c_free["t"], first["t"])),
        "red": "%d minutes" % mins(r0["t"], r1["t"]),
        "switched": sw["t"].strftime("%H:%M"), "switched_next": nxt(sw["t"])["t"].strftime("%H:%M"),
        "cleaned": cl["t"].strftime("%H:%M"), "cleaned_next": nxt(cl["t"])["t"].strftime("%H:%M"),
        "not_covered": hm(gap), "last": chat[-1]["t"].strftime("%H:%M"), "now": NOW.strftime("%H:%M"),
        "call": call["t"].strftime("%H:%M"),
        "list_rows": len(rows), "list_notes": len(with_note), "chat_n": len(chat),
    },
}, ensure_ascii=False, indent=1), encoding="utf-8")
