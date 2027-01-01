"""Put both files on one timeline and print every figure that the answer uses.

Run again with:
    cd /srv/desk/s/scratch && python3 02_timeline_and_checks.py | tee 02_timeline_and_checks.txt

Writes figures.json beside it, so that the report takes its numbers from here
and none is typed by hand.
"""
import collections
import datetime as dt
import json
import pathlib
import re
import zoneinfo

import openpyxl

TZ = zoneinfo.ZoneInfo("Europe/Berlin")
BASE = pathlib.Path("/srv/desk/s/Factory_files")
XLSX = BASE / "Maintenance" / "Wartungsliste_2026_Lift.xlsx"
CHAT = BASE / "Shift leaders" / "Teams-Export_Schichtuebergabe_Blech.txt"
NOW = dt.datetime(2026, 11, 24, 13, 40, tzinfo=TZ)          # from the person's message

# --- read -------------------------------------------------------------------
chat = []
for n, line in enumerate(CHAT.read_text(encoding="utf-8-sig").splitlines(), 1):
    m = re.match(r"\[(\d\d)\.(\d\d)\.(\d{4}) (\d\d):(\d\d)\] ([^:]+): (.*)$", line)
    if m:
        d, mo, y, h, mi = map(int, m.groups()[:5])
        chat.append({"line": n, "t": dt.datetime(y, mo, d, h, mi, tzinfo=TZ), "who": m.group(6), "text": m.group(7)})

ws = openpyxl.load_workbook(XLSX).active
head = [c.value for c in ws[1]]
rows = []
for r in range(2, ws.max_row + 1):
    v = dict(zip(head, [c.value for c in ws[r]]))
    v["row"] = r
    v["date"] = dt.datetime.strptime(v["Datum"], "%d.%m.%y").date()
    rows.append(v)

F = {}


def show(key, value, how):
    F[key] = {"value": value, "how": how}
    print("  %-46s %-34s %s" % (key, value, how))


def at(date, hhmm):
    """The chat message with that time stamp (must be exactly one or more, first is returned)."""
    h, m = map(int, hhmm.split(":"))
    hit = [c for c in chat if c["t"].date() == date and (c["t"].hour, c["t"].minute) == (h, m)]
    assert hit, (date, hhmm)
    return hit[0]


def hm(minutes):
    return "%d h %02d min" % (minutes // 60, minutes % 60)


MON, TUE, WED = dt.date(2026, 11, 23), dt.date(2026, 11, 24), dt.date(2026, 11, 18)

# --- 1. what the two files cover -------------------------------------------
print("1. WHAT THE FILES COVER")
show("chat_messages", len(chat), "lines with a time stamp in the chat export")
show("chat_first", chat[0]["t"].strftime("%a %d %b %Y %H:%M"), "first message")
show("chat_last", chat[-1]["t"].strftime("%a %d %b %Y %H:%M"), "last message")
gap = int((NOW - chat[-1]["t"]).total_seconds() // 60)
show("gap_last_message_to_now", hm(gap), "13:40 today minus last message")
wbp = openpyxl.load_workbook(XLSX).properties
show("list_saved", wbp.modified.strftime("%d %b %Y %H:%M"), "file property 'modified' of the workbook")
show("list_rows", len(rows), "data rows in the list, sheet 'Lift'")
show("list_first", rows[0]["date"].strftime("%d %b %Y"), "first row")
show("list_last", rows[-1]["date"].strftime("%d %b %Y"), "last row")
show("list_machines", sorted({r["Anlage"] for r in rows}), "distinct values in column 'Anlage'")
show("list_has_clock_times", any(re.search(r"\d\d:\d\d", str(v)) for r in rows for v in r.values()),
     "any hh:mm in any cell of the list (dates only if False)")
show("list_has_job_numbers", any("nr" in str(h).lower() or "auftrag" in str(h).lower() for h in head),
     "a column for a job number (columns: %s)" % ", ".join(head))

# --- 2. template check and coverage of notes (skill, step 3) ---------------
print("\n2. NOTES IN THE MAINTENANCE LIST")
groups = collections.defaultdict(set)
for r in rows:
    groups[(r["Was gemacht"], r["Bemerkung"])].add(r["Anlage"])
show("distinct_notes", len(groups), "rows grouped by exact text of 'Was gemacht' + 'Bemerkung'")
show("notes_on_more_than_one_machine", sum(len(a) > 1 for a in groups.values()), "template check: same text on several machines")
show("rows_with_remark", sum(bool(r["Bemerkung"]) for r in rows), "rows with something in 'Bemerkung'")

# --- 3. do the two sources agree on the events that are in both? -----------
print("\n3. DO THE TWO FILES AGREE?")
locked, back = at(MON, "15:47"), at(MON, "17:22")
swap_min = int((back["t"] - locked["t"]).total_seconds() // 60)
swap_row = next(r for r in rows if "Steuerungs-PC" in r["Was gemacht"])
show("swap_window_chat", "%s to %s = %s" % (locked["t"].strftime("%H:%M"), back["t"].strftime("%H:%M"), hm(swap_min)),
     "chat: 'gesperrt' to 'laeuft wieder'")
show("swap_hours_list", swap_row["Std."] + " h", "list row %d, %s, %s" % (swap_row["row"], swap_row["Datum"], swap_row["Wer"]))
red, ok = at(WED, "10:14"), at(WED, "10:35")
show("red_lamp_window_chat", "%s to %s = %d min" % (red["t"].strftime("%H:%M"), ok["t"].strftime("%H:%M"),
     (ok["t"] - red["t"]).total_seconds() // 60), "chat, 18 Nov; list row 4 says 0,5 h, same day")

# --- 4. before and after the swap ------------------------------------------
print("\n4. BEFORE AND AFTER THE SWAP")
first = at(MON, "19:42")
show("handback_to_first_complaint", hm(int((first["t"] - back["t"]).total_seconds() // 60)), "19:42 minus 17:22 on Monday")
WORDS = r"\bsteht\b|tr[aä]ge|wartet|warten|schon wieder"
hits = [c for c in chat if re.search(WORDS, c["text"], re.I)]
before = [c for c in hits if c["t"] < locked["t"]]
after = [c for c in hits if c["t"] >= back["t"]]
show("search_words", WORDS, "words for standing, slow, waiting, again")
show("messages_before_swap", sum(c["t"] < locked["t"] for c in chat), "messages before 15:47 on 23 Nov")
show("hits_before_swap", len(before), "of these, messages with one of the search words: %s" % [c["line"] for c in before])
show("hits_after_swap", len(after), "messages at %s" % [c["t"].strftime("%a %H:%M") for c in after])
listwords = [r["row"] for r in rows if re.search(r"steht|Stillstand|keine St[oö]rung", r["Was gemacht"] + " " + (r["Bemerkung"] or ""), re.I)]
show("list_rows_standing_without_fault", listwords, "rows with 'steht', 'Stillstand' or 'keine Stoerung' (2 to 8 exist)")
stands = [c for c in chat if c["t"].date() == TUE and re.search(r"Lift steht|schon wieder", c["text"])]
show("standstills_written_down_today", len(stands), "messages on 24 Nov: %s" % [c["t"].strftime("%H:%M") for c in stands])
gaps = [int((b["t"] - a["t"]).total_seconds() // 60) for a, b in zip(stands, stands[1:])]
show("minutes_between_them", gaps, "message times, not the start of the standstill; no end time is given")
withplace = [c for c in stands if re.search(r"Laser|Kantbank|Schwei|Fach", c["text"], re.I)]
show("standstills_with_a_place", len(withplace), "messages at %s name a station" % [c["t"].strftime("%H:%M") for c in withplace])
show("lamp_mentioned_since_swap", ["%s %s" % (c["t"].strftime("%a %H:%M"), c["text"]) for c in chat if c["t"] >= back["t"] and re.search("gr[uü]n", c["text"], re.I)],
     "every message since 17:22 that gives the colour")
show("red_since_swap", sum(bool(re.search(r"\brot", c["text"], re.I)) and "?" not in c["text"] for c in chat if c["t"] >= back["t"]),
     "messages since 17:22 that report red (the question at 19:44 is not a report)")

# --- 5. light barrier and restart: what came after -------------------------
print("\n5. WHAT WAS TRIED, AND WHAT CAME AFTER")
show("restart_to_next_stop", hm(int((at(TUE, "07:52")["t"] - at(TUE, "07:19")["t"]).total_seconds() // 60)),
     "07:52 'hat nix gebracht, schon wieder' minus 07:19 'aus und ein gemacht'")
show("cleaning_to_next_stop", hm(int((at(TUE, "09:31")["t"] - at(TUE, "08:41")["t"]).total_seconds() // 60)),
     "09:31 'steht wieder' minus 08:41 'noch mal geputzt'")
show("maker_called_to_now", hm(int((NOW - at(TUE, "07:10")["t"]).total_seconds() // 60)), "13:40 minus 07:10; no call back in the files")
show("days_cleaning_to_swap", (MON - dt.date(2026, 11, 19)).days, "19 Nov (first cleaning) to 23 Nov")

# --- 6. when do the shifts hand over? ---------------------------------------
print("\n6. SHIFTS (only inferred from who writes when)")
for name in ("Früh", "Spät"):
    t = sorted(c["t"].strftime("%H:%M") for c in chat if c["who"].endswith(name))
    show("writes_%s" % ("early" if name == "Früh" else "late"), "%s to %s" % (t[0], t[-1]), "%d messages" % len(t))
hand_e = [c["t"].strftime("%H:%M") for c in chat if c["who"].endswith("Früh") and 13 <= c["t"].hour < 15]
hand_l = [c["t"].strftime("%H:%M") for c in chat if c["who"].endswith("Spät") and c["t"].hour >= 21]
show("handover_early_to_late", "%s to %s" % (min(hand_e), max(hand_e)), "early shift's last message of the day, %d days" % len(hand_e))
show("handover_late", "%s to %s" % (min(hand_l), max(hand_l)), "late shift's last message of the day, %d days" % len(hand_l))
show("shifts_that_report_it", sorted({c["who"] for c in after}), "who wrote the messages with the search words after the swap")

# --- 7. what the files refer to but do not contain --------------------------
print("\n7. NAMED IN THE FILES, NOT IN THE FOLDER")
have = [str(p.relative_to(BASE)) for p in BASE.rglob("*") if p.is_file() and "results" not in p.parts]
show("files_in_folder", len(have), have)
show("report_named_in_list", swap_row["Bemerkung"], "list row %d; no such file in the folder" % swap_row["row"])
for word, label in (("E-117", "fault code"), ("Ohlwein", "lift maker"), ("IP|Netz|Server|Firewall|Uhrzeit|Version", "IT words"),
                    ("quittier|freigeb|freigabe|Taste|Knopf", "release by hand"), ("alte[rn]? (PC|Rechner)", "old computer")):
    h = [c["line"] for c in chat if re.search(word, c["text"])] + ["row %d" % r["row"] for r in rows
         if re.search(word, " ".join(str(x) for x in r.values()))]
    show("mentions_" + label.replace(" ", "_"), len(h), "%s: %s" % (word, h))

# --- timeline ----------------------------------------------------------------
print("\n8. ONE TIMELINE (list rows have a date only)")
tl = [(c["t"].date(), c["t"].strftime("%H:%M"), "chat line %d" % c["line"], c["who"], c["text"]) for c in chat]
tl += [(r["date"], "  -  ", "list row %d" % r["row"], r["Wer"], r["Was gemacht"] + (" | " + r["Bemerkung"] if r["Bemerkung"] else "") + " | %s h" % r["Std."])
       for r in rows]
for d, t, src, who, text in sorted(tl, key=lambda x: (x[0], x[1].strip() == "-", x[1])):
    print("  %s %s  %-13s %-18s %s" % (d.strftime("%a %d.%m."), t, src, who, text))

json.dump(F, open(pathlib.Path(__file__).with_name("figures.json"), "w"), ensure_ascii=False, indent=1, default=str)
