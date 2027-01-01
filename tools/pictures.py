"""python3 tools/pictures.py  ->  images/: the pictures of the README and the preview that appears when somebody shares the link. Needs playwright and Pillow; CHROME=/path/to/chrome if needed.

factory.png           the start page with its six questions
watch.gif             one case, step by step: folder, terminal, answer, the line behind it
preview.png           1200 x 627, for links to the page
two_ways.png, preview_two_ways.png    the page "Two ways to start"
three_folders.svg, preview_stages.png come from tools/three_folders.py
"""
import io, os, pathlib
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parents[1]; V = (ROOT / "viewer/factory").as_uri(); I = ROOT / "images"


def small(png, path, colors=128):
    Image.open(io.BytesIO(png)).convert("RGB").quantize(colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"])
    p = b.new_page(viewport=dict(width=1366, height=768)); p.goto(f"{V}/index.html"); p.wait_for_timeout(900); small(p.screenshot(), I / "factory.png")
    # one case as a film of single pictures
    p = b.new_page(viewport=dict(width=1180, height=700), reduced_motion="reduce"); p.goto(f"{V}/index.html#lift"); p.wait_for_selector("#play"); p.wait_for_timeout(500)
    F = []; box = p.locator(".win").bounding_box(); clip = dict(x=box["x"] - 8, y=box["y"] - 8, width=box["width"] + 16, height=box["height"] + 16)
    def shot(ms): F.append((Image.open(io.BytesIO(p.screenshot(clip=clip))).convert("RGB"), ms))
    shot(3200); n = p.locator("#tl button").count()
    for i in range(n):
        p.evaluate(f"document.querySelector('[data-go=\"{i}\"]').click()"); p.wait_for_timeout(120)
        if i in (0, 3, 5, 9): continue                                        # a short film
        shot(5000 if i == n - 1 else 4000)
    p.click(".pf>li:nth-child(2)>button"); p.wait_for_timeout(200); p.evaluate("(e=>e.scrollTop=e.scrollHeight)(document.querySelector('#out'))"); shot(5000)
    p.click(".pf>li:nth-child(2) [data-o] >> nth=-1"); p.wait_for_timeout(300); shot(5500)
    pal = Image.new("RGB", (F[0][0].width, F[0][0].height * 3)); [pal.paste(F[k][0], (0, j * F[0][0].height)) for j, k in enumerate((1, len(F) // 2, len(F) - 2))]; pal = pal.quantize(96, method=Image.Quantize.MEDIANCUT)
    Q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f, _ in F]; Q[0].save(I / "watch.gif", save_all=True, append_images=Q[1:], duration=[m for _, m in F], loop=0, optimize=False, disposal=1)
    # the preview
    p = b.new_page(viewport=dict(width=1200, height=627), reduced_motion="reduce"); p.goto(f"{V}/index.html#lift"); p.wait_for_selector("#play"); p.evaluate("document.querySelector('[data-go=\"7\"]').click()"); p.wait_for_timeout(300)
    p.add_style_tag(content="#m>.top,header,.tabs,.after,.foot,.ctl{display:none!important}.win{height:470px!important;grid-template-rows:minmax(0,1fr)!important}"); p.evaluate("document.querySelector('#case').insertAdjacentHTML('beforebegin','<div style=\"font:760 41px/1.1 Inter;letter-spacing:-.022em;margin:14px 0 20px\">Six questions from one factory.<br>Watch where Claude\\'s answers come from.</div>')"); p.wait_for_timeout(300); small(p.screenshot(), I / "preview.png")
    p = b.new_page(viewport=dict(width=1280, height=800)); p.goto(f"{V}/two_ways.html#2"); p.wait_for_timeout(1800); r = p.evaluate("(()=>{const l=document.querySelector('.lanes').getBoundingClientRect(),s=document.querySelector('.steps').getBoundingClientRect();return[s.top,l.bottom]})()"); small(p.screenshot(clip=dict(x=0, y=r[0] - 6, width=1280, height=r[1] - r[0] + 16)), I / "two_ways.png")
    b.close()
for f in sorted(x for x in I.iterdir() if x.suffix != ".svg"): print(f.name, round(f.stat().st_size / 1000), "KB", Image.open(f).size, getattr(Image.open(f), "n_frames", 1))
