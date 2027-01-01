#!/usr/bin/env python3
"""Pictures of the report for a check by eye (light, dark, phone, print) and a test for sideways overflow.
Run: python3 05_preview.py | tee 05_preview.txt"""
import os
import pathlib
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).resolve().parent
R = next(pathlib.Path("/srv/desk/m/Factory_files/results").glob("*.html"))
(H / "preview" / "tmp").mkdir(parents=True, exist_ok=True)
os.environ["TMPDIR"] = str(H / "preview" / "tmp")              # the browser's short-lived files stay in this folder
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for name, w, scheme in (("light", 1000, "light"), ("dark", 1000, "dark"), ("phone", 390, "light")):
        pg = b.new_page(viewport={"width": w, "height": 900}, color_scheme=scheme)
        reqs = []
        pg.on("request", lambda r: reqs.append(r.url))
        pg.goto(R.as_uri())
        sw = pg.evaluate("document.documentElement.scrollWidth")
        hgt = pg.evaluate("document.documentElement.scrollHeight")
        pg.screenshot(path=str(H / "preview" / (name + ".png")), full_page=True)
        print(name, "| width", w, "| page needs", sw, "| sideways overflow:", sw > w, "| height", hgt,
              "| requests outside the file:", [u for u in reqs if not u.startswith("file:")] or "none")
        pg.close()
    pg = b.new_page(); pg.goto(R.as_uri())
    pg.pdf(path=str(H / "preview" / "print.pdf"), prefer_css_page_size=True, print_background=True)
    b.close()
import pypdf
print("printed pages (A4):", len(pypdf.PdfReader(H / "preview" / "print.pdf").pages))
