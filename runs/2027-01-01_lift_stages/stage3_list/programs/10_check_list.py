#!/usr/bin/env python3
"""Step 10: independent check of the finished Excel file. Does not use core.py.
Every value in the list is compared with the raw line named in 'File and line'.
Every raw line must be used exactly once. Formulas are recalculated by LibreOffice.
Run: python3 10_check_list.py | tee 10_check_list.txt
"""
import collections, datetime as dt, glob, os, re, subprocess, sys
import openpyxl

ROOT = "/srv/desk/l/Factory_files"
XL = ROOT + "/results/Lift_transports_16-24_Nov_2026.xlsx"
TMP = "/srv/desk/l/scratch/render"
os.makedirs(TMP, exist_ok=True)
raw = {}
for p in glob.glob(ROOT + "/*/*.csv") + glob.glob(ROOT + "/The lift/*.log"):
    raw[os.path.basename(p)] = open(p, encoding="ascii", newline="").read().split("\r\n")
folder = {os.path.basename(p): os.path.basename(os.path.dirname(p)) for p in glob.glob(ROOT + "/*/*")}


def s(v):
    return v.strftime("%d.%m.%Y %H:%M:%S") if isinstance(v, dt.datetime) else ("" if v is None else str(v))


def ref(txt):
    out = []
    for part in (txt or "").split("; "):
        if part:
            f, n = part.split(":")
            out += [(f, int(x)) for x in n.split(",")]
    return out


wb = openpyxl.load_workbook(XL)
ws = wb["Transports"]
hd = [(ws.cell(2, c).value or "") for c in range(1, ws.max_column + 1)]
# bands from row 1
band, cur = [], ""
for c in range(1, ws.max_column + 1):
    v = ws.cell(1, c).value
    cur = v.split(" - ")[0] if v else cur
    band.append(cur)
col = {}
for i, (b, h) in enumerate(zip(band, hd)):
    col[(b, h.split("\n")[-1] if "\n" in h else h)] = i
rows = [[c.value for c in r] for r in ws.iter_rows(min_row=3)]
print("rows in the list", len(rows), "| different transports", len({r[0] for r in rows}))
err = collections.Counter()
used = collections.Counter()
SV, LF, WK = "Server list (FLS)", "Lift log (LiftControl)", "Workplace file"
checked = 0
for r in rows:
    # server
    (f, n), = ref(r[col[(SV, "File and line")]])
    used[(f, n)] += 1
    src = raw[f][n - 1].split(";")
    got = [r[0]] + [s(r[col[(SV, k)]]) for k in ("Kassette", "Von", "Nach", "Start ab", "Gesendet", "Angenommen", "Fertig gemeldet", "Meldung")]
    checked += len(got)
    if got != src:
        err["server"] += 1
        print("server differs", got, src)
    # lift
    lines = {}
    for f, n in ref(r[col[(LF, "File and lines")]]):
        used[(f, n)] += 1
        c = raw[f][n - 1].split(";")
        lines[c[1]] = c
    for ev in ("AUFTRAG_EIN", "PLATZ_BELEGT", "FAHRT_START", "LHM_AUF", "LHM_AB", "FERTIG", "PLATZ_FREI"):
        want = lines[ev][0] if ev in lines else ""
        checked += 1
        if s(r[col[(LF, ev)]]) != want:
            err["lift time"] += 1
            print("lift time differs", r[0], ev, s(r[col[(LF, ev)]]), want)
    e = lines["AUFTRAG_EIN"]
    want = [e[2], e[3]] + list(re.match(r"Q=(\S+) Z=(\S+) START=(.+)", e[4]).groups())
    got = [s(r[col[(LF, k)]]) for k in ("Auftrag", "Ladungstraeger", "Q", "Z", "START")]
    checked += 5
    if want != got:
        err["lift order"] += 1
        print("lift order differs", r[0], got, want)
    for ev, c in lines.items():
        if c[3] != e[3] or (c[2] and c[2] != e[2]):
            err["foreign lift line"] += 1
    # workplace
    w = {}
    for f, n in ref(r[col[(WK, "File and lines")]]):
        used[(f, n)] += 1
        c = raw[f][n - 1].split(";")
        w[c[3].split(" FA-")[0]] = c
    for k in ("Kassette ausgeschoben", "Platz frei", "Kassette eingezogen"):
        checked += 1
        if s(r[col[(WK, k)]]) != (w[k][0] if k in w else ""):
            err["workplace time"] += 1
    fa = [c for k, c in w.items() if k in ("Start", "Fertig")]
    checked += 2
    if (s(r[col[(WK, "Meldung")]]), s(r[col[(WK, "Zeit")]])) != ((fa[0][3], fa[0][0]) if fa else ("", "")):
        err["production order"] += 1
    if w and ({c[1] for c in w.values()} != {r[col[(WK, "Platz")]]} or {c[2] for c in w.values()} != {r[col[(WK, "Kassette")]]}):
        err["workplace key"] += 1
print("values compared with the raw line:", checked, "| differences:", dict(err))
# every raw line used exactly once
rest = wb["Lift lines without transport"]
n_rest = 0
for r in rest.iter_rows(min_row=5, values_only=True):
    if r[4]:
        used[(r[4], r[5])] += 1
        n_rest += 1
        c = raw[r[4]][r[5] - 1].split(";")
        if [s(r[0]), r[1], r[2] or ""] != [c[0], c[1], c[4]]:
            err["rest line"] += 1
allraw = {(f, i) for f, ls in raw.items() for i, l in enumerate(ls, 1) if l and not l.startswith("#") and not l.startswith("Zeit;") and not l.startswith("Auftrag;")}
print("raw data lines", len(allraw), "| used", len(used), "| used twice", sum(v > 1 for v in used.values()), "| not used", len(allraw - set(used)), "| unknown", len(set(used) - allraw), "| lines on no transport", n_rest, "| rest differs", err["rest line"])
# formulas
subprocess.run(["soffice", "-env:UserInstallation=file://" + TMP + "/lo_profile", "--headless", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", TMP, XL], capture_output=True, timeout=170)
a = openpyxl.load_workbook(XL, data_only=True)["Transports"]
b = openpyxl.load_workbook(TMP + "/" + os.path.basename(XL), data_only=True)["Transports"]
nf = bad = 0
for c in range(1, ws.max_column + 1):
    for x in range(3, ws.max_row + 1):
        if isinstance(ws.cell(x, c).value, str) and ws.cell(x, c).value.startswith("="):
            nf += 1
            u, v = a.cell(x, c).value, b.cell(x, c).value
            u, v = ("" if u in (None, "") else u), ("" if v in (None, "") else v)
            if u != v:
                bad += 1
                if bad < 5:
                    print("formula differs", x, c, repr(u), repr(v))
errs = sum(1 for sh in openpyxl.load_workbook(TMP + "/" + os.path.basename(XL), data_only=True) for r in sh.iter_rows(values_only=True) for v in r if isinstance(v, str) and v.startswith("#") and v.endswith(("!", "?", "A")))
print("formulas", nf, "| stored result differs from recalculation:", bad, "| error values:", errs)
print("sheets", wb.sheetnames)
sys.exit(1 if sum(err.values()) or bad or errs else 0)
