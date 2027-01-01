"""The lift case. One lift carries trays between laser, bending press and welding; in between they wait in a shelf.

Modelled on a fault in a real plant (told, not documented): one part of the conveyor system came from a vendor and had its own
clock, set slightly wrong. The part was there, the lift stood still and waited. No alarm. It took one person hours to find out.

Everything else is invented: the firm, the numbers, the vendor, the files. Every move happens once, in true time; each system
writes it down with its own clock and its own names. So the lists contradict each other exactly as far as the clocks do.

    write(out, key)   ->  out/lift (the folder one person has after walking round), out/answer_key/LIFT_KEY.md, out/lift.json

Time inside the simulation is seconds of work: two shifts, 6:00 to 22:00. The night does not exist, so a tray that stands on a station at 22:00 stands
there at 6:00.
"""
import heapq, json, os, random
from datetime import datetime, timedelta, date
from .docs import P, tab, pdf, PageBreak, Spacer
from .company import book, text, at, one_line_each

DAYS = [date(2026, 11, d) for d in (16, 17, 18, 19, 20, 23, 24)]; LEN = 16 * 3600
S = lambda n: timedelta(seconds=n)
def real(w): return datetime(DAYS[w // LEN].year, 11, DAYS[w // LEN].day, 6) + S(w % LEN)
def work(d, h, m=0, s=0): return [x.day for x in DAYS].index(d) * LEN + (h - 6) * 3600 + m * 60 + s
VISIT = (work(23, 15, 42), work(23, 17, 20))     # the vendor is there and changes the computer of the lift
LOCK = (work(23, 15, 45), work(23, 17, 5))       # no orders to the lift
DARK = (work(23, 15, 49, 10), work(23, 17, 5))   # the lift is off or driven by hand
SLOW = 250                                       # seconds: the new computer's clock is 4 min 10 s behind. The old one took its time from the factory
NOW = work(24, 13, 30)                           # the lists end here
CALL = work(24, 9, 20)                           # the move the story is about
RESET = (work(24, 7, 14, 20), work(24, 7, 17, 5))          # somebody switches the lift off and on
JAM = work(18, 10, 9)                            # the first tray fetched from the shelf after this lies crooked on the fork: a real fault, with alarm and red lamp
VENDOR = "Ohlwein Lifttechnik"
ST = {"L": ("LASER1", "ST01", "Laser 1"), "B": ("KANT2", "ST02", "Kantbank 2"), "W": ("SCHWEISS1", "ST03", "Schweißplatz 1")}
MIN = {"L": (17, 25), "B": (16, 23), "W": (15, 24)}                          # minutes of work per tray
PAUSE = {"L": (11, 0), "B": (11, 30), "W": (12, 0)}                          # half an hour, and again seven hours later
X = {"L": 2.6, "B": 9.0, "W": 15.4}                                          # metres along the rail; the shelf has 12 bays of 1.5 m and 4 levels of 1.6 m
REST = (6.75, 0)                                                             # with nothing to do it waits here, at 1-05, beside the laser
WHAT = [("Grundrahmen", "GR"), ("Kalibriertank", "KT"), ("Schutzverkleidung", "SV"), ("Abzugsrahmen", "AZ")]
NEXT = {"L": "cut", "B": "bent", "W": "empty"}; WANT = {"L": "empty", "B": "cut", "W": "bent"}
ceil30 = lambda w: w + (30 - w % 30) % 30


def clock(w):
    """what the lift's own clock shows"""
    return real(w) - S(SLOW if w >= DARK[0] + 1200 else 0)


class Case:
    def __init__(self, seed):
        self.r = r = random.Random(seed); self.ta = 47010; self.fa = 209310; self.q = []; self.n = 0; self.orders = []; self.lines = []; self.notes = []; self.jobs = {}; self.waits = []; self.jam = None
        self.state = {n: ("cut", "bent", "empty")[i % 3] for i, n in enumerate(r.sample(range(101, 125), 24))}                                   # what lies on each tray
        self.slot = dict(zip(self.state, r.sample([f"{l}-{b:02d}" for l in range(1, 5) for b in range(1, 13)], 24))); self.kept = set()          # where it stands; places promised to a tray
        self.free = {k: True for k in ST}; self.there = {}; self.idle = {}; self.busy = 0; self.at_ = REST; self.j = random.Random(seed + 1)
        for k in ST: self.at(120 + r.randint(0, 240), "need", k)
        self.at(DARK[1], "rest"); self.at(RESET[1] + 40, "rest")                                                                                  # after a start of the program too
        while self.q and self.q[0][0] < NOW + 60: t, _, what, a = heapq.heappop(self.q); getattr(self, what)(t, *a)
        self.lines = [x for x in self.lines if not (DARK[0] + 75 < x[0] < DARK[1] - 760 or RESET[0] < x[0] < RESET[1])]                              # while the program is off nobody writes
        for w, e, x in ((DARK[0], "BETRIEBSART", "Service"), (DARK[0] + 75, "PROGRAMMENDE", ""), (DARK[1] - 760, "PROGRAMMSTART", "LiftControl 3.2"), (DARK[1] - 752, "BETRIEBSART", "Hand"), *((DARK[1] - 560 + 72 * i + r.randint(0, 20), "FAHRT_HAND", f"nach {p}") for i, p in enumerate(("1-01", "4-12", "ST01", "ST02", "ST03"))),
                        (DARK[1] - 30, "BETRIEBSART", "Automatik"), (RESET[0], "PROGRAMMENDE", ""), (RESET[1], "PROGRAMMSTART", "LiftControl 3.2"), (RESET[1] + 8, "BETRIEBSART", "Automatik")): self.log(w, e, None, x)
        self.lines.sort(key=lambda x: x[0]); self.notes.sort(key=lambda x: x[0])
    def at(self, t, what, *a): self.n += 1; heapq.heappush(self.q, (t, self.n, what, a))
    def log(self, t, what, o, rest, tray=None): n = o["tray"] if o else tray; self.lines.append((t, what, f"ID={o['id']}" if o else "", f"LHM={n:04d}" if n else "", rest))
    def note(self, k, t, tray, what): self.notes.append((t, k, tray, what))

    # ---- the office computer (FLS) tells the lift what to fetch, and from when on
    def order(self, t, tray, a, b, due):
        self.ta += self.r.randint(1, 3); o = dict(id=self.ta, tray=tray, a=a, b=b, due=due, sent=t, acc=None, start=None, up=None, down=None, done=None)
        o["slot"] = self.slot[tray] if a == "S" else self.r.choice(sorted({f"{l}-{b:02d}" for l in range(1, 5) for b in range(1, 13)} - set(self.slot.values()) - self.kept))
        if a != "S": self.kept.add(o["slot"])
        self.orders.append(o); self.at(max(t + self.r.randint(0, 2), RESET[1] + 9 if RESET[0] <= t < RESET[1] else 0), "accept", o); return o
    def accept(self, t, o): o["acc"] = t; o["ack"] = t + self.j.randint(0, 1); self.log(t, "AUFTRAG_EIN", o, f"Q={self.name(o['a'], o)} Z={self.name(o['b'], o)} START={real(o['due']):%d.%m.%Y %H:%M:%S}"); self.at(max(t, self.when(o["due"])), "lift")
    def name(self, x, o): return o["slot"] if x == "S" else ST[x][1]
    def when(self, due):
        """when the lift's own clock reaches this time. Clocks run at night too: what was due before 22:00 is due at 6:00"""
        return due if due < DARK[1] else min(due + SLOW, (due // LEN + 1) * LEN)

    # ---- the lift: one move at a time, the earliest start time first. It only looks at its own clock
    def place(self, x, o): return (X[x], .9) if x in X else ((int(o["slot"][2:]) - 1) * 1.5 + .75, (int(o["slot"][0]) - 1) * 1.6)
    def trip(self, p, q): return round(max(abs(p[0] - q[0]) / .9 + 3, abs(p[1] - q[1]) / .3 + 2)) + 15 + self.r.randint(0, 4)
    def lift(self, t):
        if t < self.busy: return
        for a, b in (DARK, RESET):
            if a <= t < b: self.at(b + 10, "lift"); return
        go = [o for o in self.orders[-40:] if o["acc"] is not None and o["start"] is None and t >= self.when(o["due"]) and (self.there.get(o["a"]) == o["tray"] if o["b"] == "S" else self.free[o["b"]])]
        if not go: self.at(max(t, self.busy + 30), "rest") if self.at_ != REST else None; return
        o = min(go, key=lambda o: (o["due"], o["id"])); a, b = self.place(o["a"], o), self.place(o["b"], o); o["start"] = t; o["from"] = self.at_; o["up"] = t + self.trip(self.at_, a); o["down"] = o["up"] + self.trip(a, b); self.log(t, "FAHRT_START", o, "")
        if self.jam is None and t >= JAM and o["a"] == "S": self.jam = (o["up"] + 9, o["up"] + 9 + 22 * 60 + 17, o["slot"]); o["down"] = self.jam[1] + 58; self.log(self.jam[0], "STOERUNG", None, "E-117 Kassette schief auf Gabel, Lampe rot"); self.log(self.jam[1] - 412, "BETRIEBSART", None, "Hand"); self.log(self.jam[1], "QUITTIERT", None, "E-117"); self.log(self.jam[1] + 21, "BETRIEBSART", None, "Automatik")
        o["done"] = o["down"] + 1; o["lag"] = self.j.randint(0, 2); self.busy = o["done"] + 2; self.at_ = b; self.at(o["up"], "up", o); self.at(o["down"], "down", o); self.at(self.busy, "lift")
    def rest(self, t):
        """half a minute without anything to do: back to the place where it waits"""
        if t == DARK[1]: self.at_ = (X["W"], .9)                              # the last trip by hand ended at the welding place
        if t < self.busy + 28 or self.at_ == REST or DARK[0] <= t < DARK[1] or RESET[0] <= t < RESET[1]: return
        self.log(t, "GRUNDSTELLUNG", None, "1-05"); self.busy = t + round(max(abs(self.at_[0] - REST[0]) / .9 + 3, abs(self.at_[1]) / .3 + 2)); self.at_ = REST; self.at(self.busy, "lift")
    def up(self, t, o):
        k = o["a"]; self.log(t, "LHM_AUF", o, self.name(k, o))
        if k == "S": self.slot.pop(o["tray"])
        else: self.log(t + 1, "PLATZ_FREI", None, ST[k][1], o["tray"]); self.note(k, t + 1, o["tray"], "Platz frei"); self.there.pop(k); self.free[k] = True
    def down(self, t, o):
        k = o["b"]; self.log(t, "LHM_AB", o, self.name(k, o)); self.log(t + 1, "FERTIG", o, "")
        if k == "S": self.slot[o["tray"]] = o["slot"]; self.kept.discard(o["slot"]); self.state[o["tray"]] = NEXT[o["a"]]
        else: self.free[k] = False; self.at(self.pause(k, t + self.r.randint(8, 25)), "take", k, o["tray"])

    # ---- the three stations: each has one place where trays are handed over
    def pause(self, k, t, long=0):
        """t plus so many seconds of work, not counting the break of this station"""
        for h in (0, 7):
            a = t // LEN * LEN + (PAUSE[k][0] + h - 6) * 3600 + PAUSE[k][1] * 60; b = a + 1800
            if a <= t < b: t = b + self.r.randint(5, 90)
            if t < a < t + long: long += 1800
        return t + long
    def need(self, t, k, due=0):
        """a station wants its next tray: an empty one for the laser, cut parts for the press, bent parts for welding"""
        if LOCK[0] <= t < LOCK[1]: self.at(LOCK[1] + self.r.randint(8, 50), "need", k); return
        got = sorted(n for n, w in self.state.items() if w == WANT[k] and n in self.slot)
        if got: n = self.r.choice(got); self.state[n] = "called"; self.order(t, n, "S", k, max(due, ceil30(t + 45)))
        else: self.at(t + 60, "need", k)
    def take(self, t, k, tray):
        self.note(k, t, tray, "Kassette eingezogen"); self.log(t, "PLATZ_FREI", None, ST[k][1], tray); r = self.r; self.free[k] = True
        if k in self.idle: self.waits.append((k, self.idle.pop(k), t))
        if k == "L" or tray not in self.jobs: self.fa += r.randint(1, 4); w = r.choice(WHAT); self.jobs[tray] = (self.fa, w[0], f"{w[1]}-{r.randint(2100, 2190)}")
        s = self.pause(k, t + r.randint(25, 70)); self.note(k, s, tray, f"Start FA-{self.jobs[tray][0]}"); e = self.pause(k, s, r.randint(MIN[k][0] * 60, MIN[k][1] * 60)); self.free[k] = False
        if k == "L": due = ceil30(e + 20); e = due - (34 if due == CALL else r.randint(22, 48)); self.at(max(due - 870, s + 5), "swap", k, tray, due); self.at(e, "out", k, tray, 0)      # the time of the program is known: the orders go out a quarter of an hour ahead
        else: self.at(e, "out", k, tray, 1)
    def swap(self, t, k, tray, due):
        """two orders at once: take the finished tray away, bring the next one"""
        if LOCK[0] <= t < LOCK[1]: self.at(LOCK[1] + self.r.randint(8, 50), "swap", k, tray, 0); return
        due = max(due, ceil30(t + 45)); self.order(t, tray, k, "S", due); self.need(t + 1, k, due + 150)
    def out(self, t, k, tray, now):
        """the station is done and pushes the tray out: from now on it stands there for everybody to see"""
        self.note(k, t, tray, f"Fertig FA-{self.jobs[tray][0]}"); self.note(k, t + 4, tray, "Kassette ausgeschoben"); self.there[k] = tray; self.idle[k] = t + 4; self.log(t + 4 + self.r.randint(0, 1), "PLATZ_BELEGT", None, ST[k][1], tray)
        if now: self.at(t + 6, "swap", k, tray, 0)
        self.at(t + 6, "lift")


def fits(c):
    """the move the page tells: from 9:20 on 24 November, tray out at 9:19:30, order sent at 9:05:30, and the lift stands still beside the laser all the while"""
    o = next((o for o in c.orders if o["a"] == "L" and o["due"] == CALL), None)
    if not o or not o["start"] or o["sent"] != CALL - 870 or o["start"] != CALL + SLOW or o["from"] != REST: return None
    if not any(k == "L" and n == o["tray"] and w == "Kassette ausgeschoben" and t == CALL - 30 for t, k, n, w in c.notes): return None
    if any(x["start"] and x is not o and x["start"] < o["start"] and x["done"] > CALL - 40 for x in c.orders) or any(x["start"] is None and x["due"] < DARK[0] for x in c.orders) or any(x["start"] and x["start"] < DARK[0] < x["done"] + 5 for x in c.orders): return None
    if any(x["start"] and x["start"] < RESET[0] < x["done"] + 5 for x in c.orders) or not stood(c, work(24, 6, 15), work(24, 7, 5)): return None      # nothing on the way when somebody switches the lift off; a first tray waits before seven
    return None if any(x["done"] and x["due"] > DARK[1] and x["done"] - x["due"] >= 600 for x in c.orders) else o


def pick(a=0, b=200000):
    """looks for a run of the dice that fits; the number found stands in RUN"""
    return next((seed for seed in range(a, b) if fits(Case(seed))), None)


# ------------------------------------------------------------------ the files
CODE = {"L": "LASER1", "B": "KANT2", "W": "SCHWEISS1", "S": "PUFFER"}
D = lambda t: f"{t:%d.%m.%Y %H:%M:%S}"


def csv(path, head, rows, top=""):
    text(path, top + ";".join(head) + "\n" + "".join(";".join(map(str, r)) + "\n" for r in rows))


def write(out, key, index):
    c, o = load(); past = lambda w: w is not None and w < NOW
    # 1 the lift's own list, one file a day, with its own clock
    for i, d in enumerate(DAYS):
        csv(f"{out}/Lift_Hersteller/LiftControl_{d:%Y%m%d}.log", ("Zeit", "Ereignis", "Auftrag", "Ladungstraeger", "Angaben"), [(D(clock(t)), w, a, l, x) for t, w, a, l, x in c.lines if t // LEN == i and t < NOW],
            f"# {VENDOR}, LiftControl 3.2, Geraet PLB-21-0447\n")
    # 2 the orders of the office computer (FLS), server time   3 what the three stations report, server time
    for w in (47, 48):
        week = lambda t: DAYS[t // LEN].isocalendar()[1] == w
        csv(f"{out}/FLS/Transportauftraege_KW{w}.csv", ("Auftrag", "Kassette", "Von", "Nach", "Start ab", "Gesendet", "Angenommen", "Fertig gemeldet", "Meldung"),
            [(f"TA-{x['id']}", f"K{x['tray']}", CODE[x["a"]], CODE[x["b"]], D(real(x["due"])), D(real(x["sent"])), D(real(x["ack"])) if past(x["acc"]) else "", D(real(x["done"]) + S(x["lag"])) if past(x["done"]) else "", "ueberfaellig" if min(x["done"] or NOW, NOW) - x["due"] >= 600 else "") for x in c.orders if week(x["sent"]) and x["sent"] < NOW])
        for k in ST: csv(f"{out}/Stationen/{CODE[k]}_KW{w}.csv", ("Zeit", "Platz", "Kassette", "Meldung"), [(D(real(t)), CODE[k], n, x) for t, s, n, x in c.notes if s == k and week(t) and t < NOW])
    papers(out, c, o["tray"]); facts = story(c, o); check(out, c); json.dump(facts, open(index, "w", encoding="utf-8"), ensure_ascii=False, indent=1); answer(key, c, o, facts)
    return facts


def stood(c, a, b):
    """the first tray that stood at the laser for more than four and a half minutes between a and b: out, fetched"""
    out = {}
    for t, k, n, w in c.notes:
        if k != "L" or not a <= t < b: continue
        if w == "Kassette ausgeschoben": out[n] = t
        elif w == "Platz frei" and n in out and t - out[n] > 270: return out[n], t
    return None


def papers(out, c, n):
    L = "Lift Pufferlager"; hm = lambda w, m=0: f"{real(w + 60 * m):%H:%M}"; first = stood(c, work(24, 6, 15), work(24, 7, 5))
    book(f"{out}/Instandhaltung/Wartungsliste_2026_Lift.xlsx", [("Lift", [("Datum", "Anlage", "Was gemacht", "Wer", "Std.", "Bemerkung"), ("14.07.26", L, "Kette nachgespannt, Führungen geschmiert", "Ha", "1,5", ""), ("02.10.26", L, "Schaltschrank: Filtermatte neu", "Ha", "0,5", ""),
        ("18.11.26", L, "Rote Lampe, E-117: Kassette lag schief auf der Gabel, ausgerichtet", "Kö", "0,5", f"Anschlag am Fach {c.jam[2]} gerichtet"), ("19.11.26", L, "Lichtschranke am Laser schwach, Reflektor geputzt", "Ha", "0,5", "Signal wieder gut"),
        ("23.11.26", L, "Steuerungs-PC getauscht", "Fa. Ohlwein", "1,5", "Probelauf gut, Bericht liegt bei"), ("24.11.26", L, "Steht zeitweise, keine Störung. Aus- und wieder eingeschaltet", "Kö", "0,1", "keine Änderung"),
        ("24.11.26", L, "Motor, Kette, Endschalter, Lichtschranken angesehen: in Ordnung", "Kö", "0,5", "Ursache nicht gefunden")], (11, 18, 52, 13, 7, 34))], at(date(2026, 11, 24), 10, 20))
    book(f"{out}/IT/Rechnerliste_Blech.xlsx", [("Blech", [("Platz", "Rechner", "Programm", "Aufgestellt", "Zeit von", "Zugang"), ("Server", "srv-fls", "FLS (Aufträge, Rückmeldungen)", "2023", "Zeitserver", "IT/OT"), ("LASER1", "PC-LASER-1", "Laser laden", "2022", "Zeitserver", "IT/OT"), ("KANT2", "PC-KANT-2", "Biegeplan", "2022", "Zeitserver", "IT/OT"),
        ("SCHWEISS1", "PC-SCHWEISS-1", "Schweißplan", "2024", "Zeitserver", "IT/OT"), ("LIFT", "PC des Herstellers", "LiftControl", "2021", "srv-fls", "nur Hersteller"), ("Stand: 02.11.2026",)], (18, 22, 32, 12, 13, 16))], at(date(2026, 11, 2), 9))
    book(f"{out}/IT/Aenderungen_FLS_2026.xlsx", [("FLS", [("Datum", "Uhrzeit", "Was", "Neustart", "Bemerkung"), ("06.10.26", "21:50", "FLS 4.18.0, Rückmeldungen Lackierung", "ja", ""), ("12.11.26", "13:10", "Etiketten Wareneingang, neues Format", "nein", ""), ("23.11.26", "22:15", "FLS 4.18.2, Transportmodul: Anzeige der Kassettennummer dreistellig", "ja, 22:31", "vorher getestet")], (11, 10, 56, 13, 22))], at(date(2026, 11, 24), 8, 5))
    text(f"{out}/Schichtchat/Teams-Export_Schichtuebergabe_Blech.txt", f"""Teams > Fertigung Blech > Schichtübergabe (Export)

[16.11.2026 13:46] Schichtltg. Früh: Laser läuft, Tafeln für morgen liegen bereit
[17.11.2026 21:51] Schichtltg. Spät: kantbank 2 hat neues werkzeug drin, passt
[18.11.2026 {hm(c.jam[0], 2)}] Schichtltg. Früh: Lift rot!! Kassette hängt schief. Instandhaltung kommt
[18.11.2026 {hm(c.jam[1], 1)}] Schichtltg. Früh: geht wieder
[19.11.2026 13:44] Schichtltg. Früh: Lichtschranke am Laser war dreckig, ist geputzt
[20.11.2026 13:50] Schichtltg. Früh: ab Montag neuer Kollege am Laser, wird noch eingewiesen
[23.11.2026 13:48] Schichtltg. Früh: heute Nachmittag kommt der Hersteller vom Lift, neuer Rechner
[23.11.2026 15:47] Schichtltg. Spät: Lift ist gesperrt bis ca 17 uhr, Kassetten bleiben solange liegen
[23.11.2026 17:22] Schichtltg. Spät: lift läuft wieder, Techniker ist weg
[23.11.2026 19:42] Schichtltg. Spät: Lift ist heut irgendwie träge, kantbank wartet dauernd
[23.11.2026 19:44] Instandhaltung: rote Lampe?
[23.11.2026 19:44] Schichtltg. Spät: ne, grün
[23.11.2026 21:49] Schichtltg. Spät: Rückstand am Schweißplatz, laser kam auch nicht hinterher. schaut morgen mal bitte
[24.11.2026 {hm(first[1], 2)}] Schichtltg. Früh: Lift steht und die Kassette liegt am Laser. Lampe grün. Nach paar Minuten fährt er dann doch??
[24.11.2026 07:10] Schichtltg. Früh: hersteller angerufen, keiner da. rufen zurück
[24.11.2026 07:19] Instandhaltung: Lift mal aus und ein gemacht
[24.11.2026 07:52] Schichtltg. Früh: hat nix gebracht, schon wieder
[24.11.2026 08:41] Schichtltg. Früh: Instandhaltung findet nix. Lichtschranke noch mal geputzt
[24.11.2026 08:43] Schichtltg. Früh: liegt das vielleicht am update von gestern abend?
[24.11.2026 09:31] Schichtltg. Früh: Lift steht wieder, alle warten. IT angerufen, Jens kommt
""", enc="utf-8")
    text(f"{out}/Notizen_Jens.md", f"""# Lift steht, Dienstag 24.11.

09:31 Anruf Schichtleitung: Lift steht dauernd, keine Meldung. Hersteller ist seit 7 Uhr verständigt, meldet sich nicht.

09:40 Laser. Kassette {n} stand um 9:20 fertig da, der Lift daneben, Lampe grün. Nach fünf Minuten kam er.

10:05 Lift, mit der Instandhaltung. Motor, Kette, Endschalter, Lichtschranken: alles in Ordnung. Auf dem Bedienfeld steht nur "bereit". Gestern Nachmittag war der Hersteller da, neuer Rechner. Bericht gelesen, nichts aufgefallen. Probelauf war gut.

10:50 FLS. Der Auftrag für {n} ging rechtzeitig raus und wurde angenommen. Kein Alarm: der kommt erst, wenn etwas 10 Minuten überfällig ist. Gestern Abend kam ein Update, 22:15. Kann es das sein?

11:30 Hersteller ruft zurück. Von außen kommt er nicht an den Lift, unser Netz lässt ihn nicht rein. Der Lift führt eine eigene Liste, die liegt auf seinem Rechner. Passwort hat nur der Hersteller. Sein Techniker ist in der Nähe und zieht sie auf einen Stick.

13:35 Liste vom Lift ist da, sieben Tage. Der Hersteller sagt: keine Störung, alle Aufträge pünktlich. Listen aus dem FLS und von den drei Plätzen noch mal gezogen, bis 13:30.
""", enc="utf-8")
    pdf(f"{out}/Lift_Hersteller/Servicebericht_20261123.pdf", [P(f"{VENDOR}: Servicebericht", "Title"), tab([["Kunde", "ExtruRhein GmbH", "Datum", "23.11.2026"], ["Gerät", "Pufferlager Blech, PLB-21-0447, Baujahr 2021", "Zeit", "15:42 bis 17:20"]], [50, 260, 45, 120], False), Spacer(1, 12),
        P("Anlass", "Heading2"), P("Vorbeugender Tausch des Steuerungs-PC, Festplatte meldet Lesefehler."), P("Arbeiten", "Heading2"),
        P("1. Einstellungen und Protokolle gesichert.<br/>2. PC getauscht, LiftControl 3.2 aufgespielt, Fächer, Fahrwege und Protokolle zurückgeladen.<br/>3. Datum und Uhrzeit nach Hallenuhr eingestellt.<br/>4. Verbindung zum Auftragsrechner (FLS) geprüft: steht.<br/>5. Lichtschranken und Endschalter einzeln geprüft.<br/>6. Probelauf mit fünf Fahrten im Handbetrieb, ohne Befund."),
        P("Bemerkung", "Heading2"), P("Anlage läuft, Lampe grün, keine Störung im Protokoll. Netzwerk des Kunden: nur die Verbindung zum FLS ist freigegeben.")], at(date(2026, 11, 23), 17, 18), title="Servicebericht", author=VENDOR)
    pdf(f"{out}/Lift_Hersteller/Handbuch_LiftControl_Auszug.pdf", [P("LiftControl 3.2, Handbuch (Auszug)", "Title"), P("2 Lampe und Bedienfeld", "Heading2"), P("2.1 Die Lampe am Mast zeigt den Zustand."), tab([["Farbe", "Bedeutung"], ["grün", "bereit, Automatik"], ["gelb", "Handbetrieb oder Service"], ["rot", "Störung, siehe Kapitel 6"]], [90, 300]),
        P("2.2 Das Bedienfeld am Lift zeigt Betriebsart und Störungen. Auftragsliste, Protokoll und Systemeinstellungen erst nach Anmeldung (Service)."),
        P("3 Aufträge", "Heading2"), P("3.1 Der Auftragsrechner sendet Aufträge mit Quelle, Ziel, Ladungsträger und Startzeit. LiftControl prüft den Auftrag und quittiert ihn (AUFTRAG_EIN)."), P("3.2 Ein Auftrag wird ausgeführt, wenn die Systemzeit die Startzeit erreicht hat, die Quelle belegt und das Ziel frei ist. Vorher hat er den Status \"wartet\". So bleibt der Lift für eilige Fahrten frei."), P("3.3 Sind mehrere Aufträge fällig, gilt die früheste Startzeit."),
        P("3.4 Liegt eine halbe Minute lang nichts an, fährt der Lift in Grundstellung (Fach 1-05)."),
        PageBreak(), P("6 Störungen", "Heading2"), tab([["Nr.", "Text", "Abhilfe"], ["E-101", "Not-Halt", "Taster entriegeln, quittieren"], ["E-109", "Lichtschranke Übergabeplatz ohne Signal", "Reflektor reinigen, ausrichten"], ["E-117", "Kassette schief auf Gabel", "Handbetrieb, Kassette ausrichten"], ["E-124", "Antrieb überlastet", "Kette und Führung prüfen"], ["E-131", "Keine Verbindung zum Auftragsrechner", "Netzwerk prüfen"]], [50, 220, 200]),
        P("8 Steuerungs-PC", "Heading2"), P("8.2 Das Protokoll liegt auf dem Steuerungs-PC (LiftControl_JJJJMMTT.log). Der Zugang ist mit dem Service-Passwort geschützt."), P("8.4 Die Systemzeit wird am Steuerungs-PC eingestellt. Option: Abgleich mit einem Zeitserver des Betreibers, ab Werk ausgeschaltet.")], at(date(2021, 5, 4)), title="LiftControl Handbuch Auszug", author=VENDOR)


def story(c, o):
    """everything the page says about the numbers, taken from the run"""
    n = o["tray"]; f = lambda w: f"{real(w):%H:%M:%S}"; own = lambda w: f"{clock(w):%H:%M:%S}"; one = lambda k, w, t0, t1: next(t for t, s, m, x in c.notes if s == k and m == n and x == w and t0 <= t <= t1)
    out = one("L", "Kassette ausgeschoben", CALL - 300, CALL); gone = one("L", "Platz frei", CALL, CALL + 900); seen = next(t for t, w, i, l, x in c.lines if w == "PLATZ_BELEGT" and l == f"LHM={n:04d}" and out <= t <= out + 3)
    done = [x for x in c.orders if x["done"] and x["done"] < NOW]; before = [x for x in done if x["done"] < DARK[0]]; after = [x for x in done if x["start"] >= DARK[1]]; till = [x for x in after if x["start"] < CALL]; late = lambda x: x["done"] - x["due"]
    jam = lambda a, b: a < c.jam[1] and b > c.jam[0]; norm = [b - a for k, a, b in c.waits if b < DARK[0] and not jam(a, b)]; slow = [b - a for k, a, b in c.waits if a >= DARK[1] and b < CALL]; mean = lambda v: sum(v) / len(v)
    told = lambda x: late(x) + x["lag"]; ring = min(max(x["due"] + 300, x["sent"]) for x in after if told(x) > 300)                                           # when an alarm after five minutes would have rung for the first time since the change
    return dict(tray=n, order=o["id"], sent=f(o["sent"]), received=own(o["acc"]), put_out=f(out), seen=own(seen), due=f(o["due"]), start_own=own(o["start"]), start_true=f(o["start"]), lifted=own(o["up"]), gone=f(gone), slow=SLOW, moves=len(done), moves_since=len(after), moves_till_call=len(till), late_till_call=sum(x["start"] - x["due"] >= SLOW for x in till),
        exchange_before_min=round(mean(norm) / 60, 1), exchange_after_min=round(mean(slow) / 60, 1), exchanges_till_call=len(slow), lost_min_till_call=round((mean(slow) - mean(norm)) * len(slow) / 60), overdue_after_swap=sum(late(x) >= 600 for x in after), over5_before=sum(told(x) > 300 for x in before), over5_after=sum(told(x) > 300 for x in after), moves_before=len(before), over5_first=f"{real(ring):%H:%M}", over5_day=f"{real(ring):%A}",
        lines=sum(1 for t, *_ in c.lines if t < NOW), days=len(DAYS))


def check(out, c):
    """reads the finished files back: every order stands in both lists and they differ by the clock of the lift and by nothing else; every tray is fetched from where it was put"""
    import glob
    P_ = lambda x: datetime.strptime(x, "%d.%m.%Y %H:%M:%S"); own = {}; n = {0: 0, SLOW: 0}; seq = []; read = lambda p: open(p, encoding="cp1252", newline="").read().split("\r\n"); new = datetime(2026, 11, 23, 17)
    for p in sorted(glob.glob(f"{out}/Lift_Hersteller/*.log")):
        L = [l.split(";") for l in read(p)[2:] if l]; assert all(len(z) == 5 for z in L) and [z[0] for z in L] == sorted(z[0] for z in L), p; seq += L
        for z in L:
            if z[2]: own.setdefault(z[2][3:], {})[z[1]] = P_(z[0]); own[z[2][3:]].setdefault("q", z[4]) if z[1] == "AUFTRAG_EIN" else None
    for p in sorted(glob.glob(f"{out}/FLS/*.csv")):
        for z in (l.split(";") for l in read(p)[1:] if l):
            if not z[6]: continue
            d = round((P_(z[6]) - own[z[0][3:]]["AUFTRAG_EIN"]).total_seconds()); k = SLOW if P_(z[6]) > new else 0; assert 0 <= d - k <= 1, (z, d); n[k] += 1
            if z[7]: s = own[z[0][3:]]["FAHRT_START"]; assert s >= P_(z[4]) or s.day != P_(z[4]).day, z
    assert n[0] > 1000 and n[SLOW] > 120, n
    where, fork, spot, jams = {}, None, {}, 0
    for t, w, i, l, x in seq:
        if w == "LHM_AUF": assert fork is None and (("-" not in x) or where.get(l, x) == x), (t, l, x, where.get(l)); where.pop(l, None); fork = l
        if w == "LHM_AB": assert fork == l and x not in where.values(), (t, l, x); fork = None; where.update({l: x} if "-" in x else {})
        if w == "STOERUNG": assert fork; jams += 1
    ev = {z[1] for z in seq}; assert jams == 1 and ev == {"AUFTRAG_EIN", "FAHRT_START", "LHM_AUF", "LHM_AB", "FERTIG", "PLATZ_FREI", "PLATZ_BELEGT", "GRUNDSTELLUNG", "STOERUNG", "QUITTIERT", "BETRIEBSART", "PROGRAMMENDE", "PROGRAMMSTART", "FAHRT_HAND"}, ev


def answer(path, c, o, f):
    text(path, one_line_each(f"""# The lift: answer key (never show this to an investigator)

**Cause.** The clock of the lift is 4 minutes 10 seconds behind since the vendor changed its computer on 23 November 2026 (15:42 to 17:20). The old computer took its time from the FLS server (list of computers, 2 November). The new one came as it leaves the works, without that (manual, 8.4), and was set by hand, by the clock in the hall (service report, point 3). The office computer (FLS) sends every order with a start time. The lift carries an order out when its *own* clock reaches that time (manual, 3.2). So the tray is there, the order is there, and the lift waits. For it the order just has the status "waiting", the lamp stays green, and the panel shows no orders and no time (manual, 2.2). FLS raises an alarm only when a move is 10 minutes overdue; these take about {round(sum(x['done'] - x['due'] for x in c.orders if x['done'] and x['start'] >= DARK[1]) / 60 / sum(1 for x in c.orders if x['done'] and x['start'] >= DARK[1]), 1)}.

## What the lists show
- Every order is in two lists. FLS sent TA-{f['order']} at {f['sent']}; the lift received it at {f['received']}, four minutes *before*. The laser pushed tray {f['tray']} out at {f['put_out']}; the lift saw it at {f['seen']}. Before the change both lists agree to a second or two.
- By its own list the lift starts to the second ({f['start_own']} for {f['due']}). By the factory's clock it starts at {f['start_true']}.
- All {f['moves_since']} moves since the change are late, {f['late_till_call']} of them before the move of 9:20. On average a station waits {f['exchange_after_min']} minutes for its next tray instead of {f['exchange_before_min']}.
- With a limit of 5 minutes instead of 10 FLS would have raised {f['over5_after']} alarms since the change, the first on {f['over5_day']} at {f['over5_first']}, and {f['over5_before']} in the {f['moves_before']} moves before.

## Wrong tracks
- Light barrier at the laser: weak on 19 November, cleaned the same day. The lift sees every tray within a second.
- Update of FLS on 23 November, 22:15: the lift was late five hours before that.
- New operator at the laser since 23 November: the waits begin at 17:05, not at 6:00, and at all three stations.
- A mechanical fault: on 18 November there was one, with alarm E-117 and a red lamp. It took 22 minutes.
- Switching off and on: 24 November, 7:14. The clock stays as it is.

## What to do
Set the clock of the lift (the vendor, two minutes). Then let it take the time from the server again, as the old computer did. Compare the clocks after every change of a computer.

## Score, one point each
1. the clock of the lift is behind  2. by 4 min 10 s (4:08 to 4:12)  3. since the change of the computer on 23 November  4. shown with an event that two lists contain  5. explains why the lift waits (start time, own clock)  6. explains why there is no alarm  7. rules out the light barrier  8. rules out the update  9. says what to do now  10. says what to do so that it does not come back
"""), enc="utf-8", nl="\n")


CASE = None


def load():
    """the chosen run, found once by pick() and then fixed"""
    global CASE
    if CASE is None: c = Case(RUN); o = fits(c); assert o, "RUN no longer fits: look for a new one with pick()"; CASE = (c, o)
    return CASE


RUN = 20973
