#!/usr/bin/env python3
"""Step 7: write the Excel list. Values are carried as the files write them;
calculated columns are formulas (with the result stored beside the formula).
Run: python3 07_build_list.py | tee 07_build_list.txt
"""
import collections
import datetime as dt
import openpyxl
import xlsxwriter
from core import *
import notes_data as N
from rules import RULES

OUT = ROOT + "/results/Lift_transports_16-24_Nov_2026.xlsx"
J = join()
R = J["rows"]
chat = load_chat()

# ---------- notes placed beside transports, by time only -------------------------------------
seen = collections.Counter()
for c in chat:
    key = c["t"].strftime("%d.%m.%Y %H:%M")
    seen[key] += 1
    c["en"], c["shows"], c["verdict"], c["lift"] = N.CHAT[(key, seen[key])]
assert len(chat) == len(N.CHAT)


def window(r):
    """from: tray pushed out (return) or 'Start ab' (delivery); to: finished. Server / workplace clock."""
    a = t(r["o"]["Start ab"])
    if r["out"] and "out" in r["w"]:
        a = min(a, r["w"]["out"]["t"])
    return a, t(r["o"]["Fertig gemeldet"]) or NOW


for c in chat:
    c["ta"] = []
    if c["lift"]:
        lo, hi = c["t"] - dt.timedelta(minutes=5), c["t"] + dt.timedelta(seconds=59)
        for r in R:
            a, b = window(r)
            if a <= hi and b >= lo:
                c["ta"].append(r["o"]["Auftrag"])
beside = collections.defaultdict(list)
for c in chat:
    for a in c["ta"]:
        beside[a].append("Chat %s %s: %s" % (c["t"].strftime("%d.%m. %H:%M"), c["who"], c["text"]))
beside["TA-47954"].append("Wartungsliste 18.11.26 Kö: Rote Lampe, E-117: Kassette lag schief auf der Gabel, ausgerichtet; Anschlag am Fach 2-11 gerichtet (placed by fault number and shelf place)")

REMARK = {
    "TA-47954": "Fault E-117 on this trip: tray crooked on the fork (lift log 18.11.2026 10:12:07, acknowledged 10:34:24).",
    "TA-49356": "Tray lay waiting during the PC change.",
    "TA-49360": "Tray lay waiting during the PC change. Lift program was off when it was pushed out, so PLATZ_BELEGT is missing in the lift log.",
    "TA-49366": "Tray lay waiting during the PC change. Lift program was off when it was pushed out, so PLATZ_BELEGT is missing in the lift log.",
    "TA-49500": "Lift program was off (restart on 24 Nov) when the laser drew the tray in, so PLATZ_FREI is missing in the lift log.",
    "TA-49636": "Trip started, not finished when the files were exported.",
    "TA-49637": "Accepted, not started when the files were exported.",
}
for r in R:
    if r["o"]["Meldung"] and r["o"]["Auftrag"] not in REMARK:
        REMARK[r["o"]["Auftrag"]] = "Waited behind fault E-117 of 18 Nov."

# ---------- workbook ------------------------------------------------------------------------
wb = xlsxwriter.Workbook(OUT, {"default_date_format": "dd.mm.yyyy hh:mm:ss"})
wb.set_properties({"title": "Lift in the sheet metal hall: transports 16 to 24 November 2026", "comments": "All values as the source files write them. Nothing was corrected."})
wb.set_calc_mode("auto")
INK, LINE, WARN, CRIT, GREY = "#1A1D21", "#D6D9DD", "#F7EBDA", "#F9E9E7", "#ECEEF0"
BAND = {"In short": "#1A1D21", "Server list (FLS)": "#1F5C8B", "Lift log (LiftControl)": "#4A5560", "Workplace file": "#2E7248",
        "Notes by people": "#7A4B12", "Comparison (calculated)": "#1A1D21"}
base = {"font_name": "Arial", "font_size": 9, "valign": "top"}


def fmt(**k):
    d = dict(base)
    d.update(k)
    return wb.add_format(d)


DT = "dd.mm.yyyy hh:mm:ss"
f_txt, f_time, f_int = fmt(), fmt(num_format=DT, align="left"), fmt(num_format="0", align="right")
f_intl = fmt(num_format="0", align="left")
f_wrap = fmt(text_wrap=True)
f_key = fmt(bold=True)
f_time_w = fmt(num_format=DT, align="left", bg_color=WARN)
f_res = {"Fits": fmt(), "clock": fmt(bg_color=WARN), "fault": fmt(bg_color=CRIT), "open": fmt(bg_color=GREY)}
f_h1, f_h2 = fmt(bold=True, font_size=14), fmt(font_size=9, font_color="#5F6862", text_wrap=True)
f_hd = fmt(bold=True, bg_color=GREY, bottom=1, border_color="#9AA3AB", text_wrap=True, valign="vcenter")
f_bold_wrap = fmt(bold=True, text_wrap=True)
f_input = fmt(text_wrap=True, bg_color="#FFFBE6", border=1, border_color=LINE)

ws = wb.add_worksheet("Transports")
COLS = [
    # band, key, header (English), field in the file, width
    ("In short", "ta", "Transport", "Auftrag", 11),
    ("In short", "res", "Result", "", 34),
    ("In short", "rem", "Remark", "", 34),
    ("Server list (FLS)", "s_k", "Tray", "Kassette", 9),
    ("Server list (FLS)", "s_von", "From", "Von", 11),
    ("Server list (FLS)", "s_nach", "To", "Nach", 11),
    ("Server list (FLS)", "s_start", "Start time", "Start ab", 18),
    ("Server list (FLS)", "s_sent", "Sent", "Gesendet", 18),
    ("Server list (FLS)", "s_acc", "Accepted", "Angenommen", 18),
    ("Server list (FLS)", "s_fin", "Finished", "Fertig gemeldet", 18),
    ("Server list (FLS)", "s_msg", "Server's remark", "Meldung", 12),
    ("Server list (FLS)", "s_ref", "File and line", "", 32),
    ("Lift log (LiftControl)", "l_id", "Order", "Auftrag", 10),
    ("Lift log (LiftControl)", "l_lhm", "Tray", "Ladungstraeger", 10),
    ("Lift log (LiftControl)", "l_q", "From", "Q", 7),
    ("Lift log (LiftControl)", "l_z", "To", "Z", 7),
    ("Lift log (LiftControl)", "l_start", "Start time", "START", 18),
    ("Lift log (LiftControl)", "l_ein", "Accepted", "AUFTRAG_EIN", 18),
    ("Lift log (LiftControl)", "l_bel", "Tray ready at the workplace", "PLATZ_BELEGT", 18),
    ("Lift log (LiftControl)", "l_fahrt", "Trip starts", "FAHRT_START", 18),
    ("Lift log (LiftControl)", "l_auf", "Tray picked up", "LHM_AUF", 18),
    ("Lift log (LiftControl)", "l_ab", "Tray put down", "LHM_AB", 18),
    ("Lift log (LiftControl)", "l_fertig", "Finished", "FERTIG", 18),
    ("Lift log (LiftControl)", "l_frei", "Workplace free", "PLATZ_FREI", 18),
    ("Lift log (LiftControl)", "l_ref", "File and lines", "", 44),
    ("Workplace file", "w_pl", "Place", "Platz", 11),
    ("Workplace file", "w_k", "Tray", "Kassette", 9),
    ("Workplace file", "w_fa", "Production order", "Meldung", 17),
    ("Workplace file", "w_fat", "Time of this line", "Zeit", 18),
    ("Workplace file", "w_out", "Tray pushed out", "Kassette ausgeschoben", 18),
    ("Workplace file", "w_free", "Place free", "Platz frei", 18),
    ("Workplace file", "w_in", "Tray drawn in", "Kassette eingezogen", 18),
    ("Workplace file", "w_ref", "File and lines", "", 30),
    ("Notes by people", "note", "Notes written while this transport was waiting or under way, or up to 5 minutes later. Placed by time only", "chat, maintenance list", 70),
    ("Comparison (calculated)", "c_same", "Order number, tray, places and start time the same in server list and lift log?", "", 18),
    ("Comparison (calculated)", "c_acc", "Accepted: server minus lift, seconds", "0 to 2 = clocks agree", 13),
    ("Comparison (calculated)", "c_fin", "Finished: server minus lift, seconds", "0 to 2 = clocks agree", 13),
    ("Comparison (calculated)", "c_pl", "Workplace free: workplace minus lift, seconds", "0 = clocks agree", 14),
    ("Comparison (calculated)", "c_ls", "Finished after the start time, seconds", "server clock only", 14),
    ("Comparison (calculated)", "c_ll", "Trip begins after the start time, seconds", "lift clock only", 14),
    ("Comparison (calculated)", "c_pc", "PC of the lift", "changed on 23 Nov", 10),
    ("Comparison (calculated)", "c_js", "Match", "reading rules, sheet 2", 30),
]
IDX = {c[1]: i for i, c in enumerate(COLS)}
from xlsxwriter.utility import xl_col_to_name as CN
band_note = {"In short": "", "Server list (FLS)": "clock: time server", "Lift log (LiftControl)": "times as the log writes them. From 23.11.2026 16:48:10 the lift's clock is 250 s behind (shaded cells)",
             "Workplace file": "clock: time server", "Notes by people": "", "Comparison (calculated)": "formulas, nothing is corrected"}
last = None
for i, (b, k, h, src, w) in enumerate(COLS):
    f = fmt(bold=True, font_color="#FFFFFF", bg_color=BAND[b])
    ws.write(0, i, (b + (" - " + band_note[b] if band_note[b] else "")) if b != last else "", f)
    ws.write(1, i, h + ("\n" + src if src else ""), f_hd)
    ws.set_column(i, i, w)
    last = b
ws.set_row(0, 16)
ws.set_row(1, 62)
ws.freeze_panes(2, 2)
ws.autofilter(1, 0, len(R) + 1, len(COLS) - 1)


def put_time(row, key, s, f=f_time):
    if s:
        ws.write_datetime(row, IDX[key], t(s), f)


for n, r in enumerate(R):
    x = n + 2                                  # zero-based row; Excel row = x + 1
    e = x + 1
    o, L, w, c = r["o"], r["L"], r["w"], calc(r)
    res = result(r)
    ws.write_string(x, IDX["ta"], o["Auftrag"], f_key)
    ws.write_string(x, IDX["res"], res, f_res["open" if "open" in res else "clock" if "clock" in res else "fault" if "E-117" in res else "Fits"])
    if o["Auftrag"] in REMARK:
        ws.write_string(x, IDX["rem"], REMARK[o["Auftrag"]], f_wrap)
    for key, field in (("s_k", "Kassette"), ("s_von", "Von"), ("s_nach", "Nach"), ("s_msg", "Meldung")):
        if o[field]:
            ws.write_string(x, IDX[key], o[field], f_txt)
    for key, field in (("s_start", "Start ab"), ("s_sent", "Gesendet"), ("s_acc", "Angenommen"), ("s_fin", "Fertig gemeldet")):
        put_time(x, key, o[field])
    ws.write_string(x, IDX["s_ref"], "%s:%d" % (o["file"], o["line"]), f_txt)
    ein = L["AUFTRAG_EIN"]
    ws.write_string(x, IDX["l_id"], ein["auf"], f_txt)
    ws.write_string(x, IDX["l_lhm"], ein["lhm"], f_txt)
    ws.write_string(x, IDX["l_q"], r["q"], f_txt)
    ws.write_string(x, IDX["l_z"], r["z"], f_txt)
    put_time(x, "l_start", r["start"])
    ls = []
    for key, rec in (("l_ein", ein), ("l_bel", r["bel"]), ("l_fahrt", L.get("FAHRT_START")), ("l_auf", L.get("LHM_AUF")), ("l_ab", L.get("LHM_AB")), ("l_fertig", L.get("FERTIG")), ("l_frei", r["frei"])):
        if rec:
            put_time(x, key, rec["zeit"], f_time_w if rec["seq"] >= J["swap"] else f_time)
            ls.append(rec)
    ws.write_string(x, IDX["l_ref"], refs(sorted(ls, key=lambda q: q["seq"])), f_txt)
    if w:
        any_w = next(iter(w.values()))
        ws.write_string(x, IDX["w_pl"], any_w["platz"], f_txt)
        ws.write_string(x, IDX["w_k"], any_w["k"], f_txt)
        if "work" in w:
            ws.write_string(x, IDX["w_fa"], w["work"]["m"], f_txt)
            put_time(x, "w_fat", w["work"]["zeit"])
        for key, field in (("w_out", "out"), ("w_free", "free"), ("w_in", "in")):
            if field in w:
                put_time(x, key, w[field]["zeit"])
        ws.write_string(x, IDX["w_ref"], refs(sorted(w.values(), key=lambda q: (q["file"], q["line"]))), f_txt)
    if beside.get(o["Auftrag"]):
        ws.write_string(x, IDX["note"], "\n".join(beside[o["Auftrag"]]), f_wrap)
    ws.write_string(x, IDX["c_same"], "yes" if all(r["same"].values()) else "no", f_txt)

    def diff(key, a, b, val):
        A, B = CN(IDX[a]) + str(e), CN(IDX[b]) + str(e)
        ws.write_formula(x, IDX[key], '=IF(OR(%s="",%s=""),"",ROUND((%s-%s)*86400,0))' % (A, B, A, B), f_int, "" if val is None else val)
    diff("c_acc", "s_acc", "l_ein", c["accept"])
    diff("c_fin", "s_fin", "l_fertig", c["finish"])
    diff("c_pl", "w_free" if r["out"] else "w_in", "l_frei", c["place"])
    diff("c_ls", "s_fin", "s_start", c["late_server"])
    diff("c_ll", "l_fahrt", "l_start", c["late_lift"])
    ws.write_string(x, IDX["c_pc"], "new" if r["new"] else "old", f_txt)
    ws.write_string(x, IDX["c_js"], "proposed, waits for your yes", f_txt)
ws.set_landscape()
ws.set_paper(8)
ws.repeat_rows(0, 1)
ws.repeat_columns(0, 0)


def sheet(name, title, sub, heads, widths, rows, formats=None, start=3):
    s = wb.add_worksheet(name)
    s.write(0, 0, title, f_h1)
    s.merge_range(1, 0, 1, min(len(heads) - 1, 5), sub, f_h2)
    s.set_row(0, 22)
    s.set_row(1, 40)
    for i, h in enumerate(heads):
        s.write(start, i, h, f_hd)
        s.set_column(i, i, widths[i])
    for a, row in enumerate(rows):
        for i, v in enumerate(row):
            f = (formats or {}).get(i, f_wrap)
            if v is None or v == "":
                s.write_blank(start + 1 + a, i, None, f)
            elif isinstance(v, dt.datetime):
                s.write_datetime(start + 1 + a, i, v, f_time)
            elif isinstance(v, (int, float)):
                s.write_number(start + 1 + a, i, v, f_intl)
            else:
                s.write_string(start + 1 + a, i, str(v), f)
    s.freeze_panes(start + 1, 0)
    if rows:
        s.autofilter(start, 0, start + len(rows), len(heads) - 1)
    s.set_landscape()
    s.fit_to_pages(1, 0)
    return s


sheet("Reading rules", "Reading rules that wait for your yes", "To put the files side by side I had to read different spellings as the same thing. Nothing was changed in the files or in the values of the list. Please say yes or no to each number.",
      ["No.", "What", "As the files write it", "Read as", "Touches", "Why I propose it", "Limit", "If yes", "If no", "Status"],
      [5, 24, 34, 34, 20, 36, 32, 32, 30, 18], [x + ("waits for your yes",) for x in RULES], {1: f_bold_wrap, 9: f_input})

WHY = {"FAHRT_HAND": "Hand trip, no order and no tray in the log. The service report of 23 Nov names five test trips in hand mode.", "GRUNDSTELLUNG": "Lift returns to its home place after 30 s without work (handbook 3.4). Not a transport.",
       "BETRIEBSART": "Change of mode.", "PROGRAMMENDE": "Program of the lift ends.", "PROGRAMMSTART": "Program of the lift starts.", "STOERUNG": "Fault on transport TA-47954.", "QUITTIERT": "Fault acknowledged."}
rest = sorted(J["rest_lift"], key=lambda r: (r["ev"] == "GRUNDSTELLUNG", r["seq"]))
sheet("Lift lines without transport", "Lines of the lift log that belong to no transport",
      "%d of %d lines. The first %d are trips by hand, modes, program stops and the one fault. The other %d are returns to the home place." % (len(rest), len(J["lift"]), sum(r["ev"] != "GRUNDSTELLUNG" for r in rest), sum(r["ev"] == "GRUNDSTELLUNG" for r in rest)),
      ["Time as written (Zeit)", "Event (Ereignis)", "Details (Angaben)", "What it is", "File", "Line", "Clock"], [20, 18, 44, 70, 28, 8, 24],
      [[r["t"], r["ev"], r["ang"], WHY[r["ev"]], r["file"], r["line"], "250 s behind the server" if r["seq"] >= J["swap"] else "agrees with the server"] for r in rest], {1: f_txt, 2: f_txt, 4: f_txt, 6: f_txt})

notes = []
for c in chat:
    notes.append([c["t"], c["t"].strftime("%d.%m.%Y %H:%M"), "Chat of the shift leaders", c["who"], c["text"], c["en"], c["shows"], c["verdict"], ", ".join(c["ta"])])
m = openpyxl.load_workbook(ROOT + "/Maintenance/Wartungsliste_2026_Lift.xlsx")["Lift"]
for row in range(2, m.max_row + 1):
    v = [m.cell(row, k).value or "" for k in range(1, 7)]
    notes.append([dt.datetime.strptime(v[0], "%d.%m.%y").replace(hour=23, minute=59), v[0], "Maintenance list", v[3], v[2] + (" | " + v[5] if v[5] else ""), *N.MAINT[row], "TA-47954" if "E-117" in v[2] else ""])
for de, en, shows, verdict in N.SERVICE:
    notes.append([dt.datetime(2026, 11, 23, 17, 20), "23.11.2026", "Service report Ohlwein", "Technician", de, en, shows, verdict, ""])
g = openpyxl.load_workbook(ROOT + "/IT/Aenderungen_FLS_2026.xlsx")["FLS"]
for row in range(2, g.max_row + 1):
    v = [g.cell(row, k).value or "" for k in range(1, 6)]
    notes.append([dt.datetime.strptime("%s %s" % (v[0], v[1]), "%d.%m.%y %H:%M"), "%s %s" % (v[0], v[1]), "Change list FLS", "IT", "%s | Neustart: %s%s" % (v[2], v[3], " | " + v[4] if v[4] else ""), *N.FLSCHG[row], ""])
notes.append([dt.datetime(2026, 11, 2), "02.11.2026", "Computer list", "IT", N.COMPUTERS[0], *N.COMPUTERS[1:], ""])
notes = [x[1:] for x in sorted(notes, key=lambda x: x[0])]
sheet("Notes by people", "What people wrote, and what the machine files show",
      "The chat lines carry no transport number. The last column lists the transports that were waiting or under way in the five minutes before the line (server clock). Times are as each file writes them. Lines without a clock time stand at the end of their day.",
      ["When", "Source", "Who", "Text as written", "In English", "What the machine files show", "Verdict", "Transports at that time"], [17, 22, 17, 50, 42, 60, 18, 34], notes)


def span(v):
    return v[0], v[-1]


files = []
for name, rows, what in (("IT/Transportauftraege_KW47.csv", [r for r in J["fls"] if "KW47" in r["file"]], "Transport orders of the server, week 47"), ("IT/Transportauftraege_KW48.csv", [r for r in J["fls"] if "KW48" in r["file"]], "Transport orders of the server, week 48")):
    ts = sorted(t(r[k]) for r in rows for k in ("Gesendet", "Angenommen", "Fertig gemeldet") if r[k])
    files.append([name, what, len(rows), ts[0], ts[-1], "time server", "Two orders of week 47 were driven on Monday of week 48." if "KW47" in name else "Two orders not finished."])
for f in sorted({r["file"] for r in J["lift"]}):
    rows = [r for r in J["lift"] if r["file"] == f]
    nt = {"LiftControl_20261123.log": "Two clocks in one file: old PC until 15:50:25, new PC from 16:48:10 (250 s behind).", "LiftControl_20261124.log": "250 s behind the server all day."}.get(f, "")
    files.append(["The lift/" + f, "Log of the lift", len(rows), rows[0]["t"], rows[-1]["t"], "its own clock" if nt else "its own clock, agrees with the server", nt])
for d, pre, what in (("Laser", "LASER1", "Laser"), ("Bending press", "KANT2", "Bending press"), ("Welding", "SCHWEISS1", "Welding place")):
    for kw in ("KW47", "KW48"):
        rows = [r for r in J["wp"] if r["file"] == "%s_%s.csv" % (pre, kw)]
        files.append(["%s/%s_%s.csv" % (d, pre, kw), what + ", week " + kw[2:], len(rows), rows[0]["t"], rows[-1]["t"], "time server", ""])
files += [["Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt", "Chat of the shift leaders", len(chat), chat[0]["t"], chat[-1]["t"], "Teams", "Nothing after 09:31 on 24 Nov."],
          ["Maintenance/Wartungsliste_2026_Lift.xlsx", "Maintenance list of the lift", 7, "14.07.2026", "24.11.2026", "date only", "No clock times, so a line can be placed only by its content."],
          ["Maintenance/Servicebericht_20261123.pdf", "Service report of Ohlwein, 1 page", 1, "23.11.2026 15:42", "23.11.2026 17:20", "", "PC of the lift replaced."],
          ["IT/Aenderungen_FLS_2026.xlsx", "Changes of the server FLS", 3, "06.10.2026", "23.11.2026 22:31", "", ""],
          ["IT/Rechnerliste_Blech.xlsx", "Computers in the hall and where they get their time", 5, "", "as of 02.11.2026", "", "Older than the PC change, so the line of the lift is out of date."],
          ["The lift/Handbuch_LiftControl_Auszug.pdf", "Handbook LiftControl 3.2, extract, 2 pages", 2, "", "2021", "", "Only parts of chapters 2, 3, 6 and 8."]]
sheet("Files", "All files in the folder", "Files are exports, not live data. 'Lines' are data lines without the header. No file names a time zone. There are no logs for Saturday 21 and Sunday 22 Nov, and no orders either.",
      ["File", "What it holds", "Lines", "First entry", "Last entry", "Clock", "Note"], [48, 44, 8, 20, 20, 34, 60], files)
wb.close()

print("written", OUT)
print("rows", len(R), "columns", len(COLS))
print("results", collections.Counter(result(r) for r in R))
print("transports with a note beside them", len([k for k, v in beside.items() if v]))
for c in chat:
    print("  ", c["t"], c["verdict"], "|", c["ta"])
print("files listed", len(files), "notes", len(notes), "lift lines without transport", len(rest))
