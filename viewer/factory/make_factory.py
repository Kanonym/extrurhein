"""python3 viewer/factory/make_factory.py  ->  viewer/factory/index.html
Takes lines out of out/company and puts them into template.html, so that the page quotes the data set and cannot drift from it."""
import csv, glob, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from words import FROM, GLOSS, SITE_EN, SUBJ, subject
here = os.path.dirname(os.path.abspath(__file__)); raw = os.path.join(here, "..", "..", "out", "company")
def lines(path): return open(f"{raw}/{path}", encoding="cp1252").read().splitlines()
def pick(path, *need, n=None, head=True):
    """the header and every line that holds all the words in need"""
    L = lines(path); hit = [x for x in L[1:] if all(w in x for w in need)]
    assert hit, (path, need)
    return ([L[0]] if head else []) + hit[:n]
MES, COOIS, MB51 = "FLS_MES_Export/FLS_Buchungen_20261005_20261120.csv", "SAP_Exporte/COOIS_FAUF_EXPORT.csv", "SAP_Exporte/MB51_Materialbelege.csv"
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
def when(s): d, t = s.split(" "); return f"{int(d[:2])} {MON[int(d[3:5]) - 1]} {t}"
def of(job): return pick(COOIS, f"{job};", head=False)[0].split(";")[3]          # the customer order a job belongs to
def mes(job, place):
    """start and end of one job at one place, as booked"""
    L = pick(MES, f"FA-{job};", f";{place};"); b = {x.split(";")[4]: x.split(";")[0] for x in L[1:]}
    a, e = when(b["AN"]), when(b["AB"]) if "AB" in b else None
    if e and e.rsplit(" ", 1)[0] == a.rsplit(" ", 1)[0]: e = e.rsplit(" ", 1)[1]
    return dict(d=a + (f" to {e}" if e else ", still running"), f=MES, l=L, o=of(job))
order = "26-111"; parts = [x for x in pick(COOIS, f";{order};", head=False) if "Extrusionslinie" not in x]; ready = [p for p in parts if "GLFT" in p]; open_ = [p for p in parts if "GLFT" not in p]
assert len(open_) == 1 and "Werkzeugkopf" in open_[0]
log = "Fileserver_fs01/Maschinen/BAZ3/Log/BAZ3_LOG_2026_KW41.csv"; L = pick(log, "05.10.2026 21:0", n=5); flow = L[1].split(";")[-1].replace(",", ".")
assert 20 <= float(flow) <= 24
pdf = "Fileserver_fs01/Messraum/Protokolle/2026-11/20261112_WK-4486.pdf"
P = [" ".join(x.split()) for x in subprocess.run(["pdftotext", "-layout", f"{raw}/{pdf}", "-"], capture_output=True, text=True, check=True).stdout.splitlines()]
P = [x for x in P if x.startswith(("Teil", "Raum", "Position", "Maße"))]; assert any("0,030 n.i.O." in x for x in P)
# the die head that holds up the order: first measurement, and the coolant flow while it was made
run = [r for r in csv.DictReader(open(f"{here}/../../out/plant_aligned/cnc3_runs.csv")) if r["work_order"] == open_[0].split(";")[0].lstrip("0")][0]
bad = dict(y=int(run["bore_y_um"]) / 1000, q=run["coolant_flow_l_min_last_35min"]); assert abs(bad["y"]) > .025 and float(bad["q"]) < 16
FILES = {
    "plan": dict(d=f"order {order} · {len(parts)} main parts to make", f=COOIS, l=pick(COOIS, f";{order};", n=4)),
    "receive": dict(d="lot S-2611 · 120 forged discs", f=MB51, l=pick(MB51, ";101;", "S-2611;120,000")),
    "store": dict(d="11 Nov · 1 disc out for job 204762", f=MB51, l=pick(MB51, ";261;", "000000204762"), o=of(204762)),
    "cut": mes(204823, "LASER"), "bend": mes(204823, "KANT"), "weld": mes(204823, "ROBSW"), "mill": mes(204823, "BAZ1"), "paint": mes(204823, "LACK"),
    "turn": mes(204760, "DZ2"),
    "bore": dict(d=f"cooling water {flow} l/min · normal 20 to 24", f=log, l=L),
    "measure": dict(d="hole 0.030 mm off · limit 0.025", f=pdf, l=P, o=open_[0].split(";")[3]),
    "collect": dict(d=f"order {order} · {len(ready)} of {len(parts)} main parts", f=COOIS, l=[lines(COOIS)[0], ready[3], open_[0], ready[4]]),
    "part": [f"hole {abs(bad['y']):.3f} mm off · limit 0.025", f"cooling water {bad['q']} l/min · normal 20 to 24"],
    "ship": mes(208907, "VERS"),
}
# ---- the office side: out/company, described in out/company.json
CO = f"{here}/../../out/company"; C = json.load(open(f"{here}/../../out/company.json", encoding="utf-8")); X = C["facts"]
def pdftext(f): return [" ".join(x.split()) for x in subprocess.run(["pdftotext", "-layout", f"{CO}/{f}", "-"], capture_output=True, text=True, check=True).stdout.splitlines() if x.strip()]
def real(f, d, need, order, rows=None):
    """a line that stands in a file of the company; need: words that must be in it"""
    if f.endswith("pdf"): L = pdftext(f)
    else:
        from openpyxl import load_workbook
        L = [" | ".join(str(v) for v in r if v not in (None, "")) for r in load_workbook(f"{CO}/{f}").worksheets[0].iter_rows(values_only=True)]
    assert all(any(w in x for x in L) for w in need), (f, need); return dict(d=d, f=f, l=L[:rows], o=order)
opl = real("SharePoint/Montage/Offene Punkte/OPL_26-108.xlsx", "", ["offen"], "26-108"); k = sum(x.endswith("offen") for x in opl["l"]); opl["d"] = f"{k} open points"
FILES.update(assemble=opl, test=real("SharePoint/Montage/Probelauf/Probelaufprotokoll_26-107.pdf", "212 °C · 380 kg/h", ["212 °C", "380 kg/h"], "26-107"), prepare=real("SharePoint/Montage/Checklisten/Vormontage_26-110_Scan.pdf", "85 Nm · signed", ["85 Nm", "Unterschrift"], "26-110"),
             wire=real("SharePoint/Konstruktion/Auftraege/EL-109/Elektro/Stromlaufplan_EL-109_V3.pdf", "wiring plan · version 3", ["Version 3"], "26-109"))
FILES["late"] = ["The supplier wrote: it comes on 8 Dec", "SAP still says: 13 Nov"]; FILES["lost"] = [f"{X['nc']} saved under order 26-108"]      # both checked in sim/company.py
def gloss(name): return next((e for g, e in GLOSS if g in name or g in name + "/"), "")
HOT = ("26-111", "EL-111", "AN-26-0231", "M-26107", "20261103", "26-107")
def tree(root, label=None, most=4, flat=False):
    """a folder as a list of lines (name, tab, what it is), opened where order 26-111 lies; the rest is only counted. A star marks the order sheet."""
    out = []
    def inside(p): return [os.path.join(a, f) for a, _, F in os.walk(p) for f in F]
    def go(p, n):
        E = sorted(os.scandir(p), key=lambda e: (e.is_file(), e.name)); hot = [e for e in E if any(w in e.name for w in HOT[:3])] or [e for e in E if any(w in e.name for w in HOT[3:])]
        show = E if len(E) <= most else (hot or E)[:2]
        for e in show:
            g = "*" if "uftragsblatt" in e.name and any(w in e.path for w in HOT[:2]) and e.name.endswith("xlsx") else gloss(e.name); I = inside(e.path) if e.is_dir() else []; opened = len(I) < 4 or any(w in x[len(p):] for x in I for w in HOT)
            out.append("  " * n + e.name + ("/" if e.is_dir() else "") + "\t" + g + (f"{', ' if g else ''}{len(I)} file{'s' if len(I) > 1 else ''}" if I and (flat or not opened) else ""))
            if e.is_dir() and opened and not flat: go(e.path, n + 1)
        if len(E) > len(show): out.append("  " * n + f"… {len(E) - len(show)} more\t")
    out.append((label or os.path.basename(root) + "/") + "\t"); go(root, 1); return out
for d in C["depts"]:
    if d["k"] == "it": d["n"] = "IT"                                    # "IT and OT" in the data; one word is enough for visitors
    for s in d["sites"]: s["e"] = SITE_EN[s["n"]]
    d["tree"] = [x for s in d["sites"] for x in tree(f"{CO}/SharePoint/{s['n']}")]
    if d["k"] in ("fine", "make", "it"): x = "FLS_Import" if d["k"] == "it" else "Auftraege/26-111"; d["tree"] += tree(f"{CO}/Fileserver_fs01/{x}", f"File server/{x}/", 8, True)
# the newest mails in every mailbox. Subjects are German in the files, English on the page
def inbox(box, n):
    from email import message_from_bytes, policy
    own = {b["n"]: d["n"] for d in C["depts"] for b in d["boxes"]} | {"t.vogt": "T. Vogt, Sales", "s.adler": "S. Adler, Sales", "m.reuter": "M. Reuter, Sales"}; L = []
    for f in sorted(glob.glob(f"{CO}/Postfaecher/{box}/Posteingang/*.eml"), reverse=True) if n else ():
        x = message_from_bytes(open(f, "rb").read(), policy=policy.default); a, dom = str(x["From"]).split("@"); t = x["Date"].datetime
        if a == box: continue
        L.append([f"{t.day} {MON[t.month - 1]} {t:%H:%M}", own[a] if dom.startswith("extrurhein") else " ".join(C["firms"][dom].split()[:2]), subject(str(x["Subject"])), int(X["gear"] in str(x["Subject"]) and "neuer" in str(x["Subject"]))])
        if len(L) == n: break
    return L
for d in C["depts"]:
    for i, b in enumerate(d["boxes"]): b["last"] = inbox(b["n"], 1 if b["n"] == "a.lorenz" else 3 if len(d["boxes"]) == 1 else 2 if i < 2 else 0)
def en(v):
    for a, b in (("PE-Rohrlinie", "PE pipe line"), (" bis ", " to "), ("Englisch", "English"), (" vom ", ", "), ("3 Raten:", "3 parts:"), ("FCA Werk", "FCA, customer's carrier")): v = v.replace(a, b)
    return re.sub(r"(\d\d)\.(\d\d)\.(\d{4})", lambda g: f"{int(g[1])} {MON[int(g[2]) - 1]} {g[3]}", v)
WHO = {"Vertrieb": "Sales", "Konstruktion": "R&D", "Auftragsplanung": "Rough planning", "Werksplanung": "Factory planning", "Service": "Service"}
SITE = {s["n"]: d["k"] for d in C["depts"] for s in d["sites"]}; SH = C["sheet"]
for r in SH["rows"]: r["v"], r["who"] = en(r["v"]), WHO[r["who"]]; del r["de"], r["src"]
SH.update(date=en(SH["date"]), copies=[[SITE[x.split("/")[1]], x in SH["old"]] for x in SH["copies"]]); del SH["old"]
# where one order lies and what it is called there
PLACE = {"Vertrieb, Angebot": "Sales, quote", "Montage": "Assembly", "Finanzen": "Finance", "Fertigung": "Manufacturing", "Einkauf": "Purchasing", "Kunde": "Customer", **WHO}
def where(f): t = f.split("/"); return "SAP" if f.startswith("SAP") else "SharePoint, once shipped" if "nach dem Versand" in f else "File server" if t[0].startswith("File") else f"SharePoint, {t[1]}" if f else "Its own order"
POS = sum("P-26111" in x for x in open(f"{CO}/SAP_Exporte/ME2M_Bestellungen.csv", encoding="cp1252"))
NAMES = [[PLACE[a], where(f), n.replace(" und weitere", f", +{POS - 1}")] for a, f, n in C["names"]]; NAMED = len({n for *_, n in NAMES}); assert NAMED == 9
COMPANY = dict(names=NAMES, named=NAMED, count=dict(fs=sum(len(f) for *_, f in os.walk(f"{CO}/Fileserver_fs01")), mails=C["mails"], boxes=sum(len(d["boxes"]) for d in C["depts"])), depts=C["depts"], flows=[{k: v for k, v in f.items() if k != "f"} for f in C["flows"]], how=C["how"], sites=C["sites"], sheet={k: v for k, v in C["sheet"].items()}, facts=dict({k: X[k] for k in ("heatpo", "heatgot", "gear")}, ord="26111.ORD"))
# ---- who must say yes: every claim of asks.py is looked up in the files and in the access rights
import asks, make_files
RIGHTS = C["rights"]; KEY = {d["k"] for d in C["depts"]}
def can(k, p):
    """may department k open this file or folder?"""
    hit = [r for r in RIGHTS if p == r or p.startswith(r + "/")]; assert hit, p; return bool(RIGHTS[max(hit, key=len)][k])
def content(p):
    """everything that stands in a file, as one text"""
    v = make_files.view(p)[0] if p.endswith((".pdf", ".xlsx", ".eml")) else None
    if v is None: return open(f"{CO}/{p}", "rb").read().decode("utf-8" if p.startswith("SharePoint") else "cp1252")
    if "m" in v: return v["m"][4].replace("\n", " ")
    if "t" in v: return "\n".join(";".join(map(str, r)) for _, R in v["t"] for r in R if isinstance(r, list))
    return " ".join(re.findall(r">([^<]+)</text>", " ".join(v["v"])))
make_files.KEEP.update(asks.keep())
def stands(p, w):
    for x in asks.words(w): assert x in content(p), (p, x)
ASKS = []
for a in asks.ASKS:
    for p, w, *_ in a["open"]: stands(p, w); assert can(a["by"], p), (a["k"], p)
    D_ = []
    for d in a["doors"]:
        p, w, text = d["clue"]; stands(p, w); assert can(a["by"], p) == bool(d.get("use")), (a["k"], p); m = C["doors"][d.setdefault("m", d["d"])]; body = content(m)
        assert d["de"] in body and d["until"] in body and d["kind"] in ("political", "legal", "time", "technical") and d["d"] in KEY, d
        D_.append(dict(d=d["d"], m=d["m"], kind=d["kind"], why=d["why"], what=d["what"], said=d["said"], full=d["full"], law=d.get("law"), mail=m, de=d["de"], until=f"{int(d['until'].split('.')[0])} {MON[int(d['until'].split('.')[1]) - 1]}" if d["until"] else "", fix=d["fix"], p=p, w=asks.words(w), text=text))
    note = a.get("note"); note and stands(*note[1:])
    ASKS.append(dict(k=a["k"], by=a["by"], spot=a.get("spot"), q=a["q"], tag=a["tag"], tag2=a.get("tag2"), good=a["good"], now=a["now"], src=a["src"], then=a["then"], src2=a.get("src2"), nodoor=a.get("nodoor"), asked=a.get("asked"), note=note and note[0], open=[[p, asks.words(w), n, t] for p, w, n, t in a["open"]], doors=D_))
assert sorted(d["m"] for a in ASKS for d in a["doors"]) == sorted(C["doors"])                        # every request for access in the files is on the page
stands(*asks.WARM[:2]); assert {m for _, L in asks.CHAIN for m in L} - {"x"} == {d["m"] for a in ASKS if a["k"] == "holes" for d in a["doors"]} > set(asks.LACKS)   # and every door of the last question is a link in the chain
for day, text, p, w, _ in asks.COST: p and stands(p, w)
# the numbers in the way out: holes finished since the service, before and after 10:30 (joined table, which the AI did not have)
from datetime import datetime, timedelta
ROWS = [dict(t=datetime.strptime(x["program_end_utc"], "%Y-%m-%dT%H:%MZ") + timedelta(hours=1), y=float(x["bore_y_um"]), new=x["run"] == "first run", ok="in tol" in x["result_tol_25um"], late=x["shift_at_program_end"] == "late") for x in csv.DictReader(open(f"{here}/../../out/plant_aligned/cnc3_runs.csv", encoding="utf-8")) if x["bore_y_um"] and x["program_end_utc"] > "2026-10-29T12"]
early = lambda r: (r["t"].hour, r["t"].minute) < (10, 30)
A_, B_ = [r for r in ROWS if early(r)], [r for r in ROWS if not early(r)]; assert (len(A_), sum(r["ok"] for r in A_), len(B_), sum(not r["ok"] and r["new"] for r in B_), sum(not r["ok"] and not r["new"] for r in B_)) == (17, 17, 40, 13, 6) and "All 17" in asks.PROVEN
N_ = [r for r in ROWS if r["new"] and r["t"] > datetime(2026, 11, 9)]; assert (len(N_), sum(not r["ok"] for r in N_)) == (22, 13) and "13 of 22" in str(asks.TALE)
assert [(sum(r["late"] == k for r in N_), sum(r["late"] == k and not r["ok"] for r in N_)) for k in (True, False)] == [(14, 11), (8, 2)] and not any(early(r) for r in N_ if not r["ok"])
W_ = [r["y"] for r in ROWS if r["new"] and datetime(2026, 11, 2) < r["t"] < datetime(2026, 11, 7)]; assert len(W_) == 16 and round(sum(W_) / 16 / 1000, 3) == .012 and min(W_) >= 0 and W_[-1] == 24
# files of order 26-111 that a search for its number does not find: other names of the order, its purchase orders, its drawings
mine = [x.split(";") for x in lines(COOIS) if f";{order};" in x]; other = {n for *_, n in NAMES if n not in (order, "FA-208911", "26111.ORD")} - {next(n for *_, n in NAMES if ", +" in n)} | {x.split(";")[0] for x in lines("SAP_Exporte/ME2M_Bestellungen.csv") if "P-26111" in x} | {x[2] for x in mine if x[1] != "Extrusionslinie"}
def mine_(q):
    """does this file belong to the order without showing its number in name, folder or subject? A mail counts if its text names the order"""
    t = q
    if q.endswith(".eml"): v = make_files.view(q)[0]["m"]; t = f"{q} {v[3]} {v[4]}"; shown = f"{q} {make_files.what(q, v[3])}"
    else: shown = q
    return order not in shown and any(re.search(rf"(?<![A-Z\d]){re.escape(n)}(?!\d)", t) for n in (other | ({order} if q.endswith(".eml") else set())))
# the twelve stops of CNC 1: read from the messages of the machine, not from the program that wrote them
L_ = [x.split(None, 4) for x in lines("Fileserver_fs01/Maschinen/BAZ1/Meldungen/MELDUNGEN_BAZ1_EXPORT.txt") if "  4417  " in x]; T_ = [datetime.strptime(x[0] + x[1], "%Y%m%d%H%M%S") for x in L_]; assert len(L_) == 24 and [x[4].split()[0] for x in L_] == ["KOMMT", "GEHT"] * 12
STOPS = [((a.date() - datetime(2026, 10, 5).date()).days, round((b - a).total_seconds() / 60 - 480 * (b.date() - a.date()).days, 1)) for a, b in zip(T_[::2], T_[1::2])]; S_ = [m for _, m in STOPS if m < 5]; Z_ = [m for d, m in STOPS if d > 25]
assert (len(S_), round(sum(S_)), len(Z_), round(sum(Z_) / 60)) == (7, 14, 4, 6) and max(d for d, m in STOPS if m < 5) == 25 and len(STOPS) == 12 and all((b.hour, b.minute) <= (16, 10) for a, b in zip(T_[::2], T_[1::2]))
gone = [q for r, _, F in os.walk(CO) for f in F for q in [os.path.relpath(os.path.join(r, f), CO)] if q.endswith((".eml", ".txt", ".csv", ".xlsx")) and re.search(r"\bJens\b", content(q))]
assert sum(not q.endswith(".eml") for q in gone) == 1 and len(gone) == 17, gone                       # the chat and one mail in 16 folders: nothing else names him
for a in asks.ASKS: a.get("askedw") and stands(a["open"][0][0], a["askedw"])                        # who was asked, and who knew it, stands in the chat
ALSO = sorted(q for r, _, F in os.walk(CO) for f in F for q in [os.path.relpath(os.path.join(r, f), CO)] if mine_(q)); assert len(ALSO) > 10; print(len(ALSO), "files of the order under other names,", sum(q.endswith(".eml") for q in ALSO), "of them mails")
import run
RUN = run.load(C, make_files.what)
YES = dict(also=ALSO, asks=ASKS, cost=[[a, b, c, [d], e] for a, b, c, d, e in asks.COST], costh=asks.COST_H, costt=asks.COST_T, first=asks.FIRST, tale=asks.TALE, chain=asks.CHAIN, who=asks.WHO_ASKS, found=asks.FOUND, proven=asks.PROVEN, lacks=asks.LACKS, short=asks.SHORT, warm=dict(p=asks.WARM[0], w=asks.WARM[1], text=asks.WARM[2]), about=asks.ABOUT, by=asks.BY, host=asks.HOST, source=FROM, run=RUN, stops=[[d, m, int(d > 25)] for d, m in STOPS], stopst=asks.STOPS_T, stopsa=asks.STOPS_A, stopsb=asks.STOPS_B, stopsl=asks.STOPS_L, rights={r: "".join(v[d["k"]] or "-" for d in C["depts"]) for r, v in RIGHTS.items()}, total=C["files"])
assert all(any(re.search(g, os.path.relpath(os.path.join(r, f), CO)) for g, _ in FROM) for r, _, F in os.walk(CO) for f in F if f != "README.md")      # every file has a source
t = open(f"{here}/template.html", encoding="utf-8").read(); assert t.count("/*FILES*/{}") == t.count("/*COMPANY*/{}") == t.count("/*YES*/{}") == 1
open(f"{here}/index.html", "w", encoding="utf-8").write(t.replace("/*FILES*/{}", json.dumps(FILES, ensure_ascii=False)).replace("/*COMPANY*/{}", json.dumps(COMPANY, ensure_ascii=False, separators=(",", ":"))).replace("/*YES*/{}", json.dumps(YES, ensure_ascii=False, separators=(",", ":"))))
make_files.write(); run.docs(RUN["docs"], make_files.OUT)
for k, v in FILES.items(): print(f"{k:9}", v["d"] if isinstance(v, dict) else v)
if "-v" in __import__("sys").argv: [print("\n" + d["n"] + "\n" + "\n".join(d["tree"])) for d in C["depts"]]
