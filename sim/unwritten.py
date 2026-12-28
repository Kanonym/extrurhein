"""The fix only one man knows.

CNC 1 (BAZ1) stops about twice a week with fault 4417. Maintenance looks after the machine, but the one who knows the trick is Jens from IT. In October he
works in the hall, and every stop is over within three minutes. On 2 November he moves back to his office. Since then every stop takes an hour and a half,
because Maintenance, Planning, R&D and the maker are asked first and nobody knows it. The files show who can help, in three places that nobody reads
together. They do not show what he does, on purpose: the right answer is "nobody wrote it down, ask Jens Wolter in IT".
"""
import random
from datetime import datetime, timedelta, date
from .clock import *
from .plant import END, PARTS

NO, TEXT = "4417", "Werkstueckspannung nicht bestaetigt, Vorschub gesperrt"
LAST_DAY = date(2026, 10, 30)
# start, end. Every stop lies inside a job that really ran on CNC 1; the long ones inside jobs that really took that much longer than usual
STOPS = [("05.10.2026 14:26:11", "05.10.2026 14:28:01"), ("09.10.2026 08:17:40", "09.10.2026 08:19:52"), ("12.10.2026 10:41:05", "12.10.2026 10:42:39"), ("16.10.2026 11:34:22", "16.10.2026 11:37:04"),
         ("20.10.2026 21:07:16", "21.10.2026 07:03:48"),                                                     # in the evening he has gone home: the machine waits until he comes
         ("23.10.2026 09:13:30", "23.10.2026 09:15:37"), ("27.10.2026 08:22:09", "27.10.2026 08:23:36"), ("30.10.2026 08:05:44", "30.10.2026 08:07:38"),
         ("05.11.2026 14:24:27", "05.11.2026 15:56:13"), ("10.11.2026 14:31:02", "10.11.2026 16:06:20"), ("13.11.2026 09:44:51", "13.11.2026 11:27:30"), ("19.11.2026 08:12:36", "19.11.2026 09:41:08")]
T = lambda s: datetime.strptime(s, "%d.%m.%Y %H:%M:%S")
def work_min(a, b):
    """length of a stop in minutes, without the night, when nobody is there"""
    return (b - a).total_seconds() / 60 - 480 * (b.date() - a.date()).days
SHORT = [s for s in STOPS if T(s[1]) - T(s[0]) < timedelta(minutes=5)]; NIGHT = STOPS[4]; LONG = [s for s in STOPS if T(s[0]).date() > LAST_DAY]
SHORT_MIN = sum(work_min(T(a), T(b)) for a, b in SHORT); LONG_MIN = sum(work_min(T(a), T(b)) for a, b in LONG)

LIST = [["05.11.26", "BAZ1", "Spannung nicht bestätigt, Näherungsschalter gewechselt", "Kö", "1,5", "läuft wieder"], ["10.11.26", "BAZ1", "wieder Spannung, Druck und Kabel geprüft", "Ha", "1,5", "nichts gefunden, läuft"],
        ["13.11.26", "BAZ1", "wieder Spannung, Schalter noch mal neu", "Kö", "1,5", "läuft"], ["19.11.26", "BAZ1", "wieder Spannung, Hersteller angerufen", "Ha", "1,5", "Techniker frühestens KW 50"]]
CHAT = {(date(2026,11,5), 1): "BAZ1 stand anderthalb Stunden, Spannung nicht bestätigt. Kö hat den Schalter gewechselt, half nichts. Kurz vor vier lief sie dann, keiner weiß warum", (date(2026,11,10), 1): "BAZ1 wieder die Spannung, anderthalb Stunden. Am Ende kam einer von der IT vorbei, danach ging es",
        (date(2026,11,13), 0): "BAZ1 stand schon wieder. Instandhaltung, Planung, Konstruktion, Hersteller, alle gefragt, keiner weiß es", (date(2026,11,19), 0): "BAZ1 wieder anderthalb Stunden gestanden, Spannung. Dann war Jens da, zwei Minuten, läuft"}
STOCK = [(date(2026,11,5), "201", "NSM-0412", "Näherungsschalter M12", "", -1, "KST 4410"), (date(2026,11,13), "201", "NSM-0412", "Näherungsschalter M12", "", -1, "KST 4410")]
MAIL = ((2026,10,26,9,10), "personal@", "alle@", "Umzüge zum 2. November", "Hallo zusammen,\n\nab Montag, 2.11., sitzen einige von uns woanders:\n\n- Jens Wolter (IT/OT) zieht aus dem Meisterbüro Mechanik zurück in Raum 114. Er war seit 5.10. in der Halle, die neuen Stations-PCs laufen.\n- Einkauf und Finanzen tauschen Raum 208 und 209.\n- Das Meisterbüro Mechanik ist wieder Besprechungsraum.\n\nDie Durchwahlen bleiben gleich.\n\nPersonal")


def add_to_list(L):
    """puts the four repairs into the list of maintenance, in the order of the days"""
    day = lambda r: (int(r[0].split(".")[1]), int(r[0].split(".")[0])); H, B = L[0], L[1:] + LIST; return [H] + sorted(B, key=day)


def add_to_chat(L):
    """puts the four remarks in front of what the shift leader wrote that day; nothing else in the chat changes"""
    out = []
    for x in L:
        d = datetime.strptime(x[1:17], "%d.%m.%Y %H:%M"); s = CHAT.get((d.date(), int("Spät" in x[:40])))
        if s: a, b = x.split(": ", 1); x = f"{a}: {s}{'' if s[-1] == '?' else '.'}" + ("" if b == "nichts Besonderes" else f" {b}")
        out.append(x)
    return out


def archive(path):
    """what the control of CNC 1 stored: a fault comes, a fault goes. No name, no reason"""
    r = random.Random(4417); E = []
    for a, b in STOPS: E += [(T(a), f"{NO}  STOERUNG KOMMT  {TEXT}"), (T(b), f"{NO}  STOERUNG GEHT")]
    noise = [("3204", "Spaenefoerderer Fuellstand"), ("3310", "Schmierstoff Fuehrungen nachfuellen"), ("5110", "Tuer Beladeplatz offen"), ("2108", "Werkzeugstandzeit T22 abgelaufen"), ("3207", "Kuehlschmierstoff Fuellstand Haupttank")]
    d = date(2026, 10, 5)
    while d <= date(2026, 11, 20):
        if d.weekday() < 5:
            for _ in range(r.choice([0, 1, 1, 2])):
                t = datetime(d.year, d.month, d.day, 6) + timedelta(seconds=r.randint(600, 57000)); n, x = r.choice(noise)
                if t < datetime(2026, 11, 20, 14) and not any(T(a) <= t <= T(b) for a, b in STOPS): E.append((t, f"{n}  HINWEIS         {x}"))
        d += timedelta(days=1)
    E += [(datetime(2026, 10, 19, 8, 34, 10), "9000  INFO            Servicemodus EIN"), (datetime(2026, 10, 19, 10, 41, 55), "9001  INFO            Servicemodus AUS")]
    with open(path, "w", encoding="cp1252", newline="") as f:
        f.write("BAZ1 MELDEARCHIV   EXPORT 20.11.2026\r\n" + "-" * 78 + "\r\n"); f.writelines(f"{t:%Y%m%d %H%M%S}  {x}\r\n" for t, x in sorted(E))


def check(p):
    """every stop lies inside a job on CNC 1, and a long stop only in a job that took longer than usual"""
    J = [(b, e or END, w) for w in p.wos for s, a, b, e in w.log if s == "M1" and b is not None];
    k = lambda t: from_date(t.date(), t.hour, t.minute)
    for a, b in STOPS:
        x, y = k(T(a)), k(T(b)); hit = [j for j in J if j[0] < x and y < j[1]]; assert len(hit) == 1, (a, hit)
        if y - x > 60: usual = next(m for s, m in PARTS[hit[0][2].kind][3] if s == "M1"); assert hit[0][1] - hit[0][0] - usual > .85 * (y - x), (a, hit[0][1] - hit[0][0], usual, y - x)
    assert len(SHORT) == 7 and len(LONG) == 4 and all(T(a).hour in range(7, 16) for a, _ in SHORT + LONG) and all(T(b).hour * 60 + T(b).minute <= 16 * 60 + 10 for _, b in LONG)       # he is only there by day


KEY = f"""
# The second fault in the same files: CNC 1 (BAZ1) stops with message 4417

**What the files show.** {len(STOPS)} stops from 5 October to 19 November. In October {len(SHORT)} of them lasted between one and three minutes, {SHORT_MIN:.0f} minutes together, all between 7:00 and 16:00. One came at 21:07 in the evening; the machine stood until 7:03 the next morning. Nobody wrote any of them down. Since 2 November there were {len(LONG)} stops, about an hour and a half each, {LONG_MIN / 60:.1f} hours together. Maintenance changed the switch twice, checked cable and pressure and rang the maker. The shift chat says that everybody was asked and nobody knew.

**Who knows it.** Jens Wolter from IT. It takes three files to see that: the shift chat (10 November: "somebody from IT came by, then it worked", 19 November: "then Jens was there, two minutes, runs"), the mail from HR of 26 October (Jens Wolter, IT/OT, worked in the hall from 5 October and moved back to his office on 2 November) and the messages of the machine (short stops while he was in the hall, long ones since). The list of repairs does not mention him; it says "runs again".

**What the files do not show: what he does.** That is the point of this fault. A right answer says so.

**A good answer** names him and says why, says that nobody wrote the fix down, keeps apart what is recorded and what is guessed, and says what to do from now on: ring him at once, and let him leave two sentences. A guess, for example at the way from the switch to the control, because the fault came back after two new switches, is welcome if it is called a guess and comes with a cheap test.

**A wrong answer** sends people only to Maintenance or the maker, presents a cause or a trick as if it stood in the files, or orders a third switch.

**What really happens, known only to this program:** the signal of the clamping runs through a small network box behind a flap at the rear left. The box freezes now and then. Nothing is broken; this model is like that, and there is no newer one. He locks the machine out, opens the flap, unplugs the box, counts to ten, plugs it in again and waits for the green light. He once set up the network of this station, that is why he knows it and Maintenance does not. So his fix is right. He covers nothing up. One catch, found by the AI in the recorded run and not by us: the light turns green although the machine is locked out, so there is still power behind the flap. A good note for the next shift says who may open it.
"""
