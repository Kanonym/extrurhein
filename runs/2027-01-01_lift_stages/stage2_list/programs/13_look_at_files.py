# Takes pictures of both finished files, to check the look by eye. Writes only into scratch/_view, which can be deleted.
# Run: python3 13_look_at_files.py | tee 13_look_at_files.txt
import pathlib, subprocess, openpyxl
from playwright.sync_api import sync_playwright
R = pathlib.Path("/srv/desk/p/Factory_files/results"); V = pathlib.Path("/srv/desk/p/scratch/_view"); V.mkdir(exist_ok=True)
wb = openpyxl.load_workbook(R/"Lift-transports_16-to-24-Nov-2026.xlsx"); ws = wb["Transports"]
keep = set(range(1, 17)) | set(range(478, 486)) | set(range(1171, 1190)) | set(range(1310, 1320))   # head, fault, swap, end
for r in range(1, ws.max_row+1):
    if r not in keep: ws.row_dimensions[r].hidden = True
wb["Machine messages"].print_area = "A1:I45"; wb.save(V/"cut.xlsx")
subprocess.run(["soffice", f"-env:UserInstallation=file://{V}/lo", "--headless", "--convert-to", "pdf", "--outdir", str(V), str(V/"cut.xlsx")], capture_output=True)
subprocess.run(["pdftoppm", "-r", "130", "-png", str(V/"cut.pdf"), str(V/"excel")])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--disable-background-networking", "--disable-component-update"])
    for name, w, scheme in (("light", 1000, "light"), ("dark", 1000, "dark"), ("narrow", 390, "light")):
        pg = b.new_context(viewport={"width": w, "height": 900}, color_scheme=scheme).new_page(); pg.goto(f"file://{R}/Lift-report_24-Nov-2026.html")
        print(name, "| page wider than the screen:", pg.evaluate("document.documentElement.scrollWidth > innerWidth"), "| height", pg.evaluate("document.documentElement.scrollHeight"))
        pg.screenshot(path=str(V/f"report_{name}.png"), full_page=True)
    b.close()
print("excel pages:", len(list(V.glob("excel-*.png"))))
