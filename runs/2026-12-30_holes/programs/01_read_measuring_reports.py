"""Reads every measuring report (PDF) in 'Measuring room' into one table.
Run: python3 01_read_measuring_reports.py | tee 01_read_measuring_reports.txt
Writes measurements.csv beside this file. No value is typed by hand."""
import csv, glob, os, re, subprocess, collections

BASE = "/srv/cases/holes/CNC3_holes/"
OUT = "/srv/cases/holes/scratch/measurements.csv"
num = lambda s: float(s.replace(",", "."))

rows, layouts, problems = [], collections.Counter(), []
for path in sorted(glob.glob(BASE + "Measuring room/*.pdf")):
    fn = os.path.basename(path)
    t = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True).stdout
    pages = subprocess.run(["pdfinfo", path], capture_output=True, text=True).stdout
    npages = int(re.search(r"Pages:\s+(\d+)", pages).group(1))
    g = lambda pat: (re.search(pat, t) or [None, None])[1]
    r = dict(
        file=fn,
        machine=(t.strip().splitlines() or [""])[0].strip(),
        part=g(r"Teil / Zeichnung\s+(\S+)"),
        date=g(r"Datum\s+(\d\d\.\d\d\.\d{4} \d\d:\d\d)"),
        name=g(r"Benennung\s+(\S+)"),
        order=g(r"FA-Nr\.[ ]+(\S+)") or "",
        room=g(r"Raumtemperatur\s+([\d,]+) °C"),
        inspector=g(r"Prüfer\s+(\S+)") or "",
        pages=npages,
    )
    for ax in "XY":
        m = re.search(r"Position Aufnahmebohrung %s\s+([\d,]+)\s+(± [\d,]+)\s+(-?[\d,]+)\s+(n\.i\.O\.|i\.O\.)" % ax, t)
        r[ax + "_nom"], r[ax + "_tol"], r[ax], r[ax + "_verdict"] = m.groups()
    m = re.search(r"Durchmesser Aufnahmebohrung\s+(Ø 60 H7)\s+(\+[\d,]+ / 0)\s+(-?[\d,]+)\s+(n\.i\.O\.|i\.O\.)", t)
    r["D_nom"], r["D_tol"], r["D"], r["D_verdict"] = m.groups()
    r["overall"] = g(r"Gesamtbewertung:\s*(.+)").strip()
    r["repair"] = {None: 0, "": 1}.get((re.search(r"_NA(\d*)\.pdf$", fn) or [None, None])[1],
                                      int((re.search(r"_NA(\d+)\.pdf$", fn) or [0, 0])[1]))
    r["file_date"] = "%s.%s.%s" % (fn[6:8], fn[4:6], fn[:4])
    r["file_part"] = re.match(r"\d{8}_([A-Z]{2}-\d+)", fn).group(1)
    # every line of text that is not one of the known ones is reported
    known = r"Messprotokoll KMG 1|Teil / Zeichnung|Benennung|Raumtemperatur|Merkmal|Position Aufnahmebohrung [XY]|Durchmesser Aufnahmebohrung|Maße in mm\. Gesamtbewertung"
    extra = [l.strip() for l in t.splitlines() if l.strip() and not re.search(known, l)]
    if extra: problems.append((fn, "extra text", extra))
    layouts[(r["machine"], r["X_nom"], r["X_tol"], r["Y_nom"], r["Y_tol"], r["D_nom"], r["D_tol"], npages)] += 1
    rows.append(r)

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

print("reports read:", len(rows), "-> measurements.csv")
print("layout, limits and pages (count):")
for k, v in layouts.items(): print("  ", v, k)
print("reports by kind:", dict(collections.Counter(r["part"][:2] for r in rows)))
print("first measurements:", sum(r["repair"] == 0 for r in rows), " after repair (_NA):", sum(r["repair"] > 0 for r in rows))
print("different part numbers:", len({r["part"] for r in rows}))
print("inspectors:", dict(collections.Counter(r["inspector"] for r in rows)))
rt = [num(r["room"]) for r in rows]; print("room temperature min/max:", min(rt), max(rt))
print("extra text:", problems or "none")

print("\nChecks")
for r in rows:
    if r["file_part"] != r["part"]: print("  part in file name differs:", r["file"], r["part"])
    if r["file_date"] != r["date"][:10]: print("  date in file name differs:", r["file"], r["date"])
    if not r["order"]: print("  no order number on the report:", r["file"], r["part"], r["date"], "X", r["X"], "Y", r["Y"], "D", r["D"])
    for ax, lim in (("X", .025), ("Y", .025)):
        ok = abs(num(r[ax])) <= lim + 1e-9
        if ok != (r[ax + "_verdict"] == "i.O."): print("  verdict does not fit value:", r["file"], ax, r[ax], r[ax + "_verdict"])
    okd = 0 <= num(r["D"]) <= .030
    if okd != (r["D_verdict"] == "i.O."): print("  verdict does not fit value:", r["file"], "D", r["D"], r["D_verdict"])
    allok = all(r[a + "_verdict"] == "i.O." for a in "XYD")
    if allok != r["overall"].startswith("i.O."): print("  overall verdict does not fit:", r["file"], r["overall"])
print("  (end of checks)")
print("overall verdicts:", dict(collections.Counter(r["overall"] for r in rows)))
for a in "XYD":
    v = [num(r[a]) for r in rows]
    print(a, "min", min(v), "max", max(v), "n.i.O.:", sum(r[a + "_verdict"] == "n.i.O." for r in rows))

print("\nEvery report in time order")
key = lambda r: (r["date"][6:10], r["date"][3:5], r["date"][:2], r["date"][11:])
for r in sorted(rows, key=key):
    print("  %s  %-8s %-10s NA%d  X %6s  Y %6s  D %5s  %-26s %s %s" % (r["date"], r["part"], r["order"] or "-", r["repair"], r["X"], r["Y"], r["D"], r["overall"], r["inspector"], r["room"]))
