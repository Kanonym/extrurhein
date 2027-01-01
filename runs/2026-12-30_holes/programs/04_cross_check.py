"""Joins measuring reports, planning (COOIS), bookings (MB51), quality list, shift notes and the CNC 3 log.
Finds: numbers that do not match, parts bored but not measured, and the window in which the Y values moved.
Run: python3 04_cross_check.py | tee 04_cross_check.txt     (needs 01 and 03 run before)"""
import csv, re, datetime as dt, collections, statistics as st, json
import openpyxl
B = "/srv/cases/holes/CNC3_holes/"; S = "/srv/cases/holes/scratch/"
num = lambda s: float(s.replace(",", "."))
D = lambda s: dt.datetime.strptime(s, "%d.%m.%Y %H:%M")
rep = list(csv.DictReader(open(S + "measurements.csv", encoding="utf-8")))
for r in rep: r["t"] = D(r["date"]); r["y"] = num(r["Y"]); r["repair"] = int(r["repair"])
coois = list(csv.DictReader(open(B + "Planning/COOIS_FAUF_EXPORT.csv", encoding="latin-1", newline=""), delimiter=";"))
by_part = collections.defaultdict(list); by_order = {}
for c in coois: by_part[c["Zeichnung"]].append(c); by_order[c["Auftrag"].lstrip("0")] = c
mb = list(csv.DictReader(open(B + "Logistics/MB51_Materialbelege.csv", encoding="latin-1", newline=""), delimiter=";"))
runs = list(csv.DictReader(open(S + "runs.csv")))
for u in runs: u["first"] = dt.datetime.fromisoformat(u["first"]); u["last"] = dt.datetime.fromisoformat(u["last"])
runs = [u for u in runs if u["prg"]]
name = lambda prg: re.sub(r"^([A-Z]{2})(\d{4})_.*$", r"\1-\2", prg)

print("1. Planning: orders", len(coois), "| same drawing twice:", [k for k, v in by_part.items() if len(v) > 1] or "none", "| same order twice:", len(coois) - len(by_order))
print("   status values:", dict(collections.Counter(c["Systemstatus"] for c in coois)))

print("\n2. Part number and order number on each report against planning")
for r in rep:
    o = r["order"].replace("FA-", "")
    if r["part"] not in by_part: print("   no such drawing number in planning:", r["file"], "| order on report:", r["order"] or "(empty)", "| that order in planning:", by_order.get(o, {}).get("Zeichnung"))
    elif o and by_order[o]["Zeichnung"] != r["part"]: print("   order belongs to another part:", r["file"], by_order[o]["Zeichnung"])
print("   reports without an order number:", sum(not r["order"] for r in rep), "of", len(rep))

op20 = {name(u["prg"]): u for u in runs if u["prg"].endswith("_OP20")}
na = collections.defaultdict(list)
for u in runs:
    if u["prg"].endswith("_NA"): na[name(u["prg"])].append(u)
print("\n3. CNC 3 log: first runs (_OP20):", len(op20), "| repair runs (_NA):", sum(map(len, na.values())), "| kinds:", dict(collections.Counter(k[:2] for k in op20)))
first = {r["part"]: r for r in rep if r["repair"] == 0}
reps = collections.defaultdict(list)
for r in rep:
    if r["repair"]: reps[r["part"]].append(r)
print("   on CNC 3 but no report under that number:", [k for k in op20 if k not in first])
print("   WK/DH report but no CNC 3 run in the log:", [k for k in first if k[:2] != "KF" and k not in op20])
print("   head flanges (KF) in the CNC 3 log:", [k for k in op20 if k.startswith("KF")] or "none", "| KF reports:", sum(k.startswith("KF") for k in first))
print("   repair runs against repair reports:")
for k in na:
    print("     %-8s runs %d  reports %d %s" % (k, len(na[k]), len(reps[k]), "" if len(na[k]) == len(reps[k]) else "<-- repaired, not measured again"))

print("\n4. Clock of CNC 3: does each run end before its measurement?")
off = lambda t: dt.timedelta(minutes=7 if t < dt.datetime(2026, 10, 25, 3) else 67)
bad_raw = bad_cor = 0; waits = []
pairs = [(op20[k], first[k]) for k in op20 if k in first] + [(u, r) for k in na for u, r in zip(na[k], reps[k])]
for u, r in pairs:
    raw = (r["t"] - u["last"]).total_seconds() / 60; cor = (r["t"] - (u["last"] - off(u["last"]))).total_seconds() / 60
    bad_raw += raw < 0; bad_cor += cor < 0; waits.append(cor)
print("   pairs", len(pairs), "| measured before the run ends, machine clock as is:", bad_raw, "| clock put right by 7 / 67 minutes:", bad_cor, "| shortest wait then: %d min" % min(waits))

print("\n5. Y of parts bored on CNC 3 (first measurement)")
same = {"DH-3364": "DH-3346", "WK-4682": "WK-4628"}      # wrong numbers on two reports, see part 2
cnc = sorted((r for r in first.values() if same.get(r["part"], r["part"]) in op20), key=lambda r: r["t"])      # only parts the CNC 3 log names (DH-3433 was bored before the log starts)
for r in cnc: op20.setdefault(r["part"], op20[same.get(r["part"], r["part"])])
kf = sorted((r for r in first.values() if r["part"][:2] == "KF"), key=lambda r: r["t"])
def show(tag, rr):
    v = [r["y"] for r in rr]
    print("   %-34s n %2d  min %+.3f  max %+.3f  mean %+.4f  sd %.4f  above 0.013: %d  outside: %d" % (tag, len(v), min(v), max(v), st.mean(v), st.stdev(v), sum(x > .0130001 for x in v), sum(abs(x) > .0250001 for x in v)))
cut1, cut2 = dt.datetime(2026, 11, 2), dt.datetime(2026, 11, 9)
A = [r for r in cnc if r["t"] < cut1]; Bb = [r for r in cnc if cut1 <= r["t"] < cut2]; C = [r for r in cnc if r["t"] >= cut2]
show("CNC 3, 5 to 30 Oct", A); show("CNC 3, 2 to 6 Nov", Bb); show("CNC 3, 9 to 20 Nov", C)
show("KF (not CNC 3), 5 to 30 Oct", [r for r in kf if r["t"] < cut1]); show("KF (not CNC 3), 2 to 20 Nov", [r for r in kf if r["t"] >= cut1])
xs = [(num(r["X"]), r["part"]) for r in cnc]; print("   X of CNC 3 parts: min %s max %s" % (min(xs), max(xs)))
for tag, rr in (("before 2 Nov", A), ("from 2 Nov", Bb + C)): v = [num(r["X"]) for r in rr]; print("   X %s: mean %+.4f sd %.4f" % (tag, st.mean(v), st.stdev(v)))
print("   first part above October's highest value:", next((r["part"], r["date"], r["Y"], op20[r["part"]]["first"].strftime("%d.%m. %H:%M")) for r in cnc if r["y"] > max(x["y"] for x in A)))
print("   highest October values:", sorted(((r["y"], r["part"], r["date"]) for r in A), reverse=True)[:4])

print("\n6. Rejected parts against the quality list and the shift notes")
ws = openpyxl.load_workbook(B + "Quality/QM-Meldungen_2026.xlsx").active
qm = {}
for row in ws.iter_rows(min_row=2, values_only=True):
    if row[4] and "Bohrungslage" in row[4]: qm[row[3]] = row
rej = [r for r in cnc if r["y"] > .0250001]
teams = open(B + "Manufacturing/Teams-Export_Schichtuebergabe_Mechanik.txt", encoding="utf-8").read()
lot = {m["Auftrag/Kostenstelle"].lstrip("0"): m for m in mb if m["BwA"] == "261"}
fix = {"DH-3364": "DH-3346", "WK-4682": "WK-4628"}
for r in rej:
    p = r["part"]; c = by_part[p][0]; o = c["Auftrag"].lstrip("0"); q = qm.get(p)
    seq = [r["Y"]] + [x["Y"] for x in sorted(reps[p], key=lambda x: x["t"])]
    print("   %-8s FA-%s %s | first %s | Y %-22s | QM %s Y %s FA %s %s | lot %s | %s | %s | Teams %s" % (p, o, c["Kundenauftrag"], r["date"], " > ".join(seq), q[0], q[5], q[2] == "FA-" + o, q[8], lot[o]["Charge"], c["Systemstatus"], c["Eckendtermin"], all(("Bohrung Y " + y) in teams for y in seq if num(y) > .025)))
print("   rejected parts:", len(rej), "| in the quality list:", len(qm), "| same set:", {r["part"] for r in rej} == set(qm), "| Y the same:", all(qm[r["part"]][5] == r["Y"] for r in rej))
print("   lots of the rejected parts:", dict(collections.Counter(lot[by_part[r["part"]][0]["Auftrag"].lstrip("0")]["Charge"] for r in rej)))
print("   rejected by month before November:", sum(r["t"] < cut1 for r in rej))

print("\n7. Parts bored on CNC 3 and measured from 2 Nov, or not measured yet")
groups = collections.OrderedDict((k, []) for k in ["rejected, still outside", "rejected, repaired, not measured again", "rejected, repaired, back inside but within 0.002 of the limit", "rejected, repaired, inside", "passed, within 0.002 of the limit", "report under another number", "bored, no report", "passed, clear"])
def put(g, p, why): groups[g].append((p, why))
for k, u in op20.items():
    if k in same: continue
    p = k; real = {v: a for a, v in fix.items()}.get(p, p); r = first.get(real)
    if r is None: put("bored, no report", p, "run %s to %s" % (u["first"].strftime("%d.%m. %H:%M"), u["last"].strftime("%d.%m. %H:%M"))); continue
    if r["t"] < cut1: continue
    if r["y"] > .0250001:
        rr = sorted(reps[p], key=lambda x: x["t"])
        if len(na[p]) > len(rr): put("rejected, repaired, not measured again", p, r["Y"])
        elif not rr or rr[-1]["y"] > .0250001: put("rejected, still outside", p, " > ".join([r["Y"]] + [x["Y"] for x in rr]))
        elif rr[-1]["y"] > .0230001: put("rejected, repaired, back inside but within 0.002 of the limit", p, r["Y"] + " > " + rr[-1]["Y"])
        else: put("rejected, repaired, inside", p, r["Y"] + " > " + rr[-1]["Y"])
    elif real != p: put("report under another number", p, real + " " + r["Y"])
    elif r["y"] > .0230001: put("passed, within 0.002 of the limit", p, r["Y"])
    else: put("passed, clear", p, r["Y"])
tot = 0
for g, v in groups.items():
    tot += len(v); print("   %2d  %s" % (len(v), g))
    for p, w in v:
        c = by_part[p][0]; print("         %-8s FA-%s  %-7s end %s  %-9s lot %s  Y %s" % (p, c["Auftrag"].lstrip("0"), c["Kundenauftrag"], c["Eckendtermin"], c["Systemstatus"], lot.get(c["Auftrag"].lstrip("0"), {}).get("Charge"), w))
print("   total bored on CNC 3 and measured from 2 Nov or still unmeasured:", tot)
json.dump(groups, open(S + "groups.json", "w"), indent=1, ensure_ascii=False)

print("\n8. WK/DH with steel booked out but no CNC 3 run yet")
for m in mb:
    if m["BwA"] != "261": continue
    c = by_order[m["Auftrag/Kostenstelle"].lstrip("0")]
    if c["Zeichnung"][:2] in ("WK", "DH") and c["Zeichnung"] not in op20: print("   ", c["Zeichnung"], c["Auftrag"].lstrip("0"), "booked", m["Buchungsdatum"], m["Charge"], c["Systemstatus"])
print("   movement types in the booking export:", dict(collections.Counter(m["BwA"] for m in mb)), "| first/last date:", mb[1]["Buchungsdatum"], mb[-1]["Buchungsdatum"])
print("   assembly orders (EL):", [(c["Zeichnung"], c["Kundenauftrag"], c["Eckstarttermin"], c["Systemstatus"]) for c in coois if c["Zeichnung"].startswith("EL")])
