"""python3 tools/all_tests.py  ->  images/all_tests.svg (the overview on top of the README) and images/preview_tests.png (1200 x 627, shown when somebody shares the page)
The same words as on the website: viewer/factory/tests_words.py. Needs playwright for the preview."""
import html, os, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path[:0] = [f"{ROOT}/viewer/factory"]
import tests_words as WORDS
NAVY, GREY, LINE, ORANGE, BLUE, PALE = "#1c2742", "#59647a", "#d6dae2", "#c94f00", "#2f62c4", "#dbe6f8"; esc = html.escape
W = 1600; X0, CW, GAP, TOP, RH = 372, 264, 40, 190, 196; H = TOP + RH * len(WORDS.TESTS) + 86; o = []; a = o.append
FILL = dict(r=(BLUE, "#fff"), l=(PALE, NAVY), h=(PALE, NAVY), x=(ORANGE, "#fff"), o=("#eef0f4", NAVY))


def text(x, y, s, size=18, color=NAVY, w=400, anchor="start"): a(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{color}" text-anchor="{anchor}">{esc(s)}</text>')


def wrap(s, n):
    L = [""]
    for x in s.split():
        if len(L[-1]) + len(x) + 1 > n and L[-1]: L.append("")
        L[-1] = (L[-1] + " " + x).strip()
    return L


a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Inter,-apple-system,Helvetica,Arial,sans-serif">\n<rect width="{W}" height="{H}" fill="#fff"/>')
text(52, 78, "Four faults in one factory. Does Claude find the cause?", 40, NAVY, 700)
text(52, 116, "Each time the folder grows, and a new Claude is asked. Invented factory, real answers of Claude Code with the plugin Claude for Manufacturing.", 20, GREY)
for i, t in enumerate(WORDS.TESTS):
    y = TOP + i * RH; a(f'<path d="M52 {y - 26}H{W - 52}" stroke="{NAVY if i == 0 else LINE}" stroke-width="{2 if i == 0 else 1}"/>'); ask = wrap(t["ask"], 30)
    text(52, y + 18, t["name"], 24, NAVY, 700); [text(52, y + 48 + j * 24, l, 18, GREY) for j, l in enumerate(ask)]
    if t["tag"]: text(52, y + 54 + 24 * len(ask), t["tag"], 18, ORANGE, 700)
    for k, f in enumerate(t["folders"]):
        x = X0 + k * (CW + GAP); bg, c = FILL[f["kind"]]; a(f'<rect x="{x}" y="{y}" width="{CW}" height="{RH - 52}" rx="10" fill="{bg}"/>'); says = wrap(f["says"], 27); assert len(says) <= 3 and len(f["plus"]) < 40, (t["id"], k, says, f["plus"])
        text(x + 18, y + 34, f"{f['n']} files", 22, c, 700); text(x + CW - 18, y + 33, f["word"], 15, c, 600, "end"); [text(x + 18, y + 64 + j * 23, l, 17.5, c) for j, l in enumerate(says)]
        if k: a(f'<g fill="none" stroke="{NAVY}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M{x - 31} {y + 72}h20m-8-8l8 8-8 8"/></g>')
        if f["plus"]: text(x + 2, y - 8, "+ " + f["plus"], 15, GREY, 600)
y = TOP + RH * len(WORDS.TESTS) - 26; a(f'<path d="M52 {y}H{W - 52}" stroke="{NAVY}" stroke-width="2"/>')
text(52, y + 44, "Not the number of files decides, but whether the right one is among them, and whether what stands in it is true.", 22, NAVY, 700)
text(52, y + 74, "Right: names the true cause as at least very likely. Half right: the right place, not the reason. Every folder was asked twice, with the same result. Factory, files and faults are invented.", 16, GREY); a("</svg>")
svg = "\n".join(o); assert "TODO" not in svg; open(f"{ROOT}/images/all_tests.svg", "w", encoding="utf-8").write(svg)
# the preview: only the squares and the words that can be read small
from playwright.sync_api import sync_playwright
col = dict(r=BLUE, l="#a9c4f2", h="#a9c4f2", x=ORANGE, o="#c5ccd8"); inv = dict(r="#fff", x="#fff")
rows = "".join(f"""<div class="r"><div><b>{t['name']}</b><span>{esc(t['tag'] or t['ask'])}</span></div>{''.join(f'<i style="background:{col[f["kind"]]};color:{inv.get(f["kind"], NAVY)}"><b>{f["n"]} files</b>{f["word"]}</i>' for f in t['folders'])}</div>""" for t in WORDS.TESTS)
page = f"""<style>@font-face{{font-family:Inter;src:url(file://{ROOT}/viewer/factory/font/inter.woff2);font-weight:100 900}}body{{margin:0;width:1200px;height:627px;box-sizing:border-box;padding:38px 52px;font-family:Inter;color:{NAVY};background:#fff}}h1{{font-size:47px;letter-spacing:-.025em;margin:0 0 20px;line-height:1.05}}.r{{display:grid;grid-template-columns:300px repeat(4,1fr);gap:12px;border-top:2px solid {LINE};padding:11px 0}}.r div b{{display:block;font-size:27px}}.r div span{{font-size:20px;color:{GREY}}}i{{font-style:normal;border-radius:10px;padding:11px 14px;font-size:20px;height:62px}}i b{{display:block;font-size:25px}}p{{position:absolute;left:52px;bottom:26px;margin:0;font-size:20px;color:{GREY}}}</style><h1>Four faults in one factory.<br>Does Claude find the cause?</h1>{rows}"""
tmp = f"{ROOT}/images/_preview.html"; open(tmp, "w", encoding="utf-8").write(page)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"]); p = b.new_page(viewport=dict(width=1200, height=627)); p.goto("file://" + tmp); p.wait_for_timeout(500); p.screenshot(path=f"{ROOT}/images/preview_tests.png"); b.close()
os.remove(tmp); print("images/all_tests.svg, images/preview_tests.png", os.path.getsize(f"{ROOT}/images/preview_tests.png") // 1000, "KB")
