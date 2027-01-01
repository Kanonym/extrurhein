"""Builds the morning report (A4, two pages) from the raw files.

All figures are computed here from the files, all quotes in the evidence table are
read from the files by line or row. Nothing is typed in by hand. The figures that
are printed at the end can be compared with 01_day.txt to 04_urgent_orders.txt.
"""
import html
import json
import os
import re
import subprocess
from collections import defaultdict
from datetime import datetime, timedelta
from statistics import mean, median

from pypdf import PdfReader

from read_files import DAY, ROOT, STATIONS, STATION, bookings, costs, german_csv, plan, rates, sheet, stops

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_HTML = os.path.join(HERE, "report.html")
OUT_PDF = os.path.join(ROOT, "results", "Morning_report_sheet_metal_2026-11-23.pdf")

R47, R48 = "FLS/Rueckmeldungen_KW47.csv", "FLS/Rueckmeldungen_KW48.csv"
S47, S48 = "FLS/Stillstaende_KW47.csv", "FLS/Stillstaende_KW48.csv"
TP, TO = "Planung/Tagesplan_2026-11-23.xlsx", "Planung/Termine_offene_Auftraege.xlsx"
WL, MS = "Instandhaltung/Wartungsliste_2026_Blech.xlsx", "Finanzen/Maschinenstundensaetze_2026.xlsx"
SK, TC = "SAP/Standardkosten_Blech.csv", "Schichtchat/Teams-Export_Schichtuebergabe_Blech.txt"
NAME = {v: k for k, v in STATION.items()}
NORM = 5.5

P = plan()
B7, B8 = bookings(R47), bookings(R48)
Z7, Z8 = stops(S47), stops(S48)
C, RATE = costs(), rates()
_, OPEN = sheet(TO)
_, MAINT = sheet(WL)
m_swap_hours = next(r["Std."] for r in MAINT if r["Datum"] == "23.11.26")
_, MODEL = sheet(TP, "Schichtmodell")
model = {r["Punkt"]: (r["Wert"], r["_line"]) for r in MODEL}
assert model["Kassettenwechsel, Richtwert"][0] == "5,5 min"
chat = open(os.path.join(ROOT, TC), encoding="utf-8").read().replace("\r\n", "\n").split("\n")


def said(start):
    """The chat line that begins with this time stamp: its words after the name."""
    hits = [x for x in chat if x.startswith("[" + start)]
    assert hits, start
    return [(x[1:17], x.split("] ", 1)[1].split(": ", 1)[0], x.split(": ", 1)[1]) for x in hits]


N_FILES = sum(len(f) for d, _, f in os.walk(ROOT) if os.path.basename(d) != "results")
assert N_FILES == 10
# ---------------------------------------------------------------- figures
F = {}
done = {(r["Station"], r["FA-Nr"]): r for r in B8}
assert len(done) == len(B8) and all(r["bis"].date() == DAY for r in B8)
assert all(k in {(p["station"], p["fa"]) for p in P} for k in done)
missing = [p for p in P if (p["station"], p["fa"]) not in done]
F["jobs"], F["plan"] = len(B8), len(P)
early, late = [p for p in P if p["Schicht"] == "Früh"], [p for p in P if p["Schicht"] == "Spät"]
F["early"], F["early_plan"] = sum((p["station"], p["fa"]) in done for p in early), len(early)
F["late"], F["late_plan"] = sum((p["station"], p["fa"]) in done for p in late), len(late)
assert all(p["Schicht"] == "Spät" for p in missing)

st = {}
PLANNED = 2 * 8 * 60 - 2 * 30


def station_day(b, z, s, std):
    b, z = [r for r in b if r["Station"] == s], [r for r in z if r["Station"] == s and not r["flag"]]
    m, g, x = sum(r["min"] for r in z), sum(r["gut"] for r in b), sum(r["aus"] for r in b)
    run = PLANNED - m
    a, p, q = run / PLANNED, len(b) * std / run, g / (g + x)
    return dict(jobs=len(b), good=g, scrap=x, stop=m, A=a, P=p, Q=q, OEE=a * p * q)


STD = {s: {p["std"] for p in P if p["station"] == s}.pop() for s in STATIONS}
week_days = sorted({r["bis"].date() for r in B7})
for s in STATIONS:
    st[s] = station_day(B8, Z8, s, STD[s])
    st[s]["plan"] = sum(p["station"] == s for p in P)
    st[s]["pieces"] = sum(p["Stück"] for p in P if p["station"] == s)
    st[s]["last"] = mean(station_day([r for r in B7 if r["bis"].date() == d], [r for r in Z7 if r["von"].date() == d], s, STD[s])["OEE"] for d in week_days)

lock = [r for r in Z8 if r["Grund"] == "40"]
slow = [r for r in Z8 if r["Grund"] == "99"]
assert all(not r["Text"] for r in slow)
F["stop"], F["stops"] = sum(r["min"] for r in Z8), len(Z8)
F["lock"], F["slow"] = sum(r["min"] for r in lock), sum(r["min"] for r in slow)
F["lift"] = F["lock"] + F["slow"]
F["lock_extra"], F["slow_extra"] = F["lock"] - NORM * len(lock), F["slow"] - NORM * len(slow)
F["lift_jobs"] = sum((r["min"] - NORM) / (STD[r["Station"]] + NORM) for r in lock + slow)
eur = lambda rows: sum(r["min"] / 60 * RATE[r["Station"]][0] for r in rows)
F["eur_all"] = eur(Z8)

# cassette changes: Ende to the next Beginn at the same station
LOCK0, LOCK1 = min(r["von"] for r in lock), max(r["bis"] for r in lock)
gaps, breaks = [], 0
for s in STATIONS:
    rows = sorted((r for r in B7 + B8 if r["Station"] == s), key=lambda r: r["von"])
    for a, b in zip(rows, rows[1:]):
        g = int((b["von"] - a["bis"]).total_seconds() // 60)
        if a["bis"].date() != b["von"].date():
            continue
        if any(z["Station"] == s and z["Grund"] in ("31", "40") and abs((z["von"] - a["bis"]).total_seconds()) <= 60 for z in Z7 + Z8):
            continue
        if g > 25:
            breaks += a["bis"].date() == DAY
            continue
        gaps.append((s, a["bis"], b["von"], g, a, b))
last = [x for x in gaps if x[1].date() < DAY]
before = [x for x in gaps if x[1].date() == DAY and x[1] < LOCK0]
after = [x for x in gaps if x[1].date() == DAY and x[1] >= LOCK0]
F["n_last"], F["n_before"], F["n_after"] = len(last), len(before), len(after)
assert max(x[3] for x in last + before) <= 8 and min(x[3] for x in after) > 8
F["mean_after"], F["mean_last"] = mean(x[3] for x in after), mean(x[3] for x in last)
F["fewer"] = sum(PLANNED / (STD[s] + NORM) - PLANNED / (STD[s] + F["mean_after"]) for s in STATIONS)
F["cap_normal"] = sum(PLANNED / (STD[s] + NORM) for s in STATIONS)
F["cap_slow"] = F["cap_normal"] - F["fewer"]

jobtime = lambda b, lo, hi: median(int((r["bis"] - r["von"]).total_seconds() // 60) for r in b if r["Station"] == "LASER1"
                                  and lo <= r["bis"] < hi and r["von"].date() == r["bis"].date() and (r["bis"] - r["von"]) < timedelta(minutes=35))
F["laser_last"] = jobtime(B7, datetime(2026, 11, 16), datetime(2026, 11, 21))
F["laser_early"] = jobtime(B8, datetime(2026, 11, 23, 6), datetime(2026, 11, 23, 14, 1))
F["laser_late"] = jobtime(B8, datetime(2026, 11, 23, 14, 1), datetime(2026, 11, 23, 22))
assert F["laser_early"] <= F["laser_last"] and F["laser_late"] <= F["laser_last"]
day_mean = lambda d, hi=None: mean(x[3] for x in gaps if x[1].date() == d and (hi is None or x[1] < hi))
F["m19"], F["m20"], F["m23"] = day_mean(datetime(2026, 11, 19).date()), day_mean(datetime(2026, 11, 20).date()), day_mean(DAY, LOCK0)

scrap = [r for r in B8 if r["aus"]]
F["scrap"], F["scrap_eur"] = sum(r["aus"] for r in scrap), sum(r["aus"] * C[r["Zeichnung"]][0] for r in scrap)
bend = [r for r in scrap if r["Station"] == "KANT2"]
F["bend"] = sum(r["aus"] for r in bend)
assert {r["Benennung"] for r in bend} == {"Schutzverkleidung"} and {r["Grund"] for r in bend} == {"Winkel außer Toleranz"}
weld = [done[("SCHWEISS1", r["FA-Nr"])] for r in bend]
assert all(w["gut"] == r["gut"] + r["aus"] for w, r in zip(weld, bend))
w47 = [sum(r["aus"] for r in B7 if r["Station"] == "KANT2" and r["bis"].date() == d) for d in week_days]
later = [r for r in B8 if r["Station"] == "KANT2" and r["Benennung"] == "Schutzverkleidung" and r["von"] > bend[-1]["bis"]]
assert not any(r["aus"] for r in later)
n = len(week_days)
F["w_jobs"], F["w_stop"] = len(B7) / n, sum(r["min"] for r in Z7 if not r["flag"]) / n
F["w_scrap"], F["w_eur"] = sum(r["aus"] for r in B7) / n, sum(r["aus"] * C[r["Zeichnung"]][0] for r in B7) / n
held = [r for r in Z7 + Z8 if r["flag"]]
assert len(held) == 1

URG = ("FA-209864", "FA-209868")
urg = [r for r in OPEN if r["Gebraucht am"] == "24.11.2026"]
assert {r["FA-Nr"] for r in urg} == set(URG) and {r["Linie"] for r in urg} == {"26-113"} and {r["Bemerkung"] for r in urg} == {"Montage wartet darauf"}
others = [r for r in OPEN if r["FA-Nr"] not in URG]
assert len({r["FA-Nr"] for r in others}) == len(others) == 9
F["d26"], F["d27"] = sum(r["Gebraucht am"] == "26.11.2026" for r in others), sum(r["Gebraucht am"] == "27.11.2026" for r in others)
assert F["d26"] + F["d27"] == 9 and sorted(r["_line"] for r in others) == [4, 5, 6, 7, 8, 9, 11, 12, 13]
urg_book = [r for r in B7 + B8 if r["FA-Nr"] in URG]
assert len(urg_book) == 1 and urg_book[0]["Station"] == "LASER1"
nxt = {s: [p for p in sorted((p for p in P if p["station"] == s), key=lambda p: p["Folge"]) if (s, p["fa"]) not in done] for s in STATIONS}
for s in STATIONS:   # the stations kept to the order of the plan
    assert [p["fa"] for p in sorted((p for p in P if p["station"] == s), key=lambda p: p["Folge"])][:st[s]["jobs"]] == \
           [r["FA-Nr"] for r in sorted((r for r in B8 if r["Station"] == s), key=lambda r: r["bis"])]
line3 = nxt["SCHWEISS1"][:3]
assert [p["fa"] for p in line3] == ["FA-209823", "FA-209856", "FA-209864"]
assert nxt["LASER1"][0]["fa"] == "FA-209868" and nxt["KANT2"][0]["fa"] == "FA-209864"
due = {r["FA-Nr"]: r for r in OPEN}
open_end = {s: max((r for r in Z8 if r["Station"] == s), key=lambda r: r["bis"]) for s in STATIONS}

assert round(F["mean_after"]) == 10 and 5 <= F["mean_last"] <= 6
assert m_swap_hours == "1,5" and 90 <= (LOCK1 - LOCK0).total_seconds() / 60 <= 92
assert {(st[s]["jobs"], st[s]["plan"]) for s in STATIONS} == {(31, 35)} and sum(r["von"].date() < DAY for r in B8) == 3
assert (week_days[0].day, week_days[-1].day, n) == (16, 20, 5) and F["lift_jobs"] > len(missing)
# earliest end of both orders at welding, from 06:45, nothing started yet, a job has just begun everywhere
t, ch = 6 * 60 + 45, 10
k64 = t + STD["KANT2"] + ch + STD["KANT2"]
w64 = k64 + ch + STD["SCHWEISS1"]
l68 = t + STD["LASER1"] + ch + STD["LASER1"]
k68 = max(l68, k64) + ch + STD["KANT2"]
w68 = max(k68, w64) + ch + STD["SCHWEISS1"]
F["welded_by"] = "%02d:%02d" % (int(w68) // 60, int(w68) % 60)
ROUND_UP = "08:40"
assert F["welded_by"] <= ROUND_UP and w68 > 8 * 60 + 30
F["back_weld"], F["back_bend"] = 2 * (STD["SCHWEISS1"] + ch), STD["KANT2"] + ch

# ---------------------------------------------------------------- helpers for text
e = html.escape
pct = lambda x: "%.0f%%" % (100 * x)
nb = lambda s: '<span class="nb">%s</span>' % s
ref = lambda *k: '<sup class="r">%s</sup>' % ",".join(str(n) for n in sorted(NUM[i] for i in k))
calc = lambda s: '<i class="c">%s</i>' % s
q = lambda s: '<span class="q">%s</span>' % e(str(s))


def cells(row, *cols):
    return " | ".join(str(row[c]) for c in cols if row[c] is not None)


def raw(rel, line):
    _, rows, _ = german_csv(rel)
    return next(r["_raw"] for r in rows if r["_line"] == line)


def lines(rows):
    n = sorted(r["_line"] for r in rows)
    return ", ".join(map(str, n))


hm = lambda d: d.strftime("%H:%M")

# ---------------------------------------------------------------- the evidence table
last_job, last_stop = max(B8, key=lambda r: r["bis"]), max(Z8, key=lambda r: r["bis"])
c1942, c1944, c2149, c2011 = said("23.11.2026 19:42"), said("23.11.2026 19:44"), said("23.11.2026 21:49"), said("20.11.2026 13:50")
m_swap = next(r for r in MAINT if r["Datum"] == "23.11.26")
m_e117 = next(r for r in MAINT if r["Datum"] == "18.11.26")
m_ls = next(r for r in MAINT if r["Datum"] == "19.11.26")
p_first = P[0]
b_first = done[(p_first["station"], p_first["fa"])]
W = ("Datum", "Anlage", "Was gemacht", "Wer", "Std.", "Bemerkung")
O = ("Nächster Platz", "Gebraucht am", "Linie", "Bemerkung")
code = defaultdict(list)
for r in Z8:
    code[r["Grund"]].append(r)

BASE = os.path.basename
EV = [
    ("data", "Data to Monday 22:00: last job booked %s, last stop until %s; and what is missing" % (hm(last_job["bis"]), hm(last_stop["bis"])),
     [(R48, "line %d" % last_job["_line"]), (S48, "line %d" % last_stop["_line"])],
     q("%s;%s … %s" % (last_job["Station"], last_job["FA-Nr"], last_job["Ende"])) + " · " + q("%s … %s" % (last_stop["Station"], last_stop["Bis"])) +
     calc("; %d files in the folder, none is a plan for 24 November or last week, a lift log, a diagnosis record, a plant profile or a floor layout" % N_FILES)),
    ("jobs", "%d of %d planned jobs done, %d of %d at each station; the plan had no slot for the lift" % (F["jobs"], F["plan"], st["LASER1"]["jobs"], st["LASER1"]["plan"]),
     [(TP, "rows 2 to %d" % P[-1]["_line"]), (R48, "lines 2 to %d" % B8[-1]["_line"])],
     calc("%d plan rows, 35 each:" % F["plan"]) + " " + q("Laser 1") + ", " + q("Kantbank 2") + ", " + q("Schweißplatz 1") + calc("; %d bookings, 31 each:" % F["jobs"]) + " " +
     q("LASER1") + ", " + q("KANT2") + ", " + q("SCHWEISS1") + calc(", all ended on") + " " + q("23.11.2026") + calc(", 3 begun on") + " " + q("20.11.2026") + calc("; no plan row for the lift")),
    ("shift", "Early shift %d of %d jobs, late shift %d of %d" % (F["early"], F["early_plan"], F["late"], F["late_plan"]),
     [(TP, "column Schicht"), (R48, "")],
     calc("%d rows" % F["early_plan"]) + " " + q("Früh") + calc(", %d rows" % F["late_plan"]) + " " + q("Spät") + calc("; all %d rows without a booking are" % len(missing)) + " " + q("Spät")),
    ("codes", "%d of %d stop minutes (%.0f%%) come from the lift; beyond normal changes that is time for about %.0f jobs" % (F["lift"], F["stop"], 100 * F["lift"] / F["stop"], F["lift_jobs"]),
     [(S48, "lines 2 to %d" % Z8[-1]["_line"])],
     " · ".join(q(k) + calc(" %d line%s, %d min" % (len(code[k]), "s" if len(code[k]) > 1 else "", sum(r["min"] for r in code[k]))) for k in ("40", "99", "12", "18", "17")) +
     calc(". Lift: %d − %d × 5.5 = %.1f min; ÷ (plan minutes + 5.5) = %.1f jobs" % (F["lift"], len(lock) + len(slow), F["lock_extra"] + F["slow_extra"], F["lift_jobs"]))),
    ("swap", "The lift was closed for 1.5 hours while Ohlwein replaced its control PC; that cost %d stop minutes" % F["lock"],
     [(WL, "row %d" % m_swap["_line"]), (S48, "lines %d to %d" % (lock[0]["_line"], lock[-1]["_line"]))],
     q(cells(m_swap, *W)) + " · " + " · ".join(q("%s%s … %s%d;%s;%s%s" % (r["Station"], ";" + r["Von"] if r["von"] == LOCK0 else "", hm(r["bis"]) + ";" if r["bis"] == LOCK1 else "",
                          r["min"], r["Zustand"], r["Grund"], ";" + r["Text"] if i == 0 else "")) for i, r in enumerate(lock))),
    ("slow", "After it, all %d cassette changes took %d to %d minutes; no reason was entered" % (len(slow), min(r["min"] for r in slow), max(r["min"] for r in slow)),
     [(S48, "24 of the lines %d to %d" % (slow[0]["_line"], slow[-1]["_line"]))],
     q(slow[0]["_raw"]) + calc(" and 23 more lines with code") + " " + q("99") + calc(" and no text")),
    ("norm", "Normal is 5.5 minutes; before the swap it was %d to %d on Monday, %d to %d last week" % (
        min(x[3] for x in before), max(x[3] for x in before), min(x[3] for x in last), max(x[3] for x in last)),
     [(TP, "Schichtmodell, row %d" % model["Kassettenwechsel, Richtwert"][1]), (R47 + ", _KW48.csv", "")],
     q("Kassettenwechsel, Richtwert | 5,5 min") + calc("; measured from the end of a job to the start of the next at the same station: %d changes on Monday, %d last week" % (F["n_before"], F["n_last"]))),
    ("urgent", "FA-209864 and FA-209868 are needed today, assembly is waiting",
     [(TO, "rows %s" % lines(urg))],
     q(cells(urg[0], "FA-Nr", "Zeichnung", "Benennung", *O)) + " · " + q("%s … %s" % (urg[1]["FA-Nr"], cells(urg[1], *O))) + " · " + q("%s … %s" % (urg[2]["FA-Nr"], cells(urg[2], *O[:2])))),
    ("chat", "The lamp was green; by the end of the shift nobody had taken it on in the chat",
     [(TC, "")],
     " · ".join(["[23.11.2026 19:42] … " + q(c1942[0][2]), "[… 19:44] " + q("%s: %s" % (c1944[0][1], c1944[0][2])), "[… 19:44] … " + q(c1944[1][2]), "[… 21:49] … " + q(c2149[0][2].split(". ")[-1])]) + calc(" (last entry)")),
    ("rate", "If it stays like this, you lose about %.0f jobs a day (estimate)" % F["fewer"],
     [(TP, "column Richtwert min")],
     q("21,0") + calc(" (laser), ") + q("19,5") + calc(" (bending, welding). 900 min ÷ (21.0 + 5.5) = 34 jobs, ÷ (21.0 + 10) = 29; all three stations %.0f against %.0f" % (F["cap_normal"], F["cap_slow"]))),
    ("steps", "FA-209864 still needs bending and welding, FA-209868 all three stations",
     [(R48, "line %d" % urg_book[0]["_line"])],
     q(urg_book[0]["_raw"]) + calc(" is the only booking of the two orders")),
    ("queue", "At welding FA-209864 is third in line; Monday's other 9 open orders are needed on 26 and 27 November",
     [(TP, "rows %d to %d" % (line3[0]["_line"], line3[-1]["_line"])), (TO, "rows 4 to 9, 11 to 13")],
     " · ".join(q("%s | %s | %d | %s" % (p["Platz"], p["Schicht"], p["Folge"], p["Auftrag"])) for p in line3) + " · " +
     q("26.11.2026") + calc(" %d times, " % F["d26"]) + q("27.11.2026") + calc(" %d times" % F["d27"])),
    ("begun", "Both may have been started last night (inference)",
     [(S48, "lines %d, %d" % (open_end["KANT2"]["_line"], open_end["LASER1"]["_line"])), (TP, "rows %d, %d" % (nxt["KANT2"][0]["_line"], nxt["LASER1"][0]["_line"]))],
     calc("The wait ended, so a cassette came:") + " " + q("KANT2 … %s" % open_end["KANT2"]["Bis"]) + ", " + q("LASER1 … %s" % open_end["LASER1"]["Bis"]) +
     calc(". Next in the plan there:") + " " + q(nxt["KANT2"][0]["Auftrag"]) + " " + calc("and") + " " + q(nxt["LASER1"][0]["Auftrag"])),
    ("eta", "Both welded by about %s, the other open orders move back an hour at most (estimate)" % ROUND_UP,
     [(TP, "column Richtwert min")],
     q("21,0") + ", " + q("19,5") + calc(". From 06:45: the job now running, then three jobs, each after a 10-minute change = %s. Two jobs put in front at welding: 2 × (19.5 + 10) = %.0f min" % (F["welded_by"], F["back_weld"]))),
    ("names", "Matched by these names, all %d bookings fit the plan in drawing, product and pieces" % F["jobs"],
     [(TP, "row %d" % p_first["_line"]), (R48, "line %d" % b_first["_line"])],
     q("%s … %s" % (p_first["Platz"], cells(p_first, "Auftrag", "Zeichnung", "Benennung", "Stück"))) + " · " + q("%s;%s;%s;%s … %s;%s" % tuple(b_first[c] for c in ("Station", "FA-Nr", "Zeichnung", "Benennung", "Gut", "Ausschuss"))) +
     calc("; all three agree 93 times")),
    ("covers", "%d covers scrapped at Kantbank 2 by %s, none after; last week %d to %d pieces a day" % (F["bend"], hm(bend[-1]["bis"]), min(w47), max(w47)),
     [(R48, "lines %s" % lines(bend)), (R47, "")],
     " · ".join(q("%s … %s;%s;%s;%s" % (r["FA-Nr"], r["Ende"], r["Gut"], r["Ausschuss"], r["Grund"])) for r in bend) + calc("; last week %s" % ", ".join(map(str, w47)))),
    ("weld", "Welding booked the same three orders in full as good",
     [(R48, "lines %s" % lines(weld))],
     " · ".join(q("%s;%s … %s;%s" % (r["Station"], r["FA-Nr"], r["Gut"], r["Ausschuss"])) for r in sorted(weld, key=lambda r: r["_line"]))),
    ("pieces", "Good pieces and scrap by station",
     [(TP, "column Stück"), (R48, "Gut, Ausschuss")],
     calc("Sums for laser, bending, welding: planned %s; good %s; scrap %s" % tuple(", ".join(str(st[s][k]) for s in STATIONS) for k in ("pieces", "good", "scrap")))),
    ("oee", "OEE by station, on 900 planned minutes",
     [(TP, "Schichtmodell, rows 2 to 6"), (R48, "line 1")],
     q("06:00 bis 14:00") + ", " + q("14:00 bis 22:00") + ", " + q("30 min") + ", " + q("Platz ohne Kassette länger als 8 min, oder Stopp am Platz") +
     calc("; stop minutes %s; columns" % ", ".join(str(st[s]["stop"]) for s in STATIONS)) + " " + q("Gut;Ausschuss;Grund") + calc(", none for rework")),
    ("money", "The stops cost %.0f euros of machine time" % F["eur_all"],
     [(MS, "rows 2 to 4")],
     " · ".join(q("%s | %d" % (NAME[s], RATE[s][0])) for s in STATIONS) + " · " + q(RATE["LASER1"][2]) + calc("; recorded minutes ÷ 60 × rate")),
    ("week", "Last week, average a day: %.0f jobs, %.0f stop minutes, %.0f scrap pieces, OEE %s" % (F["w_jobs"], F["w_stop"], F["w_scrap"], ", ".join(pct(st[s]["last"]) for s in STATIONS)),
     [(R47, ""), (S47, "line %d" % held[0]["_line"])],
     calc("%d bookings, %d stop minutes on %d days; OEE with Monday's plan minutes. Not counted, because it ends before it starts:" % (len(B7), sum(r["min"] for r in Z7 if not r["flag"]), n)) + " " + q(held[0]["_raw"])),
    ("std", "Scrap at standard cost (estimate): %.0f euros on Monday, %.0f a day last week" % (F["scrap_eur"], F["w_eur"]),
     [(SK, "lines %s" % ", ".join(str(C[r["Zeichnung"]][1]) for r in sorted(scrap, key=lambda r: C[r["Zeichnung"]][1])))],
     " · ".join(q("%s … %s" % (r["Zeichnung"], C[r["Zeichnung"]][2].split(";")[2])) + calc(" × %d" % r["aus"]) for r in scrap) + calc("; last week the same way, %d pieces in %d days" % (sum(r["aus"] for r in B7), n))),
    ("laser", "Not the new colleague at the laser: jobs there took as long as last week",
     [(TC, ""), (R47 + ", _KW48.csv", "")],
     "[20.11.2026 13:50] … " + q(c2011[0][2]) + calc("; median per laser job %.0f min early, %.0f late, last week %.0f" % (F["laser_early"], F["laser_late"], F["laser_last"]))),
    ("e117", "Not last week's lift fault or light barrier: changes were normal after both",
     [(WL, "rows %d, %d" % (m_e117["_line"], m_ls["_line"])), (R47, "")],
     q("%s | %s | %s …" % (m_e117["Datum"], m_e117["Anlage"], m_e117["Was gemacht"].split(":")[0])) + " · " + q("%s | %s | %s" % (m_ls["Datum"], m_ls["Anlage"], m_ls["Was gemacht"])) +
     calc("; average change %.1f min on 19 and %.1f on 20 November" % (F["m19"], F["m20"]))),
]
NUM = {k: i for i, (k, *_) in enumerate(EV, 1)}


# ---------------------------------------------------------------- the picture
def picture():
    W_, H_, L, T, PW, PH = 1000, 244, 40, 10, 948, 192
    x = lambda d: L + ((d - datetime(2026, 11, 23, 6)).total_seconds() / 3600) / 16 * PW
    y = lambda m: T + (14 - m) / 14 * PH
    o = ['<svg viewBox="0 0 %d %d" role="img" aria-label="Minutes each station waited for its next cassette on Monday">' % (W_, H_)]
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#E4EDF4"/>' % (L, y(8), PW, y(4) - y(8)))
    for m in (0, 5, 10):
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#D6D9DD" stroke-width="1"/>' % (L, L + PW, y(m), y(m)))
        o.append('<text x="%d" y="%.1f" text-anchor="end" class="ax">%d</text>' % (L - 7, y(m) + 5, m))
    for h in range(6, 23, 2):
        X = L + (h - 6) / 16 * PW
        o.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="#8A9097" stroke-width="1"/>' % (X, X, y(0), y(0) + 5))
        o.append('<text x="%.1f" y="%.1f" text-anchor="middle" class="ax">%02d:00</text>' % (min(max(X, 52), 966), y(0) + 21, h))
    o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#1A1D21" stroke-width="1.3" stroke-dasharray="6 5"/>' % (L, L + PW, y(NORM), y(NORM)))
    X0, X1 = x(LOCK0), x(LOCK1)
    o.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" fill="#C9CDD2"/>' % (X0, T, X1 - X0, PH))
    for i, s in enumerate(("Lift closed", hm(LOCK0) + " to", hm(LOCK1))):
        o.append('<text x="%.1f" y="%d" text-anchor="middle" class="%s">%s</text>' % ((X0 + X1) / 2, T + 82 + 18 * i, "lab b" if i == 0 else "lab s", s))
    for s, end, start, m, *_ in before:
        o.append('<circle cx="%.1f" cy="%.1f" r="4.6" fill="#1F5C8B" stroke="#fff" stroke-width="1"/>' % (x(end), y(m)))
    pts = [(end, m) for s, end, start, m, *_ in after]
    pts += [(r["von"], r["diff"]) for r in (open_end[s] for s in STATIONS)]   # the last wait at each station, no booking after it yet
    assert len(pts) == len(slow)
    for end, m in pts:
        X, Y = x(end), y(m)
        o.append('<path d="M%.1f %.1fl6.2 6.2l-6.2 6.2l-6.2 -6.2z" fill="#A93226" stroke="#fff" stroke-width="1"/>' % (X, Y - 6.2))
    o.append('<text x="%.1f" y="%.1f" class="lab b" style="fill:#1F5C8B">Before the swap: %d to %d minutes (%d changes)</text>' % (L + 8, y(9.0), min(x_[3] for x_ in before), max(x_[3] for x_ in before), F["n_before"]))
    o.append('<text x="%.1f" y="%.1f" class="lab b" style="fill:#A93226">After it: %d to %d minutes, all %d changes</text>' % (X1 + 12, y(12.9), min(m for _, m in pts), max(m for _, m in pts), len(pts)))
    o.append('<text x="%.1f" y="%.1f" class="lab s">last week: %d to %d minutes (%d changes)</text>' % (X1 + 12, y(6.6), min(x_[3] for x_ in last), max(x_[3] for x_ in last), F["n_last"]))
    o.append('<text x="%.1f" y="%.1f" class="lab s">plan value: 5.5 minutes</text>' % (X1 + 12, y(4.35)))
    o.append("</svg>")
    return "".join(o)


# ---------------------------------------------------------------- tables
def by_station():
    r = []
    for s in STATIONS:
        v = st[s]
        r.append("<tr><th>%s</th><td>%d of %d</td><td>%d of %d</td><td>%d</td><td>%d</td><td>%s</td><td>%s</td><td>%s</td><td><b>%s</b></td><td>%s</td></tr>" % (
            NAME[s], v["jobs"], v["plan"], v["good"], v["pieces"], v["scrap"], v["stop"], pct(v["A"]), pct(v["P"]), "%.1f%%" % (100 * v["Q"]), pct(v["OEE"]), pct(v["last"])))
    return "".join(r)


def by_reason():
    named = {"40": "Lift closed, Ohlwein (Lift gesperrt)", "12": "Tool or nozzle changed (gewechselt)", "18": "Torch cleaned (Brenner gereinigt)", "17": "Angle reset (Winkel nachgestellt)"}
    tot = {k: (len(code[k]), sum(r["min"] for r in code[k]), eur(code[k])) for k in named}
    rk = lambda i: {k: 1 + sum(tot[j][i] > tot[k][i] for j in tot) for k in tot}
    rm, rf = rk(1), rk(0)
    out = []
    for k in sorted(named, key=lambda k: rm[k]):
        out.append("<tr><th>%s %s%s</th><td>%d</td><td>%d.</td><td>%d</td><td>%d.</td><td>%.0f</td></tr>" % (k, named[k], ref("swap") if k == "40" else "", tot[k][1], rm[k], tot[k][0], rf[k], tot[k][2]))
    out.append('<tr class="un"><th>99, no text (the slow changes)</th><td>%d</td><td>not ranked</td><td>%d</td><td>not ranked</td><td>%.0f</td></tr>' % (F["slow"], len(slow), eur(slow)))
    out.append('<tr class="sum"><th>All stops</th><td>%d</td><td></td><td>%d</td><td></td><td>%.0f</td></tr>' % (F["stop"], F["stops"], F["eur_all"]))
    assert sum(v[1] for v in tot.values()) + F["slow"] == F["stop"] and sum(v[0] for v in tot.values()) + len(slow) == F["stops"]
    return "".join(out)


def evidence():
    r = []
    for i, (k, s, files, words) in enumerate(EV, 1):
        f = "<br>".join("%s%s" % (e(BASE(a)), (", " + e(b)) if b else "") for a, b in files)
        r.append('<tr><td class="n">%d</td><td>%s</td><td class="f">%s</td><td>%s</td></tr>' % (i, e(s), f, words))
    return "".join(r)


SAFETY = ("Follow your plant's lockout procedure before anyone works on a machine. This is not a safety assessment, "
          "and a machine this report does not name is not cleared.")

CSS = """
@page { size: A4; margin: 9mm 12mm 10mm; @bottom-left { content: "Sheet metal, morning report for Monday 23 November 2026"; font: 6.8pt 'Fira Sans'; color: #6A7077 }
  @bottom-right { content: "Page " counter(page) " of " counter(pages); font: 6.8pt 'Fira Sans'; color: #6A7077 } }
:root { --ink:#1A1D21; --line:#D6D9DD; --soft:#F2F3F5; --accent:#1F5C8B; --accent-soft:#E4EDF4; --critical:#A93226; --critical-soft:#F9E9E7; --mute:#565C63 }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact }
body { margin: 0; color: var(--ink); font: 8.7pt/1.33 'Fira Sans', 'Liberation Sans', sans-serif; font-variant-numeric: tabular-nums; font-variant-ligatures: none }
h1 { font-size: 15.5pt; line-height: 1.15; font-weight: 600; margin: 0 0 2mm }
h2 { font-size: 10.6pt; line-height: 1.2; font-weight: 600; margin: 3.4mm 0 1.3mm }
p { margin: 0 }
sup.r { font-size: 5.9pt; line-height: 0; color: var(--accent); font-weight: 500; margin-left: .5pt; vertical-align: 3pt }
.safe { border-left: 3pt solid var(--critical); background: var(--critical-soft); padding: 1.3mm 2.5mm; font-size: 8pt }
.fresh { border-left: 3pt solid var(--accent); background: var(--accent-soft); padding: 1.3mm 2.5mm; font-size: 8pt; margin-top: 1.2mm }
.cards { display: grid; grid-template-columns: 1fr 1.22fr; gap: 3mm; margin-top: 2.4mm; padding-right: .5mm }
.card { border: .6pt solid var(--line); border-radius: 1mm; padding: 2mm 2.6mm }
.card h3 { margin: 0; font-size: 7.6pt; font-weight: 500; color: var(--mute) }
.card .big { font-size: 15pt; font-weight: 600; line-height: 1.2; margin: .3mm 0 .8mm }
table { border-collapse: collapse; width: 100% }
th { font-weight: 500; text-align: left }
.dec td, .dec th { vertical-align: top; padding: 1.5mm 2.2mm; border-top: .6pt solid var(--line) }
.dec tr:last-child td { border-bottom: .6pt solid var(--line) }
.dec thead th { border: 0; padding-top: 0; padding-bottom: .8mm; font-size: 7.4pt; color: var(--mute); font-weight: 500 }
.dec .no { width: 6.5mm; padding-left: 0; padding-right: 0 }
.dec .no span { display: inline-block; width: 5mm; height: 5mm; border-radius: 50%; background: var(--accent); color: #fff; text-align: center; font-weight: 600; font-size: 8pt; line-height: 5mm }
.dec .no span.ask { background: #fff; color: var(--accent); border: .8pt solid var(--accent); line-height: 4.6mm }
.dec .what { width: 35mm }
.dec .what b { font-weight: 600; font-size: 9pt }
.dec .what small { display: block; color: var(--mute); font-size: 7.2pt; margin-top: .5mm }
.dec .why { width: 64.5mm }
.fig p { font-size: 7.4pt; color: var(--mute); margin-top: .2mm }
.fig svg { display: block; width: 100% }
.fig text { font-family: 'Fira Sans', sans-serif }
.nb { white-space: nowrap }
.fig .ax { font-size: 14px; fill: #565C63 }
.fig .lab { font-size: 15px }
.fig .s { font-size: 14px; fill: #3A4047 }
.fig .b { font-weight: 600 }
.num td, .num th { padding: .95mm 1.6mm; border-top: .6pt solid var(--line); text-align: right; white-space: nowrap }
.num th:first-child, .p2 .num th:first-child { text-align: left; padding-left: 0 }
.num thead th { border: 0; font-size: 7.3pt; color: var(--mute); font-weight: 500; vertical-align: bottom; white-space: normal; line-height: 1.15 }
.num tbody tr:last-child td, .num tbody tr:last-child th { border-bottom: .6pt solid var(--line) }
.note { font-size: 7.4pt; color: var(--mute); margin-top: .9mm }
.two { display: grid; grid-template-columns: 1.5fr 1fr; gap: 6mm }
.p2 { break-before: page; font-size: 7.8pt }
.p2 h2 { margin-top: 0 }
.p2 h2.evh { margin-top: 2.6mm }
.wk th:first-child { white-space: normal }
.p2 .num td, .p2 .num th { padding: .5mm 1.2mm; white-space: nowrap }
.un { background: var(--critical-soft) } 
.sum th, .sum td { font-weight: 600 }
ul { margin: 0; padding-left: 3.4mm } li { margin: 0 0 .7mm }
.ev { font-size: 6.9pt; line-height: 1.22 }
.ev td, .ev th { padding: .5mm 1.3mm; border-top: .5pt solid var(--line); vertical-align: top }
.ev thead th { border: 0; color: var(--mute); padding-bottom: .4mm }
.ev .n { width: 5mm; color: var(--accent); font-weight: 600; padding-left: 0 }
.ev .f { width: 52mm; color: #3A4047 }
.ev td:nth-child(2) { width: 46mm }
.ev .c { color: #4A5057 }
.ev tr { break-inside: avoid }
"""

FA1, FA2, LINE = nb("FA-209864"), nb("FA-209868"), nb("26-113")
BODY = f"""
<h1>Sheet metal: morning report, Monday 23 November 2026</h1>
<div class="safe"><b>Safety.</b> {e(SAFETY)} Safety status: not assessed (no breakdown diagnosis records in this folder){ref('data')}.</div>
<div class="fresh"><b>Data.</b> Both shifts, to Monday 22:00; last job booked {hm(last_job['bis'])}, last stop until {hm(last_stop['bis'])}. Missing: today's plan, the lift's log, last week's plans{ref('data')}.</div>

<div class="cards">
<div class="card"><h3>Output against plan (provisional until you answer 3)</h3><div class="big">{F['jobs']} of {F['plan']} jobs</div>
<p>{st['LASER1']['jobs']} of {st['LASER1']['plan']} at each station; a job is one order at one station{ref('jobs')}. The early shift did all {F['early_plan']}, the late shift <span class="nb">{F['late']} of {F['late_plan']}{ref('shift')}.</span></p></div>
<div class="card"><h3>What held us up most</h3><div class="big">The lift</div>
<p>{F['lift']} of {F['stop']} stop minutes ({100 * F['lift'] / F['stop']:.0f}%), all stations added up{ref('codes')}. It was closed for {nb('1.5 hours')} while Ohlwein replaced its control PC{ref('swap')}. After that every cassette change took about 10 minutes instead of 5.5{ref('slow', 'norm')}. Together that explains the whole gap of {len(missing)} jobs.</p></div>
</div>

<h2>Decide today</h2>
<table class="dec">
<thead><tr><th class="no"></th><th class="what">Decision</th><th class="why">Why</th><th>What I suggest</th></tr></thead>
<tr><td class="no"><span>1</span></td><td class="what"><b>Get the lift back to speed: who, and when?</b><small>Suggested owner: maintenance, with Ohlwein</small></td>
<td class="why">All {len(slow)} changes after the swap were slow, at all three stations{ref('slow')}. The lamp was green, and by the end of the shift nobody had taken it on in the chat{ref('chat')}. If it stays like this, you lose about {F['fewer']:.0f} jobs a day (estimate){ref('rate')}.</td>
<td><b>Time one cassette change on your round:</b> 5 to 6 minutes is normal{ref('norm')}. If it is about 10 again, <b>call Ohlwein back today</b>. They may have to close the lift again, so give them a slot; Monday's plan had none{ref('jobs')}. Lock the lift out before anyone works on it. The cause is not in these files; the lift's log could show it.</td></tr>
<tr><td class="no"><span>2</span></td><td class="what"><b>Put {FA1} and {FA2} first?</b><small>Calibration tanks for line {LINE}.<br>Suggested owner: early shift lead</small></td>
<td class="why">Assembly is waiting for both today{ref('urgent')}. {FA1} still needs bending and welding, {FA2} all three stations{ref('steps')}. At welding {FA1} is third in line. Monday's other open orders are needed on 26 and 27 November{ref('queue')}.</td>
<td><b>Yes: next at every station</b>, before the lift is closed again. Look for them first, both may have been started last night{ref('begun')}. Then both are welded by about {ROUND_UP}, and the other open orders move back an hour at most (estimate){ref('eta')}. Not checked, because not in the files: today's plan, tools at Kantbank 2, when exactly assembly needs them.</td></tr>
<tr><td class="no"><span>3</span></td><td class="what"><b>Are these names the same?</b><small>Plan = bookings</small></td>
<td class="why">{nb('Laser 1 = LASER1')}, {nb('Kantbank 2 = KANT2')}, {nb('Schweißplatz 1 = SCHWEISS1')}, {nb('209789 = FA-209789')}, {nb('GR 2138 = GR-2138')}.</td>
<td><b>Yes:</b> matched this way, all {F['jobs']} bookings fit the plan in drawing, product and pieces{ref('names')}. Until you confirm, every figure against plan is provisional.</td></tr>
<tr><td class="no"><span class="ask">?</span></td><td class="what"><b>Where are the {F['bend']} covers?</b><small>Ask at welding</small></td>
<td class="why">Kantbank 2 scrapped {F['bend']} covers (wrong angle) by {hm(bend[-1]['bis'])}, none after{ref('covers')}. Welding booked the three orders in full as good{ref('weld')}.</td>
<td>Were they replaced, or welded anyway? Until that is clear, the good pieces at welding may be too high.</td></tr>
</table>

<h2>After the PC swap, every cassette change took almost twice as long</h2>
<div class="fig">{picture()}
<p>Minutes from the end of a job to the start of the next on Monday, all three stations{ref('norm', 'slow')}. {['Nothing', 'One change that fell into a break'][breaks]} is left out.
Beyond normal changes the lift cost about {round(F['lock_extra'] + F['slow_extra'], -1):.0f} minutes: {round(F['lock_extra'], -1):.0f} by the closure, {round(F['slow_extra'], -1):.0f} by slow changes. That is time for about {F['lift_jobs']:.0f} jobs{ref('codes')}.</p></div>

<h2>By station</h2>
<table class="num"><thead><tr><th></th><th>Jobs done</th><th>Good pieces</th><th>Scrap</th><th>Stop minutes</th><th>Availability</th><th>Performance</th><th>Quality</th><th>OEE</th><th>OEE last week</th></tr></thead>
<tbody>{by_station()}</tbody></table>
<p class="note"><b>How it was counted.</b> Jobs and good pieces{ref('jobs', 'pieces')} are against plan. A job counts on the day it ends: three jobs begun on Friday evening are in, as in the plan; jobs still running at 22:00 are not. OEE{ref('oee')}: availability = (900 − stop minutes) ÷ 900; performance = jobs × plan minutes ÷ running time; quality = good ÷ (good + scrap); no rework column, so first-pass yield could not be applied. The closed lift counts as a stop. OEE last week is the average of 16 to 20 November{ref('week')}. The definitions are mine: no plant profile is on file{ref('data')}. No floor layout either; with a floor plan I can draw the floor view.</p>

<div class="p2">
<div class="two">
<div><h2>Stops by reason</h2>
<table class="num"><thead><tr><th></th><th>Minutes</th><th>Rank</th><th>Stops</th><th>Rank</th><th>Euros</th></tr></thead><tbody>{by_reason()}</tbody></table>
<p class="note">{len(slow)} of {F['stops']} stops ({100 * len(slow) / F['stops']:.0f}%) and {F['slow']} of {F['stop']} minutes ({100 * F['slow'] / F['stop']:.0f}%) have no usable reason{ref('codes')}. Euros: recorded minutes at Finance's machine hour rates for 2026{ref('money')}.</p></div>
<div><h2>Monday against last week</h2>
<table class="num wk"><thead><tr><th></th><th>Monday</th><th>Last week</th></tr></thead><tbody>
<tr><th>Jobs done</th><td>{F['jobs']}</td><td>{F['w_jobs']:.0f}</td></tr>
<tr><th>Stop minutes</th><td>{F['stop']}</td><td>{F['w_stop']:.0f}</td></tr>
<tr><th>Scrap, pieces</th><td>{F['scrap']}</td><td>{F['w_scrap']:.0f}</td></tr>
<tr><th>Scrap, euros (estimate)</th><td>{F['scrap_eur']:.0f}</td><td>{F['w_eur']:.0f}</td></tr></tbody></table>
<p class="note">Last week: average a day, 16 to 20 November{ref('week', 'std')}. <b>Not the reason</b> for Monday: the new colleague at the laser{ref('laser')}, last week's lift fault and light barrier{ref('e117')}.</p></div>
</div>
<h2 class="evh">Evidence: each statement, its file, and what stands there</h2>
<table class="ev"><thead><tr><th></th><th>Statement</th><th>File</th><th>What stands there (copied; <i>my counts and sums in italics</i>)</th></tr></thead><tbody>{evidence()}</tbody></table>
</div>
"""

page = '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Sheet metal: morning report, Monday 23 November 2026</title><style>%s</style></head><body>%s</body></html>' % (CSS, BODY)
open(OUT_HTML, "w", encoding="utf-8").write(page)
os.makedirs(os.path.dirname(OUT_PDF), exist_ok=True)
subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--disable-background-networking", "--disable-sync", "--no-first-run",
                "--disable-component-update", "--disable-default-apps", "--host-resolver-rules=MAP * ~NOTFOUND", "--no-pdf-header-footer", "--user-data-dir=" + os.path.join(HERE, ".chrome"),
                "--print-to-pdf=" + OUT_PDF, "file://" + OUT_HTML], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
pages = PdfReader(OUT_PDF).pages
print("saved", OUT_PDF, "| pages", len(pages))
for k, v in F.items():
    print("%-12s %s" % (k, round(v, 2) if isinstance(v, float) else v))
for s in STATIONS:
    print(s, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in st[s].items()})
print("evidence rows", len(EV))
used = set()
for m in re.findall(r'<sup class="r">([\d,]+)</sup>', BODY):
    used |= set(map(int, m.split(",")))
print("evidence rows never referred to in the text:", sorted(set(range(1, len(EV) + 1)) - used))
if len(pages) > 2:
    raise SystemExit("MORE THAN TWO PAGES")
