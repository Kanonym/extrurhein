#!/usr/bin/env python3
"""One timeline out of all five files, a clock check BETWEEN the files, the searches in the
maintenance list that the breakdown-diagnosis skill asks for, and the figures block.

Reads only. Writes 02_timeline.json beside itself (the report and the checks read that file,
so no number is typed a second time).
Run:  python3 -I 02_timeline.py | tee 02_timeline.txt
"""
import collections
import datetime as dt
import json
import pathlib
import re

import openpyxl
import pdfplumber

ROOT = pathlib.Path("/srv/desk/m/Factory_files")
HERE = pathlib.Path(__file__).resolve().parent
CHAT = ROOT / "Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt"
FLS = ROOT / "IT/Aenderungen_FLS_2026.xlsx"
PCS = ROOT / "IT/Rechnerliste_Blech.xlsx"
WART = ROOT / "Maintenance/Wartungsliste_2026_Lift.xlsx"
SERV = ROOT / "Maintenance/Servicebericht_20261123.pdf"

NOW = dt.datetime(2026, 11, 24, 13, 40)          # given by the person in the message


def hm(minutes):
    m = int(minutes)
    return "%d h %02d min" % divmod(m, 60) if m >= 60 else "%d min" % m


def mins(a, b):
    return int((b - a).total_seconds() // 60)


# ---------------------------------------------------------------- 1. read the files
chat = []
for n, line in enumerate(CHAT.read_text(encoding="utf-8").splitlines(), 1):
    m = re.match(r"^\[(\d\d)\.(\d\d)\.(\d{4}) (\d\d):(\d\d)\] ([^:]+): (.*)$", line)
    if m:
        d, mo, y, h, mi = map(int, m.groups()[:5])
        chat.append({"line": n, "t": dt.datetime(y, mo, d, h, mi), "who": m.group(6), "text": m.group(7)})


def rows(path):
    ws = openpyxl.load_workbook(path).worksheets[0]
    it = ws.iter_rows(values_only=True)
    head = [str(c) for c in next(it)]
    return [dict(zip(head, ["" if c is None else str(c) for c in r]), _row=i) for i, r in enumerate(it, 2)]


fls, pcs, wart = rows(FLS), rows(PCS), rows(WART)
pcs_stand = [r for r in pcs if r["Platz"].startswith("Stand")]
pcs = [r for r in pcs if not r["Platz"].startswith("Stand")]

with pdfplumber.open(SERV) as pdf:
    serv_text = "\n".join(p.extract_text() for p in pdf.pages)
    serv_meta = pdf.metadata
    serv_pages = len(pdf.pages)
m = re.search(r"Datum (\d\d)\.(\d\d)\.(\d{4})", serv_text)
sd = dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
m = re.search(r"Zeit (\d\d):(\d\d) bis (\d\d):(\d\d)", serv_text)
a, b, c, d = map(int, m.groups())
swap_start, swap_end = dt.datetime.combine(sd, dt.time(a, b)), dt.datetime.combine(sd, dt.time(c, d))
print("1. READ")
print("   chat lines: %d | FLS changes: %d | computers: %d (%s) | maintenance rows: %d | service report pages: %d"
      % (len(chat), len(fls), len(pcs), pcs_stand[0]["Platz"], len(wart), serv_pages))
print("   service report text:\n      " + serv_text.replace("\n", "\n      "))

# ---------------------------------------------------------------- 2. do the clocks of the FILES agree?
print("\n2. CLOCK CHECK BETWEEN THE FILES (only files that are on one clock may be put in one order)")
c_lock = next(x for x in chat if "gesperrt" in x["text"])
c_free = next(x for x in chat if "läuft wieder" in x["text"])
mm = re.match(r"D:(\d{14})([+-])(\d\d)'(\d\d)'", serv_meta["CreationDate"])
pdf_utc = dt.datetime.strptime(mm.group(1), "%Y%m%d%H%M%S")
offset_guess = round(mins(pdf_utc, swap_end) / 60)
print("   start of the swap: service report %s, chat %s -> %+d min" % (swap_start.time(), c_lock["t"].time(), mins(swap_start, c_lock["t"])))
print("   end of the swap:   service report %s, chat %s -> %+d min" % (swap_end.time(), c_free["t"].time(), mins(swap_end, c_free["t"])))
print("   service report PDF was made at %s UTC, its own text ends at %s local -> local time = UTC%+d h"
      % (pdf_utc.time(), swap_end.time(), offset_guess))

# ---------------------------------------------------------------- 3. the events that decide the order
STOP = r"träge|[Ll]ift steht|schon wieder"
BACK = r"Rückstand"
lift_msgs = [x for x in chat if re.search(STOP, x["text"])]
back_msgs = [x for x in chat if re.search(BACK, x["text"])]
before = [x for x in lift_msgs if x["t"] < swap_start]
after = [x for x in lift_msgs if x["t"] > swap_end]
first = after[0]
upd = next(r for r in fls if r["Was"].startswith("FLS 4.18.2"))
ud = dt.datetime.strptime(upd["Datum"] + " " + upd["Uhrzeit"], "%d.%m.%y %H:%M")
ur = dt.datetime.combine(ud.date(), dt.time(*map(int, re.search(r"(\d\d):(\d\d)", upd["Neustart"]).groups())))
power = next(x for x in chat if "aus und ein" in x["text"])
after_power = next(x for x in after if x["t"] > power["t"])
clean = [x for x in chat if "noch mal geputzt" in x["text"]][0]
after_clean = next(x for x in after if x["t"] > clean["t"])
last = chat[-1]
e117a = next(x for x in chat if "Lift rot" in x["text"])
e117b = next(x for x in chat if "geht wieder" in x["text"])
backlog = back_msgs[0]

print("\n3. ORDER OF EVENTS")
print("   chat messages that match %r" % STOP)
print("      before the swap: %d" % len(before))
for x in after:
    print("      after the swap:  line %2d  %s  %s: %s" % (x["line"], x["t"], x["who"], x["text"]))
for x in back_msgs:
    print("   backlog message:    line %2d  %s  %s: %s" % (x["line"], x["t"], x["who"], x["text"]))
print("   swap            %s to %s = %s" % (swap_start, swap_end.time(), hm(mins(swap_start, swap_end))))
print("   first report    %s = %s after the swap" % (first["t"], hm(mins(swap_end, first["t"]))))
print("   FLS update      %s = %s after the first report; restart %s = %s after the first report"
      % (ud, hm(mins(first["t"], ud)), ur.time(), hm(mins(first["t"], ur))))
print("   backlog report  %s = %s before the update" % (backlog["t"], hm(mins(backlog["t"], ud))))
print("   lift off and on %s, next report %s = %s later" % (power["t"], after_power["t"].time(), hm(mins(power["t"], after_power["t"]))))
print("   barrier cleaned %s, next report %s = %s later" % (clean["t"], after_clean["t"].time(), hm(mins(clean["t"], after_clean["t"]))))
print("   last entry      %s = %s before now (%s)" % (last["t"], hm(mins(last["t"], NOW)), NOW))
print("   E-117 on 18.11.: red lamp %s, running again %s = %s" % (e117a["t"], e117b["t"].time(), hm(mins(e117a["t"], e117b["t"]))))
shifts = collections.Counter(x["who"] for x in after)
print("   reports after the swap by shift:", dict(shifts))

print("   Is 'first report before the update' safe against a wrong time zone in one file?")
robust = True
for shift in (-60, 0, 60):
    t = first["t"] + dt.timedelta(minutes=shift)
    ok = t < ud
    robust &= ok
    print("      chat clock %+d min -> first report %s, update %s -> first report comes first: %s" % (shift, t.time(), ud.time(), ok))

# the weak spot: the evening words are "sluggish" and "bending press waits", not "stands still"
word_stands = [x for x in after if re.search(r"[Ll]ift steht", x["text"])]
print("   WEAK SPOT: first message with the word 'steht' is %s, that is %s AFTER the update."
      % (word_stands[0]["t"], hm(mins(ud, word_stands[0]["t"]))))
print("   So 'not the update' rests on reading 19:42 (sluggish, press waits all the time, green lamp) as the same fault.")

# ---------------------------------------------------------------- 4. who gets the time from where
print("\n4. WHERE EACH COMPUTER GETS ITS TIME (list as of 02.11.2026 = BEFORE the swap)")
for r in pcs:
    print("   %-10s %-18s time from: %-10s access: %s" % (r["Platz"], r["Rechner"], r["Zeit von"], r["Zugang"]))
lift_pc = next(r for r in pcs if r["Platz"] == "LIFT")
others = [r for r in pcs if r["Platz"] != "LIFT"]
saved = re.search(r"1\. (.+)", serv_text).group(1)
restored = re.search(r"2\. (.+)", serv_text).group(1)
clock = re.search(r"3\. (.+)", serv_text).group(1)
test = re.search(r"6\. (.+)", serv_text).group(1)
print("   service report: saved    = %s" % saved)
print("                   restored = %s" % restored)
print("                   clock    = %s" % clock)
print("                   test     = %s" % test)
alltext = {"chat": "\n".join(x["text"] for x in chat), "service report": serv_text,
           "maintenance list": "\n".join(" ".join(str(v) for k, v in r.items() if k != "_row") for r in wart),
           "FLS changes": "\n".join(" ".join(str(v) for k, v in r.items() if k != "_row") for r in fls),
           "computer list": "\n".join(" ".join(str(v) for k, v in r.items() if k != "_row") for r in pcs)}
pat_clock = r"Uhrzeit|Hallenuhr|Zeitserver|Zeitquelle|geht (vor|nach)|NTP"
print("   search for the clock in all five files, pattern %r:" % pat_clock)
clock_hits = {}
for k, v in alltext.items():
    clock_hits[k] = [l for l in v.splitlines() if re.search(pat_clock, l)]
    print("      %-17s %d line(s) %s" % (k, len(clock_hits[k]), clock_hits[k] if k != "computer list" else ""))
ver_list = lift_pc["Programm"]                                   # only that one cell, not the year beside it
ver_serv = re.search(r"LiftControl [\d.]+\d", serv_text).group(0)
print("   program on the lift: computer list says %r (no version), service report says %r" % (ver_list, ver_serv))

# ---------------------------------------------------------------- 5. maintenance history: the searches
print("\n5. MAINTENANCE LIST")
assets = collections.Counter(r["Anlage"] for r in wart)
print("   query A, this asset (Anlage == 'Lift Pufferlager'): %d of %d rows" % (assets["Lift Pufferlager"], len(wart)))
sib = [r for r in wart if r["Anlage"] != "Lift Pufferlager"]
print("   query B, any other asset in the file (siblings of the same model): %d rows" % len(sib))
SYM = r"[Ss]teht|keine Störung|Ursache nicht gefunden"
sym = [r for r in wart if re.search(SYM, r["Was gemacht"] + " " + r["Bemerkung"])]
print("   query C, this symptom (%r): %d rows -> %s" % (SYM, len(sym), [(r["_row"], r["Datum"]) for r in sym]))
sym_before = [r for r in sym if dt.datetime.strptime(r["Datum"], "%d.%m.%y").date() < sd]
print("            of these before the swap: %d" % len(sym_before))
withrem = [r for r in wart if r["Bemerkung"]]
print("   coverage: %d of %d rows say what was done, %d of %d also carry a remark"
      % (sum(1 for r in wart if r["Was gemacht"]), len(wart), len(withrem), len(wart)))
tmpl = collections.defaultdict(list)
for r in wart:
    tmpl[(r["Was gemacht"] + " | " + r["Bemerkung"]).strip(" |")].append(r["Anlage"])
print("   template check (same text grouped): %d rows, %d different texts, largest group %d, assets per text: %s"
      % (len(wart), len(tmpl), max(len(v) for v in tmpl.values()), sorted({len(set(v)) for v in tmpl.values()})))
for r in wart:
    print("      row %d  %s  %s (%s, %s h) %s" % (r["_row"], r["Datum"], r["Was gemacht"], r["Wer"], r["Std."], "| " + r["Bemerkung"] if r["Bemerkung"] else ""))

# ---------------------------------------------------------------- 6. everything that changed in the two weeks before
print("\n6. WHAT CHANGED BEFORE THE FIRST REPORT (two weeks)")
changes = [
    ("12.11. 13:10", dt.datetime(2026, 11, 12, 13, 10), "FLS: new label format, goods receipt", "FLS changes, row 3"),
    ("17.11. 21:51", dt.datetime(2026, 11, 17, 21, 51), "New tool in bending press 2", "chat, line 4"),
    ("18.11. 10:14", dt.datetime(2026, 11, 18, 10, 14), "E-117, tray crooked on the fork, red lamp; stop at shelf place 2-11 straightened", "maintenance list, row 4; chat, lines 5 and 6"),
    ("19.11. 13:44", dt.datetime(2026, 11, 19, 13, 44), "Light barrier at the laser weak, reflector cleaned", "maintenance list, row 5; chat, line 7"),
    ("23.11.", dt.datetime(2026, 11, 23, 0, 0), "New colleague at the laser, still being trained (\"from Monday\", no time given)", "chat, line 8"),
    ("23.11. 15:42", swap_start, "Control PC of the lift replaced, clock set by hand", "service report; maintenance list, row 6"),
    ("23.11. 22:15", ud, "FLS 4.18.2, transport module", "FLS changes, row 4"),
]
for lab, t, what, src in changes:
    print("   %-13s %-6s first report | %s [%s]" % (lab, "before" if t < first["t"] else "AFTER", what, src))

# ---------------------------------------------------------------- 7. figures block
F = collections.OrderedDict()


def fig(key, label, value, source, query):
    F[key] = {"label": label, "value": str(value), "from": source, "query": query}


fig("swap_len", "Length of the PC swap", hm(mins(swap_start, swap_end)), "Service report", "Zeit 15:42 bis 17:20")
fig("first_after_swap", "End of swap to first report", hm(mins(swap_end, first["t"])), "Service report, chat line %d" % first["line"], "17:20 to first message after it that matches: %s" % STOP)
fig("upd_after_first", "First report to FLS update", hm(mins(first["t"], ud)), "Chat line %d, FLS changes row %d" % (first["line"], upd["_row"]), "19:42 to 22:15")
fig("backlog_before_upd", "Backlog message to FLS update", hm(mins(backlog["t"], ud)), "Chat line %d, FLS changes row %d" % (backlog["line"], upd["_row"]), "21:49 to 22:15")
fig("stops_after", "Messages about a slow or standing lift after the swap", "%d (late shift %d, early shift %d)" % (len(after), shifts["Schichtltg. Spät"], shifts["Schichtltg. Früh"]), "Chat lines " + ", ".join(str(x["line"]) for x in after), STOP)
fig("stops_before", "The same search before the swap", len(before), "Chat, 16.11. to 23.11. 15:42", STOP)
fig("sym_before", "Maintenance entries with this symptom before the swap", len(sym_before), "Maintenance list, 14.07. to 23.11.", SYM)
fig("power_to_next", "Lift switched off and on, to next report", hm(mins(power["t"], after_power["t"])), "Chat lines %d, %d" % (power["line"], after_power["line"]), "07:19 to 07:52")
fig("clean_to_next", "Light barrier cleaned, to next report", hm(mins(clean["t"], after_clean["t"])), "Chat lines %d, %d" % (clean["line"], after_clean["line"]), "08:41 to 09:31")
fig("gap_now", "Last entry in the files to now", hm(mins(last["t"], NOW)), "Chat line %d" % last["line"], "24.11. 09:31 to 13:40")
fig("wart_rows", "Maintenance entries on this lift", "%d of %d" % (assets["Lift Pufferlager"], len(wart)), "Maintenance list", "Anlage == Lift Pufferlager")
fig("sib_rows", "Entries on any other lift of this model", "%d, none in this file" % len(sib), "Maintenance list", "Anlage != Lift Pufferlager")
fig("rem_rows", "Entries that also carry a remark", "%d of %d" % (len(withrem), len(wart)), "Maintenance list", "Bemerkung not empty")
fig("sym_rows", "Entries that describe this symptom", "%d of %d (both 24.11.)" % (len(sym), len(wart)), "Maintenance list, rows " + ", ".join(str(r["_row"]) for r in sym), SYM)
fig("templates", "Template check: different texts among the entries", "%d of %d, so no stock phrases" % (len(tmpl), len(wart)), "Maintenance list", "grouped by exact text")
n_clock = sum(len(v) for v in clock_hits.values())
fig("clock_readings", "Readings of the lift's clock in the files", "0 (%d lines name a clock or the time server, none says what the lift shows)" % n_clock, "All 5 files", pat_clock)
fig("n_wart", "", assets["Lift Pufferlager"], "", "")
fig("n_after", "", len(after), "", "")
fig("n_late", "", shifts["Schichtltg. Spät"], "", "")
fig("n_early", "", shifts["Schichtltg. Früh"], "", "")
fig("files_clock", "Chat against service report (same swap)", "+%d min at the start, +%d min at the end" % (mins(swap_start, c_lock["t"]), mins(swap_end, c_free["t"])), "Chat lines %d, %d; service report" % (c_lock["line"], c_free["line"]), "15:42 / 15:47 and 17:20 / 17:22")
fig("timeserver", "Computers that take the time straight from the time server", "%d of %d; the lift took it from srv-fls" % (sum(r["Zeit von"] == "Zeitserver" for r in pcs), len(pcs)), "Computer list, 02.11.2026", "Zeit von == Zeitserver")
print("\n7. FIGURES BLOCK")
for k, v in F.items():
    if not v["label"]:
        continue                                                # parts of a figure above, used in sentences
    print("   %-58s %-46s [%s | %s]" % (v["label"], v["value"], v["from"], v["query"]))

out = {
    "now": NOW.isoformat(), "robust_to_one_hour": robust,
    "swap_start": swap_start.isoformat(), "swap_end": swap_end.isoformat(),
    "first": first["t"].isoformat(), "backlog": backlog["t"].isoformat(),
    "update": ud.isoformat(), "update_restart": ur.isoformat(),
    "last": last["t"].isoformat(), "utc_offset_h": offset_guess,
    "first_stands": word_stands[0]["t"].isoformat(),
    "upd_to_first_stands": hm(mins(ud, word_stands[0]["t"])),
    "figures": F,
    "chat": [{**x, "t": x["t"].isoformat()} for x in chat],
    "changes": [{"when": l, "before_first": t < first["t"], "what": w, "src": s} for l, t, w, s in changes],
    "service": {"saved": saved, "restored": restored, "clock": clock, "test": test},
    "pcs": pcs, "wart": wart, "fls": fls,
}
(HERE / "02_timeline.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("\nwritten: 02_timeline.json")
