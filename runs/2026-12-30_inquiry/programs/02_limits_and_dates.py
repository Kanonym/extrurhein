#!/usr/bin/env python3
"""Limits and dates for the Brabant inquiry. All inputs are read from the case files.

Counting rule for working days: Monday to Friday, the day after arrival is day 1
unless the parts are there on the morning of the start day (then the start day
is day 1). Hardening shop: closed days do not count. Public holidays 25 December
and 1 January fall into the closed period and are left out for the steel supplier.

The hours of the finished orders are used for the date check only. They are not
the hours for a quote.

Run: python3 02_limits_and_dates.py | tee 02_limits_and_dates.txt
"""
import csv
import datetime as dt
import email
import email.policy
import pathlib
import re

import openpyxl
import pdfplumber

CASE = pathlib.Path("/srv/cases/inquiry/Inquiry_Brabant")
TODAY = dt.date(2026, 11, 26)
HOLIDAYS = {dt.date(2026, 12, 25), dt.date(2027, 1, 1)}
D = dt.date


def de(x):
    return float(str(x).replace(".", "").replace(",", ".")) if isinstance(x, str) else float(x)


def day(d):
    return d.strftime("%a %d %b %Y")


def h(t):
    print("\n== " + t)


# ---------------------------------------------------------------- inputs
ws = openpyxl.load_workbook(CASE / "Planning/Maschinen_und_Grenzen_2026.xlsx").active
limits = {r[0]: dict(work=r[1], length=r[2], dia=r[3], note=r[4])
          for r in ws.iter_rows(min_row=2, values_only=True)}
ws = openpyxl.load_workbook(CASE / "Planning/Belegung_DZ2_KW48_bis_KW5.xlsx").active
plan = [(int(r[0].split()[1]), r[1], r[2], r[3]) for r in ws.iter_rows(min_row=2, values_only=True)]
orders = list(csv.DictReader(open(CASE / "SAP/Fertigungsauftraege_Schnecke_75.csv", encoding="cp1252"), delimiter=";"))
stock = list(csv.DictReader(open(CASE / "SAP/Bestand_Rundstahl.csv", encoding="cp1252"), delimiter=";"))
ws = openpyxl.load_workbook(CASE / "Customer/Spare_parts_list.xlsx").active
parts = list(ws.iter_rows(min_row=2, values_only=True))

note = limits["Härterei (extern)"]["note"]
HARD_DAYS = int(re.search(r"(\d+) Arbeitstage", note).group(1))
m = re.search(r"geschlossen (\d+)\.(\d+)\. bis (\d+)\.(\d+)\.", note)
CLOSED = (D(2026, int(m.group(2)), int(m.group(1))), D(2027, int(m.group(4)), int(m.group(3))))


def is_wd(d, hard=False):
    if d.weekday() > 4 or d in HOLIDAYS:
        return False
    return not (hard and CLOSED[0] <= d <= CLOSED[1])


def ready(first_day, n, hard=False):
    """Last of n working days, first_day being the first day that can count."""
    d, k = first_day, 0
    while True:
        if is_wd(d, hard):
            k += 1
            if k == n:
                return d
        d += dt.timedelta(1)


def next_wd(d, hard=False):
    d += dt.timedelta(1)
    while not is_wd(d, hard):
        d += dt.timedelta(1)
    return d


def back(last_day, n, hard=False):
    d, k = last_day, 0
    while True:
        if is_wd(d, hard):
            k += 1
            if k == n:
                return d
        d -= dt.timedelta(1)


# ---------------------------------------------------------------- figures for the documents
def iso_monday(week):
    return D.fromisocalendar(2026 if week >= 48 else 2027, week, 1)


def figures():
    """Every worked-out number the documents use, in one place."""
    free = {w: fr for w, used, fr, rem in plan}
    hrs = [de(r["DZ2 h"]) for r in orders]
    avg = sum(hrs) / len(hrs)
    start = next_wd(CLOSED[1])
    due = D(2027, 1, 29)
    back3 = ready(start, HARD_DAYS, True)
    steel_days = int([r for r in stock if r["Material"] == "RST-8519-80"][0]["Wiederbeschaffung Arbeitstage"])
    fri = lambda w: iso_monday(w) + dt.timedelta(4)
    back3b = ready(iso_monday(3), HARD_DAYS, True)
    last_open = back(CLOSED[0] - dt.timedelta(1), 1)
    return dict(
        free=free, hrs=hrs, avg=avg, low=min(hrs), high=max(hrs),
        h3=3 * avg, h3max=3 * max(hrs), h4=4 * avg,
        free5051=free[50] + free[51], free12=free[1] + free[2],
        left3=free[50] + free[51] - 3 * avg, rest4=4 * avg - free[50] - free[51],
        hard_days=HARD_DAYS, closed=CLOSED, reopen=start,
        back3=back3, days_left=sum(is_wd(back3 + dt.timedelta(i)) for i in range(1, (due - back3).days + 1)),
        first_early=ready(iso_monday(51), HARD_DAYS, True), first_early_in=iso_monday(51),
        before_close=sum(is_wd(iso_monday(51) + dt.timedelta(i), True) for i in range((CLOSED[0] - iso_monday(51)).days)),
        fourth=ready(iso_monday(2), HARD_DAYS, True), fourth_in=iso_monday(2),
        steel_days=steel_days, steel_today=ready(next_wd(TODAY), steel_days),
        steel_dec7=ready(next_wd(D(2026, 12, 7)), steel_days),
        alt_turned=fri(2), alt_in=iso_monday(3), alt_back=back3b, alt_late=(back3b - due).days,
        alt_first=ready(iso_monday(2), HARD_DAYS, True),
        last_open=last_open, xmas_in=back(last_open, HARD_DAYS, True),
        due=due, due_week=due.isocalendar().week, week5=(iso_monday(5), fri(5)),
        price=D(2026, 12, 4), order=iso_monday(50),
        over={k: 3450 - limits[k]["length"] for k in ("DZ2", "Härterei (extern)", "Messraum")},
        min_dia=min(limits[k]["dia"] for k in ("DZ2", "Härterei (extern)", "Messraum")),
    )


# ---------------------------------------------------------------- printout
def main():
    h("CALENDAR")
    print("today:", day(TODAY), "ISO week", TODAY.isocalendar().week)
    for label, d in [("price wanted", D(2026, 12, 4)), ("delivery wanted", D(2027, 1, 29)),
                     ("first working day after 4 December", D(2026, 12, 7))]:
        print(f"{label}: {day(d)}, ISO week {d.isocalendar().week}")
    weeks = {}
    for w, used, free, rem in plan:
        y = 2026 if w >= 48 else 2027
        mon = D.fromisocalendar(y, w, 1)
        weeks[w] = dict(mon=mon, fri=mon + dt.timedelta(4), used=used, free=free, rem=rem)
        print(f"week {w:>2}: {day(mon)} to {day(mon + dt.timedelta(4))}  used {used:>2} h  free {free:>2} h  {rem or ''}")

    # ---------------------------------------------------------------- size
    h("SIZE CHECK (needed against the largest length and diameter)")
    need = {"Pos 1": (2910, 75), "Pos 3": (3450, 90)}
    for name, (L, dia) in need.items():
        for place in ("DZ2", "Härterei (extern)", "Messraum"):
            lim = limits[place]
            print(f"{name}  {place:<18} length {L} / {lim['length']}: {'ok' if L <= lim['length'] else 'TOO LONG by ' + str(L - lim['length']) + ' mm'}"
                  f"   diameter {dia} / {lim['dia']}: {'ok' if dia <= lim['dia'] else 'TOO THICK'}")
    print("Pos 1 flighted length / diameter:", 2700 / 75, "D (drawing: 36 D)")
    print("Pos 1 outer diameter from the drawing:", round(75 - 0.10, 2), "to", round(75 - 0.14, 2), "mm")
    print("Pos 1 runout tolerance 0.04 mm, measuring uncertainty 0.01 mm: share", round(0.01 / 0.04 * 100), "%")

    # ---------------------------------------------------------------- stock
    h("STEEL")
    for r in stock:
        print(f"{r['Material']}  {r['Kurztext']}  {r['Abmessung mm']}  stock {de(r['Bestand']):.0f} {r['ME']}  "
              f"replacement {r['Wiederbeschaffung Arbeitstage']} working days")
    STEEL_DAYS = int([r for r in stock if r["Material"] == "RST-8519-80"][0]["Wiederbeschaffung Arbeitstage"])
    print("one bar of 3000 mm gives one screw of 2910 mm (rest", 3000 - 2910, "mm); Pos 3 needs 3450 mm, bar 95 x 3000 is",
          3450 - 3000, "mm too short")

    # ---------------------------------------------------------------- hours
    h("TURNING HOURS OF FINISHED 75 MM SCREWS (date check only, not for the quote)")
    hrs = []
    for r in orders:
        print(f"order {r['Auftrag']}  {r['Zeichnung']}  {r['Werkstoff']}  qty {de(r['Menge']):.0f}  DZ2 {r['DZ2 h']} h  "
              f"measuring {r['MESSR h']} h  finished {r['Fertig am']}")
        hrs.append(de(r["DZ2 h"]))
    avg, hi = sum(hrs) / len(hrs), max(hrs)
    print(f"one screw: average {avg:.2f} h, lowest {min(hrs)} h, highest {hi} h")
    for n in (1, 2, 3, 4):
        print(f"{n} screw(s): {n * avg:.1f} h average, {n * hi:.1f} h at the highest")

    # ---------------------------------------------------------------- dates
    f = {w: v["free"] for w, v in weeks.items()}
    h("A  ONE SCREW BEFORE CHRISTMAS")
    last_open = back(CLOSED[0] - dt.timedelta(1), 1)
    must = back(last_open, HARD_DAYS, True)
    print("last open day of the hardening shop before the closing:", day(last_open))
    print(f"to be ready that day it must be there on the morning of: {day(must)} ({HARD_DAYS} working days)")
    print(f"free on DZ2 until then: week 48 {f[48]} h; needed for one screw: {avg:.1f} h -> "
          f"{'possible' if f[48] >= min(hrs) else 'NOT POSSIBLE, ' + format(avg - f[48], '.1f') + ' h short'}")
    print(f"weeks 48 and 49 together: {f[48] + f[49]} h, still less than the lowest {min(hrs)} h")
    print("(steel 1.8519: first bar at the earliest", day(ready(next_wd(TODAY), STEEL_DAYS)), "if ordered today)")

    h("B  THREE SCREWS IN 1.8550, ORDER HERE BY MON 7 DECEMBER")
    free_ab = f[50] + f[51]
    print(f"free on DZ2 in weeks 50 and 51: {f[50]} + {f[51]} = {free_ab} h")
    for n in (3, 4):
        print(f"  {n} screws: {n * avg:.1f} h average / {n * hi:.1f} h highest -> left {free_ab - n * avg:.1f} / {free_ab - n * hi:.1f} h")
    s = next_wd(CLOSED[1])
    r3 = ready(s, HARD_DAYS, True)
    print(f"turned by {day(weeks[51]['fri'])}; hardening from {day(s)}, {HARD_DAYS} working days -> back {day(r3)}")
    left = sum(is_wd(r3 + dt.timedelta(i)) for i in range(1, (D(2027, 1, 29) - r3).days + 1))
    print(f"working days left until Fri 29 January: {left}")
    lat = back(D(2027, 1, 29), HARD_DAYS, True)
    print("latest first day at the hardening shop to be back on 29 January itself:", day(lat))
    print(f"if the order comes one week later: only week 51 with {f[51]} h before the closing -> {int(f[51] // avg)} screw(s)")

    h("C  FIRST SCREW AHEAD OF THE OTHERS (1.8550)")
    print(f"week 50: {f[50]} h free, one screw {avg:.1f} h (highest {hi} h) -> turned by {day(weeks[50]['fri'])}")
    print("at the hardening shop on Mon 14 December -> back", day(ready(D(2026, 12, 14), HARD_DAYS, True)),
          "(only if the shop splits a run over its closing)")

    h("D  FOURTH SCREW (1.8550)")
    rest = 4 * avg - free_ab
    print(f"rest after weeks 50 and 51: {rest:.1f} h, week 1 has {f[1]} h ({weeks[1]['rem']}) -> turned by {day(weeks[1]['fri'])}")
    print("hardening from", day(weeks[2]["mon"]), "-> back", day(ready(weeks[2]["mon"], HARD_DAYS, True)),
          "-> cannot be at the customer's plant on 29 January")

    h("E  THREE SCREWS IN 1.8519 (AS ON THE DRAWING)")
    for od in (TODAY, D(2026, 12, 7)):
        print(f"steel ordered {day(od)}: {STEEL_DAYS} working days -> here {day(ready(next_wd(od), STEEL_DAYS))}; "
              f"we are closed until Wed 06 Jan 2027, so turning starts Thu 07 Jan 2027")
    print(f"free on DZ2: week 1 {f[1]} h, week 2 {f[2]} h, together {f[1] + f[2]} h; needed {3 * avg:.1f} h -> turned by {day(weeks[2]['fri'])}")
    e3 = ready(weeks[3]["mon"], HARD_DAYS, True)
    print("hardening from", day(weeks[3]["mon"]), "-> back", day(e3), f"= {(e3 - D(2027, 1, 29)).days} calendar days after 29 January")
    print("first screw alone: turned by", day(weeks[1]["fri"]), "-> hardening from", day(weeks[2]["mon"]), "-> back",
          day(ready(weeks[2]["mon"], HARD_DAYS, True)), "-> not at their plant that day either")

    h("F  THEIR TERMS")
    print("1 % per calendar day, at most 15 %: the cap is reached after", 15, "days late")

    h("G  WHAT IS NOT IN THE FOLDER")
    texts = {}
    for p in sorted(CASE.rglob("*")):
        if not p.is_file() or "results" in p.parts or "plant-setup" in p.parts:
            continue
        if p.suffix == ".eml":
            msg = email.message_from_bytes(p.read_bytes(), policy=email.policy.default)
            texts[p] = str(msg["subject"]) + "\n" + "\n".join(
                x.get_content() for x in msg.walk() if not x.is_multipart() and not x.get_filename())
        elif p.suffix == ".pdf":
            with pdfplumber.open(p) as pdf:
                texts[p] = "\n".join((g.extract_text() or "") for g in pdf.pages)
        elif p.suffix == ".xlsx":
            texts[p] = "\n".join(str(c.value) for w in openpyxl.load_workbook(p).worksheets for r in w.iter_rows() for c in r if c.value is not None)
        else:
            texts[p] = p.read_bytes().decode("cp1252")
    print("files searched:", len(texts))
    for what, pat in [("drawing ZY-1907", r"ZY-?1907"), ("inquiry number", r"\b(RFQ|inquiry no|request no|reference|our ref|ref\.)"),
                      ("prices or costs", r"(EUR|€|\bprice\b|\bPreis|\bKosten|\bcost)"), ("certificates", r"(certificat|Zeugnis|3\.1\b)"),
                      ("freight, packing or delivery term", r"(freight|packag|packing|incoterm|\bDAP\b|\bEXW\b|\bFCA\b|Fracht|Verpackung)"),
                      ("our own terms of sale", r"(Lieferbedingung|Verkaufsbedingung|terms of sale|\bAGB\b)")]:
        hits = [(p.name, l.strip()[:90]) for p, t in texts.items() for l in t.splitlines() if re.search(pat, l, re.I)]
        print(f"{what:<36} pattern {pat!r}: {len(hits)} hit(s) {hits}")
    h("H  FIGURES USED IN THE DOCUMENTS")
    for k, v in figures().items():
        print(f"{k:<14} {v.isoformat() if isinstance(v, D) else v}")


if __name__ == "__main__":
    main()
