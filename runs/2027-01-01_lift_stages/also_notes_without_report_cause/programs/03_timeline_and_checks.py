"""Puts the four sources on one timeline and runs every check the diagnosis rests on.
Reads /srv/desk/r/Factory_files only. Writes figures.json beside this file, which the report
program reads, so that no number is typed by hand later.

Run:  python3 03_timeline_and_checks.py | tee 03_timeline_and_checks.txt
"""
import json, pathlib, re
from collections import defaultdict
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import openpyxl

ROOT = pathlib.Path("/srv/desk/r/Factory_files")
HERE = pathlib.Path(__file__).resolve().parent
TZ = ZoneInfo("Europe/Berlin")            # assumption: all sources write local German time
NOW = datetime(2026, 11, 24, 13, 40, tzinfo=TZ)   # given by the person

FILES = {
    "fls": ROOT / "IT" / "Aenderungen_FLS_2026.xlsx",
    "pcs": ROOT / "IT" / "Rechnerliste_Blech.xlsx",
    "mnt": ROOT / "Maintenance" / "Wartungsliste_2026_Lift.xlsx",
    "chat": ROOT / "Shift leaders" / "Teams-Export_Schichtuebergabe_Blech.txt",
}


def head(t):
    print("\n" + "=" * 100 + "\n" + t + "\n" + "=" * 100)


def hm(td):
    m = int(round(td.total_seconds() / 60))
    return m, f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"


def rows(path):
    ws = openpyxl.load_workbook(path).worksheets[0]
    it = list(ws.iter_rows(values_only=True))
    cols = [str(c) for c in it[0]]
    return [dict(zip(cols, r), _row=i) for i, r in enumerate(it[1:], 2)]


# ---------------------------------------------------------------- read
fls, pcs, mnt = rows(FILES["fls"]), rows(FILES["pcs"]), rows(FILES["mnt"])
stand = next(r["Platz"] for r in pcs if str(r["Platz"]).startswith("Stand"))
pcs = [r for r in pcs if r["Rechner"]]
list_date = datetime.strptime(stand.split(":")[1].strip(), "%d.%m.%Y").replace(tzinfo=TZ)
chat = []
for ln, line in enumerate(FILES["chat"].read_text(encoding="utf-8-sig").splitlines(), 1):
    m = re.match(r"\[(\d\d\.\d\d\.\d{4} \d\d:\d\d)\] ([^:]+): (.*)", line)
    if m:
        chat.append({"t": datetime.strptime(m[1], "%d.%m.%Y %H:%M").replace(tzinfo=TZ),
                     "who": m[2], "text": m[3], "line": ln})

F = {}          # figures: name -> value, shown in the report
B = []          # figures block rows: (figure, value, computed from, filter)


def fig(key, label, value, source, query):
    F[key] = value
    B.append((label, str(value), source, query))


def at(text):                       # one chat message by a piece of its text
    hit = [c for c in chat if text in c["text"]]
    assert len(hit) == 1, (text, len(hit))
    return hit[0]


# ---------------------------------------------------------------- 1 sources
head("1  WHAT IS IN THE FOLDER, AND HOW FRESH IT IS")
given = [p for p in sorted(ROOT.rglob("*")) if p.is_file()
         and p.relative_to(ROOT).parts[0] not in ("results", "plant-setup")]
for p in given:
    print("  ", p.relative_to(ROOT))
fig("n_files", "Files in the folder", len(given), "whole folder listed", "all files except results/")
report_files = [p for p in given if re.search(r"bericht|ohlwein|service|lift.?control|log|protokoll", p.name, re.I)]
fig("n_report", "Visit report or log file in the folder", f"{len(report_files)} (folder listed completely)",
    "whole folder listed", "file name has Bericht, Ohlwein, Service, LiftControl, Log or Protokoll")
last = chat[-1]["t"]
mins, txt = hm(NOW - last)
fig("data_gap", "Last entry of all files until now", f"{last:%H:%M} to {NOW:%H:%M} = {txt}", "Teams export", "newest message")
days_old_at_swap = (datetime(2026, 11, 23, tzinfo=TZ).date() - list_date.date()).days
fig("list_age", "Age of the computer list on the day of the swap", f"{days_old_at_swap} days", "computer list", "'Stand: 02.11.2026' to 23.11.2026")
print("  computer list:", stand, "| maintenance list: last entry", mnt[-1]["Datum"], "(no time of day) | FLS list: last entry",
      fls[-1]["Datum"], fls[-1]["Uhrzeit"], "| chat:", f"{chat[0]['t']:%d.%m.%Y %H:%M} to {last:%d.%m.%Y %H:%M}")
fig("n_chat", "Messages in the Teams export", len(chat), "Teams export", "all lines with a time stamp")
fig("chat_from", "Teams export starts", f"{chat[0]['t']:%d %b %Y, %H:%M}", "Teams export", "oldest message")

# ---------------------------------------------------------------- 2 timeline
head("2  ONE TIMELINE (chat and FLS list carry a time; the maintenance list has only the day)")
ev = [{"t": c["t"], "src": "chat", "who": c["who"], "text": c["text"], "ref": f"line {c['line']}"} for c in chat]
for r in fls:
    t = datetime.strptime(r["Datum"] + " " + r["Uhrzeit"], "%d.%m.%y %H:%M").replace(tzinfo=TZ)
    ev.append({"t": t, "src": "FLS list", "who": "IT", "text": f"{r['Was']} | Neustart: {r['Neustart']} | {r['Bemerkung'] or ''}", "ref": f"row {r['_row']}"})
for e in sorted(ev, key=lambda e: e["t"]):
    print(f"  {e['t']:%a %d.%m.%Y %H:%M}  {e['src']:<9} {e['who']:<19} {e['text']}  [{e['ref']}]")
print("\n  maintenance list (day only):")
for r in mnt:
    print(f"  {datetime.strptime(r['Datum'], '%d.%m.%y'):%a} {r['Datum']}  {r['Wer']:<12} {r['Std.']:>4} h  {r['Was gemacht']} | {r['Bemerkung'] or '-'}  [row {r['_row']}]")

# ---------------------------------------------------------------- 3 clocks of the sources
head("3  DO THE SOURCES AGREE ABOUT TIME? Same event seen in two sources")
locked, runs = at("Lift ist gesperrt")["t"], at("lift läuft wieder")["t"]
swap = next(r for r in mnt if "Steuerungs-PC getauscht" in r["Was gemacht"])
m1, s1 = hm(runs - locked)
m2 = float(swap["Std."].replace(",", ".")) * 60
print(f"  computer swap   : chat locked {locked:%d.%m. %H:%M} -> runs {runs:%H:%M} = {m1} min | maintenance list {swap['Datum']}, {swap['Std.']} h = {m2:.0f} min")
red, ok = at("Lift rot")["t"], at("geht wieder")["t"]
m3, _ = hm(ok - red)
e117 = next(r for r in mnt if "E-117" in r["Was gemacht"])
print(f"  red lamp, E-117 : chat {red:%d.%m. %H:%M} -> {ok:%H:%M} = {m3} min | maintenance list {e117['Datum']}, {e117['Std.']} h")
upd_row = fls[-1]
update = datetime.strptime(upd_row["Datum"] + " " + upd_row["Uhrzeit"], "%d.%m.%y %H:%M").replace(tzinfo=TZ)
restart = update.replace(hour=int(upd_row["Neustart"][-5:-3]), minute=int(upd_row["Neustart"][-2:]))
print(f"  FLS update      : FLS list {update:%d.%m. %H:%M}, restart {restart:%H:%M} | chat {at('update von gestern abend')['t']:%d.%m. %H:%M}: 'update von gestern abend'")
fig("lock_min", "Lift locked for the swap (chat)", f"{locked:%H:%M} to {runs:%H:%M} = {m1} min", "Teams export", "'Lift ist gesperrt' to 'lift läuft wieder'")
fig("lock_list", "Same job in the maintenance list", f"{swap['Std.'].replace(',', '.')} h = {m2:.0f} min", "maintenance list, row %d" % swap["_row"], "column Std.")

# ---------------------------------------------------------------- 4 order of events
head("4  ORDER OF EVENTS ON 23 NOVEMBER")
first = at("irgendwie träge")["t"]
second = at("Rückstand am Schweißplatz")["t"]
morning = at("Lift steht und die Kassette liegt am Laser")["t"]
_, a = hm(first - runs); _, b = hm(update - first); _, c = hm(restart - first)
print(f"  lift runs again with the new computer  {runs:%H:%M}")
print(f"  first complaint, lamp green            {first:%H:%M}   = {a} after the swap")
print(f"  second complaint, backlog              {second:%H:%M}")
print(f"  FLS update                             {update:%H:%M}   = {b} AFTER the first complaint; restart {restart:%H:%M} = {c} after it")
fig("swap_to_first", "New computer running to first complaint", f"{runs:%H:%M} to {first:%H:%M} = {a}", "Teams export", "'lift läuft wieder' to 'irgendwie träge'")
fig("first_to_update", "First complaint to FLS update", f"{first:%H:%M} to {update:%H:%M} = {b}", "Teams export, FLS change list", "first complaint to row 4, Uhrzeit")
fig("first_to_restart", "First complaint to FLS restart", f"{first:%H:%M} to {restart:%H:%M} = {c}", "Teams export, FLS change list", "first complaint to row 4, Neustart")
_, h2 = hm(update - locked)
fig("two_changes", "Start of the swap to the FLS update", f"{locked:%H:%M} to {update:%H:%M} = {h2}", "Teams export, FLS change list", "'Lift ist gesperrt' to row 4, Uhrzeit")
fig("red_min", "Red lamp on 18 November until it ran again", f"{red:%H:%M} to {ok:%H:%M} = {m3} min", "Teams export", "'Lift rot' to 'geht wieder'")
between = [x for x in chat if runs < x["t"] < update and re.search(r"träge|wartet|Rückstand", x["text"])]
fig("n_between", "Complaints after the swap and before the update",
    f"{len(between)} ({', '.join(f'{x["t"]:%H:%M}' for x in between)})", "Teams export", "träge, wartet or Rückstand, 17:22 to 22:15")
after = [x for x in chat if x["t"] > restart and re.search(r"steht|schon wieder", x["text"])]
fig("n_after", "Messages 'stands' or 'again' after the update",
    f"{len(after)} ({', '.join(f'{x["t"]:%H:%M}' for x in after)})", "Teams export", "steht or schon wieder, after 22:31")

# ---------------------------------------------------------------- 5 was it there before the swap?
head("5  WAS THE SAME TROUBLE THERE BEFORE THE SWAP?")
SYM = r"\b(steht|stehen|träge|wartet|warten|Rückstand|grün)\b"
hits = [c for c in chat if re.search(SYM, c["text"], re.I)]
for c in hits:
    print(f"  {'BEFORE' if c['t'] < locked else 'after '}  {c['t']:%d.%m. %H:%M}  {c['text']}")
before = [c for c in hits if c["t"] < locked]
fig("sym_before", "Same trouble in the chat before the swap", f"{len(before)} of {sum(c['t'] < locked for c in chat)} messages",
    "Teams export", "steht, träge, wartet, Rückstand, grün; before 23.11. 15:47")
mb = [r for r in mnt if re.search(r"steht|stillstand|zeitweise", r["Was gemacht"], re.I)]
mb_before = [r for r in mb if datetime.strptime(r["Datum"], "%d.%m.%y") < datetime(2026, 11, 23)]
fig("sym_before_mnt", "Same trouble in the maintenance list before the swap",
    f"{len(mb_before)} of {sum(datetime.strptime(r['Datum'], '%d.%m.%y') < datetime(2026, 11, 23) for r in mnt)} entries",
    "maintenance list", "steht, Stillstand, zeitweise; before 23.11.")

# ---------------------------------------------------------------- 6 maintenance notes
head("6  MAINTENANCE NOTES: template check and search for a sister lift")
groups = defaultdict(list)
for r in mnt:
    groups[(r["Was gemacht"], r["Bemerkung"])].append(r["Anlage"])
for (w, bm), assets in groups.items():
    print(f"  {len(assets)}x on {len(set(assets))} machine(s): {w} | {bm or '-'}")
same = [k for k, v in groups.items() if len(v) > 1]
fig("n_mnt", "Entries on the lift in the maintenance list", f"{len(mnt)} ({mnt[0]['Datum']} to {mnt[-1]['Datum']})", "maintenance list", "Anlage = 'Lift Pufferlager'")
fig("n_template", "Stock phrases among them (same text twice or more)", len(same), "maintenance list", "grouped by exact text")
fig("n_remark", "Entries with a useful text", f"{sum(bool(r['Was gemacht']) for r in mnt)} of {len(mnt)}; {sum(bool(r['Bemerkung']) for r in mnt)} also have a remark", "maintenance list", "columns Was gemacht, Bemerkung")
fig("n_sister", "Other machines in the list (sister lift)", len({r["Anlage"] for r in mnt}) - 1, "maintenance list", "Anlage other than 'Lift Pufferlager'")

# ---------------------------------------------------------------- 7 what was tried
head("7  WHAT WAS TRIED, AND DID THE TROUBLE COME BACK?")
off, again = at("Lift mal aus und ein")["t"], at("schon wieder")["t"]
clean, again2 = at("Lichtschranke noch mal geputzt")["t"], at("Lift steht wieder, alle warten")["t"]
_, d = hm(again - off); _, e = hm(again2 - clean)
print(f"  off and on {off:%H:%M} -> again {again:%H:%M} = {d}")
print(f"  light barrier cleaned (reported {clean:%H:%M}) -> stands again {again2:%H:%M} = {e}")
fig("off_again", "Switched off and on, until it was reported again", f"{off:%H:%M} to {again:%H:%M} = {d}", "Teams export", "'aus und ein' to 'schon wieder'")
fig("clean_again", "Light barrier cleaned, until the next report", f"{clean:%H:%M} to {again2:%H:%M} = {e}", "Teams export", "'noch mal geputzt' to 'Lift steht wieder'")
lengths = [c for c in chat if re.search(r"\d+\s*(min|minuten)", c["text"], re.I)]
fig("n_length", "Messages that say how many minutes the lift stood", f"{len(lengths)} (only 'nach paar Minuten', {morning:%H:%M})", "Teams export", "a number followed by min or Minuten")
fig("first_stand", "First message that says 'stands'", f"24 Nov, {morning:%H:%M}", "Teams export", "'Lift steht und die Kassette liegt am Laser'")
places = [c for c in chat if c["t"] > runs and re.search(r"liegt am (\w+)", c["text"])]
fig("n_place", "Messages that say where the tray was waiting", f"{len(places)} (laser, {places[0]['t']:%H:%M})", "Teams export", "'liegt am ...' after the swap")

# ---------------------------------------------------------------- 8 computers
head("8  WHERE DO THE COMPUTERS GET THEIR TIME FROM? (list of 2 November, before the swap)")
for r in pcs:
    print(f"  {r['Platz']:<10} {r['Rechner']:<20} {r['Programm']:<32} set up {r['Aufgestellt']}  time from {r['Zeit von']:<11} access {r['Zugang']}")
other = [r for r in pcs if r["Zeit von"] != "Zeitserver"]
lift, srv = next(r for r in pcs if r["Platz"] == "LIFT"), next(r for r in pcs if r["Platz"] == "Server")
fig("n_time_other", "Computers that do not use the time server", f"{len(other)} of {len(pcs)} ({', '.join(r['Platz'] for r in other)}, from {other[0]['Zeit von']})", "computer list", "Zeit von is not 'Zeitserver'")
only = [r for r in pcs if r["Zugang"] != "IT/OT"]
fig("n_access", "Computers that IT cannot open", f"{len(only)} of {len(pcs)} ({', '.join(r['Platz'] for r in only)}, '{only[0]['Zugang']}')", "computer list", "Zugang is not 'IT/OT'")
fig("years", "Set up: lift computer, FLS server", f"{lift['Aufgestellt']}, {srv['Aufgestellt']}", "computer list", "Aufgestellt, rows LIFT and Server")

# ---------------------------------------------------------------- 9 manufacturer, shifts, FLS version
head("9  MANUFACTURER, SHIFTS, FLS")
call = at("hersteller angerufen")["t"]
back = [c for c in chat if c["t"] > call and re.search(r"hersteller|ohlwein|techniker", c["text"], re.I)]
_, g = hm(NOW - call)
fig("call", "Call to the manufacturer until now", f"{call:%H:%M} to {NOW:%H:%M} = {g}", "Teams export", "'hersteller angerufen'")
fig("call_back", "Call back from the manufacturer in the files", f"{len(back)} (files end {last:%H:%M})", "Teams export", "Hersteller, Ohlwein or Techniker after 07:10")
hand = [c for c in chat if "Früh" in c["who"] and 13 <= c["t"].hour < 14]
fig("handover", "Early shift writes its handover at", f"{min(c['t'].strftime('%H:%M') for c in hand)} to {max(c['t'].strftime('%H:%M') for c in hand)} ({len(hand)} messages)", "Teams export", "Schichtltg. Früh, 13:00 to 14:00")
shifts = {c["who"].split()[-1] for c in between + after}
fig("shifts", "Shifts that report the trouble", f"{len(shifts)} ({', '.join(sorted(shifts))})", "Teams export", "who wrote the complaints")
fig("fls_versions", "FLS versions in the change list", " then ".join(re.search(r"FLS ([\d.]+)", r["Was"])[1] for r in fls if "FLS" in r["Was"]), "FLS change list", "column Was")
new = at("neuer Kollege am Laser")
monday = new["t"] + timedelta(days=7 - new["t"].weekday())
print(f"  {new['t']:%a %d.%m. %H:%M}: {new['text']}  -> that Monday is {monday:%d.%m.%Y}")
for d_ in ("20.11.2026", "23.11.2026", "24.11.2026"):
    print("  ", d_, datetime.strptime(d_, "%d.%m.%Y").strftime("%A"))

# ---------------------------------------------------------------- figures block
head("FIGURES BLOCK")
w = max(len(r[0]) for r in B)
for r in B:
    print(f"  {r[0]:<{w}} | {r[1]} | {r[2]} | {r[3]}")
T = {k: v.isoformat() for k, v in dict(now=NOW, locked=locked, runs=runs, first=first, second=second, update=update, restart=restart,
     morning=morning, off=off, again=again, clean=clean, again2=again2, call=call, last=last, suspect=at("update von gestern abend")["t"]).items()}
(HERE / "figures.json").write_text(json.dumps({"figures": F, "block": B, "times": T}, ensure_ascii=False, indent=1), encoding="utf-8")
print("\n  written: figures.json")
