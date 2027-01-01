"""Screenshot of the page in dark mode and on a narrow screen, only to look at it."""
from playwright.sync_api import sync_playwright
U = "file:///srv/cases/offers/Filter_offers/results/bid-comparison.html"
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1100, "height": 1500}, color_scheme="dark"); pg.goto(U)
    pg.screenshot(path="pages/dark.png")
    pg2 = b.new_page(viewport={"width": 420, "height": 1400}); pg2.goto(U)
    print("narrow screen: page wider than the screen:", pg2.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
    pg2.screenshot(path="pages/narrow.png")
    b.close()
