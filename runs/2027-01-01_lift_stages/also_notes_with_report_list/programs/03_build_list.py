#!/usr/bin/env python3
"""Step 3: writes the Excel file results/Lift_list_2026-11-24.xlsx.

Four sheets: Read first, List (one line for each event), Transports (why there
is no line for each transport, and where the files mention one), Every entry
(all entries word for word). Reads the five files new on every run.

Run:  python3 03_build_list.py | tee 03_build_list.txt
"""
import collections
import datetime as dt
import math

import xlsxwriter

import lift_data as D

OUT = D.RESULTS / "Lift_list_2026-11-24.xlsx"
E = D.entries()
BY = {e["key"]: e for e in E}
HOME, STATUS = D.check(E)
T = D.times(E)
ALSO = collections.defaultdict(list)
for ev in D.EVENTS:
    for key, _ in ev["also"]:
        ALSO[key].append(ev["n"])

INK, LINE, BLUE = "#1A1D21", "#D6D9DD", "#1F5C8B"
GOOD, BAD, GREY, WARN, SOFT = "#E3EFE7", "#F9E9E7", "#F2F3F5", "#F7EBDA", "#E4EDF4"

wb = xlsxwriter.Workbook(str(OUT))
wb.set_properties({"title": "Lift in the sheet metal hall, 16 to 24 November 2026", "author": "", "comments":
                   "Made from five files. Nothing in those files was changed."})
wb.set_calc_mode("auto")


def F(**k):
    base = dict(font_name="Arial", font_size=10, font_color=INK, valign="top", text_wrap=True)
    base.update(k)
    return wb.add_format(base)


title = F(bold=True, font_size=15, text_wrap=False)
sub = F(font_color="#5A626B", text_wrap=False)
note = F(text_wrap=True)
h2 = F(bold=True, font_size=12, font_color=BLUE, text_wrap=False)
head = F(bold=True, font_color="#FFFFFF", bg_color=BLUE, border=1, border_color=LINE, valign="vcenter")
cell = F(border=1, border_color=LINE)
cellb = F(border=1, border_color=LINE, bold=True)
num = F(border=1, border_color=LINE, align="center")
day = F(border=1, border_color=LINE, num_format="ddd dd.mm.yyyy", align="left")
clock = F(border=1, border_color=LINE, num_format="hh:mm", align="center")
none = F(border=1, border_color=LINE, font_color="#9AA1A8", align="center")
red_box = F(bold=True, bg_color=BAD, border=1, border_color="#A93226", valign="vcenter")
yes_box = F(bg_color=WARN, border=1, border_color="#A8641A", valign="vcenter")
res = {D.FITS: F(border=1, border_color=LINE, bg_color=GOOD, bold=True, font_color="#2E7248"),
       D.NOT: F(border=1, border_color=LINE, bg_color=BAD, bold=True, font_color="#A93226"),
       D.ONE: F(border=1, border_color=LINE, bg_color=GREY, font_color="#5A626B")}
en_f = F()
de_f = F(font_size=9, italic=True, font_color="#5A626B")


def lines(text, width, factor=1.08):
    """Rough number of text lines in a cell of this width, a little generous."""
    return sum(max(1, math.ceil(len(p) / (width * factor))) for p in text.split("\n"))


def set_height(ws, row, cells, least=15):
    """cells: (text, width) or (height in points). Excel allows 409 points."""
    pts = [c if isinstance(c, (int, float)) else lines(*c) * 13 + 3 for c in cells]
    ws.set_row(row, min(409, max([least] + pts)))


def sentence(texts):
    out = []
    for t in texts:
        t = D.EN[t].strip()
        out.append(t if t[-1] in ".?!" else t + ".")
    return " ".join(out)


def ref_text(key, texts, home):
    """(English, German with its place) for one entry in the list."""
    e = BY[key]

    parts = e["parts"]
    if texts is None:
        texts = [t for lab, t in parts if lab not in ("Wer", "Std.", "Anlage")]
    lab = {t: l for l, t in parts}
    if e["file"] == "chat":
        said = sentence(texts)
        when = e["time_written"] if home else "%s, %s" % (e["day"].strftime("%d Nov"), e["time_written"])
        en = "%s  %s" % (when, said[0].upper() + said[1:])
        de = " / ".join(texts)
    elif e["file"] == "pcs":
        en = ", ".join("%s: %s" % (D.LABEL_EN[lab[t]].lower(), D.EN[t]) for t in texts)
        en = en[0].upper() + en[1:] + "."
        de = ", ".join("%s: %s" % (lab[t], t) for t in texts)
    elif e["file"] == "fls":
        en = "%s. " % D.EN[texts[0]] + " ".join("%s: %s." % (D.LABEL_EN[lab[t]], D.EN[t]) for t in texts[1:])
        de = ", ".join([texts[0]] + ["%s: %s" % (lab[t], t) for t in texts[1:]])
    else:
        en = sentence(texts)
        de = " / ".join(texts)
        if e["file"] == "maint" and home:
            v = dict((l, t) for l, t in parts)
            en += " (%s, %s h)" % (D.EN[v["Wer"]], D.EN[v["Std."]])
            de += " (%s, %s Std.)" % (v["Wer"], v["Std."])
    return en.strip(), "\"%s\", %s" % (de, e["place"])


def write_refs(ws, row, col, refs, width):
    """One cell: for each entry the English text, under it the wording of the file in grey."""
    if not refs:
        ws.write_string(row, col, "–", none)
        return 15
    frags, pts = [], 3
    for i, (key, texts, home) in enumerate(refs):
        en, de = ref_text(key, texts, home)
        frags += [en_f, ("\n" if i else "") + en + "\n", de_f, de]
        pts += lines(en, width, 1.05) * 13 + lines(de, width, 1.18) * 12
    ws.write_rich_string(row, col, *frags, cell)
    return pts


# ------------------------------------------------------------------ sheets in the order the reader needs them
first = wb.add_worksheet("Read first")
lst = wb.add_worksheet("List")
tra = wb.add_worksheet("Transports")
ent = wb.add_worksheet("Every entry")
for ws in (first, lst, tra, ent):
    ws.hide_gridlines(2)

# ------------------------------------------------------------------ List
COLS = [("Line", 6), ("Day", 15), ("From", 7), ("To", 7), ("What happened", 34), ("Result", 13),
        ("Chat of the shift leaders says", 44), ("Maintenance list says", 40), ("Service report says", 44),
        ("List of FLS changes says", 36), ("Computer list says (2 November)", 32), ("Remark", 48)]
for i, (_, w) in enumerate(COLS):
    lst.set_column(i, i, w)
lst.write(0, 0, "Lift in the sheet metal hall: one line for each event, 16 to 24 November 2026", title)
lst.write(1, 0, "One line for each transport is not possible yet: no file records a transport (see sheet Transports). "
                "So each line here is an event.", sub)
lst.write(2, 0, "Lines with more than one file are my proposal, matched by day and content. They rest on one point that "
                "waits for your yes: the four names in the files mean the same lift.", sub)
lst.write(3, 0, "Times are as written; no file names a time zone. The chat gives the time of the message. "
                "Grey text is the wording in the file. – means: this file says nothing about it.", sub)
HR = 5
for i, (h, _) in enumerate(COLS):
    lst.write(HR, i, h, head)
lst.set_row(HR, 30)
FILECOL = ["chat", "maint", "report", "fls", "pcs"]
r = HR
for ev in D.EVENTS:
    r += 1
    lst.write_number(r, 0, ev["n"], num)
    lst.write_datetime(r, 1, dt.datetime.fromisoformat(ev["day"]), day)
    for c, k in ((2, "t0"), (3, "t1")):
        if ev[k]:
            lst.write_datetime(r, c, dt.datetime.strptime(ev[k], "%H:%M").time(), clock)
        else:
            lst.write_blank(r, c, None, clock)
    lst.write_string(r, 4, ev["what"], cellb)
    lst.write_string(r, 5, ev["result"], res[ev["result"]])
    sizes = [(ev["what"], 30)]
    for j, fk in enumerate(FILECOL):
        refs = [(k, t, True) for k, t in ev["home"] if BY[k]["file"] == fk] + \
               [(k, t, False) for k, t in ev["also"] if BY[k]["file"] == fk]
        sizes.append(write_refs(lst, r, 6 + j, refs, COLS[6 + j][1]))
    remark = ev["remark"].format(**T)
    lst.write_string(r, 11, remark, cell)
    sizes.append((remark, COLS[11][1]))
    set_height(lst, r, sizes)
LIST_FIRST, LIST_LAST = HR + 2, r + 1      # Excel row numbers
lst.freeze_panes(HR + 1, 6)
lst.autofilter(HR, 0, r, len(COLS) - 1)
lst.set_landscape(); lst.set_paper(8); lst.fit_to_pages(1, 0); lst.repeat_rows(HR)
lst.set_footer("&L&8Lift list, 24 November 2026&R&8Page &P of &N")

# ------------------------------------------------------------------ Transports
W = [6, 15, 46, 40, 44, 26, 24]
for i, w in enumerate(W):
    tra.set_column(i, i, w)
tra.write(0, 0, "One line for each transport: not possible yet", title)
tra.merge_range(2, 0, 2, 6, "None of the %d entries in the five files has a transport number, a tray number, or the start "
                "and end of a run. All five files were written by people; none is a log from FLS or from the lift. "
                "This is a gap in the folder. It does not mean that the lift made no runs." % len(E), red_box)
tra.set_row(2, 46)
tra.write(4, 0, "What one line for each transport needs", h2)
for c, h in ((0, "No."), (1, "What"), (3, "In the five files?"), (4, "Expected in the missing file")):
    tra.write(5, c, h, head)
tra.merge_range(5, 1, 5, 2, "What one line needs", head)
NEED = [("Number of the transport or order", "No", D.ORD),
        ("Tray number", "No", "Both missing files"),
        ("From where, to where", "No. Only \"at the laser\", once (line 12)", "Both missing files"),
        ("When it was ordered", "No", D.ORD),
        ("When the run started and ended", "No", D.LOG),
        ("How long the tray waited", "\"A few minutes\", once (line 12)", "Both missing files, side by side"),
        ("By hand or ordered by FLS", "Only for the five test runs (line 8)", D.LOG),
        ("Fault", "E-117, once (line 3)", D.LOG)]
r = 5
for i, (a, b, c) in enumerate(NEED, 1):
    r += 1
    tra.write_number(r, 0, i, num)
    tra.merge_range(r, 1, r, 2, a, cell)
    tra.write_string(r, 3, b, cell)
    tra.write_string(r, 4, c, cell)
r += 2
tra.write(r, 0, "Places where the files speak of a transport or a tray. None of them can be identified.", h2)
r += 1
for c, h in enumerate(["No.", "Day, time of the entry", "What the files say", "What they do not say",
                       "Missing file that would answer it", "Look there at", "Where I read it"]):
    tra.write(r, c, h, head)
tra.set_row(r, 30)
for i, m in enumerate(D.MENTIONS, 1):
    r += 1
    ev = D.EVENTS[m["line"] - 1]
    e0 = BY[m["keys"][0]]
    when = "%s, %s" % (e0["day"].strftime("%d %b"), e0["time_written"] or "during the visit")
    where = "; ".join("%s, %s" % ({"chat": "Chat", "maint": "Maintenance list", "report": "Service report"}[BY[k]["file"]],
                                  BY[k]["place"]) for k in m["keys"]) + " (line %d of the list)" % ev["n"]
    vals = [when, m["known"], m["unknown"], m["missing"], m["window"], where]
    tra.write_number(r, 0, i, num)
    for c, v in enumerate(vals, 1):
        tra.write_string(r, c, v, cell)
    set_height(tra, r, list(zip(vals, W[1:])))
tra.set_landscape(); tra.set_paper(9); tra.fit_to_pages(1, 0)
tra.set_footer("&L&8Lift list, 24 November 2026&R&8Page &P of &N")

# ------------------------------------------------------------------ Every entry
EW = [6, 26, 19, 13, 15, 15, 18, 64, 64, 32, 15, 28]
EH = ["No.", "File", "Line or row", "Date as written", "Read as", "Time as written", "Who", "As written", "In English",
      "The lift is called", "Line in the list", "Status"]
for i, w in enumerate(EW):
    ent.set_column(i, i, w)
ent.write(0, 0, "Every entry of the five files, word for word", title)
ent.write(1, 0, "Search here for any spelling a file uses. The English is my translation. Dates are read as day.month.year; "
                "the text of the files is unchanged.", sub)
for i, h in enumerate(EH):
    ent.write(3, i, h, head)
ent.set_row(3, 30)
r = 3
WORD = {"before": "older than 16 November, kept as history", "general": "general information, no event"}
ASOF, _ = D.pcs_as_of()
for e in E:
    r += 1
    labelled = e["file"] != "chat" and any(l for l, _ in e["parts"])
    de = " | ".join(("%s: %s" % (l, t)) if labelled and l else t for l, t in e["parts"])
    en = " | ".join(("%s: %s" % (D.LABEL_EN[l], D.EN[t])) if labelled and l else D.EN[t] for l, t in e["parts"])
    home = HOME.get(e["key"])
    where = ("%d" % home if home else "–") + ("; also %s" % ", ".join(map(str, ALSO[e["key"]])) if ALSO[e["key"]] else "")
    status = "in the list" if home else WORD[STATUS[e["key"]]]
    ent.write_number(r, 0, e["no"], num)
    ent.write_string(r, 1, D.FILE_TITLE[e["file"]], cell)
    ent.write_string(r, 2, e["place"], cell)
    ent.write_string(r, 3, e["date_written"] or "Stand: %s" % ASOF.strftime("%d.%m.%Y"), cell)
    ent.write_datetime(r, 4, dt.datetime.combine(e["day"] or ASOF, dt.time()), day)
    ent.write_string(r, 5, e["time_written"] or "no time", cell)
    ent.write_string(r, 6, e["who"] or "–", cell)
    ent.write_string(r, 7, de, cell)
    ent.write_string(r, 8, en, cell)
    ent.write_string(r, 9, e["lift"] or "–", cell)
    ent.write_string(r, 10, where, cell)
    ent.write_string(r, 11, status, cell)
    set_height(ent, r, [(de, EW[7]), (en, EW[8]), (status, EW[11]), (e["lift"] or "", EW[9]),
                        ("x" * 20 if not e["date_written"] else "", EW[3])])
ENT_FIRST, ENT_LAST = 5, r + 1
ent.freeze_panes(4, 3)
ent.autofilter(3, 0, r, len(EH) - 1)
ent.set_landscape(); ent.set_paper(8); ent.fit_to_pages(1, 0); ent.repeat_rows(3)
ent.set_footer("&L&8Lift list, 24 November 2026&R&8Page &P of &N")

# ------------------------------------------------------------------ Read first
FW = [44, 50, 12, 62]
for i, w in enumerate(FW):
    first.set_column(i, i, w)
first.write(0, 0, "Lift in the sheet metal hall: what the five files say", title)
first.write(1, 0, "16 to 24 November 2026. Made on Tuesday, 24 November 2026, 13:40. Nothing in your files was changed.", sub)
first.merge_range(3, 0, 3, 3, "There is no list by transport yet. No entry in the five files has a transport number, a tray "
                  "number, or the start and end of a run. The files that record transports are not in the folder. "
                  "This does not mean that the lift made no runs.", red_box)
first.set_row(3, 46)
r = 5
first.write(r, 0, "The sheets", h2)
for name, text in (("List", "One line for each event, with what each file says about it."),
                   ("Transports", "What one line for each transport needs, and the %d places where the files speak of one." % len(D.MENTIONS)),
                   ("Every entry", "All %d entries word for word, with line or row, in English, and where each one is in the list." % len(E))):
    r += 1
    first.write_url(r, 0, "internal:'%s'!A1" % name, F(border=1, border_color=LINE, font_color=BLUE, underline=1), name)
    first.merge_range(r, 1, r, 3, text, cell)

r += 2
first.write(r, 0, "Missing files", h2)
r += 1
first.write(r, 0, "File", head); first.write(r, 1, "What stays open without it", head)
first.merge_range(r, 2, r, 3, "Who can get it", head)
MISSING = [
    ("Transport orders from FLS, 16 to 24 November", "Which tray had to go where, and when it was ordered",
     "IT. FLS runs on srv-fls (computer list, row 2)."),
    ("Run log of the lift (LiftControl), 16 to 24 November", "Which runs took place, when each one started and ended, by hand or "
     "ordered by FLS", "Ohlwein. Only the manufacturer has access to the lift's computer (computer list, row 6). The logs were "
     "backed up on 23 November (service report, item 1)."),
    ("Settings of the lift's new computer", "Where it takes its time from", "Ohlwein."),
    ("Newer export of the chat", "How the lift has run since 09:31 today", "The shift leaders."),
]
for a, b, c in MISSING:
    r += 1
    first.write_string(r, 0, a, cellb); first.write_string(r, 1, b, cell)
    first.merge_range(r, 2, r, 3, c, cell)
    set_height(first, r, [(a, 40), (b, FW[1]), (c, FW[2] + FW[3])])

r += 2
first.write(r, 0, "Waits for your yes or no: one name for the lift", h2)
names = collections.Counter((e["lift"].lower() if e["file"] == "chat" else e["lift"], e["file"]) for e in E if e["lift"])
N_NAMES = sum(names.values())
r += 1
first.write(r, 0, "Name as written", head); first.write(r, 1, "File", head)
first.merge_range(r, 2, r, 3, "Entries with this name", head)
show = {"lift": "Lift, lift"}
NAME_ROWS = []
for (nm, fk), n in names.items():
    r += 1
    NAME_ROWS.append((show.get(nm, nm), D.FILE_TITLE[fk], n))
    first.write_string(r, 0, show.get(nm, nm), cellb); first.write_string(r, 1, D.FILE_TITLE[fk], cell)
    first.write_number(r, 2, n, num); first.write_blank(r, 3, None, cell)
r += 1
first.merge_range(r, 0, r, 3, "Yes: these %d entries count as one machine, LIFT. Every entry keeps its own spelling. "
                  "No: each name stays a machine of its own, and lines with more than one file stay a proposal." % N_NAMES, yes_box)
first.set_row(r, 32)

r += 2
first.write(r, 0, "The files I read", h2)
r += 1
for c, h in enumerate(["File", "Covers", "Entries", "Please note"]):
    first.write(r, c, h, head)
per = collections.Counter(e["file"] for e in E)
old = collections.Counter(e["file"] for e in E if STATUS[e["key"]] == "before")
READ = [("chat", "16.11.2026 13:46 to 24.11.2026 09:31", "Ends %s before now. Gives the time of the message, not of the stop." % T["chat_gap"]),
        ("maint", "14.07.2026 to 24.11.2026", "Gives the day, no time. %d entries are older than 16 November." % old["maint"]),
        ("report", "23.11.2026, 15:42 to 17:20", "One visit, %d statements." % per["report"]),
        ("fls", "06.10.2026 to 23.11.2026 22:31", "%d entries are older than 16 November. 4.18.0 is followed by 4.18.2; there is no entry for 4.18.1." % old["fls"]),
        ("pcs", "As of 02.11.2026", "%d days old. Older than the lift's new computer." % T["pcs_age"])]
for fk, cov, nt in READ:
    r += 1
    first.write_string(r, 0, D.FILES[fk].name, cell); first.write_string(r, 1, cov, cell)
    first.write_number(r, 2, per[fk], num); first.write_string(r, 3, nt, cell)
    set_height(first, r, [(D.FILES[fk].name, FW[0]), (nt, FW[3])])

r += 2
first.write(r, 0, "Count (the sheet counts itself)", h2)
res_rng = "List!$F$%d:$F$%d" % (LIST_FIRST, LIST_LAST)
st_rng = "'Every entry'!$L$%d:$L$%d" % (ENT_FIRST, ENT_LAST)
cnt = collections.Counter(ev["result"] for ev in D.EVENTS)
inlist = len(HOME); before = sum(v == "before" for v in STATUS.values()); general = sum(v == "general" for v in STATUS.values())
COUNT = [
    ("Lines in the list", "=COUNT(List!$A$%d:$A$%d)" % (LIST_FIRST, LIST_LAST), len(D.EVENTS)),
    ("   fits: two or more files say the same", '=COUNTIF(%s,"fits")' % res_rng, cnt[D.FITS]),
    ("   does not fit: the files do not go together on one point", '=COUNTIF(%s,"does not fit")' % res_rng, cnt[D.NOT]),
    ("   one file only: nothing to compare with", '=COUNTIF(%s,"one file only")' % res_rng, cnt[D.ONE]),
    ("Entries in the five files", "=COUNT('Every entry'!$A$%d:$A$%d)" % (ENT_FIRST, ENT_LAST), len(E)),
    ("   in a line of the list", '=COUNTIF(%s,"in the list")' % st_rng, inlist),
    ("   older than 16 November, kept as history", '=COUNTIF(%s,"older than*")' % st_rng, before),
    ("   general information, no event", '=COUNTIF(%s,"general*")' % st_rng, general),
]
for lab, fx, val in COUNT:
    r += 1
    first.write_string(r, 0, lab, cell if lab.startswith(" ") else cellb)
    first.write_formula(r, 1, fx, F(border=1, border_color=LINE, align="left"), val)
first.set_portrait(); first.set_paper(9); first.fit_to_pages(1, 1)
first.set_footer("&L&8Lift list, 24 November 2026&R&8Page &P of &N")
first.activate()
wb.close()

assert cnt[D.FITS] + cnt[D.NOT] + cnt[D.ONE] == len(D.EVENTS)
assert inlist + before + general == len(E)
print("written:", OUT)
print("lines in the list: %d = fits %d + does not fit %d + one file only %d" % (len(D.EVENTS), cnt[D.FITS], cnt[D.NOT], cnt[D.ONE]))
print("entries: %d = in the list %d + older than 16 November %d + general information %d" % (len(E), inlist, before, general))
print("entries by file:", dict(per))
print("names of the lift:", NAME_ROWS, "together", N_NAMES)
print("places that mention a transport: %d" % len(D.MENTIONS))
print("time spans:", T)
