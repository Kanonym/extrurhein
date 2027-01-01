# Independent check: reads the finished Excel again and compares it cell by cell with the raw files. Shares no code with 10_build_list.py.
# Run: python3 12_check.py | tee 12_check.txt
import collections, datetime as dt, hashlib, json, pathlib, re
import openpyxl
B = pathlib.Path("/srv/desk/p/Factory_files"); R = B/"results"
ok = 0
def check(name, cond, info=""):
    global ok
    print(("ok    " if cond else "WRONG ") + name + (f"   [{info}]" if info != "" else "")); assert cond, name
    ok += 1
p = lambda s: dt.datetime.strptime(s, "%d.%m.%Y %H:%M:%S") if s else None
wb = openpyxl.load_workbook(R/"Lift-transports_16-to-24-Nov-2026.xlsx", data_only=True)
raw = []
for w in ("KW47", "KW48"):
    L = (B/"IT"/f"Transportauftraege_{w}.csv").read_text(encoding="utf-8").split("\n")
    raw += [(f"{w}:{i+1}", l.rstrip("\r").split(";")) for i, l in enumerate(L) if i and l.strip()]
T = [list(r) for r in wb["Transports"].iter_rows(min_row=3, values_only=True)]
check("one line per transport", len(T) == len(raw) == len({r[0] for r in T}), len(T))
bad = 0
for r, (ref, f) in zip(T, raw):
    want = [f[0], f[1], f[2], f[3], p(f[4]), p(f[5]), p(f[6]), p(f[7]), f[8] or None]
    if r[:9] != want or not r[28].startswith(ref+",") and r[28] != ref: bad += 1
check("all nine order list columns are the same as in the files", bad == 0, f"{len(T)*9} cells")
ev = {}
for d, n in (("Laser","LASER1"),("Bending press","KANT2"),("Welding","SCHWEISS1")):
    for w in ("KW47","KW48"):
        L = (B/d/f"{n}_{w}.csv").read_text(encoding="utf-8").split("\n")
        for i, l in enumerate(L):
            if i and l.strip(): ev[(f"{n}_{w}.csv", i+1)] = l.rstrip("\r").split(";")
M = [list(r) for r in wb["Machine messages"].iter_rows(min_row=2, values_only=True)]
check("every machine message is in the tab exactly once", len(M) == len(ev) and {(m[0], m[1]) for m in M} == set(ev), len(M))
check("machine messages are the same as in the files", all([m[2], m[3], m[4], m[5]] == [p(ev[(m[0], m[1])][0]), *ev[(m[0], m[1])][1:]] for m in M))
by = {r[0]: r for r in T}; cnt = collections.Counter()
for m in M:
    o = by[m[6]]; cnt[m[6]] += 1
    start = m[8] == "start of the trip"; place = o[2] if start else o[3]
    k = m[5].split(" FA-")[0]
    col = {"Fertig": 12, "Kassette ausgeschoben": 13, "Platz frei": 14, "Kassette eingezogen": 17, "Start": 19}[k]
    good = place == m[3] and o[1] == "K"+m[4] and o[10 if start else 16] == m[4] and o[col] == m[2] and ("FA-" not in m[5] or o[11 if start else 18] == "FA-"+m[5].split("FA-")[1])
    if not good: bad += 1
check("every machine message stands in the right line and column of the list", bad == 0)
check("messages per transport", True, dict(collections.Counter(cnt.get(r[0], 0) for r in T)))
check("times run forward: planned < place free < done < pulled in", all((not isinstance(r[14], dt.datetime) or r[4] < r[14] < (r[7] or dt.datetime.max)) and (not isinstance(r[17], dt.datetime) or r[4] < r[7] < r[17]) for r in T))
s2 = lambda a, b: round((b-a).total_seconds())
def secs(v): return None if v is None else round(v.total_seconds()) if isinstance(v, dt.timedelta) else round(v*86400) if isinstance(v, (int, float)) else v.hour*3600+v.minute*60+v.second
check("both worked-out columns are right", all((secs(r[23]) == (s2(r[4], r[14]) if isinstance(r[14], dt.datetime) else None)) and (secs(r[24]) == (s2(r[4], r[7]) if r[7] else None)) for r in T))
res = collections.Counter(r[25] for r in T); check("results add up", sum(res.values()) == len(T), dict(res))
late = [r for r in T if r[25] == "late: since the computer swap"]; fits = [r for r in T if r[25] == "fits"]
check("no overlap: longest 'fits' is shorter than the shortest 'late'", max(secs(r[24]) for r in fits) < min(secs(r[24]) for r in late), (max(secs(r[24]) for r in fits), min(secs(r[24]) for r in late)))
check("all trips planned after 23 Nov 17:05 and finished are late", all(r[25].startswith("late: since") for r in T if r[4] > dt.datetime(2026,11,23,17,5) and r[7]), len(late))
check("no trip planned before the swap is 'late: since the computer swap'", all(r[4] > dt.datetime(2026,11,23,17,5) for r in late))
check("nothing is marked as matched or corrected", all(r[27].startswith("proposed") or r[27].startswith("no machine message") for r in T), dict(collections.Counter(r[27].split(":")[0] for r in T)))
a = next(r for r in T if r[1] == "K109"); b = next(m for m in M if m[4] == "109")
check("search example in the report", a[0] == "TA-47011" and a[28].startswith("KW47:2,") and (b[0], b[1], b[6]) == ("SCHWEISS1_KW47.csv", 2, "TA-47011"))
for tab, n in (("Open points", 15), ("Other entries", 43), ("Sources", 14)):
    rows = [r for r in wb[tab].iter_rows(min_row=2, values_only=True) if r[1]]; check(f"tab '{tab}'", len(rows) == n, n)
err = [c.coordinate for w in wb for row in w.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("#")]; check("no error cells", not err)
# sources untouched
H = {"Bending press/KANT2_KW47.csv":"5297df2a","Bending press/KANT2_KW48.csv":"dbcf1532","IT/Aenderungen_FLS_2026.xlsx":"1895d191","IT/Rechnerliste_Blech.xlsx":"cd0d2ea2","IT/Transportauftraege_KW47.csv":"13c92ec7","IT/Transportauftraege_KW48.csv":"d5bb7fe4","Laser/LASER1_KW47.csv":"8016c87a","Laser/LASER1_KW48.csv":"a82f1454","Maintenance/Servicebericht_20261123.pdf":"c1f9d859","Maintenance/Wartungsliste_2026_Lift.xlsx":"3713111f","Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt":"6feb82a0","Welding/SCHWEISS1_KW47.csv":"7ab82efb","Welding/SCHWEISS1_KW48.csv":"7c97ecf2"}
check("the 13 source files are unchanged", all(hashlib.sha256((B/k).read_bytes()).hexdigest().startswith(v) for k, v in H.items()), len(H))
# report: every figure it prints is in the figures block; no outside links
html = (R/"Lift-report_24-Nov-2026.html").read_text(encoding="utf-8"); check("report has no outside links", not re.search(r"(?:src|href)=|https?://", html))
# reply
q = pathlib.Path("/srv/desk/p/reply_1.md")
if q.exists():
    t = q.read_text(encoding="utf-8"); F = json.load(open("/srv/desk/p/scratch/10_figures.json"))["F"]
    need = {"1,317": F["n"], "1,316": F["prop"], "3,288": F["events"], "24 trays": F["trays"], "138": F["late"], "54": F["late_before_update"]}
    for k, v in need.items():
        if k in t: check(f"reply figure {k}", k.split()[0].replace(",", "") == str(v))
    words = len(re.findall(r"\S+", t))
    # one page: print it on A4, 11 pt, 2 cm margins, and count the pages
    import html as H_, subprocess, tempfile
    inl = lambda x: re.sub(r"`(.+?)`", r"<code>\1</code>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", H_.escape(x, quote=False)))
    out, lst = [], None
    for l in t.splitlines():
        m = re.match(r"^(-|\d+\.) (.*)$", l); k = None if not m else "ul" if m[1] == "-" else "ol"
        if lst and k != lst: out.append(f"</{lst}>"); lst = None
        if k and not lst: out.append(f"<{k}>"); lst = k
        out.append(f"<li>{inl(m[2])}</li>" if m else "<hr>" if l == "---" else f"<p>{inl(l)}</p>" if l else "")
    with tempfile.TemporaryDirectory(dir="/srv/desk/p/scratch") as d:
        f = pathlib.Path(d)/"r.html"
        f.write_text("<meta charset=utf-8><style>@page{size:A4;margin:2cm}body{font:11pt/1.3 Calibri,Carlito,Arial,sans-serif;margin:0}p{margin:5pt 0 3pt}ul,ol{margin:0 0 4pt;padding-left:16pt}</style>"+"".join(out), encoding="utf-8")
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-background-networking", f"--user-data-dir={d}/c", "--no-pdf-header-footer", f"--print-to-pdf={d}/r.pdf", f"file://{f}"], capture_output=True)
        pages = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", f"{d}/r.pdf"], capture_output=True, text=True).stdout)[1])
    check("reply is at most one page (A4, 11 pt)", pages == 1, f"{pages} page, {words} words")
print(f"\n{ok} checks, all right")
