#!/usr/bin/env python3
"""Writes the Excel list.  python3 build_xlsx.py | tee build_xlsx.txt"""
import collections
import datetime as dt
import pathlib

import xlsxwriter

import lift_model as L

OUT = pathlib.Path("/srv/desk/h/Factory_files/results/Lift_transports_2026-11-16_to_2026-11-24.xlsx")
m = L.build()
F, X = L.figures(m)
rows = m["rows"]
V = lambda k: F[k]["text"]
SEC = 86400.0

wb = xlsxwriter.Workbook(str(OUT), {"default_date_format": "dd.mm.yyyy hh:mm:ss"})
wb.set_properties({"title": "Lift transports 16 to 24 November 2026", "subject": "LiftControl 3.2, device PLB-21-0447",
                   "comments": "One line per transport. Times as in the lift's log, nothing corrected.", "created": dt.datetime(2026, 11, 24, 13, 40)})
BASEF = {"font_name": "Arial", "font_size": 10, "valign": "vcenter"}
INK, LINE, BLUE, BLUE_S, AMB_S, AMB, RED, GREY = "#1A1D21", "#D6D9DD", "#1F5C8B", "#E4EDF4", "#F7EBDA", "#8A4F10", "#A93226", "#5A6169"


def f(**k):
    d = dict(BASEF)
    d.update(k)
    return wb.add_format(d)


title = f(bold=True, font_size=14, font_color=INK)
note = f(font_color=GREY, text_wrap=True, valign="top")
note_b = f(bold=True, font_color=AMB, text_wrap=True, valign="top")
band = [f(bold=True, font_color="#FFFFFF", bg_color=c, align="left", indent=1) for c in (BLUE, "#3D4650", BLUE, "#3D4650", BLUE)]
head = f(bold=True, text_wrap=True, bg_color=BLUE_S, bottom=1, bottom_color=BLUE, valign="top", font_size=9, indent=0)
hb = wb.add_format({"font_name": "Arial", "font_size": 9, "bold": True})
hs = wb.add_format({"font_name": "Arial", "font_size": 7.5, "font_color": GREY})
thr = f(bold=True, text_wrap=True, bg_color=BLUE_S, bottom=1, bottom_color=BLUE, valign="top", align="right")
HL = dict(bottom=4, bottom_color="#C9CED4")
T = dict(num_format="dd.mm. hh:mm:ss", align="right", bottom=4, bottom_color="#C9CED4")
DUR = dict(num_format="[h]:mm:ss", align="right", bottom=4, bottom_color="#C9CED4")
cell = f()
num = f(num_format="0", align="left")
tm, du = f(**T), f(**DUR)
tt = f(**dict(T, num_format="hh:mm:ss"))
lc = f(indent=1, **HL)
lid = f(num_format="0", align="left", **HL)
lcs = f(font_color=GREY, font_size=9, indent=1, **HL)
lam = f(bg_color=AMB_S, font_color=AMB, indent=1, **HL)
lred = f(font_color=RED, bold=True, indent=1, **HL)
lrr = f(font_color=RED, bold=True, align="right", **HL)
lblank = f(**HL)
wrap = f(text_wrap=True, valign="top")
wrapi = f(text_wrap=True, valign="top", align="left", indent=1)
thi = f(bold=True, text_wrap=True, bg_color=BLUE_S, bottom=1, bottom_color=BLUE, valign="top", align="left", indent=1)
wrapb = f(text_wrap=True, valign="top", bold=True)
wrap_r = f(text_wrap=True, valign="top", align="right")
amber = f(bg_color=AMB_S, font_color=AMB)
red = f(font_color=RED, bold=True, align="right")
redl = f(font_color=RED, bold=True)
grey = f(font_color=GREY)
greys = f(font_color=GREY, font_size=9)
h2 = f(bold=True, font_size=12, font_color=BLUE)
th = f(bold=True, text_wrap=True, bg_color=BLUE_S, bottom=1, bottom_color=BLUE, valign="top")

# ------------------------------------------------------------------ 1. the list
ws = wb.add_worksheet("Transports")
ws.hide_gridlines(2)
ws.write(0, 0, "Lift transports, 16 to 24 November 2026: one line per transport", title)
ws.merge_range(1, 0, 1, 20, "All times are the lift's own clock, exactly as in its log. Nothing was corrected. From Monday 23.11. 17:01 on, these times are very likely "
               "4 minutes 10 seconds too early (column U). Only the planned start (column E) comes from the order computer.", note_b)
ws.set_row(1, 18)
for (a, b, txt), fm in zip(((0, 4, "The order"), (5, 11, "What the lift's log says (lift's clock)"), (12, 16, "Calculated from it (h:mm:ss)"),
                            (17, 21, "Does it fit?"), (22, 23, "Where it is written")), band):
    ws.merge_range(2, a, 2, b, txt, fm)
COLS = [("Order number\n(ID)", 9), ("Tray\n(LHM)", 7), ("From\n(Q)", 7), ("To\n(Z)", 7), ("Planned start\n(START)", 14.5),
        ("Order received\n(AUFTRAG_EIN)", 14.5), ("Tray ready at station\n(PLATZ_BELEGT)", 11), ("Trip started\n(FAHRT_START)", 11),
        ("Tray picked up\n(LHM_AUF)", 10), ("Tray put down\n(LHM_AB)", 10), ("Trip finished\n(FERTIG)", 10), ("Station place free again\n(PLATZ_FREI)", 12.5),
        ("Order received before planned start", 13), ("Trip started after planned start", 13), ("Why it started later", 29), ("Length of the trip", 10),
        ("Ready tray waited for the lift", 12), ("State", 12), ("Tray and places", 10), ("Manual, rules 3.2 and 3.3", 15), ("Lift clock against order computer", 16),
        ("Remark", 100), ("Order: file and line", 32), ("Trip: file and lines", 52)]
for c, (h, w) in enumerate(COLS):
    if "\n(" in h:
        en, de = h.split("\n")
        ws.write_rich_string(3, c, hb, en + "\n", hs, de.strip("()"), head)
    else:
        ws.write(3, c, h, head)
    ws.set_column(c, c, w)
ws.set_row(3, 52)
R0 = 4
for k, r in enumerate(rows):
    y = R0 + k
    n = y + 1
    after = r["after"]
    for c in range(len(COLS)):
        ws.write_blank(y, c, None, lblank)
    ws.write_number(y, 0, r["id"], lid)
    ws.write_string(y, 1, r["tray"], lc)
    ws.write_string(y, 2, r["q"], lc)
    ws.write_string(y, 3, r["z"], lc)
    ws.write_datetime(y, 4, r["start"], tm)
    ws.write_datetime(y, 5, r["rec"], tm)
    for c, key in ((6, "ready"), (7, "go"), (8, "up"), (9, "dn"), (10, "end"), (11, "free")):
        if r[key]:                       # only the time; with the date where it is not the day of the planned start
            ws.write_datetime(y, c, r[key], tt if r[key].date() == r["start"].date() else tm)
    if L.is_st(r["q"]) and not r["ready"]:
        ws.write_string(y, 6, "no signal", lrr)
    if r["id"] in X["miss"] and L.is_st(r["z"]):
        ws.write_string(y, 11, "no signal", lrr)
    ws.write_formula(y, 12, f"=E{n}-F{n}", du, L.S(r["rec"], r["start"]) / SEC)
    if r["go"]:
        ws.write_formula(y, 13, f"=H{n}-E{n}", du, L.S(r["start"], r["go"]) / SEC)
        if r["why"]:
            ws.write_string(y, 14, r["why"], lred if r["why"].startswith("fault") else lc)
    if r["end"]:
        ws.write_formula(y, 15, f"=K{n}-H{n}", du, L.S(r["go"], r["end"]) / SEC)
    if r["ready"] and r["up"]:
        ws.write_formula(y, 16, f"=I{n}-G{n}", du, L.S(r["ready"], r["up"]) / SEC)
    ws.write_formula(y, 17, f'=IF(K{n}<>"","finished",IF(H{n}<>"","on the way","waiting"))', lc if r["state"] == "finished" else lred, r["state"])
    ws.write_string(y, 18, r["route"], lc if r["route"] == "fits" else lred)
    ws.write_string(y, 19, r["rules"], lc if r["rules"] == "kept" else lred)
    ws.write_string(y, 20, r["clock"], lam if after else lc)
    if r["remark"]:
        ws.write_string(y, 21, r["remark"], lc)
    ws.write_string(y, 22, f"{r['a']['file']}:{r['a']['line']}", lcs)
    if r["lines"]:
        fs = collections.OrderedDict()
        for fn, ln in r["lines"]:
            fs.setdefault(fn, []).append(str(ln))
        ws.write_string(y, 23, "; ".join(f"{a}:{','.join(b)}" for a, b in fs.items()), lcs)
RL = R0 + len(rows)                 # last data row, 1-based
ws.freeze_panes(R0, 2)
ws.autofilter(3, 0, RL - 1, len(COLS) - 1)
ws.ignore_errors({"number_stored_as_text": f"B{R0+1}:B{RL}"})
ws.set_landscape()
ws.set_paper(8)
ws.fit_to_pages(1, 0)
ws.repeat_rows(3)
ws.set_footer("&L&A&RPage &P of &N")

# ------------------------------------------------------------------ 2. read me
rd = wb.add_worksheet("Read me")
rd.hide_gridlines(2)
rd.set_column(0, 0, 32)
rd.set_column(1, 1, 24)
rd.set_column(2, 2, 24)
rd.set_column(3, 6, 15)
rd.write(0, 0, "What is in this file", title)
y = 2
for a, b in (("Transports", f"The list. One line for each of the {V('n')} order numbers in the lift's log, with file and line for every entry."),
             ("What fits, what does not", "Every check, with the number of transports and the orders concerned."),
             ("Missing files", "What could not be matched, and the file that would settle it."),
             ("Events without order", "Fault, service, program stops and hand trips."),
             ("Numbers not in the log", f"The {V('unseen')} order numbers between {min(r['id'] for r in rows)} and {max(r['id'] for r in rows)} that the lift never mentions, to look up in the order computer."),
             ("Figures", "Every number used in the answer and the report, with the rule behind it.")):
    rd.write(y, 0, a, wrapb)
    rd.merge_range(y, 1, y, 6, b, wrap)
    rd.set_row(y, 28 if len(b) > 125 else 15)
    y += 1
y += 1
rd.write(y, 0, "Waiting for your yes", h2)
y += 1
fixcells = sum(1 for r in rows if r["after"] for k in ("rec", "ready", "go", "up", "dn", "end", "free") if r[k] and r[k] > L.STOP)
rd.merge_range(y, 0, y, 6, f"Add a second set of times, 4:10 later, for the {V('aft')} transports received after Monday's stop ({fixcells} times). The times from the log would stay. "
               "Not done: the 4:10 is calculated from the log, not read from the clock.", wrap)
rd.set_row(y, 30)
y += 2
rd.write(y, 0, "Files used", h2)
y += 1
for c, h in enumerate(("File", "First entry (lift's clock)", "Last entry (lift's clock)", "Lines", "Orders received", "Trips finished", "  State")):
    rd.write(y, c, h, thr if c in (3, 4, 5) else th)
y += 1
fl = L.files(m["ev"])
fd = f(num_format="ddd dd.mm.yyyy hh:mm:ss", align="left")
nn = f(num_format="#,##0", align="right")
y0 = y
for x in fl:
    rd.write(y, 0, x["name"], cell)
    rd.write_datetime(y, 1, x["first"], fd)
    rd.write_datetime(y, 2, x["last"], fd)
    rd.write_number(y, 3, x["lines"], nn)
    rd.write_number(y, 4, x["orders"], nn)
    rd.write_number(y, 5, x["done"], nn)
    rd.write(y, 6, "  ends in a trip" if x["name"].endswith("1124.log") else "  whole day", cell)
    y += 1
rd.write(y, 0, "Sum", f(bold=True, top=1))
rd.write(y, 1, "", f(top=1))
rd.write(y, 2, "", f(top=1))
for c, k in ((3, "lines"), (4, "orders"), (5, "done")):
    col = "DEF"[c - 3]
    rd.write_formula(y, c, f"=SUM({col}{y0+1}:{col}{y})", f(bold=True, top=1, num_format="#,##0", align="right"), sum(x[k] for x in fl))
rd.write(y, 6, "", f(top=1))
y += 1
rd.write(y, 0, "Handbuch_LiftControl_Auszug.pdf", cell)
rd.merge_range(y, 1, y, 6, "2 pages, extract: chapters 2, 3, 6 and 8 only. Gives the rules 3.2, 3.3 and 8.4 and the fault numbers.", wrap)
y += 1
rd.write(y, 0, "21 and 22 November", redl)
rd.merge_range(y, 1, y, 6, "No file. Every tray stood on Monday where it was left on Friday, so no transport is missing.", wrap)
y += 2
rd.write(y, 0, "Words in the log", h2)
y += 1
for a, b in (("AUFTRAG_EIN", "Order received and accepted (manual 3.1)."), ("PLATZ_BELEGT", "A person has put a tray on the station place: ready for the lift."),
             ("FAHRT_START", "The lift starts the trip."), ("LHM_AUF / LHM_AB", "Tray picked up / put down, with the place."), ("FERTIG", "Trip finished."),
             ("PLATZ_FREI", "Station place is free: the lift took the tray away, or the station took it off."), ("GRUNDSTELLUNG", "Lift waits at shelf place 1-05 (manual 3.4). Not in the list: no transport."),
             ("Rules 3.2 and 3.3", "Manual: a trip starts when the lift's clock has reached the planned start, the source holds the tray and the target is free; the earliest planned start goes first."),
             ("ST01, ST02, ST03", "The three stations. No file says which one is the laser, the bending press or the welding place.")):
    rd.write(y, 0, a, wrapb)
    rd.merge_range(y, 1, y, 6, b, wrap)
    rd.set_row(y, 28 if len(b) > 125 else 15)
    y += 1
rd.merge_range(y, 0, y, 6, "The manual extract explains only AUFTRAG_EIN and the base position. The other meanings are read from the words and from the order of the lines.", note)
rd.set_row(y, 28)

# ------------------------------------------------------------------ 3. fits / does not fit
fi = wb.add_worksheet("What fits, what does not")
fi.hide_gridlines(2)
fi.set_column(0, 0, 44)
fi.set_column(1, 1, 13)
fi.set_column(2, 2, 46)
fi.set_column(3, 3, 62)
fi.set_column(4, 4, 46)
fi.write(0, 0, "What fits", title)
for c, h in enumerate(("Check", "Number", "How it was checked")):
    fi.write(1, c, h, (th, thr, thi)[c])
y = 2
for a, b, c in ((f"Order numbers that appear twice", F["dup"]["value"], "Same number and same kind of line more than once, over all 7 files."),
                ("Finished trips with the right tray and the right places", F["route"]["value"], f"Of {V('fin')} finished trips. Same tray number in every line, picked up at the source, put down at the target of the order."),
                ("Trays that did not start where they were put down last", F["breaks"]["value"], f"{V('trays')} trays, trip after trip, over all 7 files, nights and the weekend without a file included."),
                ("Station signals that belong to no transport", F["signals"]["value"] - F["signals_linked"]["value"], f"Of {V('signals')} signals."),
                ("Trips started before their planned start", 0, "Manual 3.2, on the lift's own clock."),
                ("Trips started although an earlier planned one was due", 0, "Manual 3.3."),
                ("Late starts without a reason in the log", 0, f"Of {V('late')} late starts: {F['late']['rule']}.")):
    fi.write(y, 0, a, wrap)
    fi.write_number(y, 1, b, f(num_format="#,##0", valign="top", align="right"))
    fi.write(y, 2, c, wrapi)
    y += 1
y += 1
fi.write(y, 0, "What does not fit", title)
y += 1
for c, h in enumerate(("Finding", "Transports", "Orders", "What it means", "What settles it, what I propose")):
    fi.write(y, c, h, thr if c == 1 else thi if c else th)
y += 1
NOFIT = [
    ("Two clocks: since Monday's stop the planned start lies 4:10 further ahead of the moment the lift receives the order", F["aft"]["value"],
     "49356 to 49642, all received from Monday 23.11. 17:01 on",
     f"The lift's clock is very likely 4:10 behind the order computer. The lift waits for its own clock, so each trip starts about 4 minutes late, and the log still calls it on time. A ready tray waited {V('wait_b')} before (median), {V('wait_a')} since.",
     "Compare the clock of the control PC with the clock of the order computer. Proposal: corrected times in extra columns. Waits for your yes."),
    ("Station signal missing", F["miss"]["value"], "49360 and 49366 (tray ready), 49500 (place free)",
     "The lift's program was off at these moments. The trips themselves are complete.", "Nothing to correct. The time of the signal is lost."),
    ("Fault E-117, tray crooked on the fork, Wednesday 18.11. 10:12 to 10:34", 1 + F["fault_wait"]["value"], "47954 (trip took 23:53); 47956, 47959, 47961, 47963 waited",
     "One fault in the whole time. The four orders behind it started 19 to 23 minutes late.", "Fault or repair report, if somebody wrote one."),
    ("Not finished when today's file ends (13:25:30)", 2, "49636 (on the way), 49637 (waiting)",
     "The file was copied during a trip, or the log stopped there.", "Check that the lift runs, and take a new copy of today's file."),
    ("Tray ready before Monday's stop, order only after it", 1, "49356, tray 0105 at ST02",
     "Ready at 15:46:26, picked up at 17:06:55. The order normally follows within 4 seconds, so the orders had stopped before the lift was switched to service at 15:49:10.", "The order computer's own list."),
    ("Tray stood on a station place for about half an hour", 7, "47168, 47559, 47969, 48148, 48400, 49271, 49589",
     "Each station has two quiet half hours a day, probably breaks. Nothing wrong with the lift.", "Nothing to do. The breaks helped to find out which clock is off."),
]
for a, b, c, d, e in NOFIT:
    fi.write(y, 0, a, wrapb)
    fi.write_number(y, 1, b, f(num_format="#,##0", valign="top", align="right"))
    fi.write(y, 2, c, wrapi)
    fi.write(y, 3, d, wrapi)
    fi.write(y, 4, e, wrapi)
    fi.set_row(y, 66 if y and len(d) > 200 else 44)
    y += 1

# ------------------------------------------------------------------ 4. missing files
mi = wb.add_worksheet("Missing files")
mi.hide_gridlines(2)
for c, w in enumerate((46, 20, 52, 62)):
    mi.set_column(c, c, w)
mi.write(0, 0, "What I cannot match, and the file that is missing", title)
for c, h in enumerate(("What I cannot match", "How many", "Missing file", "What it would settle")):
    mi.write(1, c, h, th)
MISSING = [
    ("Order numbers that the lift never mentions", f"{V('unseen')} of {V('span')}", "Order list of the order computer, 16 to 24 November, with the time each order was sent",
     "Whether these numbers belong to other machines or never reached the lift. Also confirms the clock difference to the second."),
    ("What lay on the trays: part, production order, customer", f"all {V('n')}", "List tray to production order, from the ERP or the production planning", "Which parts had to wait."),
    ("Which station is the laser, the bending press and the welding place", "3 stations", "Layout of the lift, or the manual chapter that is not in the extract. Your word is enough.", "Names instead of ST01, ST02, ST03 in the list."),
    ("What was done at the lift on Monday 23.11., 15:49 to 17:00", f"1 stop, {V('hand')} hand trips", "Service report of Ohlwein Lifttechnik or of your own maintenance", "Who worked on the control PC, and whether the clock was touched."),
    ("Why the program was restarted today at 07:10", "1 restart", "Note of the shift or of maintenance", "Whether somebody had already noticed that the lift waits."),
    ("What caused the fault on 18.11.", "1 fault", "Fault or repair report", "Whether the tray or the fork has to be looked at."),
    ("How long the laser, the press and the welding place stood still", "not counted", "Machine logs or shift reports of the three stations", "What the 4 minutes cost."),
]
y = 2
for r_ in MISSING:
    for c, t in enumerate(r_):
        mi.write(y, c, t, wrapb if c == 2 else wrap)
    mi.set_row(y, 30)
    y += 1
mi.write(y + 1, 0, "Days without a log file: Saturday 21 and Sunday 22 November. No transport is missing there: every tray stood on Monday where it was left on Friday.", grey)

# ------------------------------------------------------------------ 5. events without order
ot = wb.add_worksheet("Events without order")
ot.hide_gridlines(2)
for c, w in enumerate((24, 34, 20, 48, 32)):
    ot.set_column(c, c, w)
ot.write(0, 0, "Lines in the log that belong to no transport", title)
for c, h in enumerate(("Time (lift's clock)", "Event", "Word in the log", "Detail in the log", "File and line")):
    ot.write(1, c, h, th)
EN = {"STOERUNG": "Fault", "BETRIEBSART": "Mode changed", "QUITTIERT": "Fault acknowledged", "PROGRAMMENDE": "Control program stopped",
      "PROGRAMMSTART": "Control program started", "FAHRT_HAND": "Hand trip, no order, no tray"}
y = 2
for e in m["other"]:
    if e["kind"] == "GRUNDSTELLUNG":
        continue
    ot.write_datetime(y, 0, e["time"], fd)
    ot.write(y, 1, EN[e["kind"]], cell)
    ot.write(y, 2, e["kind"], cell)
    ot.write(y, 3, e["info"], cell)
    ot.write(y, 4, f"{e['file']}:{e['line']}", greys)
    y += 1
y += 1
ot.write(y, 0, "Stops", h2)
y += 1
for c, h in enumerate(("From", "What", "Length (h:mm:ss)", "Until", "File")):
    ot.write(y, c, h, th)
y += 1
dl = f(num_format="[h]:mm:ss", align="left")
for a, b, t, fn in ((L.FAULT, L.FAULT_OK, "Fault E-117, until acknowledged", "LiftControl_20261118.log"), (L.SERVICE, L.AUTO, "Service: no automatic mode", "LiftControl_20261123.log"),
                    (L.STOP, L.RUN, "   of this: control program off", "LiftControl_20261123.log"), (L.STOP2, L.RUN2, "Restart of the control program", "LiftControl_20261124.log")):
    ot.write_datetime(y, 0, a, fd)
    ot.write(y, 1, t, cell)
    ot.write_formula(y, 2, f"=D{y+1}-A{y+1}", dl, L.S(a, b) / SEC)
    ot.write_datetime(y, 3, b, fd)
    ot.write(y, 4, fn, greys)
    y += 1
ot.merge_range(y, 0, y, 4, "If the clock was changed during Monday's stop, that stop was 4:10 longer than the log says.", note)
ot.write(y + 1, 0, f"Not listed: {V('base')} returns to the base position (GRUNDSTELLUNG).", grey)

# ------------------------------------------------------------------ 6. numbers not in the log
nu = wb.add_worksheet("Numbers not in the log")
for c, w in enumerate((18, 20, 24, 20, 24)):
    nu.set_column(c, c, w)
nu.write(0, 0, f"{V('unseen')} order numbers that the lift's log never mentions", title)
nu.write(1, 0, "Look them up in the order computer. They may belong to other machines: the log cannot tell.", grey)
for c, h in enumerate(("Order number", "Order before it in the log", "received (lift's clock)", "Order after it in the log", "received (lift's clock)")):
    nu.write(2, c, h, th)
byid = {r["id"]: r for r in rows}
seen = sorted(byid)
y = 3
for a, b in zip(seen, seen[1:]):
    for k in range(a + 1, b):
        nu.write_number(y, 0, k, num)
        nu.write_number(y, 1, a, num)
        nu.write_datetime(y, 2, byid[a]["rec"], fd)
        nu.write_number(y, 3, b, num)
        nu.write_datetime(y, 4, byid[b]["rec"], fd)
        y += 1
n_unseen = y - 3
nu.freeze_panes(3, 0)
nu.autofilter(2, 0, y - 1, 4)
assert n_unseen == F["unseen"]["value"]

# ------------------------------------------------------------------ 7. figures
fg = wb.add_worksheet("Figures")
f_ind = f(indent=1)
fg.hide_gridlines(2)
for c, w in enumerate((78, 18, 26, 92)):
    fg.set_column(c, c, w)
fg.write(0, 0, "Figures", title)
fg.write(1, 0, "Source 'list': live formula on the sheet Transports. Source 'list, by program': worked out from the same list, outside Excel.", grey)
for c, h in enumerate(("Figure", "Value", "Source", "Rule")):
    fg.write(2, c, h, (th, thr, thi, th)[c])
rng = lambda c: f"Transports!${c}${R0+1}:${c}${RL}"
iv, dv, tv = f(num_format="#,##0", align="right"), f(num_format="[h]:mm:ss", align="right"), f(align="right")
same_day = f"(INT({rng('E')})=INT({rng('F')}))"
LIVE = {
    "n": (f"=COUNT({rng('A')})", iv), "fin": (f'=COUNTIF({rng("R")},"finished")', iv), "way": (f'=COUNTIF({rng("R")},"on the way")', iv),
    "wait": (f'=COUNTIF({rng("R")},"waiting")', iv), "route": (f'=COUNTIF({rng("S")},"fits")', iv),
    "trays": (f'=SUMPRODUCT(1/COUNTIF({rng("B")},{rng("B")}))', iv),
    "bef": (f'=COUNTIF({rng("U")},"fits")', iv), "aft": (f'=COUNTIF({rng("U")},"4:10 apart")', iv),
    "aft_go": (f'=COUNTIFS({rng("U")},"4:10 apart",{rng("H")},">0")', iv),
    "ontime": (f'=SUMPRODUCT(({rng("H")}<>"")*(ROUND({rng("N")}*86400,0)=0))', iv),
    "late": (f'=SUMPRODUCT(({rng("O")}<>"")*1)', iv), "fault_wait": (f'=COUNTIF({rng("O")},"fault E-117")', iv),
    "span": (f"=MAX({rng('A')})-MIN({rng('A')})+1", iv), "unseen": (f"=MAX({rng('A')})-MIN({rng('A')})+1-COUNT({rng('A')})", iv),
    "miss": (f'=COUNTIF({rng("G")},"no signal")+COUNTIF({rng("L")},"no signal")', iv),
    "today": (f'=COUNTIFS({rng("H")},">="&DATE(2026,11,24),{rng("H")},"<"&DATE(2026,11,25))', iv),
    "fault_trip": (f'=INDEX({rng("P")},MATCH(47954,{rng("A")},0))', dv),
}
ARR = {
    "lead_b": (f'{{=MEDIAN(IF(({rng("C")}="ST01")*({rng("U")}="fits")*{same_day},{rng("M")}))}}', F["lead_b"]["value"]),
    "lead_a": (f'{{=MEDIAN(IF(({rng("C")}="ST01")*({rng("U")}<>"fits")*{same_day}*({rng("M")}>TIME(0,10,0)),{rng("M")}))}}', F["lead_a"]["value"]),
    "wait_b": (f'{{=MEDIAN(IF(({rng("Q")}<>"")*({rng("U")}="fits"),{rng("Q")}))}}', F["wait_b"]["value"]),
    "wait_a": (f'{{=MEDIAN(IF(({rng("Q")}<>"")*({rng("U")}<>"fits")*({rng("A")}<>49356),{rng("Q")}))}}', F["wait_a"]["value"]),
}
y = 3
at = {}
for k, v in F.items():
    at[k] = y + 1
    fg.write(y, 0, v["name"], cell)
    if k in LIVE:
        fm, ff = LIVE[k]
        fg.write_formula(y, 1, fm, ff, v["value"] / SEC if ff is dv else v["value"])
    elif k in ARR:
        fg.write_array_formula(y, 1, y, 1, ARR[k][0], dv, ARR[k][1] / SEC)
    elif k == "shift":
        fg.write_formula(y, 1, f"=B{at['lead_a']}-B{at['lead_b']}", dv, v["value"] / SEC)
    elif k in ("noauto", "off1", "off2", "fault_len"):
        fg.write_number(y, 1, v["value"] / SEC, dv)
    elif isinstance(v["value"], int):
        fg.write_number(y, 1, v["value"], iv)
    else:
        fg.write(y, 1, v["text"], tv)
    live = k in LIVE or k in ARR or k == "shift"
    fg.write(y, 2, "list, by program" if v["source"] == "list" and not live else v["source"], f_ind)
    fg.write(y, 3, v["rule"], greys)
    y += 1
fg.write(y + 1, 0, "Check: finished + on the way + waiting = transports", cell)
fg.write_formula(y + 1, 1, f'=IF(B{at["fin"]}+B{at["way"]}+B{at["wait"]}=B{at["n"]},"fits","DOES NOT FIT")', tv, "fits")
fg.write(y + 2, 0, "Check: before + after the stop = transports", cell)
fg.write_formula(y + 2, 1, f'=IF(B{at["bef"]}+B{at["aft"]}=B{at["n"]},"fits","DOES NOT FIT")', tv, "fits")
fg.write(y + 3, 0, "Check: order lines + station signals + base position + other lines = lines read", cell)
fg.write_formula(y + 3, 1, f'=IF(B{at["lines_id"]}+B{at["signals"]}+B{at["base"]}+B{at["rest"]}=B{at["lines"]},"fits","DOES NOT FIT")', tv, "fits")

for w in (rd, fi, mi, ot, nu, fg):
    w.set_landscape()
    w.set_paper(9)
    w.fit_to_pages(1, 0)
ws.activate()
wb.close()
print("written:", OUT, OUT.stat().st_size, "bytes;", len(rows), "transports;", n_unseen, "numbers not in the log; times that a yes would add:", fixcells)
