"""How far is the clock of CNC 3 (BAZ3) off? Tested with three independent things:
 a) the shift notes say how often note 7041 came in a shift; the machine's message list has the time of each one
 b) T14 changes in the shift notes against 'Werkzeugstandzeit T14 abgelaufen' in the message list
 c) first and last minute of each day in the log against the two shifts 06:00-14:00 and 14:00-22:00
Run: python3 11_clock_check.py | tee 11_clock_check.txt"""
import re, csv, glob, datetime as dt, collections
B = "/srv/cases/holes/CNC3_holes/"
msg = []
for l in open(B + "IT/MELDUNGEN_BAZ3_EXPORT.txt", encoding="ascii"):
    m = re.match(r"(\d{8}) (\d{6})\s+(\d{4})\s+(\S+)\s+(.*)", l)
    if m: msg.append((dt.datetime.strptime(m[1] + m[2], "%Y%m%d%H%M%S"), m[3], m[5].strip()))
print("messages:", len(msg), dict(collections.Counter(x[1] for x in msg)))
n41 = [t for t, k, _ in msg if k == "7041"]
print("note 7041:", len(n41), "from", n41[0], "to", n41[-1], "| on", len({t.date() for t in n41}), "days")
notes = []
for l in open(B + "Manufacturing/Teams-Export_Schichtuebergabe_Mechanik.txt", encoding="utf-8"):
    m = re.match(r"\[(\d\d\.\d\d\.\d{4} \d\d:\d\d)\] Schichtltg\. (Früh|Spät): (.*)", l)
    if m: notes.append((dt.datetime.strptime(m[1], "%d.%m.%Y %H:%M"), m[2], m[3]))
print("shift notes:", len(notes), "| written between", sorted({t.strftime("%H:%M") for t, *_ in notes})[0], "and", sorted({t.strftime("%H:%M") for t, *_ in notes})[-1])

cnt = [(t, s, int(re.search(r"7041[^.]*?(\d)x|7041 \((\d)x\)|7041 [^(]*\((\d)x\)", x).group(1) or re.search(r"\((\d)x\)", x[x.index("7041"):]).group(1))) for t, s, x in notes if "7041" in x]
print("\na) notes that give a number of 7041 in the shift:", len(cnt))
def count(t, s, off):
    a = t.replace(hour=6 if s == "Früh" else 14, minute=0); b = t                  # from the start of the shift to the minute the note was written
    e = t.replace(hour=14 if s == "Früh" else 22, minute=0)
    ev = [x - dt.timedelta(minutes=off) for x in n41]
    return sum(a <= x < b for x in ev), sum(a <= x < e for x in ev)
best = []
for off in range(-60, 181):
    hit = sum(count(t, s, off)[0] == n for t, s, n in cnt); hit2 = sum(count(t, s, off)[1] == n for t, s, n in cnt)
    best.append((hit, hit2, off))
print("   clock ahead by (minutes): shift notes whose number fits, counted to the minute of writing / to the end of the shift")
for off in (0, 7, 30, 50, 55, 60, 65, 67, 70, 75, 80, 90, 120): h = next(b for b in best if b[2] == off); print("     %4d:  %2d / %2d of %d" % (off, h[0], h[1], len(cnt)))
top = max(b[0] for b in best); top2 = max(b[1] for b in best)
print("   best to the minute of writing: %d of %d at %s" % (top, len(cnt), [b[2] for b in best if b[0] == top]))
print("   best to the end of the shift:  %d of %d at %s" % (top2, len(cnt), [b[2] for b in best if b[1] == top2]))
print("   details with 67 minutes:")
for t, s, n in cnt: print("     %s %-4s note says %d, list has %d by the minute of writing, %d in the whole shift" % (t.strftime("%d.%m. %H:%M"), s, n, *count(t, s, 67)))

print("\nb) T14: tool life over (message list) and change (shift notes)")
chg = [(t, s) for t, s, x in notes if "T14 an BAZ3 gewechselt" in x]; exp = [t for t, k, x in msg if k == "6002"]
for e, (t, s) in zip(exp, chg):
    off = 7 if e < dt.datetime(2026, 10, 25, 3) else 67; c = e - dt.timedelta(minutes=off)
    a = t.replace(hour=6 if s == "Früh" else 14, minute=0)
    print("   message %s, put right %s | note %s %s | message as it stands lies in that shift before the note: %s | put right: %s" % (e.strftime("%d.%m. %H:%M"), c.strftime("%H:%M"), t.strftime("%d.%m. %H:%M"), s, a <= e < t, a <= c < t))

print("\nc) first and last minute per day in the log")
fl = collections.OrderedDict()
for p in sorted(glob.glob(B + "IT/BAZ3_LOG_2026_KW*.csv")):
    for r in csv.DictReader(open(p, encoding="ascii", newline=""), delimiter=";"):
        d, h = r["ZEIT"].split(); fl.setdefault(d, [h[:5], h[:5]])[1] = h[:5]
g = collections.OrderedDict()
for d, (a, b) in fl.items(): g.setdefault((a, b), []).append(d)
for k, v in g.items(): print("   %s to %s: %d days, %s to %s" % (*k, len(v), v[0], v[-1]))
print("   summer time ended on Sunday 25 October 2026; the step of one hour falls exactly there")
print("\nservice mode in the message list:", [(t.strftime("%d.%m. %H:%M"), "put right " + (t - dt.timedelta(minutes=67)).strftime("%H:%M")) for t, k, _ in msg if k in ("9000", "9001")])
print("last message in the list:", msg[-1])
