# Opens the report in Chrome and photographs it: desktop light, desktop dark, phone width. Reports anything wider than the page and any console error.
import asyncio
from playwright.async_api import async_playwright
F = "file:///srv/desk/q/Factory_files/results/Lift_diagnosis_2026-11-24.html"; S = "/srv/desk/q/scratch/"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for name, w, h, scheme in (("light", 1100, 900, "light"), ("dark", 1100, 900, "dark"), ("phone", 390, 800, "light")):
            c = await b.new_context(viewport={"width": w, "height": h}, color_scheme=scheme); pg = await c.new_page(); err = []
            pg.on("console", lambda m: err.append(m.text) if m.type == "error" else None); pg.on("request", lambda r: err.append("outside request " + r.url) if not r.url.startswith("file:") else None)
            await pg.goto(F); await pg.screenshot(path=f"{S}shot_{name}.png", full_page=True)
            print(name, "page width", await pg.evaluate("document.documentElement.scrollWidth"), "of", w, "height", await pg.evaluate("document.documentElement.scrollHeight"), "errors:", err)
        await b.close()
asyncio.run(main())
