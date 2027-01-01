"""Prints the plan with Chrome and checks that it is one A4 page; also takes pictures for a look by eye.
Run:  python3 05_check_plan.py | tee 05_check_plan.txt
"""
import pathlib
import re

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

HERE = pathlib.Path("/srv/cases/folder/scratch")
PLAN = pathlib.Path("/srv/cases/folder/One_folder/results/connection-plan.html")
PDF = HERE / "print_of_connection-plan.pdf"

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--disable-background-networking", "--disable-sync", "--disable-component-update", "--no-first-run", "--disable-default-apps"])
    pg = b.new_page(viewport={"width": 900, "height": 1250}, device_scale_factor=2)
    asked = []
    pg.on("request", lambda r: asked.append(r.url))
    pg.goto(PLAN.as_uri())
    pg.pdf(path=str(PDF), prefer_css_page_size=True, print_background=True)
    pg.screenshot(path=str(HERE / "look_screen.png"), full_page=True)
    pg.emulate_media(media="print")
    h = pg.evaluate("document.querySelector('.sheet').getBoundingClientRect().height") / 96 * 25.4
    wide = pg.evaluate("""[...document.querySelectorAll('td,th,p,h1,h2')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.textContent.slice(0,60))""")
    pg.emulate_media(media="screen", color_scheme="dark")
    pg.screenshot(path=str(HERE / "look_dark.png"), full_page=True)
    ph = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    ph.goto(PLAN.as_uri())
    ph.screenshot(path=str(HERE / "look_phone.png"), full_page=True)
    over = ph.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    b.close()

r = PdfReader(str(PDF))
box = r.pages[0].mediabox
print("pages in print:", len(r.pages), "| size mm:", round(float(box.width) / 72 * 25.4), "x", round(float(box.height) / 72 * 25.4))
print("height of the content in print: %.1f mm of 297 mm, room left: %.1f mm" % (h, 297 - h))
print("cells with cut text:", wide or "none")
print("phone: sideways overflow in px:", over)
print("files or addresses the page loads:", [u for u in asked if not u.startswith("file:")] or "none")
t = PLAN.read_text(encoding="utf-8")
print("personnel numbers in the plan:", re.findall(r"\bP-\d+", t) or "none")
print("fields left open for a name:", t.count("<i></i>"))
