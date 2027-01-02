"""python3 viewer/factory/make_stages.py [holes|lift]  ->  stages.html (example 1, the holes) and stages_lift.html (example 2, the lift): the same two questions, three folders
Input on the left (the folders of out/stages, out/stages_lift), output on the right (the recorded runs). Words and marks come from stages_words.py and stages_lift_words.py.
Stops if a quoted sentence does not stand in the answer or the report it is said to stand in, or if a number of files is not true."""
import csv, email, glob, html, json, os, re, subprocess, sys
from email import policy
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); root = os.path.normpath(f"{here}/../..")
import importlib, make_cases as C, tests_words as FW
EX = dict(holes=dict(words="stages_words", out="stages", run="2027-01-01_stages", kind=["cause", "output"], page="stages", key="STAGES_KEY.md"),
          lift=dict(words="stages_lift_words", out="stages_lift", run="2027-01-01_lift_stages", kind=["cause", "list"], page="stages_lift", key="STAGES_LIFT_KEY.md")); MOST = 10                # pages of a report shown as pictures, the whole of it stands below as text


def choose(name):
    """the example that is drawn: its words, its folders, its runs"""
    global X, W, SRC, RUN, KIND, W_STAGE
    X = EX[name]; W = importlib.import_module(X["words"]); SRC, RUN, KIND = f"{root}/out/{X['out']}", f"{root}/runs/{X['run']}", X["kind"]; S = json.load(open(f"{SRC}.json", encoding="utf-8")); W_STAGE = S["stages"]; os.makedirs(f"{here}/{X['page']}", exist_ok=True); return S

flat = lambda s: C.squeeze(s.replace("’", "'").replace("‑", "-").replace("**", "").replace("`", "")); short = lambda t: re.sub(r"/srv/desk/\w/(Factory_files/)?", "", t)


def read(path, sheet=None):
    """rows of a table or lines of a text"""
    if path.endswith(".xlsx"):
        from openpyxl import load_workbook
        return [["" if c is None else str(c) for c in r] for r in load_workbook(path)[sheet].iter_rows(values_only=True)]
    if path.endswith(".pdf"): return [l for l in subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True).stdout.split("\n") if l.strip()]
    b = open(path, "rb").read()
    try: t = b.decode("utf-8")
    except UnicodeDecodeError: t = b.decode("cp1252")
    t = t.replace("\r\n", "\n").strip("\n").split("\n"); return [x.split(";") for x in t] if path.endswith((".csv", ".log")) else t


def look(d, title, file, keep, hot):
    """a few true lines of a file: {h: title, t: rows with a head} or {x: lines} or {i: picture}, and m: which lines mattered"""
    files = file if isinstance(file, list) else [file]; p, _, sheet = files[0].partition("#"); full = f"{SRC}/{W_STAGE[-1]}/{p}"; o = dict(h=title, f=os.path.basename(p) if len(files) == 1 else W.MANY); is_hot = lambda s: any(h in s for h in hot)
    if keep == 1:                                             # a page as a picture
        import pypdfium2; from PIL import ImageOps; f = f"{X['page']}/look-{d.lower().replace(' ', '-')}.webp"; im = pypdfium2.PdfDocument(full)[0].render(scale=1.7).to_pil().convert("RGB"); x0, y0, x1, y1 = ImageOps.invert(im.convert("L")).point(lambda v: 255 * (v > 20)).getbbox()
        im.crop((max(0, x0 - 40), max(0, y0 - 40), min(im.width, x1 + 40), min(im.height, y1 + 40))).save(f"{here}/{f}", "WEBP", quality=62, method=6); return dict(o, i=f)
    if p.endswith(".eml"):
        m = email.message_from_binary_file(open(full, "rb"), policy=policy.default); body = [l for l in m.get_body(("plain",)).get_content().strip().split("\n") if l.strip()]; a = m["date"].datetime
        L = [f"Von: {m['from']}", f"An: {m['to']}", f"Gesendet: {a:%d.%m.%Y %H:%M}", f"Betreff: {m['subject']}", ""] + body; return dict(o, x=L, m=[i for i, l in enumerate(L) if is_hot(l)])
    if p.endswith((".txt", ".pdf")): L = [re.sub(r" {3,}", "   ", l.strip()) for l in read(full) if any(k in l for k in keep)]; assert len(L) >= len(keep), (p, L); return dict(o, x=L, m=[i for i, l in enumerate(L) if is_hot(l)])
    R = [(read(full, sheet) if i == 0 else read(f"{SRC}/{W_STAGE[-1]}/{g}")) for i, g in enumerate(files)]; head = next(r for r in R[0] if sum(bool(c) for c in r) > 1); rows = [r for t in R for r in t if r != head and any(k in ";".join(r) + ";" for k in keep)]
    for k in keep: assert any(k in ";".join(r) + ";" for r in rows), (p, k)
    return dict(o, t=[head] + rows, m=[i + 1 for i, r in enumerate(rows) if is_hot(";".join(r))])


papers = lambda d: [x for x in sorted(glob.glob(f"{RUN}/{d}/results/*")) if x.endswith((".docx", ".html"))]


def chart_holes(w, h):
    """the cooling of CNC 3 day by day, from the log of IT, and every bad part, from the list of the factory manager"""
    import statistics; from datetime import date, datetime; L, T = W.W["chart"], f"{SRC}/{W_STAGE[-1]}"; day = {}
    for f in sorted(glob.glob(f"{T}/IT/Machine data/BAZ3_LOG*.csv")):
        for r in read(f)[1:]: day.setdefault(datetime.strptime(r[0][:10], "%d.%m.%Y").date(), []).append(float(r[7].replace(",", ".")))
    bad = [datetime.strptime(r[0], "%d.%m.%Y").date() for r in read(f"{T}/Factory management/Ausbeute_Mechanik_2026.xlsx", "Nacharbeit und Sperre BAZ3")[1:] if r[0]]; assert len(bad) == 13 and min(bad) == date(2026, 11, 9), bad
    F = {d: statistics.median(v) for d, v in day.items()}; assert F[date(2026, 10, 28)] > 20 and F[date(2026, 11, 20)] < 12
    d0, d1, x0, x1, y0, y1 = min(F), max(F), 30, w - 8, 30, h - 62; X = lambda d: round(x0 + (d - d0).days / (d1 - d0).days * (x1 - x0), 1); Y = lambda v: round(y1 - v / 25 * (y1 - y0), 1); small = w < 450; a, b = date(2026, 10, 29), date(2026, 11, 9); n = {}; O = []
    O.append(f'<rect x="{x0}" y="{Y(24)}" width="{x1 - x0}" height="{Y(20) - Y(24):.1f}" fill="var(--fill)"/><text x="{x0 + 6}" y="{Y(20) + 15}" class="s">{L["band2"] if small else L["band"]}</text>' + "".join(f'<text x="{x0 - 7}" y="{Y(v) + 4.5}" text-anchor="end" class="s">{v}</text>' for v in (0, 10, 20)) + f'<path d="M{x0} {y1}H{x1}" stroke="var(--line)" stroke-width="1.5"/>')
    O.append(f'<path d="M{X(a)} {y0 - 2}V{y1}" stroke="var(--hot)" stroke-width="2"/><text x="{X(a) - 7}" y="{y0 + 8 - 14}" text-anchor="end" class="h">{L["a"]}</text>' if not small else f'<path d="M{X(a)} {y0 - 2}V{y1}" stroke="var(--hot)" stroke-width="2"/><text x="{X(a) + 20}" y="{y0 - 10}" text-anchor="middle" class="h">{L["a"]}</text>')
    O.append('<path d="M' + "L".join(f"{X(d)} {Y(v)}" for d, v in sorted(F.items())) + '" fill="none" stroke="var(--ink)" stroke-width="3" stroke-linejoin="round"/>')
    for d in bad: n[d] = n.get(d, 0) + 1; O.append(f'<circle cx="{X(d)}" cy="{y1 + 4 + 10 * n[d]}" r="{3.3 if small else 4.2}" fill="var(--hot)"/>')
    O.append(f'<text x="{X(b) - 11}" y="{y1 + 19}" text-anchor="end" class="h">{L["b2"] if small else L["b"]}</text>'); ticks = [(d0, "start", "5 Oct"), (a, "middle", "29 Oct"), (d1, "end", "20 Nov")]
    O.append("".join(f'<text x="{X(d)}" y="{h - 6}" text-anchor="{t}" class="s">{l}</text>' for d, t, l in ticks)); return f'<svg viewBox="0 0 {w} {h}" class="{"cs" if small else "cw"}" role="img" aria-label="{L["y"]}: about 21 until the service on 29 October, 18 after it, 11 on 20 November. 13 bad parts from 9 November on">' + "".join(O) + "</svg>"


def chart_lift(w, h):
    """the same moves in two lists: from the start time of an order until it is done, by the office computer and by the lift itself"""
    import statistics; from datetime import datetime; L, T, small = W.W["chart"], f"{SRC}/{W_STAGE[-1]}", w < 450; P = lambda x: datetime.strptime(x, "%d.%m.%Y %H:%M:%S"); own, off = {}, {}
    for f in sorted(glob.glob(f"{T}/The lift/*.log")):
        for z in read(f)[2:]:
            if z[2] and z[1] == "AUFTRAG_EIN": own[z[2][3:]] = [P(z[4].split("START=")[1])]
            if z[2] and z[1] == "FERTIG": own[z[2][3:]].append(P(z[0]))
    for f in sorted(glob.glob(f"{T}/IT/Transport*.csv")):
        for z in read(f)[1:]:
            if z[7]: off[z[0][3:]] = (P(z[4]), P(z[7]))
    days = sorted({a.date() for a, _ in off.values()}); assert len(days) == 7; pos = lambda t: days.index(t.date()) + (t.hour + t.minute / 60 - 6) / 16; B = 32; bins = [dict(), dict()]                # eight pieces of two hours a day would be 56, half of them are enough
    for k, (a, b) in off.items():
        if not 6 <= a.hour < 22: continue
        i = int(pos(a) * 8); bins[0].setdefault(i, []).append((b - a).total_seconds() / 60); bins[1].setdefault(i, []).append((own[k][1] - own[k][0]).total_seconds() / 60)
    M = [{i: statistics.median(v) for i, v in b.items() if len(v) >= 4} for b in bins]; swap = pos(datetime(2026, 11, 23, 16, 25)); before = [v for i, v in M[0].items() if i < swap * 8 - 1]; after = [v for i, v in M[0].items() if i > swap * 8 + 1]; lone = list(M[1].values())
    assert max(before) < 2 and min(after) > 4.5 and max(lone) < 2, (before, after, lone)
    x0, x1, y0, y1 = 30, w - 8, 34, h - 40; X = lambda d: round(x0 + d / 7 * (x1 - x0), 1); Y = lambda v: round(y1 - v / 6 * (y1 - y0), 1); O = [f'<path d="M{x0} {y1}H{x1}" stroke="var(--line)" stroke-width="1.5"/>' + "".join(f'<text x="{x0 - 8}" y="{Y(v) + 4.5}" text-anchor="end" class="s">{v}</text>' for v in (0, 1, 5))]
    step = lambda m: "M" + "L".join(f"{X((i + .5) / 8)} {Y(v)}" for i, v in sorted(m.items())); A = [i for i in sorted(M[0]) if i + .5 > swap * 8]; O.append('<path d="M' + "L".join(f"{X((i + .5) / 8)} {Y(M[0][i])}" for i in A) + "L" + "L".join(f"{X((i + .5) / 8)} {Y(M[1][i])}" for i in reversed(A)) + 'z" fill="var(--warm)"/>')
    O.append(f'<path d="M{X(swap)} {y0 - 6}V{y1}" stroke="var(--hot)" stroke-width="2"/><text x="{X(swap) - 7}" y="{y0 + 4}" text-anchor="end" class="h">{L["a2"] if small else L["a"]}</text>')
    O.append(f'<path d="{step(M[1])}" fill="none" stroke="var(--old)" stroke-width="6" stroke-linejoin="round"/><path d="{step(M[0])}" fill="none" stroke="var(--ink)" stroke-width="3" stroke-linejoin="round"/>')
    O.append(f'<text x="{X(swap) - 7}" y="{Y(4.3)}" text-anchor="end" class="k">{L["b2"] if small else L["b"]}</text><text x="{x0 + 6}" y="{Y(1) - 19}" class="s">{L["c2"] if small else L["c"]}</text>')
    O.append("".join(f'<text x="{X(d + .5)}" y="{h - 16}" text-anchor="middle" class="s">{("M T W T F M T" if small else "Mon Tue Wed Thu Fri Mon Tue").split()[d]}</text>' for d in range(7)) + "".join(f'<path d="M{X(d)} {y1}v5" stroke="var(--line)" stroke-width="1.2"/>' for d in range(8)) + f'<text x="{x0}" y="{h - 1}" class="s">{L["d"]}</text><text x="{x1}" y="{h - 1}" text-anchor="end" class="s">{L["e"]}</text>')
    return f'<svg viewBox="0 0 {w} {h}" class="{"cs" if small else "cw"}" role="img" aria-label="{L["aria"]}">' + "".join(O) + "</svg>"


def report(d):
    """the report of a run: its name, its first pages as pictures, and all of it as text"""
    f = papers(d); assert len(f) == 1, (d, f); out, n = C.pages(f[0], d.replace("_", "-"), MOST); new = []
    for p in out: q = f"{X['page']}/{os.path.basename(p)}"; os.replace(f"{here}/{p}", f"{here}/{q}"); new.append(q)            # the pictures of this page lie in a folder of their own
    return dict(name=os.path.basename(f[0]), n=n, p=new, t=short(C.as_text(f[0], "none")))


def main(ex):
    S = choose(ex); typed = [open(f"{RUN}/question_{k}.md", encoding="utf-8").read().strip() for k in KIND]
    answers = [[open(f"{RUN}/stage{i + 1}_{k}/reply_1.md", encoding="utf-8").read() for k in KIND] for i in range(3)]; st = []; bad = []
    for i, name in enumerate(W_STAGE):
        on_disk = sorted(os.path.relpath(os.path.join(r, f), f"{SRC}/{name}") for r, _, F in os.walk(f"{SRC}/{name}") for f in F); deps = []; seen = []
        for s, d, f, line in S["files"]:
            if s > i + 1: continue
            if d not in seen: seen.append(d); deps.append(dict(d=d, w=W.WHAT.get((d, i + 1)) or W.WHAT[d], new=False, f=[]))
            x = deps[seen.index(d)]; x["f"].append([f, line, s == i + 1]); x["new"] |= s == i + 1; assert f"{d}/{f}" in on_disk, (name, d, f)
        assert sum(len(d["f"]) for d in deps) == len(on_disk), name
        for d in deps: d["tab"] = [look(d["d"], *x) for x in W.LOOK[d["d"]] if (x[1][0] if isinstance(x[1], list) else x[1]).partition("#")[0] in on_disk]
        out = []
        for k in (0, 1):
            t = json.load(open(f"{RUN}/stage{i + 1}_{KIND[k]}/times.json")); a = answers[i][k].split("\n---")[0].strip(); f, s = W.OUT[i][k]; opened = [r["detail"] for r in csv.DictReader(open(f"{RUN}/stage{i + 1}_{KIND[k]}/files.csv", encoding="utf-8"), delimiter=";") if r["what"] == "opens"]
            for w, d, x in W.REST[i][k]: assert any(o.startswith(d + "/") and x in o for o in opened), (i + 1, KIND[k], w)
            out.append(dict(on=[[w, seen.index(d)] for w, d, x in W.REST[i][k]], f=f, s=s, m=round(t["replies"][0] / 60), a=C.md_all(short(a)) if hasattr(C, "md_all") else md_all(short(a)), r=report(f"stage{i + 1}_{KIND[k]}")))
        st.append(dict(h=W.STAGE[i], n=len(on_disk), gh=next(q["dir"] + "/" + f["dir"] for q in FW.TESTS for f in q["folders"] if f["src"] == f"out/{X['out']}/{W_STAGE[i]}"), deps=deps, out=out))
    q = []
    for k in (0, 1):
        said = [[flat(answers[i][k]), C.said(papers(f"stage{i + 1}_{KIND[k]}")[0])] for i in range(3)]; P = []
        for h, t, *cells in W.PTS[k]:
            cells = [(c[0], c[1], c[2] if isinstance(c[2], list) else [(c[2], c[3])]) for c in cells]
            for i, (m, few, Q) in enumerate(cells):
                for quote, where in Q:
                    if flat(quote) not in (said[i][0] if where == W.A else said[i][1]): bad.append((k + 1, h, i + 1, quote, where))
            P.append(dict(h=h, t=t, c=[list(c) for c in cells]))
        WORD = lambda i: ", ".join(f"{n} {w}" for w, n in (("right", sum(p["c"][i][0] == "r" for p in P)), ("in part", sum(p["c"][i][0] == "l" for p in P)), ("not in its files", sum(p["c"][i][0] == "c" for p in P)), ("not seen", sum(p["c"][i][0] == "m" for p in P))) if n)
        q.append(dict(h=W.ASKS[k], typed=typed[k], sum=[WORD(i) for i in range(3)], pts=P))
    also = []
    for d, n_, h, f, s_, quote in getattr(W, "ALSO", []):                       # other cuts of the same files: the answer is shown, without marks
        a = open(f"{RUN}/{d}/reply_1.md", encoding="utf-8").read().split("\n---")[0].strip(); n = sum(len(x) for _, _, x in os.walk(f"{SRC}/{n_}"))
        for x in quote:
            if flat(x) not in flat(a): bad.append(("also", d, x))
        also.append(dict(h=h, n=n, f=f, s=s_, m=round(json.load(open(f"{RUN}/{d}/times.json"))["replies"][0] / 60), a=md_all(short(a)), r=report(d), d=d))
    for b in bad: print("NOT FOUND", b)
    assert not bad, f"{len(bad)} quotes do not stand where the page says"
    readme(st, q, also)
    t = open(f"{here}/stages_template.html", encoding="utf-8").read(); draw = globals()[f"chart_{ex}"]; D = dict(w=dict(W.W, svg=draw(600, 250) + draw(320, 240)), st=st, q=q, also=also, both=importlib.import_module('stages_words').BOTH, ex=[[f"{EX[k]['page']}.html", k == ex, *importlib.import_module(EX[k]["words"]).DOOR] for k in EX]); assert "/*DATA*/{}" in t
    for a, b in dict(W.META, PAGE=X["page"]).items(): t = t.replace("{{" + a + "}}", b)
    f = f"{here}/{X['page']}.html"; open(f, "w", encoding="utf-8").write(t.replace("/*DATA*/{}", C.js(D))); print(os.path.basename(f), os.path.getsize(f) // 1024, "KB,", len(glob.glob(f"{here}/{X['page']}/*")), "pictures,", [x["sum"] for x in q])


def md_all(t):
    """an answer with its tables and quoted lines"""
    out = []
    for b in re.split(r"\n\s*\n", t):
        L = b.strip().split("\n")
        if len(L) > 1 and L[0].startswith("|") and re.match(r"\|[\s:|-]+\|$", L[1].strip()):
            cells = lambda l: [re.sub(r"^<p>|</p>$", "", C.md(c.strip())) if c.strip() else "" for c in l.strip().strip("|").split("|")]
            out.append("<table><tr>" + "".join(f"<th>{c}</th>" for c in cells(L[0])) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in cells(l)) + "</tr>" for l in L[2:]) + "</table>")
        elif all(l.startswith(">") for l in L): out.append("<blockquote>" + "<br>".join(re.sub(r"^<p>|</p>$", "", C.md(l[1:].strip())) for l in L) + "</blockquote>")
        elif L[0].startswith("#"): out.append(f"<h3>{html.escape(L[0].lstrip('# '), quote=False)}</h3>" + (C.md("\n".join(L[1:])) if L[1:] else ""))
        elif b.strip(): out.append(C.md(b))
    return "".join(out)


def readme(st, q, also):
    """README.md beside the runs: input against output, the points with the sentence that earned each mark"""
    md = lambda h: html.unescape(re.sub(r"</?b>", "**", h)); cell = lambda s: s.replace("|", "\\|"); SYM = dict(r="●", l="◐", c="○", m="✕"); L = [f"""# {W.W['h']}

{chr(10).join(md(x) + chr(10) for x in W.W['p'])}

**[Watch it](https://kanonym.github.io/extrurhein/viewer/factory/{X['page']}.html)** · [the three folders](../../out/{X['out']}) · the questions, word for word: [1](question_{KIND[0]}.md), [2](question_{KIND[1]}.md)
"""]
    for k in (0, 1):
        L.append(f"## Output {k + 1}: {W.ASKS[k]}\n\n| Folder | What Claude found | What is missing | Minutes | Word for word |\n|---|---|---|---|---|")
        for i, s in enumerate(st): o = s["out"][k]; d = f"stage{i + 1}_{KIND[k]}"; L.append(f"| **{i + 1} {s['h']}**, [{s['n']} files](../../out/{X['out']}/{W_STAGE[i].replace(' ', '%20')}) | {cell(o['f'])} | {cell(o['s'])} | {o['m']} | [answer]({d}/reply_1.md), [report]({d}/results), [what it opened and ran]({d}/files.csv), [its programs]({d}/programs) |")
        L.append(f"\n{W.W['pts'][1].split('. ')[0]}: [the list](../../out/answer_key/{X['key']}). ● right, ◐ only suspected, only in part, or with a flaw, ○ says that its files do not show it" + (", ✕ does not mention it" if any(c[0] == "m" for x in q for p in x["pts"] for c in p["c"]) else "") + ".\n\n| Point | " + " | ".join(f"{i + 1} {s['h']}" for i, s in enumerate(st)) + " |\n|---|---|---|---|")
        for p in q[k]["pts"]: L.append(f"| **{p['h']}.** {cell(p['t'])} | " + " | ".join(f"{SYM[m]} {cell(few)}<br>" + "<br>".join(f"*“{cell(x)}”*" for x, _ in Q) for m, few, Q in p["c"]) + " |")
        L.append("| **Sum** | " + " | ".join(q[k]["sum"]) + " |\n")
    if also:
        L.append(f"## {W.W['also'][0]}\n\n{md(W.W['also'][1])}\n\n| Folder | What Claude found | | Minutes | Word for word |\n|---|---|---|---|---|"); names = [x[1] for x in W.ALSO]
        for x, n in zip(also, names): L.append(f"| **{x['h']}**, [{x['n']} files](../../out/{X['out']}/{n.replace(' ', '%20')}) | {cell(md(x['f']))} | {cell(md(x['s']))} | {x['m']} | [answer]({x['d']}/reply_1.md), [report]({x['d']}/results), [what it opened and ran]({x['d']}/files.csv), [its programs]({x['d']}/programs) |")
        L.append("")
    L.append(f"## {W.W['out'][0]}\n"); L += [f"- **{h}.** {md(p)}" for h, p in W.W["out"][1]]; L.append(f"\n**{W.W['care'][0]}.** {md(W.W['care'][1])}")
    if hasattr(W, "MORE"): L.append("\n" + W.MORE + "\n" + W.CARE.rstrip())
    L.append(f"\n## What lies here\n\n`stage1_{KIND[0]}` to `stage3_{KIND[1]}`: for each run `reply_1.md` (the answer, word for word), `results/`, `programs/`, `files.csv` and `times.json`, as explained in [the page above](../README.md). {W.W['foot'].split(' Claude for Manufacturing is made')[0]}\n"); open(f"{RUN}/README.md", "w", encoding="utf-8").write("\n".join(L))


if __name__ == "__main__":
    for k in sys.argv[1:] or EX: main(k)
