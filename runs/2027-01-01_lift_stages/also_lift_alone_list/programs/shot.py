import sys, pathlib
import os
from playwright.sync_api import sync_playwright
os.makedirs("tmp", exist_ok=True)
src = pathlib.Path("/srv/desk/h/Factory_files/results/Lift_report_2026-11-24.html").as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for name, w, scheme in (("light", 1100, "light"), ("dark", 1100, "dark"), ("phone", 390, "light")):
        c = b.new_context(viewport={"width": w, "height": 900}, color_scheme=scheme)
        pg = c.new_page(); reqs = []
        pg.on("request", lambda r: reqs.append(r.url))
        pg.goto(src)
        pg.screenshot(path=f"tmp/{name}.png", full_page=True)
        print(name, "height", pg.evaluate("document.documentElement.scrollHeight"), "sideways scroll:", pg.evaluate("document.documentElement.scrollWidth > window.innerWidth"), "requests:", len(reqs), [u for u in reqs if not u.startswith("file:")])
        c.close()
    b.close()
