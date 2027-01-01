"""python3 viewer/factory/make_start.py  ->  viewer/factory/lift.html: the story of one lift that waits.
Numbers and lines come from out/lift, words from lift_words.py, the drawing helpers from template.html. Stops if a sentence no longer fits the lists."""
import glob, html, json, os, re, shutil, sys, zipfile
from datetime import datetime
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import lift_words as W
root = os.path.normpath(f"{here}/../.."); raw = f"{root}/out/lift"; F = json.load(open(f"{root}/out/lift.json", encoding="utf-8")); n = F["tray"]
def lines(p): return open(f"{raw}/{p}", encoding="cp1252", newline="").read().replace("\r\n", "\n").strip("\n").split("\n")
def pick(p, *need): got = [x for x in lines(p)[1:] if all(w in x for w in need)]; assert got, (p, need); return got
sec = lambda t: sum(int(x) * f for x, f in zip(t.split(":"), (3600, 60, 1)))

LASER, ORDERS, OWN, REPAIRS = "Stationen/LASER1_KW48.csv", "FLS/Transportauftraege_KW48.csv", "Lift_Hersteller/LiftControl_20261124.log", "Instandhaltung/Wartungsliste_2026_Lift.xlsx"
las = [x for x in pick(LASER, "24.11.2026 09:", f";{n};") if "ausgeschoben" in x or "Platz frei" in x]; assert [x.split(" ")[1][:8] for x in las] == [F["put_out"], F["gone"]], las
order, = pick(ORDERS, f"TA-{F['order']};"); z = order.split(";"); assert z[1:4] == [f"K{n}", "LASER1", "PUFFER"] and z[4].endswith(F["due"]) and z[5].endswith(F["sent"]) and z[8] == "", order
own = [x for x in pick(OWN, f"LHM=0{n}") if F["received"] <= x[11:19] <= F["lifted"] and "FREI" not in x]; assert [x.split(";")[1] for x in own] == ["AUFTRAG_EIN", "PLATZ_BELEGT", "FAHRT_START", "LHM_AUF"], own
assert own[0][11:19] == F["received"] and own[1][11:19] == F["seen"] and own[2][11:19] == F["due"] and own[3][11:19] == F["lifted"]
from openpyxl import load_workbook
rep = [r for r in load_workbook(f"{raw}/{REPAIRS}").active.iter_rows(values_only=True) if r[0] in ("23.11.26", "24.11.26")]; assert len(rep) == 3 and "Steuerungs-PC" in rep[0][2] and "Probelauf gut" in rep[0][5] and "Aus- und wieder eingeschaltet" in rep[1][2] and "in Ordnung" in rep[2][2]
assert not [x for x in lines(OWN) if "STOERUNG" in x], "the lift's own list must show no fault on that day"
count = lambda g, h: sum(len(lines(os.path.relpath(p, raw))) - h for p in glob.glob(f"{raw}/{g}"))
kb = lambda k: f"{round(k, -2):,} lines" if k > 100 else f"{k} lines"

LISTS = {
    "laser": dict(short="Reports of laser, press and welding", r=[[F["put_out"], f"Tray {n} is out", 0], [F["gone"], f"Tray {n} is gone", 0]], ok="The laser is fine, says Manufacturing.", raw="\n".join(las), size=kb(count("Stationen/*.csv", 1))),
    "lift": dict(r=[["23 Nov", "New computer, by the vendor. Test run good", 0], ["24 Nov", "Off and on: no change. Motor, chain, sensors: in order", 0]], ok="The lift is fine, says Maintenance.", raw="\n".join(" | ".join(str(c) for c in r if c) for r in rep), size=f"{sum(1 for _ in load_workbook(f'{raw}/{REPAIRS}').active.iter_rows()) - 1} lines"),
    "it": dict(r=[[F["sent"], f"Order sent: fetch K{n} at {F['due'][:5]}", 0]], ok="The order is fine, says the office.", raw=order, size=kb(count("FLS/*.csv", 1))),
    "vendor": dict(r=[[F["seen"], f"LHM 0{n} is there", 0], [F["due"], "The lift starts, on time", 0]], ok="The lift was on time, says the vendor.", raw="\n".join(own), size=kb(count("Lift_Hersteller/*.log", 2)) + ", 7 days"),
}
# every order stands in two lists: how far apart are they, one point for each order
stamp = lambda x: datetime.strptime(x, "%d.%m.%Y %H:%M:%S"); OWN_IN = {z[2][3:]: stamp(z[0]) for p in glob.glob(f"{raw}/Lift_Hersteller/*.log") for x in lines(os.path.relpath(p, raw))[2:] for z in [x.split(";")] if z[1] == "AUFTRAG_EIN"}
ALL = sorted((stamp(z[6]), round((OWN_IN[z[0][3:]] - stamp(z[6])).total_seconds())) for p in glob.glob(f"{raw}/FLS/*.csv") for x in lines(os.path.relpath(p, raw))[1:] for z in [x.split(";")] if z[6]); DAYS = sorted({t.date() for t, _ in ALL}); assert len(DAYS) == 7 and len(ALL) == len(OWN_IN)
VISIT = (datetime(2026, 11, 23, 15, 42), datetime(2026, 11, 23, 17, 20)); assert all((-2 <= d <= 2) if t < VISIT[0] + (VISIT[1] - VISIT[0]) / 2 else (-252 <= d <= -248) for t, d in ALL), "the two lists must agree before the visit and be four minutes apart after it"
at_ = lambda t: DAYS.index(t.date()) * 960 + (t - t.replace(hour=6, minute=0, second=0)).total_seconds() / 60      # minutes of work since the first day, 6:00 to 22:00
CLOUD = dict(t=[round(at_(t)) for t, _ in ALL], d=[d for _, d in ALL], visit=[round(at_(t)) for t in VISIT], update=6 * 960, days=[f"{d:%a} {d.day}" for d in DAYS]); F["orders"] = f"{len(ALL):,}"
import subprocess
report = subprocess.run(["pdftotext", "-layout", f"{raw}/Lift_Hersteller/Servicebericht_20261123.pdf", "-"], capture_output=True, text=True, check=True).stdout; by_hand = next(x.strip() for x in report.split("\n") if x.strip().startswith("3.")); assert by_hand == "3. Datum und Uhrzeit nach Hallenuhr eingestellt.", by_hand
manual = " ".join(subprocess.run(["pdftotext", "-layout", f"{raw}/Lift_Hersteller/Handbuch_LiftControl_Auszug.pdf", "-"], capture_output=True, text=True, check=True).stdout.split()); assert "wenn die Systemzeit die Startzeit erreicht hat" in manual and "Vorher hat er den Status \"wartet\"" in manual and "Das Bedienfeld am Lift zeigt Betriebsart und Störungen." in manual and "Abgleich mit einem Zeitserver des Betreibers, ab Werk ausgeschaltet" in manual      # why it waits, why nobody is told, and what the new computer lacks
pcs = [r for r in load_workbook(f"{raw}/IT/Rechnerliste_Blech.xlsx").active.iter_rows(values_only=True) if r[0] == "LIFT"]; assert [r[4] for r in pcs] == ["srv-fls"], pcs      # the old computer took its time from the factory
new = [r for r in load_workbook(f"{raw}/IT/Aenderungen_FLS_2026.xlsx").active.iter_rows(values_only=True) if r[0] == "23.11.26"]; assert [r[1] for r in new] == ["22:15"] and DAYS.index(datetime(2026, 11, 23).date()) == 5 and "Gestern Abend kam ein Update, 22:15. Kann es das sein?" in open(f"{raw}/Notizen_Jens.md", encoding="utf-8").read()      # the suspect that Jens notes at 10:50; in the picture it stands between Monday and Tuesday, after the last hour of work
LISTS["found"] = dict(r=[["Point 3", "Date and time set by the clock in the hall", 1]], ok="", raw=by_hand)
MORE = sorted(os.path.relpath(p, raw) for p in glob.glob(f"{raw}/**/*", recursive=True) if os.path.isfile(p) and not re.search(r"Stationen/|FLS/|Wartungsliste|\.log$", p)); assert len(MORE) == 6 and sum(len(f) for *_, f in os.walk(raw)) == 22, MORE
for k, v in LISTS.items(): v.update(n=W.LISTS[k]["n"], w=W.LISTS[k]["w"], raw=html.escape(v["raw"]))
# things that stand in both lists; the differences must all be the same clock
PAIRS = [dict(a=F["sent"], b=F["received"], n="Order sent", m="Order received", s="Order out", t="Order in"), dict(a=F["put_out"], b=F["seen"], n="Tray pushed out", m="Tray seen", s="Tray out", t="Tray seen"), dict(a=F["gone"], b=F["lifted"], n="Tray gone", m="Tray lifted", s="Gone", t="Lifted")]
assert all(abs(sec(p["a"]) - sec(p["b"]) - F["slow"]) <= 1 for p in PAIRS), PAIRS
assert F["slow"] == 250 and sec(F["start_true"]) - sec(F["due"]) == 250 and 270 < sec(F["gone"]) - sec(F["put_out"]) < 330
assert F["moves_till_call"] == F["late_till_call"], "every time"

# Claude's answer to this folder, word for word, and its minutes by the diary of that run
RUN = f"{root}/{W.RUN}"; diary = lambda d: [x.split(";") for x in open(f"{RUN}/{d}diary.csv", encoding="utf-8").read().strip().split("\n")[1:]]; DIARY = diary(""); PLAIN = diary("without_plugin/")
def after(words, D=DIARY, asked=W.ASKED): return round((datetime.fromisoformat(next(r[0] for r in D if words in r[-1])) - datetime.fromisoformat(asked)).total_seconds() / 60)
F.update(plain_found=after("4 minutes 10 seconds slow", PLAIN, W.ASKED_PLAIN), plain_all=after("In 78 words", PLAIN, W.ASKED_PLAIN))
F.update(m_read=after("the lift only starts a job when its own clock reaches the start time"), m_found=after("4 minutes and 10 seconds too early"), m_ruled=after("so the update is not the reason"), m_all=round((datetime.fromisoformat(DIARY[-1][0]) - datetime.fromisoformat(W.ASKED)).total_seconds() / 60))
F["m_again"] = round(json.load(open(f"{root}/runs/2026-12-30_lift/times.json"))["replies"][0] / 60)
assert after("nothing on the lift is broken") == F["m_ruled"] and F["m_read"] < F["m_found"] < F["m_ruled"] < F["m_all"], F
REPLY = [re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(x, quote=False)) for x in open(f"{RUN}/reply_1.md", encoding="utf-8").read().split("Details:")[0].strip().split("\n\n")]; assert len(REPLY) == 3 and "4 min 10 s slow" in REPLY[1] and len(re.sub("<.*?>", "", " ".join(REPLY)).split()) <= 80, REPLY
told = re.sub(r"<[^>]+>", "", zipfile.ZipFile(f"{RUN}/results/Why-the-lift-waits.docx").read("word/document.xml").decode("utf-8")); assert "when the clock jumps forward, all jobs whose start time has passed are due at once" in told and "five jobs in a row done more than 3 minutes after their planned start" in told
shutil.copy(f"{RUN}/report_page_1.webp", f"{here}/data/lift_report.webp"); shutil.copy(f"{RUN}/results/Why-the-lift-waits.docx", f"{root}/start/Why-the-lift-waits.docx")
# the warning that Claude proposes, tried on all orders: five in a row reported done more than three minutes after their start time
row, rings = 0, []
for done, due in sorted((stamp(z[7]), stamp(z[4])) for p in glob.glob(f"{raw}/FLS/*.csv") for x in lines(os.path.relpath(p, raw))[1:] for z in [x.split(";")] if z[7]):
    row = row + 1 if (done - due).total_seconds() > 180 else 0
    if row == 5: rings.append(done)
assert [f"{t:%d.%m.}" for t in rings] == ["18.11.", "23.11."] and VISIT[0] < rings[1] < VISIT[1], rings          # once when the lift stood with a red lamp, and then while the technician was still there
F["row5"] = f"{rings[1]:%H:%M}"

put = lambda s: re.sub(r"\{(\w+)\}", lambda m: str(F[m[1]]), s)
def deep(x): return put(x) if isinstance(x, str) else [deep(y) for y in x] if isinstance(x, (list, tuple)) else {k: deep(v) for k, v in x.items()} if isinstance(x, dict) else x
typed = next(s["typed"] for s in W.STEPS if "typed" in s); assert typed in open(f"{RUN}/typed.md", encoding="utf-8").read(), "the question on the page must be the one that was typed"
STEPS = deep(W.STEPS); assert not re.search(r"\{\w+\}", json.dumps(STEPS)), "a number is missing"
FOLDER = [["Lists of the machine", "from its own computer"], ["Orders", "from the office computer"], ["Reports of the stations", "from the production system"], ["Repairs", "from Maintenance"], ["Manual", "from the vendor"], ["Notes", "who gave what, when, which clock"]]
facts = dict(reply=REPLY, cloud=CLOUD, more=len(MORE), tray=n, slow=F["slow"], put_out=F["put_out"], start_true=F["start_true"], lists=LISTS, pairs=PAIRS)

t = open(f"{here}/start_template.html", encoding="utf-8").read(); src = open(f"{here}/template.html", encoding="utf-8").read()
a = src.index("// ============ projection and simple solids"); b = src.index("// ============ the product, seen on the floor"); draw = src[a:b]
draw += next(l for l in src.split("\n") if l.startswith("const mesh=")) + "\n"
draw = "\n".join(l for l in draw.split("\n") if not l.startswith(("const lamp=", "const at=(")))
for mark, val in (("/*FACTS*/{}", json.dumps(facts, ensure_ascii=False)), ("/*WORDS*/{}", json.dumps(dict(chapters=W.CHAPTERS, steps=STEPS, folder=FOLDER, min=F["m_all"], found=F["m_found"]), ensure_ascii=False)), ("/*DRAW*/", draw)): assert t.count(mark) == 1, mark; t = t.replace(mark, val)
open(f"{here}/lift.html", "w", encoding="utf-8").write(t)
words = re.sub(r"<[^>]+>", " ", " ".join(" ".join([s["h"], *s.get("t", []), s.get("s", ""), *[" ".join(x) for x in s.get("li", [])], *s.get("ol", []), *s.get("can", []), *s.get("cannot", []), s.get("typed", ""), s.get("need", ""), *[" ".join(x) for x in s.get("stops", [])], *[" ".join(x) for x in s.get("mins", [])], *s.get("more", []), s.get("first", ""), s.get("note", "")]) for s in STEPS))
print(f"lift.html {len(t) / 1000:.0f} KB, {len(STEPS)} screens, {len(words.split())} words")
