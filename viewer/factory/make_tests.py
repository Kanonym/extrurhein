"""python3 viewer/factory/make_tests.py  ->  tests.html (the four tests, folder by folder), reports/ (the pages that Claude made, unchanged), and the grid of the four tests on the start page (index.html, made by make_cases.py)
Words: tests_words.py. Answers, steps and seconds: runs/2027-01-02_terminal, as recorded.
Stops if a quoted sentence does not stand in the answer or the page it is said to come from, or if a number of files is not true."""
import glob, html, json, os, re, shutil, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); root = os.path.normpath(f"{here}/../..")
import tests_words as W
RUN = f"{root}/runs/{W.RUN}"

# ---- used on tests.html and on the start page
COLORS = "--r:light-dark(#2f62c4,#3f74d8);--l:light-dark(#a9c4f2,#37589c);--h:light-dark(#a9c4f2,#37589c);--o:light-dark(#c5ccd8,#56648a);--x:light-dark(#c94f00,#d4600f);--l_:light-dark(#dbe6f8,#233a68);--o_:light-dark(#eef0f4,#222d49)"
TILECSS = """.tiles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px 34px}.ce{position:relative;display:flex;flex-direction:column}.pl{font-size:13.5px;line-height:1.25;font-weight:600;color:var(--soft);min-height:21px;padding:0 2px 4px;display:flex;align-items:flex-end}
.ti{flex:1;display:block;border-radius:10px;padding:10px 14px 12px;text-decoration:none;color:var(--ink);line-height:1.32;font-size:15px}.ti:hover{filter:brightness(.96)}.ti b{display:flex;gap:4px 10px;align-items:baseline;justify-content:space-between;font-size:18px;letter-spacing:-.01em;margin-bottom:3px;flex-wrap:wrap}.ti b i{font-style:normal;font-size:13.5px;font-weight:650;letter-spacing:0}.ti[aria-current]{outline:3px solid var(--ink);outline-offset:3px}
.k-r{background:var(--r);color:#fff}.k-x{background:var(--x);color:#fff}.k-l,.k-h{background:var(--l_)}.k-o{background:var(--o_)}a.ti.k-r,a.ti.k-x{color:#fff}
.ar_{position:absolute;left:-28px;top:calc(50% + 2px);width:22px;height:20px}
@media(max-width:999px){.tiles{grid-template-columns:1fr;gap:8px}.ar_{display:none}.pl{min-height:0}.pl:empty{display:none}}"""
TILEJS = """const tiles=(t,cur)=>t.folders.map((f,i)=>`<div class="ce"><span class="pl">${f.plus?'+ '+f.plus:''}</span>${i?'<svg class="ar_" viewBox="0 0 22 20" aria-hidden="true"><path d="M2 10h17M12 3.500l7 6.500-7 6.500" fill="none" stroke="currentColor" stroke-width="2.600" stroke-linecap="round" stroke-linejoin="round"/></svg>':''}<a class="ti k-${f.kind}" href="tests.html#${t.id}-${i+1}"${i===cur?' aria-current="true"':''}><b>${f.n} files<i>${f.word}</i></b>${f.says}</a></div>`).join('');"""
NAV = [("index.html", "All tests"), ("lift.html", "The lift, as a story"), ("factory.html#factory", "The factory"), ("factory.html#departments", "Its departments"), ("index.html#try", "Try it yourself")]
squeeze = lambda s: re.sub(r"\s+", " ", s).strip(); js = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
flat = lambda s: squeeze(html.unescape(re.sub(r"<[^>]+>", " ", s)).replace("**", "").replace("`", "").replace("’", "'").replace("‑", "-")).replace(" .", ".").replace(" ,", ",").lower()


def stands(quotes, *texts):
    """every “...” must stand in the answer or on the page, word for word"""
    T = [flat(t) for t in texts]
    for q in re.findall(r"“(.+?)”", quotes):
        for part in q.split(" ... "): assert any(flat(part).rstrip(".,") in t for t in T), ("these words do not stand there", part)


def answer(t):
    """Claude's answer as it stands in the terminal: headings, lists in lists, tables"""
    f = lambda s: re.sub(r"`(.+?)`", r"<code>\1</code>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s.strip(), quote=False))); L = t.strip().split("\n"); out = []; i = 0
    item = lambda l: re.match(r"(\s*)([-*]|\d+\.)\s+(.*)", l)
    while i < len(L):
        l = L[i]
        if not l.strip(): i += 1; continue
        if re.match(r"#{1,4} ", l): out.append(f"<h3>{f(l.lstrip('# '))}</h3>"); i += 1; continue
        if l.lstrip().startswith("|"):
            T = []
            while i < len(L) and L[i].lstrip().startswith("|"): T.append([f(c) for c in L[i].strip().strip("|").split("|")]); i += 1
            T = [r for r in T if not all(re.fullmatch(r":?-+:?", c) for c in r)]; out.append("<table><tr>" + "".join(f"<th>{c}</th>" for c in T[0]) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in T[1:]) + "</table>"); continue
        if item(l):
            S = []  # open lists: (indent, tag)
            while i < len(L):
                m = item(L[i])
                if not m:
                    if L[i].strip() and len(L[i]) - len(L[i].lstrip()) > S[-1][0]: out.append(" " + f(L[i])); i += 1; continue
                    if not L[i].strip() and i + 1 < len(L) and (item(L[i + 1]) or L[i + 1].startswith("  ")): i += 1; continue
                    break
                d, tag = len(m[1]), "ol" if m[2][0].isdigit() else "ul"
                while S and d < S[-1][0]: out.append(f"</li></{S.pop()[1]}>")
                if not S or d > S[-1][0]: out.append(f"<{tag}{' start=' + m[2][:-1] if tag == 'ol' and m[2] != '1.' else ''}>"); S.append((d, tag))
                else: out.append("</li>")
                out.append("<li>" + f(m[3])); i += 1
            while S: out.append(f"</li></{S.pop()[1]}>")
            continue
        P = []
        while i < len(L) and L[i].strip() and not item(L[i]) and not re.match(r"#{1,4} |\s*\|", L[i]): P.append(L[i]); i += 1
        out.append(f"<p>{f(' '.join(P))}</p>")
    return "".join(out)


def navcss():
    t = open(f"{here}/stages_template.html", encoding="utf-8").read(); a = t.index(".top{display:flex"); b = t.index("\n", a); m = re.search(r"@media\(max-width:999px\)\{.*?(\.top\{flex-wrap:wrap\}.*?\.sw a:nth-child\(3\)\{border-left:0!important\})", t, re.S); return t[a:b] + "\n@media(max-width:999px){" + m[1] + "}"


def grid():
    """what the start page needs of the four tests"""
    return [dict(id=t["id"], name=t["name"], ask=t["ask"], tag=t["tag"], folders=[{k: f[k] for k in ("n", "kind", "word", "plus", "says")} for f in t["folders"]]) for t in W.TESTS]


def main():
    D = []; os.makedirs(f"{here}/reports", exist_ok=True); [os.remove(f) for f in glob.glob(f"{here}/reports/*.html")]
    for t in W.TESTS:
        F = []
        for i, f in enumerate(t["folders"]):
            r = f"{RUN}/{t['id']}_{i + 1}"; run = json.load(open(f"{r}/run.json", encoding="utf-8")); rep = open(f"{r}/report.html", encoding="utf-8").read(); n = sum(len(x) for _, _, x in os.walk(f"{root}/{f['src']}"))
            assert n == f["n"] == sum(d[2] for d in f["deps"]), (t["id"], i + 1, n, f["n"], sum(d[2] for d in f["deps"]))
            stands(f["quote"] + " " + f["sure"] + " " + f["says"] + " " + f["true"] + " " + f.get("help", ""), run["answer"], rep); assert bool(f.get("help")) == (f["kind"] != "r"), (t["id"], i + 1, "help"); texts = " ".join(s[2] for s in run["steps"] if s[1] == "text"); [stands(f"“{x}”", texts, run["answer"]) for _, k, x in f["steps"] if k == "q"]; assert f["steps"][-1][0] <= run["seconds"], (t["id"], i); stands(f["again"][1], open(f"{root}/runs/{f['again'][0]}/reply_1.md", encoding="utf-8").read())
            shutil.copy(f"{r}/report.html", f"{here}/reports/{t['id']}_{i + 1}.html"); old = {d[0]: d[2] for d in t["folders"][i - 1]["deps"]} if i else {}
            deps = [[d, w, k, bool(i) and old.get(d) != k] for d, w, k in f["deps"]]; shot = f.get("shot"); assert not shot or os.path.exists(f"{here}/terminal/{shot[0]}"), shot
            F.append(dict(n=f["n"], kind=f["kind"], word=f["word"], plus=f["plus"], says=f["says"], quote=f["quote"], sure=f["sure"], true=f["true"], help=f.get("help", ""), again=f["again"][1], next=f.get("next", ""), sec=run["seconds"], deps=sorted(deps, key=lambda d: not d[3]), dir=f["dir"], ans=answer(run["answer"]), steps=f["steps"], **(dict(shot=shot) if shot else {})))
        D.append(dict(id=t["id"], name=t["name"], ask=t["ask"], tag=t["tag"], case=t["case"], learn=t["learn"], dir=t["dir"], msg=W.message(t), more=t.get("more"), folders=F))
    for q in W.SIX:
        if q["run"]: shutil.copy(f"{RUN}/{q['run']}/report.html", f"{here}/reports/{q['run']}.html")
    T = open(f"{here}/tests_template.html", encoding="utf-8").read(); nav = '<nav class="sw" aria-label="Pages">' + "".join(f'<a href="{a}">{b}</a>' for a, b in NAV) + "</nav>"
    for mark, val in (("/*TILECOLORS*/", COLORS), ("/*NAVCSS*/", navcss()), ("/*TILECSS*/", TILECSS), ("/*TILEJS*/", TILEJS), ("<!--NAV-->", nav), ("/*FOOT*/", W.FOOT), ("/*DATA*/[]", js(D)), ("/*KINDS*/{}", js(W.MARK))): assert T.count(mark) == 1, mark; T = T.replace(mark, val)
    open(f"{here}/tests.html", "w", encoding="utf-8").write(T); print(f"tests.html {len(T) / 1000:.0f} KB, {sum(len(t['folders']) for t in D)} folders, reports {sum(os.path.getsize(x) for x in glob.glob(here + '/reports/*')) / 1e6:.1f} MB")


if __name__ == "__main__": main()
