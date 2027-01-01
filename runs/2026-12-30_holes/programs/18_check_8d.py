"""Second, separate check of the 8D: reads the finished Word file, looks up every quote again,
and recomputes the key numbers from the raw files with other code (pandas) than the build.
Run: python3 18_check_8d.py | tee 18_check_8d.txt"""
import re, glob, os, subprocess, email, email.policy, warnings
import numpy as np, pandas as pd, openpyxl, docx
warnings.filterwarnings("ignore")
B = "/srv/cases/holes/CNC3_holes/"; S = "/srv/cases/holes/scratch/"; F = B + "results/8D-report_CNC3_seat-hole_DRAFT.docx"
d = docx.Document(F); norm = lambda t: " ".join(t.replace("\u2011", "-").split())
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
def yline(p): return norm(re.search(r"Position Aufnahmebohrung Y.*", text(p)).group(0))
print("1. Form:", [p.text for p in d.paragraphs if re.match(r"(8D-Report|D\d )", p.text)])
src = d.tables[-1]; ok = bad = comp = other = 0; nos = []
for r in src.rows[1:]:
    c = [cell(x) for x in r.cells]; it = all(q.italic for p in r.cells[3].paragraphs for q in p.runs if q.text.strip())
    if c[0] and int(c[0]) not in nos: nos.append(int(c[0]))
    f = c[2].replace("017_ Werk", "017_Werk").replace("Export_ Schicht", "Export_Schicht").replace("anleitung_ Kap", "anleitung_Kap")
    if it:
        m = re.search(r"computed: scratch/(\S+)$", f)
        if m:
            t = norm(open(S + m[1], encoding="utf-8").read()); g = all(q in t for q in c[3].split("; "))
            comp += g; bad += not g
            if not g: print("   NOT IN THE PRINTOUT:", m[1], "|", c[3])
        else: other += 1
        continue
    if f.startswith("Message of S. Berger"): other += 1; continue
    f = "Measuring room/" + f if re.match(r"\d{8}_[A-Z]{2}-", f) else f
    w = re.sub(r" \((lowest|highest)[^)]*\)$", "", c[3]); body = norm(text(B + f))
    if re.fullmatch(r"-?\d,\d{3} (n\.i\.O\.|i\.O\.)", w): g = yline(B + f).endswith(" " + w)
    else: g = all(q in body for part in w.split("; ") for q in part.split(" … "))
    ok += g; bad += not g
    if not g: print("   NOT FOUND:", f, "|", w)
used = {int(x) for p in d.element.body.iter(docx.oxml.ns.qn("w:t")) for x in re.findall(r"^\[(\d+)\]$", p.text or "")}
print("2. Source table: quotes found again %d, computed lines found in the printouts %d, not found %d, searched or by message %d | numbers without a gap: %s, same in text and table: %s" % (ok, comp, bad, other, nos == list(range(1, max(nos) + 1)), used == set(nos)))

L = pd.concat([pd.read_csv(p, sep=";", decimal=",", encoding="ascii") for p in sorted(glob.glob(B + "IT/BAZ3_LOG_*.csv"))], ignore_index=True)
L["m"] = pd.to_datetime(L.ZEIT, format="%d.%m.%Y %H:%M:%S"); L["t"] = L.m - pd.to_timedelta(np.where(L.m < "2026-10-25 03:00", 7, 67), unit="min"); L["PRG"] = L.PRG.fillna("")
b = pd.Timestamp("2026-10-29 10:10"); e = pd.Timestamp("2026-10-29 12:20")
print("3. Flow l/min: hour before %.1f, hour after %.1f, 20 Nov %.1f | October days %.1f to %.1f" % (L[(L.t >= b - pd.Timedelta("1h")) & (L.t < b)].AI_022.mean(), L[(L.t >= e) & (L.t < e + pd.Timedelta("1h"))].AI_022.mean(), L[L.t >= "2026-11-20"].AI_022.mean(), *L[L.t < "2026-10-29"].groupby(L.t.dt.date).AI_022.mean().agg(["min", "max"])))
L["run"] = (L.PRG != L.PRG.shift()).cumsum(); R = []
for _, g in L[L.PRG != ""].groupby("run"):
    q = g[g.AI_016 > 0].tail(10); R.append((g.PRG.iloc[0], q.t.iloc[-1], q.AI_018.mean()))
R = pd.DataFrame(R, columns=["prg", "end", "head"]); R["part"] = R.prg.str[:2] + "-" + R.prg.str[2:6]; R["na"] = R.prg.str.endswith("_NA"); R["n"] = R.groupby("part").na.cumsum()
Y = []
for p in glob.glob(B + "Measuring room/*.pdf"):
    n = os.path.basename(p)[9:-4]; q, *z = n.split("_"); k = 0 if not z else int(z[0][2:] or 1); t = text(p)
    Y.append(({"DH-3364": "DH-3346", "WK-4682": "WK-4628"}.get(q, q), k, *[float(re.search(r"Position Aufnahmebohrung %s\s+0,000\s+± 0,025\s+(-?\d,\d+)" % a, t)[1].replace(",", ".")) for a in "XY"]))
M = R.merge(pd.DataFrame(Y, columns=["part", "n", "x", "y"]), on=["part", "n"]); O, N = M[M.end < b], M[M.end > e]; bad_ = N[N.y > .0250001]
print("4. Holes before %d, since %d | head at the end of a run %.1f to %.1f and %.1f to %.1f" % (len(O), len(N), O["head"].min(), O["head"].max(), N["head"].min(), N["head"].max()))
print("5. Correlation Y with head before %.2f, since %.2f, X since %.2f" % (O["head"].corr(O.y), N["head"].corr(N.y), N["head"].corr(N.x)))
print("6. Outside since: %d, coolest %.2f | at that temperature or above: %d | not above October's maximum: %d, Y %.3f to %.3f" % (len(bad_), bad_["head"].min(), (N["head"] >= bad_["head"].min()).sum(), (N["head"] <= O["head"].max()).sum(), N[N["head"] <= O["head"].max()].y.min(), N[N["head"] <= O["head"].max()].y.max()))
f0 = O[O.n == 0].sort_values("end"); f1 = N[N.n == 0].sort_values("end")
for a in "yx": mr = f0[a].diff().abs().mean() / 1.128; u, l = f0[a].mean() + 3 * mr, f0[a].mean() - 3 * mr; o = f1[(f1[a] > u) | (f1[a] < l)]; print("7. Control limits %s: %+.4f to %+.4f, centre %+.4f from %d parts | beyond since: %d of %d, first %s" % (a.upper(), l, u, f0[a].mean(), len(f0), len(o), len(f1), o.part.iloc[0]))
r = N[N.n > 0]; print("8. Repairs: good %d at %.1f, outside %d at %.1f degrees" % ((r.y <= .0250001).sum(), r[r.y <= .0250001]["head"].mean(), (r.y > .0250001).sum(), r[r.y > .0250001]["head"].mean()))
mb = pd.read_csv(B + "Logistics/MB51_Materialbelege.csv", sep=";", encoding="latin-1", dtype=str); co = pd.read_csv(B + "Planning/COOIS_FAUF_EXPORT.csv", sep=";", encoding="latin-1", dtype=str)
lot = mb[mb.BwA == "261"].merge(co, left_on="Auftrag/Kostenstelle", right_on="Auftrag").set_index("Zeichnung").Charge; z = f1[f1.end >= "2026-11-06 21:00"].assign(lot=lambda q: q.part.map(lot)); print("9. Measured from 9 Nov, by lot:", {k: "%d of %d" % ((v.y > .0250001).sum(), len(v)) for k, v in z.groupby("lot")})
print("10. Filter elements booked:", mb[mb.Materialkurztext.str.contains("Filterelement")][["Buchungsdatum", "BwA", "Material", "Materialkurztext", "Menge"]].values.tolist())
print("11. Note 7041:", len(re.findall(r"^\d{8} \d{6}\s+7041", text(B + "IT/MELDUNGEN_BAZ3_EXPORT.txt"), re.M)), "times | head flanges in the log:", int(L.PRG.str.startswith("KF").sum()))
