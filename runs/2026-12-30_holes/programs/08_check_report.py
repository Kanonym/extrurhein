"""Second, separate check: reads the finished Word file and compares it with the case files.
Uses nothing from the build program. Run: python3 08_check_report.py | tee 08_check_report.txt"""
import re, subprocess, email, email.policy, glob, os, collections, openpyxl, docx
from docx.table import Table
B = "/srv/cases/holes/CNC3_holes/"; F = "/srv/cases/holes/scratch/Defect-report_CNC3_seat-hole_DRAFT_as_checked.docx"
d = docx.Document(F); norm = lambda t: " ".join(t.replace("\u2011", "-").split())
T = d.tables; print("tables:", len(T), "| rows:", [len(t.rows) for t in T])
def cell(c): return norm("".join("-" if e.tag.endswith("noBreakHyphen") else " " if e.tag.endswith(("}br", "}tab")) else (e.text or "") for e in c._tc.iter() if e.tag.endswith(("}t", "}noBreakHyphen", "}br", "}tab"))))
def text(p):
    e = p.rsplit(".", 1)[-1]
    if e == "pdf": return subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout
    if e == "xlsx": return "\n".join(" | ".join(str(c or "") for c in r) for r in openpyxl.load_workbook(p).active.iter_rows(values_only=True))
    if e == "docx": return "\n".join(x.text for x in docx.Document(p).paragraphs)
    if e == "eml": return email.message_from_bytes(open(p, "rb").read(), policy=email.policy.default).get_content()
    raw = open(p, "rb").read()
    try: return raw.decode("utf-8")
    except UnicodeDecodeError: return raw.decode("latin-1")
def y(p): m = re.search(r"Position Aufnahmebohrung Y\s+0,000\s+± 0,025\s+(-?\d,\d{3})\s+(\S+)", text(p)); return m.group(1), m.group(2)
en = lambda v: ("0.000" if float(v.replace(",", ".")) == 0 else ("\u2212" if v[0] == "-" else "+") + v.lstrip("-").replace(",", "."))

print("\n1. Source table: every quoted line")
src = T[-1]; ok = bad = skip = 0; nos = []
for r in src.rows[1:]:
    c = [cell(x) for x in r.cells]; italic = all(run.italic for p in r.cells[3].paragraphs for run in p.runs if run.text.strip())
    if c[0] and int(c[0]) not in nos: nos.append(int(c[0]))      # merged cells repeat their number
    if italic: skip += 1; continue
    f = c[2].replace("017_ Werk", "017_Werk"); f = "Measuring room/" + f if re.match(r"\d{8}_[A-Z]{2}-", f) else f
    if not os.path.isfile(B + f): bad += 1; print("   file not found:", f); continue
    body = norm(text(B + f)); words = re.sub(r" \((lowest|highest|smallest|largest)[^)]*\)", "", c[3])
    m = re.fullmatch(r"(-?\d,\d{3}) (n\.i\.O\.|i\.O\.)", words)
    if m: good = y(B + f) == m.groups()
    else: good = all(piece.strip().rstrip(";") in body for q in words.split("; ") for piece in q.split(" … "))
    ok += good; bad += not good
    if not good: print("   NOT FOUND:", f, "|", words)
print("   quoted lines found again:", ok, "| not found:", bad, "| counted or searched (slanted):", skip, "| numbers 1 to %d without a gap: %s" % (max(nos), nos == list(range(1, max(nos) + 1))))
used = {int(x) for p in d.element.body.iter(docx.oxml.ns.qn("w:t")) for x in re.findall(r"^\[(\d+)\]$", p.text or "")}
print("   numbers used in the text:", len(used), "| same as in the table:", used == set(nos))

print("\n2. Table 1 against the measuring reports, the quality list, planning and bookings")
ql = text(B + "Quality/QM-Meldungen_2026.xlsx").splitlines(); pl = text(B + "Planning/COOIS_FAUF_EXPORT.csv").splitlines(); mb = text(B + "Logistics/MB51_Materialbelege.csv").splitlines()
def rep(part): return sorted(glob.glob(B + "Measuring room/*_%s.pdf" % part)), sorted(glob.glob(B + "Measuring room/*_%s_NA*.pdf" % part))
err = 0
for r in T[1].rows[1:]:
    part, order, lot, qm, date, first, after, today, no = [cell(c) for c in r.cells]; a, n = rep(part); q = [l for l in ql if l.startswith(qm + " ")][0]
    want = (en(y(a[0])[0]), ", ".join(en(y(x)[0]) for x in n) or "repaired today")
    chk = [len(a) == 1, (first, after) == want, part in q and order in q and y(a[0])[0] in q, any(l.startswith("000000" + order[3:] + ";") and ";%s;" % part in l for l in pl), any(l.endswith("000000" + order[3:]) and ";%s;" % lot in l for l in mb), date == "%d Nov" % int(os.path.basename(a[0])[6:8])]
    if not all(chk): err += 1; print("   problem:", part, chk)
print("   rows checked:", len(T[1].rows) - 1, "| problems:", err)

print("\n3. Table 2 against planning and the newest report of each part")
err = 0; st = {"open": "FREI TRÜC", "finished": "RÜCK GLFT"}
for r in T[2].rows[1:]:
    part, order, last, why, status, no = [cell(c) for c in r.cells]; a, n = rep(part); newest = (a + n)[-1:] 
    val = en(y(newest[0])[0]) if newest else {"WK-4628": "unclear"}.get(part, "none")
    line = [l for l in pl if ";%s;" % part in l][0]
    if not (last == val and line.startswith("000000" + order[3:]) and line.strip().endswith(st[status])): err += 1; print("   problem:", part, last, val, line)
print("   rows checked:", len(T[2].rows) - 1, "| problems:", err)

print("\n4. Counts made again with plain text search")
allr = sorted(glob.glob(B + "Measuring room/*.pdf")); Yv = {os.path.basename(p)[:-4]: y(p) for p in allr}
v = {k: float(a.replace(",", ".")) for k, (a, b) in Yv.items()}; na = [k for k in v if "_NA" in k]; f1 = [k for k in v if "_NA" not in k]
logs = "".join(text(p) for p in sorted(glob.glob(B + "IT/BAZ3_LOG_*.csv"))); prg = list(dict.fromkeys(re.findall(r";([A-Z]{2}\d{4})_OP20;", logs))); inlog = {p[:2] + "-" + p[2:] for p in prg}
fix = lambda k: {"DH-3364": "DH-3346", "WK-4682": "WK-4628"}.get(k[9:], k[9:]); c = [k for k in f1 if fix(k) in inlog]
print("   reports", len(allr), "| first", len(f1), "| after repair", len(na), "| after repair outside", sum(abs(v[k]) > .0250001 for k in na))
a = [v[k] for k in c if k[:8] < "20261102"]; b = [v[k] for k in c if "20261102" <= k[:8] < "20261109"]; e = [v[k] for k in c if k[:8] >= "20261109"]
print("   CNC 3 up to 30 Oct: %d parts, %.3f to %.3f | 2 to 6 Nov: %d, above %.3f: %d, outside: %d | from 9 Nov: %d, outside: %d" % (len(a), min(a), max(a), len(b), max(a), sum(x > max(a) + 1e-9 for x in b), sum(abs(x) > .0250001 for x in b), len(e), sum(x > .0250001 for x in e)))
k = [v[x] for x in f1 if x[9:11] == "KF"]; print("   KF: %d parts, %.3f to %.3f, in the CNC 3 log: %d" % (len(k), min(k), max(k), sum(p[:2] == "KF" for p in prg)))
w = prg[prg.index("WK4609"):]; print("   bored on CNC 3 from WK4609 on:", len(w), "| last:", w[-1])
print("   order number missing on", sum(not re.search(r"FA-\d{6}", text(p)) for p in allr), "reports")
