#!/usr/bin/env python3
"""CNC 3: checks on the rework finding, other explanations, and what is at stake now."""
import csv, json
from collections import Counter, defaultdict, OrderedDict
from datetime import datetime, timedelta, date, time
from pathlib import Path
from statistics import mean, median

IT = Path("/srv/desk/d/Factory_files/IT")
NOW = datetime(2026, 11, 20, 14, 0)
CHANGE = datetime(2026, 10, 25, 3, 0)
plant = lambda t: t - timedelta(minutes=7 if t < CHANGE else 67)
P = lambda t: t.strftime("%a %d.%m. %H:%M") if t else "-"
week = lambda t: t.isocalendar()[1]
num = lambda s: float(s.replace(",", "."))
bk = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Buchungen_20261005_20261120_ohne_Personal.csv").open(encoding="ascii", newline=""), delimiter=";"))
ap = list(csv.DictReader((IT / "MES (FLS)" / "FLS_Arbeitspakete.csv").open(encoding="ascii", newline=""), delimiter=";"))
draw = {r["FA-Nr"]: r["Zeichnung"] for r in ap}; order = {r["FA-Nr"]: r["Auftrag"] for r in ap}
for r in bk: r["t"] = datetime.strptime(r["Buchung"], "%d.%m.%Y %H:%M")
byfa = defaultdict(list)
for r in bk: byfa[r["FA-Nr"]].append(r)
rows = []
for f in sorted((IT / "Machine data").glob("BAZ3_LOG_2026_KW*.csv")):
    for r in csv.DictReader(f.open(encoding="latin-1", newline=""), delimiter=";"):
        rows.append(dict(t=plant(datetime.strptime(r["ZEIT"], "%d.%m.%Y %H:%M:%S")), prg=r["PRG"], st=r["ST"], rpm=num(r["AI_016"]), load=num(r["AI_017"]), head=num(r["AI_018"]), flow=num(r["AI_022"])))
runs = []
for r in rows:
    if r["st"] == "2" and runs and runs[-1]["prg"] == r["prg"] and runs[-1]["open"]: runs[-1]["rr"].append(r)
    elif r["st"] == "2": runs.append(dict(prg=r["prg"], rr=[r], open=True))
    elif runs: runs[-1]["open"] = False
an3 = [r for r in bk if r["Terminal"] == "T09" and r["Art"] == "AN"]
runs[0]["fa"] = "FA-204494"
for x, a in zip(runs[1:], an3): x["fa"] = a["FA-Nr"]
for x in runs: x["start"], x["end"] = x["rr"][0]["t"], x["rr"][-1]["t"]; x["hx"] = max(r["head"] for r in x["rr"])
na = defaultdict(list)
for x in runs:
    if x["prg"].endswith("_NA"): na[x["fa"]].append(x)
first = [x for x in runs if x["prg"].endswith("_OP20")]

print("1. every first run has a measuring booking, and what followed")
st = OrderedDict()
for x in first:
    m = [(r["t"], r["Art"]) for r in byfa[x["fa"]] if r["Platz"] == "MESSR"]
    nan, nab = sum(a == "AN" for _, a in m), sum(a == "AB" for _, a in m)
    k = week(x["end"]) if x is not first[-1] else "running"
    s = "came back" if na[x["fa"]] else ("running" if k == "running" else ("ok" if nab else ("measuring since " + P(m[-1][0]) if nan else "not measured yet")))
    if s.startswith("measuring") and x["end"] < datetime(2026, 11, 19): s = "ok (measuring log-off missing)"
    st.setdefault(k, Counter())[s] += 1
for k, c in st.items(): print("   week", k, dict(c))

print("2. split by part, from WK4623 (finished 9 Nov) on")
crit = [x for x in first if x["start"] >= datetime(2026, 11, 6, 21) and x is not first[-1]]
for p in ("WK", "DH"):
    c = [x for x in crit if x["prg"].startswith(p)]
    print("   ", p, "first runs", len(c), "came back", sum(bool(na[x["fa"]]) for x in c), "twice:", [x["prg"] for x in c if len(na[x["fa"]]) > 1], "measuring now:", [x["prg"] for x in c if x["prg"] == "DH3370_OP20"])
    for w in (46, 47): print("        week", w, [(x["prg"][:6], len(na[x["fa"]])) for x in c if week(x["end"]) == w])
print("   orders behind the returned parts:", Counter(order.get(x["fa"], "no order number in the files") for x in crit if na[x["fa"]]), [(x["prg"][:6], order.get(x["fa"])) for x in crit if na[x["fa"]] and x["fa"] in order])
print("   different drawings among the returned parts:", len({x["prg"] for x in crit if na[x["fa"]]}), "of", sum(bool(na[x["fa"]]) for x in crit))

print("3. spindle head temperature (highest value during the first run) against rework")
done = [x for x in first if x is not first[-1] and x["prg"] != "DH3370_OP20"]
lo, hi = [x for x in done if x["hx"] < 30], [x for x in done if x["hx"] >= 30]
print("    below 30 C:", len(lo), "came back", sum(bool(na[x["fa"]]) for x in lo), "| 30 C or more:", len(hi), "came back", sum(bool(na[x["fa"]]) for x in hi), "| lowest value among the returned:", min(x["hx"] for x in done if na[x["fa"]]))
print("    since WK4623 only, below 30 C:", [(x["prg"][:6], x["hx"]) for x in lo if x in crit], "| 30 C or more and ok:", [(x["prg"][:6], x["hx"]) for x in hi if not na[x["fa"]]])
print("    highest head temperature per week:", {k: max(r["head"] for r in rows if week(r["t"]) == k) for k in range(41, 48)})
print("    mean flow per week:", {k: round(mean(r["flow"] for r in rows if week(r["t"]) == k and r["st"] != "9"), 1) for k in range(41, 48)})
print("    minutes of program running after 06:00 until the head passes 30 C:")
for d in sorted({r["t"].date() for r in rows if r["t"] >= datetime(2026, 11, 2)}):
    rr = [r for r in rows if r["t"].date() == d]; hit = next((r["t"] for r in rr if r["head"] >= 30), None)
    print("      ", d.strftime("%a %d.%m."), P(hit) if hit else "never", "| minutes at 30 C or more: %d" % sum(r["head"] >= 30 for r in rr))

print("4. other explanations that these files can test")
ms = defaultdict(Counter)
for fa, rr in byfa.items():
    n = sum(r["Platz"] == "MESSR" and r["Art"] == "AN" for r in rr)
    if n and min(r["t"] for r in rr if r["Platz"] == "MESSR" and r["Art"] == "AN") >= datetime(2026, 11, 9): ms[rr[0]["Bezeichnung"]]["measured again" if n > 1 else "once"] += 1
print("    measuring room since 9 Nov, all parts:", {k: dict(v) for k, v in ms.items()})
print("    shift in which the first run ended (early 06-14, late 14-22), since WK4623:", Counter(("early" if x["end"].hour < 14 else "late", "came back" if na[x["fa"]] else "ok") for x in crit if x["prg"] != "DH3370_OP20"))
print("    spindle load at cutting speeds, mean per week (by speed band):")
bands = ((900, 1000), (1100, 1250), (1300, 1500), (1600, 1800), (2500, 4500), (4500, 5500), (6000, 8000))
for lo_, hi_ in bands:
    print("       %d-%d 1/min:" % (lo_, hi_), {k: (round(mean(v), 1), len(v)) if (v := [r["load"] for r in rows if week(r["t"]) == k and lo_ <= r["rpm"] < hi_ and r["prg"].endswith("_OP20")]) else None for k in range(41, 48)})

print("5. queue and waiting time in front of CNC 3")
wait = defaultdict(list)
for x in first[1:]:
    ab = [r["t"] for r in byfa[x["fa"]] if r["Platz"] == "WE" and r["Art"] == "AB"]
    if ab: wait[week(x["start"])].append((x["start"] - min(ab)).total_seconds() / 3600)
print("    clock hours from goods-in finished to start, median per week:", {k: (round(median(v), 1), "max", round(max(v), 1), "n", len(v)) for k, v in sorted(wait.items())})
q = []
for fa, rr in byfa.items():
    if rr[0]["Bezeichnung"] in ("Werkzeugkopf", "Dornhalter"):
        ab = [r["t"] for r in rr if r["Platz"] == "WE" and r["Art"] == "AB"]; an = [r["t"] for r in rr if r["Platz"] in ("BAZ3", "BAZ1") and r["Art"] == "AN"]
        if ab: q.append((min(ab), min(an) if an else None, fa))
for k in range(41, 48):
    pts = [datetime.combine(date(2026, 10, 5) + timedelta(weeks=k - 41, days=d), time(h)) for d in range(5) for h in range(6, 22)]
    pts = [p for p in pts if p <= NOW]
    print("    week", k, "mean number waiting %.1f, highest %d" % (mean(sum(a <= p and (s is None or s > p) for a, s, _ in q) for p in pts), max(sum(a <= p and (s is None or s > p) for a, s, _ in q) for p in pts)))
print("    waiting now:", [(f, next(r["Bezeichnung"] for r in byfa[f]), draw.get(f, "-"), "since " + P(a)) for a, s, f in sorted(q) if s is None])

print("6. the job on the machine now")
x = first[-1]; wk = [len(y["rr"]) for y in first[1:-1] if y["prg"].startswith("WK")]
print("   ", x["prg"], x["fa"], "started", P(x["start"]), "running for", len(x["rr"]), "min; tool heads took a median of %.0f min (n %d)" % (median(wk), len(wk)), "-> ends about", P(x["start"] + timedelta(minutes=median(wk))), "| head now", x["rr"][-1]["head"], "flow now", x["rr"][-1]["flow"])
print("   waiting for the measuring room result: DH3370", byfa["FA-204814"][-1]["Platz"], byfa["FA-204814"][-1]["Art"], byfa["FA-204814"][-1]["Buchung"], "| WK4488 rework ended", P(next(y["end"] for y in runs if y["prg"] == "WK4488_NA")), "last booking", byfa["FA-204808"][-1]["Platz"], byfa["FA-204808"][-1]["Art"], byfa["FA-204808"][-1]["Buchung"])

print("7. extra measurements caused by rework, by the week of the repeat log-on")
rep = [r["t"] for fa, rr in byfa.items() for r in [r for r in rr if r["Platz"] == "MESSR" and r["Art"] == "AN"][1:]]
print("   ", Counter(week(t) for t in rep))
