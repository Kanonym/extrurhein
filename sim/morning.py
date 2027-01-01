"""The morning report: what the computers of the sheet metal shop save every night, up to Monday 23 November 2026, 22:00.

The same simulated days as the lift case (sim/lift.py), seen from another side. The office computer (FLS) writes down every finished job and every time a station
has no tray for more than eight minutes. On Monday the vendor changed the computer of the lift; since then every change of trays takes about ten minutes instead of
five and a half. Each stop is short and nobody types a reason. In a list ranked by minutes they hide, in a list ranked by number they stand on top.

    write(out)   ->  the folder; returns the numbers the answer key and the page use
"""
import random, zlib
from datetime import date, datetime, timedelta
from . import lift
from .lift import DAYS, LEN, PAUSE, real, S, text, book, at, csv

NAME = {"L": "Laser 1", "B": "Kantbank 2", "W": "Schweißplatz 1"}; FLS = {"L": "LASER1", "B": "KANT2", "W": "SCHWEISS1"}; RATE = {"L": 148, "B": 92, "W": 78}; AIM = {"L": 21, "B": 19.5, "W": 19.5}
KIND = {"GR": ("Grundrahmen", (6, 10), (38, 74)), "KT": ("Kalibriertank", (8, 14), (52, 96)), "SV": ("Schutzverkleidung", (12, 24), (14, 29)), "AZ": ("Abzugsrahmen", (8, 12), (31, 55))}
MON = 5; LIMIT = 8 * 60; T = lambda w: f"{real(w):%d.%m.%Y %H:%M}"; C = lambda x, n=2: f"{x:.{n}f}".replace(".", ",")


def part(fa):
    """every job number has one part, the same at each station: drawing, name, pieces, standard cost of a piece"""
    r = random.Random(zlib.crc32(str(fa).encode())); k = r.choice(list(KIND)); no = f"{k}-{r.randint(2100, 2190)}"; c = random.Random(zlib.crc32(no.encode())); n, p, e = KIND[k]
    return no, n, r.randint(*p), round(c.uniform(*e), 2)


def jobs(c):
    """(station, job, start, end) in the order in which they ran"""
    out, run = [], {}
    for t, k, tray, w in c.notes:
        if w.startswith("Start"): run[k] = (int(w[9:]), t)
        elif w.startswith("Fertig") and k in run: out.append((k, run[k][0], run[k][1], t)); del run[k]
    return out


def pauses(k, a, b):
    """seconds of break of a station between a and b"""
    return sum(max(0, min(b, x + 1800) - max(a, x)) for d in range(7) for h in (0, 7) for x in (d * LEN + (PAUSE[k][0] + h - 6) * 3600 + PAUSE[k][1] * 60,))


def stops(c, J):
    """times without a tray over eight minutes; two or three small stops a day inside a job, with a reason"""
    r = random.Random(77); out = []; last = {}
    for k, fa, a, b in J:
        if k in last and last[k] // LEN == a // LEN:
            g = a - last[k] - pauses(k, last[k], a)
            if g > LIMIT: jam = c.jam[0] - 900 < a < c.jam[1] + 1200; why = ("31", "Lift Störung E-117") if jam else ("40", "Lift gesperrt, Fa. Ohlwein") if g > 3000 else ("99", ""); out.append([k, last[k], a, g, "leer", *why])
        last[k] = b
        if b - a > 21 * 60 and r.random() < .13 and not pauses(k, a, b): m = r.randint(4, 8) * 60; s = a + r.randint(3, 6) * 60; out.append([k, s, s + m, m, "Stopp", *r.choice({"L": [("12", "Düse gewechselt"), ("14", "Tafel verklemmt")], "B": [("12", "Werkzeug gewechselt"), ("17", "Winkel nachgestellt")], "W": [("12", "Gasflasche gewechselt"), ("18", "Brenner gereinigt")]}[k])])
    return sorted(out, key=lambda x: x[1])


def write(out):
    c, _ = lift.load(); J = [x for x in jobs(c) if x[3] < 7 * LEN]; end = (MON + 1) * LEN; done = [x for x in J if x[3] < end]; mon = [x for x in done if x[3] >= MON * LEN]; week = lambda t: DAYS[t // LEN].isocalendar()[1]
    r = random.Random(5); bad = {}                                                              # rejected pieces: a few every day, on Monday three jobs of one part at the press
    for x in done:
        if x[3] < MON * LEN and r.random() < .045: bad[x[1], x[0]] = r.randint(1, 2)
    sv = [x for x in mon if x[0] == "B" and x[3] % LEN < 8 * 3600 and part(x[1])[1] == "Schutzverkleidung"][:3]
    for x, n in zip(sv, (2, 5, 4)): bad[x[1], "B"] = n
    w1 = next(x for x in mon if x[0] == "W" and x[3] % LEN > 9 * 3600); bad[w1[1], "W"] = 1; why = {"L": "Grat", "B": "Winkel außer Toleranz", "W": "Naht porig"}
    for w in (47, 48):
        csv(f"{out}/FLS/Rueckmeldungen_KW{w}.csv", ("Station", "FA-Nr", "Zeichnung", "Benennung", "Beginn", "Ende", "Gut", "Ausschuss", "Grund"),
            [(FLS[k], f"FA-{fa}", part(fa)[0], part(fa)[1], T(a), T(b), part(fa)[2] - bad.get((fa, k), 0), bad.get((fa, k), 0), why[k] if (fa, k) in bad else "") for k, fa, a, b in sorted(done, key=lambda x: x[3]) if week(b) == w])
    Z = [z for z in stops(c, J) if z[2] < end]
    for w in (47, 48):
        rows = [[FLS[k], T(a), T(b), round(g / 60), state, no, tx] for k, a, b, g, state, no, tx in Z if week(a) == w]
        if w == 47: i = next(i for i, x in enumerate(rows) if x[5] == "12"); rows[i][1], rows[i][2] = rows[i][2], rows[i][1]          # one line of last week ends before it begins
        csv(f"{out}/FLS/Stillstaende_KW{w}.csv", ("Station", "Von", "Bis", "Minuten", "Zustand", "Grund", "Text"), rows)
    # the plan for Monday: the jobs in their order. Those that were not reached ran on Tuesday morning. The plan writes stations, jobs and drawings in its own way
    n = {"L": 35, "B": 35, "W": 35}; plan = {k: [x for x in J if x[0] == k and x[3] >= MON * LEN][:n[k]] for k in "LBW"}; left = {k: [x for x in plan[k] if x[3] >= end] for k in "LBW"}
    rows = [(NAME[k], "Früh" if i < 17 + (k != "L") else "Spät", i + 1, str(x[1]), part(x[1])[0].replace("-", " "), part(x[1])[1], part(x[1])[2], C(AIM[k], 1)) for k in "LBW" for i, x in enumerate(plan[k])]
    book(f"{out}/Planung/Tagesplan_2026-11-23.xlsx", [("Mo 23.11.", [("Platz", "Schicht", "Folge", "Auftrag", "Zeichnung", "Benennung", "Stück", "Richtwert min"), *rows], (16, 9, 7, 10, 13, 20, 8, 14)),
        ("Schichtmodell", [("Punkt", "Wert"), ("Früh", "06:00 bis 14:00"), ("Spät", "14:00 bis 22:00"), ("Pause je Schicht und Platz", "30 min"), ("Kassettenwechsel, Richtwert", "5,5 min"), ("Stillstand wird erfasst", "Platz ohne Kassette länger als 8 min, oder Stopp am Platz")], (32, 58))], at(date(2026, 11, 20), 14, 30))
    late = sorted((x for k in "LBW" for x in left[k]), key=lambda x: x[2]); due = {x[1]: (date(2026, 11, 24), "26-113", "Montage wartet darauf") for x in late[:2]}
    rows = [(f"FA-{x[1]}", part(x[1])[0], part(x[1])[1], FLS[x[0]], *(lambda d: (f"{d[0]:%d.%m.%Y}", d[1], d[2]))(due.get(x[1], (date(2026, 11, 26 + i % 2), f"26-11{4 + i % 3}", "")))) for i, x in enumerate(late)]
    book(f"{out}/Planung/Termine_offene_Auftraege.xlsx", [("Offen", [("FA-Nr", "Zeichnung", "Benennung", "Nächster Platz", "Gebraucht am", "Linie", "Bemerkung"), *rows], (13, 12, 20, 16, 14, 10, 26))], at(date(2026, 11, 23), 22, 10))
    U = sorted({part(x[1])[0] for x in J}); cost = {part(x[1])[0]: part(x[1])[3] for x in J}; name = {part(x[1])[0]: part(x[1])[1] for x in J}
    csv(f"{out}/SAP/Standardkosten_Blech.csv", ("Material", "Kurztext", "Standardkosten", "Waehrung", "Je"), [(u, name[u], C(cost[u]), "EUR", "1 ST") for u in U])
    book(f"{out}/Finanzen/Maschinenstundensaetze_2026.xlsx", [("2026", [("Platz", "EUR je Stunde", "Gültig ab", "Freigegeben"), *((NAME[k], RATE[k], "01.01.2026", "Finanzen, 12.01.2026") for k in "LBW")], (18, 14, 12, 24))], at(date(2026, 1, 12), 11))
    L = "Lift Pufferlager"; book(f"{out}/Instandhaltung/Wartungsliste_2026_Blech.xlsx", [("Blech", [("Datum", "Anlage", "Was gemacht", "Wer", "Std.", "Bemerkung"), ("17.11.26", "Kantbank 2", "Oberwerkzeug gewechselt", "Kö", "1", ""), ("18.11.26", L, "Rote Lampe, E-117: Kassette lag schief auf der Gabel, ausgerichtet", "Kö", "0,5", ""),
        ("19.11.26", L, "Lichtschranke am Laser schwach, Reflektor geputzt", "Ha", "0,5", "Signal wieder gut"), ("23.11.26", L, "Steuerungs-PC getauscht", "Fa. Ohlwein", "1,5", "Probelauf gut, Lampe grün")], (11, 18, 52, 13, 7, 26))], at(date(2026, 11, 23), 17, 40))
    chat = open(f"{lift.os.path.dirname(lift.os.path.dirname(lift.os.path.abspath(lift.__file__)))}/out/lift/Schichtchat/Teams-Export_Schichtuebergabe_Blech.txt", encoding="utf-8").read(); text(f"{out}/Schichtchat/Teams-Export_Schichtuebergabe_Blech.txt", chat[:chat.index("[24.11.2026")].replace("\r\n", "\n"), enc="utf-8")
    # ---- the numbers
    zm = [z for z in Z if z[1] >= MON * LEN]; none = [z for z in zm if z[5] == "99"]; gone = [z for z in zm if z[5] == "40"]; rest = [z for z in zm if z[5] not in ("99", "40")]; shift = lambda x: "early" if x[3] % LEN < 8 * 3600 else "late"
    f = dict(planned=sum(n.values()), done=len(mon), early=sum(shift(x) == "early" for x in mon), late=sum(shift(x) == "late" for x in mon), done_week=[sum(x[3] // LEN == d for x in done) for d in range(5)],
             by_station={FLS[k]: [sum(x[0] == k for x in mon), n[k]] for k in "LBW"}, stops=len(zm), no_reason=len(none), no_reason_min=sum(round(z[3] / 60) for z in none), first=T(none[0][1])[11:], last=T(none[-1][1])[11:], shortest=min(round(z[3] / 60) for z in none), longest=max(round(z[3] / 60) for z in none),
             per_station={FLS[k]: sum(z[0] == k for z in none) for k in "LBW"}, vendor=len(gone), vendor_min=sum(round(z[3] / 60) for z in gone), other=len(rest), other_min=sum(round(z[3] / 60) for z in rest), week_no_reason=sum(z[5] == "99" for z in Z if z[1] < MON * LEN),
             cost_no_reason=round(sum(round(z[3] / 60) / 60 * RATE[z[0]] for z in none)), cost_vendor=round(sum(round(z[3] / 60) / 60 * RATE[z[0]] for z in gone)), scrap=sum(v for (fa, k), v in bad.items() if any(x[1] == fa and x[0] == k for x in mon)),
             scrap_eur=round(sum(v * part(fa)[3] for (fa, k), v in bad.items() if any(x[1] == fa and x[0] == k for x in mon)), 2), scrap_top=[(f"FA-{x[1]}", part(x[1])[0], bad[x[1], "B"], part(x[1])[3]) for x in sv], waiting=[f"FA-{x[1]}" for x in late[:2]], left=len(late))
    assert f["week_no_reason"] == 0 and f["no_reason"] >= 20 and min(f["per_station"].values()) >= 7 and f["first"] > "17:05" and len(sv) == 3 and f["done"] + f["left"] == f["planned"], f
    return f


if __name__ == "__main__":
    import json, sys; print(json.dumps(write(sys.argv[1]), ensure_ascii=False, indent=1))
