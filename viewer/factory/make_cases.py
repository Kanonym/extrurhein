"""python3 viewer/factory/make_cases.py  ->  viewer/factory/index.html and data/case-*.js, the start page "Watch Claude work".
Shows recorded runs (runs/2026-12-30_*): what was opened and run comes from files.csv, printed lines from programs/*.txt, the answer from reply_*.md.
Stops if a quoted line does not stand where the page says it stands."""
import csv, glob, html, json, os, re, shutil, subprocess, sys
from datetime import datetime
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); root = os.path.normpath(f"{here}/../..")
import make_files as MF, case_words as W, make_tests as FOUR, tests_words as FW
from case_steps import CASES
ORDER = ["lift", "holes", "morning", "offers", "inquiry", "folder"]; KEY = dict(lift="LIFT_KEY.md", holes="ANSWER_KEY.md")
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
squeeze = lambda s: re.sub(r"\s+", " ", s).strip(); js = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def raw(path):
    """the text of a file as lines, with a name for each place in it"""
    e = path.rsplit(".", 1)[-1].lower()
    if e == "pdf":
        out = []
        for i, pg in enumerate(subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True).stdout.split("\f")): out += [(f"page {i + 1}", l) for l in pg.split("\n")] + [(f"page {i + 1}", squeeze(pg))]         # and the whole page: a sentence can run over two lines
        return out
    if e == "xlsx":
        from openpyxl import load_workbook
        return [(f"sheet {s.title}, row {r[0].row}", ";".join("" if c.value is None else str(c.value) for c in r)) for s in load_workbook(path) for r in s.iter_rows()]
    if e == "docx":
        import docx; d = docx.Document(path); return [("", p.text) for p in d.paragraphs] + [("a table", ";".join(c.text for c in r.cells)) for t in d.tables for r in t.rows]
    if e == "eml": return [("", l) for l in MF.view(os.path.relpath(path, MF.CO))[0]["m"][4].split("\n")] + [("", x) for x in MF.view(os.path.relpath(path, MF.CO))[0]["m"][:4]]
    b = open(path, "rb").read()
    try: t = b.decode("utf-8")
    except UnicodeDecodeError: t = b.decode("cp1252")
    return [(f"line {i + 1:,}", l) for i, l in enumerate(t.replace("\r\n", "\n").split("\n"))]


def look(path):
    """what the browser shows of a file"""
    p = os.path.relpath(path, MF.CO); v, _ = MF.view(p)
    if "x" in v:                                              # texts: the company writes Windows letters, notes and chats are written in UTF-8
        b = open(path, "rb").read()
        try: v = dict(x=MF.cut(b.decode("utf-8").splitlines(), MF.KEEP.get(p, ()), MF.LINES, 0))
        except UnicodeDecodeError: pass
    if "t" in v and path.endswith(".csv"):
        b = open(path, "rb").read()
        try: v = dict(t=[["", MF.cut([x.split(";") for x in b.decode("utf-8").splitlines()], MF.KEEP.get(p, ()), MF.ROWS)]])
        except UnicodeDecodeError: pass
    return v


def pages(doc, name, most=99):
    """the first pages of a Word file, a web page or a PDF as pictures"""
    import pypdfium2, tempfile
    with tempfile.TemporaryDirectory() as t:
        if doc.endswith(".html"): subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--no-pdf-header-footer", f"--print-to-pdf={t}/x.pdf", f"--user-data-dir={t}/c", "file://" + doc], capture_output=True, check=True, timeout=120)
        elif doc.endswith(".pdf"): shutil.copy(doc, f"{t}/x.pdf")
        else: subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", t, doc], capture_output=True, check=True, timeout=180)
        pdf = pypdfium2.PdfDocument(glob.glob(f"{t}/*.pdf")[0]); out = []
        for i in range(min(most, len(pdf))):
            im = pdf[i].render(scale=1.5).to_pil().convert("RGB"); f = f"{here}/data/{name}-{i + 1}.webp"; im.save(f, "WEBP", quality=58, method=6); out.append(f"data/{name}-{i + 1}.webp")
        return out, len(pdf)


def as_text(f, cid):
    """a Word file or a web page as plain HTML without its form, to read on a phone"""
    from lxml import html as LH, etree
    if f.endswith(".docx"): h = subprocess.run(["pandoc", "-f", "docx", "-t", "html5", "--wrap=none", f], capture_output=True, text=True, check=True).stdout
    else: h = open(f, encoding="utf-8").read()
    d = LH.fromstring(h if f.endswith(".html") else f"<div>{h}</div>"); d = d.find("body") if d.find("body") is not None else d
    for e in list(d.iter()):
        if not isinstance(e.tag, str) or e.tag in ("script", "style", "svg", "head", "colgroup", "button", "input"):
            if e.getparent() is not None: e.drop_tree()
    KEEP = {"h1", "h2", "h3", "h4", "p", "ul", "ol", "li", "table", "thead", "tbody", "tr", "td", "th", "b", "strong", "i", "em", "br", "sup", "div", "img", "code"}
    for e in list(d.iter()):
        if e is d: continue
        a = {k: v for k, v in e.attrib.items() if k in ("colspan", "rowspan")}
        if e.tag == "img":
            p = [x for x in glob.glob(f"{here}/data/case-{cid}-chart*.webp")]
            if not p or "chart" not in (e.get("alt", "") + "chart"): e.drop_tree(); continue
            a = dict(src="data/" + os.path.basename(p[0]), alt="A chart drawn by Claude")
        if e.tag not in KEEP: e.drop_tag(); continue
        e.attrib.clear(); e.attrib.update(a)
    t = "".join([d.text or ""] + [LH.tostring(x, encoding="unicode") for x in d]); t = re.sub(r"\s+", " ", t); t = t.replace("<div>", "").replace("</div>", "<br>")          # a box of its own becomes a line of its own
    t = re.sub(r"(<br/?>\s*)+(?=</|<(?:p|h\d|table|thead|tbody|ul|ol|tr|td|th|li)\b)", "", re.sub(r"(<br/?>\s*){2,}", "<br>", t)); return re.sub(r"<(p|li|h\d)>\s*</\1>", "", t).strip()


def said(f):
    """the words of a document that a run wrote, without its form"""
    if f.endswith(".docx"):
        import zipfile; x = zipfile.ZipFile(f).read("word/document.xml").decode("utf-8"); t = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</w:p>|<w:br/>|<w:tab/>", " ", x)))
    elif f.endswith(".pdf"): t = subprocess.run(["pdftotext", f, "-"], capture_output=True, text=True, check=True).stdout
    else:
        t = open(f, encoding="utf-8").read()
        if f.endswith(".html"): t = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</(?:p|li|td|th|tr|h\d|div)>", " ", re.sub(r"<(style|script).*?</\1>|<sup.*?</sup>", "", t, flags=re.S))))
    return squeeze(t.replace("’", "'").replace("‑", "-").replace("**", ""))


def md(t):
    """the little Markdown that answers use"""
    out, ul, kind = [], [], ["ul"]
    def flush():
        if ul: out.append(f"<{kind[0]}>" + "".join(f"<li>{x}</li>" for x in ul) + f"</{kind[0]}>"); ul.clear()
    fmt = lambda s: re.sub(r"`(.+?)`", r"\1", re.sub(r"(?<!\*)\*(?!\*)(.+?)\*", r"<i>\1</i>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s, quote=False))))
    for b in re.split(r"\n\s*\n", t.strip()):
        L = b.split("\n"); para = []
        for l in L:
            m = re.match(r"\s*(?:[-*]|\d+\.)\s+(.*)", l)
            if m:
                if para: flush(); out.append(f"<p>{fmt(' '.join(para))}</p>"); para = []
                kind[0] = "ol" if re.match(r"\s*\d", l) else "ul"; ul.append(m[1] and fmt(m[1]))
            else: flush(); para.append(l.strip())
        if para: out.append(f"<p>{fmt(' '.join(para))}</p>")
        flush()
    return "".join(out)


def plain(h):
    """the words of the page as Markdown, for the README of a recording"""
    h = re.sub(r'<p class="kl">.*?</p>|<details.*?</details>|<a class="bt".*?</a>|<button.*?</button>', "", h, flags=re.S); h = re.sub(r"</?b>", "**", h); h = re.sub(r"<li>(.*?)</li>", r"\n- \1", h); h = re.sub(r'<span class="big">(.*?)</span>', r"**\1** ", h); h = re.sub(r"</p>\s*<p[^>]*>", "\n\n", h)
    return html.unescape(re.sub(r"<[^>]+>", "", h)).strip()


def readme(c, S, n):
    """runs/<run>/README.md: the recording as a table, minute by minute, with the words of the page"""
    clock = lambda s: f"{s // 60}:{s % 60:02d}"; T = []; cell = lambda x: plain(x).replace("|", "\\|").replace("\n", " "); site = "https://kanonym.github.io/extrurhein/viewer/factory/index.html#" + c["id"]
    for o in S:
        if o.get("more") or o.get("gap"): T.append(f"| | *{o['gap'][0] if o.get('gap') else ''}{' minutes' * bool(o.get('gap'))}{' and ' * bool(o.get('gap') and o.get('more'))}{str(o['more']) + ' more command' + 's' * (o['more'] != 1) if o.get('more') else ''}, see `files.csv`* | | |")
        did = f"{o['who']}: \"{o['say']}\"" if "say" in o else {"skill": "skill ", "reads": "reads "}.get(o.get("k"), "") + (f"`{o['cmd']}`" if o.get("cmd") else "answers and stops" if o.get("an") else "")
        out = o["cl"]["h"] + "".join(f"<br>**{a}** {b}" for a, b, *_ in o["cl"].get("w", [])) if "cl" in o else f"writes {o['sv']}" if o.get("sv") else "the answer" if o.get("k") == "answer" else ""
        T.append(f"| {clock(o['t'])} | {cell(o.get('no', ''))} | {cell(did)} | {cell(out).replace(' ** ', ' ')} |" if "<br>" not in out else f"| {clock(o['t'])} | {cell(o.get('no', ''))} | {cell(did)} | {out} |")
    a = {x["h"]: x["b"] for x in c["after"]}; P_ = "".join(f"{i + 1}. {x[0][1:] + ' **Not found.**' if x[0][0] == '-' else x[0] + '<br>*“' + x[1] + '”* (' + c['where'](x[2]) + ')'}\n" for i, x in enumerate(c["pts"]))
    web_ = [f for f in sorted(os.listdir(f"{root}/runs/{c['run']}/results")) if f.endswith(".html")]; web_ = "".join(f" ([{f}](https://kanonym.github.io/extrurhein/runs/{c['run']}/results/{f}) as a page)" for f in web_)
    src = f"../../{c['src']}"; two = " and `reply_2.md`" if c.get("reply") == 2 else ""
    open(f"{root}/runs/{c['run']}/README.md", "w", encoding="utf-8").write(f"""# {c['ask']}

{c['who']}. {c['when']}. {n} files, {c['min']} minutes, Claude Opus 5.6 with the plugin Claude for Manufacturing 1.0.3, recorded on 30 December 2026.

{c['about']}

**[Watch it]({site})** · [the folder](../../tests/{FW.SIX_DIR}/{next(q['dir'] for q in FW.SIX if q['id'] == c['id'])}) · [the question, word for word](typed.md) · the answer: `reply_1.md`{two} · [its documents](results){web_}

| Minute | What it was after | What it did | What came out |
|---|---|---|---|
""" + "\n".join(T) + f"""

The words in the second and fourth column are ours. The table shows {c['shown'][0]} of its {c['shown'][1]} commands. All of them, and every file of the folder that it opened, stand in `files.csv` with the seconds since the question (`<<'EOF' ...` marks a text typed into the command, mostly a program); its programs and what they printed are in `programs`. A file can change without a command: Claude also has a tool of its own to write files. A program that ran more than once is here with its last printout. The small program watched the folder only. Which skill and which pages of the plugin it read, it told us afterwards: `typed.md`. `times.json`: the start and the second of each answer.

## Was it right?

{plain(a['Was it right?']).replace('So open the list: below', 'Below')}

The list, as we wrote it: [`{KEY.get(c['id'], 'CASES_KEY.md')}`](../../out/answer_key/{KEY.get(c['id'], 'CASES_KEY.md')})

{P_}
## Where it is weak

{plain(a['Where it is weak'])}

## What people still do

{plain(a['What people still do'])}
""")


def build(c):
    R = f"{root}/runs/{c['run']}"; F = f"{root}/{c['src']}"; MF.CO = F; MF.KEEP = {}
    log = list(csv.DictReader(open(f"{R}/files.csv", encoding="utf-8"), delimiter=";")); T = json.load(open(f"{R}/times.json"))
    paths = []; groups = []; en = {}; frm = []
    everything = {os.path.relpath(os.path.join(r, f), F) for r, _, fs in os.walk(F) for f in fs}
    for name, by, pats, *more in c["groups"]:
        L = sorted(p for p in everything if any(glob.fnmatch.fnmatch(p, q) for q in pats) and p not in paths); assert L, (c["id"], name); groups.append(dict(n=name, en=by, f=[len(paths) + i for i in range(len(L))], sq=1 if more else 0)); paths += L; frm += [by] * len(L)
    assert set(paths) == everything, (c["id"], sorted(everything - set(paths))[:5]); idx = {p: i for i, p in enumerate(paths)}
    def one(p):
        got = [q for q in paths if q == p or glob.fnmatch.fnmatch(q, p)]; assert got, (c["id"], p); return got
    for p, t in c["en"].items():
        for q in one(p): en.setdefault(idx[q], t)
    opened = {}                                                  # file -> seconds at which it was opened
    for r in log:
        if r["what"] == "opens" and r["detail"] in idx: opened.setdefault(r["detail"], []).append(int(r["seconds"]))
    txt = {}
    def lines(p):
        if p not in txt: txt[p] = raw(f"{F}/{p}")
        return txt[p]
    def where(p, words):
        part = [squeeze(x) for x in words.split(" ... ")]              # "a ... b": both stand in the same line, in this order
        def fits(l):
            i = 0; l = squeeze(l)
            for x in part:
                i = l.find(x, i)
                if i < 0: return False
                i += len(x)
            return True
        hit = [(a, l) for a, l in lines(p) if fits(l)]; assert hit, (c["id"], p, words); MF.KEEP.setdefault(p, []).append(hit[0][1] if len(part) > 1 else words); return hit[0][0]
    # ---- steps
    S, code = [], {}
    def prog(n):
        k = n.replace(".", "_")
        if k not in code: s = open(f"{R}/programs/{n}", encoding="utf-8").read(); code[k] = dict(n=n, w="a program written by Claude" if n.endswith(".py") else "printed by the program", t=s if len(s) < 60000 else s[:60000] + "\n... (the rest is in runs/)")
        return k
    last = -1; ran = [(int(r["seconds"]), r["detail"]) for r in log if r["what"] == "runs"]; used = set()
    for s in c["steps"]:
        t = s["t"]; assert t >= last, (c["id"], s); last = t; o = dict(t=t)
        if "cmd" in s: o["cmd"] = s["cmd"]
        if s.get("k"): o["k"] = s["k"]
        if "f" in s:
            L = [q for p in s["f"] for q in one(p)]; o["f"] = [idx[q] for q in L]
            for q in L: assert any(t - s.get("tol", 40) <= x <= t + s.get("tol", 40) for x in opened.get(q, [])), (c["id"], "not opened at that time", q, t, opened.get(q))
        if "say" in s: assert squeeze(s["say"]) in squeeze(open(f"{R}/typed.md", encoding="utf-8").read()), (c["id"], s["say"]); assert t in range(T["replies"][0], T["replies"][0] + 3); o["say"], o["who"] = s["say"], s["who"]          # a second message of the person
        for k in ("op", "sv", "no", "an"):
            if k in s: o[k] = s[k]
        if "prog" in s: o["src"] = prog(s["prog"])
        if "cmd" in s and not s.get("k"):                         # the command has to stand in the recording, at that time
            near = [r["detail"] for r in log if r["what"] == "runs" and abs(int(r["seconds"]) - t) <= 45]; new_ = [r["detail"] for r in log if r["what"] == "saves" and abs(int(r["seconds"]) - t) <= 45]; P_ = re.findall(r"[\w-]+\.(?:py|js)", s["cmd"])
            for w in P_: assert any(w in x for x in near) or f"programs/{w[:-3]}.txt" in new_, (c["id"], t, "this program did not run then", w)
            if not P_: assert any(s["cmd"].split()[0] in x for x in near), (c["id"], t, "this command did not run then", s["cmd"])
            hit = [(abs(x - t), j) for j, (x, d) in enumerate(ran) if abs(x - t) <= 45 and any(w in d for w in P_ or [s["cmd"].split()[0]])] or [(abs(x - t), j) for j, (x, d) in enumerate(ran) if abs(x - t) <= 45]; used |= {j for a, j in hit if a == min(hit)[0]}
        printed = s.get("from")
        if "out" in s:
            def of(l):                                              # the name of the file in which a shown line stands, "" for what a program printed
                for q in ([printed] if isinstance(printed, str) else printed):
                    if os.path.exists(f"{R}/programs/{q}"):
                        if all(z in squeeze(open(f"{R}/programs/{q}", encoding="utf-8").read()) for z in map(squeeze, l.split(" ... "))): return ""
                    elif q.startswith("reply_"): return ""
                    elif any(squeeze(l) in squeeze(y) for _, y in lines(q)) or squeeze(l) in squeeze(" ".join(y for _, y in lines(q))): return os.path.basename(q)
                raise AssertionError((c["id"], printed, l))
            body = " ".join(squeeze(open(f"{R}/{q}", encoding="utf-8").read().replace("**", "") if q.startswith("reply_") else open(f"{R}/programs/{q}", encoding="utf-8").read() if os.path.exists(f"{R}/programs/{q}") else " ".join(l for _, l in lines(q))) for q in ([printed] if isinstance(printed, str) else printed))
            o["out"] = []; now_ = ""
            for x in s["out"]:
                l, e, h = (x, None, 0) if isinstance(x, str) else (*x, 0)[:3] if len(x) < 3 else x
                if l == "...": o["out"].append(dict(t="...", c=1)); continue
                if " ... " in l:                                       # words left out in the middle of one line
                    P_ = [squeeze(z) for z in l.split(" ... ")]; assert any(all(z in q for z in P_) and [q.index(z) for z in P_] == sorted(q.index(z) for z in P_) for q in map(squeeze, open(f"{R}/programs/{printed}", encoding="utf-8").read().split("\n"))), (c["id"], printed, l)
                else: assert squeeze(l) in body, (c["id"], printed, l)
                o["out"].append({k: v for k, v in dict(t=l, e=e, h=h).items() if v}); f_ = of(l)
                if f_ != now_: o["out"][-1]["f"] = f_ or "printed by the program"; now_ = f_
            if isinstance(printed, str) and os.path.exists(f"{R}/programs/{printed}"): o["all"] = prog(printed)
        if "cl" in s:
            for p, w in s["cl"].get("chk", []):
                if p in idx: where(p, w)
                else: assert squeeze(w) in squeeze(open(f"{R}/{p}", encoding="utf-8").read().replace("**", "") if p.startswith("reply_") else open(f"{R}/programs/{p}", encoding="utf-8").read()), (c["id"], p, w)
            assert s["cl"].get("chk"), (c["id"], "a finding needs a check", s["cl"]["h"]); o["cl"] = {k: v for k, v in s["cl"].items() if k != "chk"}
            if s["cl"].get("pic"):                                # a picture that the run drew itself
                from PIL import Image; f_ = f"case-{c['id']}-{s['cl']['pic'].rsplit('.', 1)[0]}.webp"; Image.open(f"{R}/programs/{s['cl']['pic']}").convert("RGB").save(f"{here}/data/{f_}", "WEBP", quality=72, method=6); o["cl"]["pic"] = f"data/{f_}"
        if "m" in s: o["m"] = s["m"]
        S.append(o)
    end = T["replies"][c.get("reply", 1) - 1]; assert end >= last, (end, last); S.append(dict(t=end, k="answer", cmd="", no=c.get("last", "The answer is ready.")))
    if c.get("lastm"): S[-1]["m"] = c["lastm"]
    seen1 = {}                                                   # every file, not only the ones of the steps shown: when was it opened first?
    for q, x in opened.items(): seen1[idx[q]] = min(x)
    rest_ = [x for j, (x, _) in enumerate(ran) if j not in used]; c["shown"] = (len(used), len(ran)); seen_ = set(); before = 0
    for k, o in enumerate(S):                                    # files that no step names: they count from the moment they were opened, unless one of the next steps shows them
        soon = {i for q in S[k + 1:] if q["t"] <= o["t"] + 45 for i in q.get("f", ())}; seen_ |= set(o.get("f", ()))
        rest = [i for i, x in sorted(seen1.items()) if i not in seen_ and (o is S[-1] or x <= o["t"] and i not in soon)]; seen_ |= set(rest)
        if rest: o["w"] = rest
        n = sum(before <= x < o["t"] for x in rest_)
        if n: o["more"] = n
        if o["t"] - before > 240: o["gap"] = [round((o["t"] - before) / 60)]
        before = o["t"]
    # ---- the answer and where it comes from
    t = open(f"{R}/reply_{c.get('reply', 1)}.md", encoding="utf-8").read().split("\n---")[0].strip(); rep = md(re.sub(r"/srv/cases/\w+/\w+/", "", t))          # without the name of the test machine's folder
    for words, k in c["marks"]:
        assert rep.count(words) == 1, (c["id"], "mark", words, rep.count(words)); first, _, lastw = words.rpartition(" "); rep = rep.replace(words, f'{first} <span class="nb">{lastw}<sup><a href="#" data-n="{k}" aria-label="Where line {k} comes from">{k}</a></sup></span>')
    for p in c["proofs"]: assert p["k"] in ("read", "counted", "concluded", "open") and all(seen1[idx[one(f)[0]]] <= S[p["i"]]["t"] + 40 for f, *_ in p["l"]), (c["id"], "a file of this proof was opened later than the step it names", p["s"], [(f, seen1[idx[one(f)[0]]]) for f, *_ in p["l"]])
    P = [dict(s=p["s"], k=p["k"], i=p["i"], l=[{k: v for k, v in dict(f=idx[one(f)[0]], at=where(one(f)[0], w), t=w, e=e).items() if v or k == "f"} for f, w, e in p["l"]]) for p in c["proofs"]]; assert {k for _, k in c["marks"]} <= set(range(1, len(P) + 1))
    # ---- files as the browser shows them
    show = set(range(len(paths))) if len(paths) <= 45 else {i for i in range(len(paths)) if not any(g["sq"] and i in g["f"] for g in groups)} | {idx[p] for p in MF.KEEP} | {i for g in groups if g["sq"] for i in g["f"][:4]}
    rows, lines_ = MF.ROWS, MF.LINES; MF.ROWS, MF.LINES = 150, 150          # these folders are small: show more of each file than in the big factory
    view = [look(f"{F}/{p}") if i in show else dict(x=[l for _, l in raw(f"{F}/{p}") if l.strip()][:-1]) if p.endswith(".pdf") else None for i, p in enumerate(paths)]; MF.ROWS, MF.LINES = rows, lines_
    made = []
    for m in c["made"]:
        f = f"{R}/results/{m['f']}"; assert os.path.exists(f), f; MF.CO = f"{R}/results"; MF.KEEP = {}
        if f.endswith((".docx", ".html", ".pdf")): im, n = pages(f, f"case-{c['id']}-{m['id']}", m.get("pages", 99)); v = dict(i=im, **(dict(more=n - len(im)) if n > len(im) else {}))
        else: v = look(f)
        if f.endswith((".docx", ".html")): v["h"] = as_text(f, c["id"])
        made.append(dict(id=m["id"], n=m["f"], v=v))
    assert len(c["pts"]) == 10 and str(10 - sum(x[0][0] == "-" for x in c["pts"])) + " of 10" in c["after"][0]["b"], c["id"]
    doc_ = {"a": said(f"{R}/reply_{c.get('reply', 1)}.md"), **{m["id"]: said(f"{R}/results/{m['f']}") for m in c["made"] if any(len(x) > 2 and x[2] == m["id"] for x in c["pts"])}}; name_ = {m["id"]: m["f"] for m in c["made"]}
    c["where"] = lambda k: "the answer" if k == "a" else name_[k]
    for x in c["pts"]: assert x[0][0] == "-" or all(squeeze(z) in doc_[x[2]] for z in x[1].split(" ... ")), (c["id"], "these words do not stand there", x)
    c["after"][0]["b"] += '<details class="pt"><summary>The ten points, and what earned them</summary><ol>' + "".join(f'<li class="x">{x[0][1:]}</li>' if x[0][0] == "-" else f"<li>{x[0]}<q>{html.escape(x[1], quote=False)}</q><small>{'the answer' if x[2] == 'a' else 'its document'}</small></li>" for x in c["pts"]) + "</ol></details>" + f'<p class="kl"><a href="https://github.com/Kanonym/extrurhein/blob/main/out/answer_key/{KEY.get(c["id"], "CASES_KEY.md")}">The list, as we wrote it</a></p>'
    d = dict(folder=c["folder"], typed=c["typed"], groups=groups, paths=paths, en=en, **{"from": frm}, steps=S, code=code, made=made, reply=rep, **(dict(rn=c["rn"]) if c.get("rn") else {}), proofs=P, view=view, after=c["after"])
    typed = open(f"{R}/typed.md", encoding="utf-8").read(); assert all(squeeze(x) in squeeze(typed) for x in c["typed"].split("\n") if x and x != "[...]"), c["typed"]
    d["shown"], d["run"] = c["shown"], c["run"]; out = f"CASE_({js(c['id'])},{js(d)});\n"; open(f"{here}/data/case-{c['id']}.js", "w", encoding="utf-8").write(out)
    day = re.search(r"Day in the story: (.+?, \d+ \w+ 2026, \d\d:\d\d)\.", typed); assert day, c["id"]; c["day"] = f"Today is {day[1]}.\n\n"; c["say2"] = next((o["say"] for o in S if "say" in o), "")
    c["files"], c["min"] = len(paths), round(end / 60); readme(c, S, len(paths)); return len(out), len(opened), len(S)


def main():
    os.makedirs(f"{here}/data", exist_ok=True)
    for f in glob.glob(f"{here}/data/case-*"): os.remove(f)
    CASES.sort(key=lambda c: ORDER.index(c["id"]))
    for c in CASES: print(c["id"], *build(c))
    M = [c["min"] for c in CASES]; F = dict(least=min(M), most=max(M), shown=sum(1 for *_, k in W.PAGE["skills"] if k)); num = ["no", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]; F["shown"] = num[sum(1 for *_, k in W.PAGE["skills"] if k and set(k) & {c["id"] for c in CASES})]; F["n"] = num[len(CASES)]
    put = lambda s: re.sub(r"\{(\w+)\}", lambda m: str(F[m[1]]), s)
    def deep(x): return put(x) if isinstance(x, str) else [deep(y) for y in x] if isinstance(x, (list, tuple)) else x
    page = {k: deep(v) for k, v in W.PAGE.items()}
    ids = {c["id"] for c in CASES}; page["skills"] = [[a, b, [k for k in c if k in ids] or None if c else None] for a, b, c in page["skills"]]
    t = open(f"{here}/cases_template.html", encoding="utf-8").read(); src = open(f"{here}/template.html", encoding="utf-8").read()
    a = src.index("// ============ projection and simple solids"); b = src.index("// ============ the product, seen on the floor"); draw = src[a:b]; draw = "\n".join(l for l in draw.split("\n") if not l.startswith(("const lamp=", "const at=(")))
    from lift_words import STEPS; old = [s["u"] for s in STEPS if s.get("u") and s["u"] != "start"]
    cards = [dict(id=c["id"], tab=c["tab"], who=c["who"], when=c["when"], ask=c["ask"], kind=c["kind"], about=c["about"], typed=c["typed"], zip=re.search(r"START/([\w.-]+)", c["after"][-1]["b"])[1], pic=c["pic"], files=c["files"], min=c["min"], day=c["day"], say2=c["say2"], gh=FW.SIX_DIR + "/" + next(q["dir"] for q in FW.SIX if q["id"] == c["id"])) for c in CASES]
    for mark, val in (("/*CASES*/[]", js(cards)), ("/*WORDS*/{}", js(page)), ("/*OLD*/[]", js(old)), ("/*DRAW*/", draw), ("/*TESTS*/[]", js([dict(x, dir=y["dir"]) for x, y in zip(FOUR.grid(), FW.TESTS)])), ("/*TILECOLORS*/", FOUR.COLORS), ("/*TILECSS*/", FOUR.TILECSS), ("/*TILEJS*/", FOUR.TILEJS)): assert t.count(mark) == 1, mark; t = t.replace(mark, val)
    open(f"{here}/index.html", "w", encoding="utf-8").write(t); print(f"index.html {len(t) / 1000:.0f} KB,", len(CASES), "cases")


if __name__ == "__main__":
    import logging; logging.disable(logging.WARNING); main()
