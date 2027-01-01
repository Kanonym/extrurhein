# Checks the numbers in reply_1.md against the computed figures, and whether the reply fits on one A4 page (11 pt, 2 cm margins).
import json, re, os, html, asyncio
R = json.load(open("/srv/desk/q/scratch/figures.json"))["raw"]; t = open("/srv/desk/q/reply_1.md", encoding="utf-8").read()
body, last = t.split("\n---\n"); print("words without the last line:", len(re.findall(r"[A-Za-z0-9½][^\s|]*", body)))
def chk(n, c): print("ok   " if c else "WRONG", n); assert c
chk("4 min 10 s = shift of 250 s", R["shift"] == 250 and "4 minutes 10 seconds" in t and "A fixed 4:10" in t)
chk("54 late trips before 22:15", R["n_mon"] == 54 and "54 trips" in t); chk("138 trips, all within 20 s", R["n_after"] == R["rep250"] == 138 and "all 138 trips" in t)
chk("2.5 minutes = longest normal trip, every late trip is above it", R["b_max"] == 150 and "2½ minutes" in t and R["a_min"] > 290)
for f in re.findall(r"^- (\S+\.(?:html|yaml))", t, re.M): chk("file exists: " + f, os.path.getsize("/srv/desk/q/Factory_files/results/" + f) > 0)
chk("one line after the three dashes", len(last.strip().splitlines()) == 1)
# plain markdown to HTML, enough for this reply
def inl(x): return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(x, quote=False))
out, mode = [], None
def close():
    global mode
    if mode: out.append({"ul": "</ul>", "ol": "</ol>", "table": "</table>"}[mode]); mode = None
for l in t.splitlines():
    if l.startswith("- ") or re.match(r"\d\. ", l):
        m = "ul" if l.startswith("- ") else "ol"
        if mode != m: close(); out.append(f"<{m}>"); mode = m
        out.append("<li>" + inl(l.split(" ", 1)[1]) + "</li>")
    elif l.startswith("|"):
        c = [x.strip() for x in l.strip("|").split("|")]
        if set("".join(c)) <= set("-"): continue
        if mode != "table": close(); out.append("<table>"); mode = "table"
        out.append("<tr>" + "".join(f"<td>{inl(x)}</td>" for x in c) + "</tr>")
    else:
        close()
        if l.startswith("## "): out.append("<h2>" + inl(l[3:]) + "</h2>")
        elif l == "---": out.append("<hr>")
        elif l: out.append("<p>" + inl(l) + "</p>")
close()
doc = "<meta charset=utf-8><style>body{font:11pt/1.3 Arial,sans-serif;margin:0}h2{font-size:12.5pt;margin:8pt 0 3pt}p{margin:0 0 5pt}ul,ol{margin:0 0 5pt;padding-left:16pt}li{margin:0 0 2pt}table{border-collapse:collapse;width:100%;margin:0 0 5pt}td{border:1px solid #bbb;padding:2pt 5pt}</style>" + "".join(out)
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); pg = await b.new_page(); await pg.set_content(doc)
        await pg.pdf(path="/srv/desk/q/scratch/reply_1_A4.pdf", format="A4", margin={k: "2cm" for k in ("top", "bottom", "left", "right")}); await b.close()
asyncio.run(main())
import pypdfium2 as P
d = P.PdfDocument("/srv/desk/q/scratch/reply_1_A4.pdf"); print("A4 pages:", len(d))
for i in range(len(d)): d[i].render(scale=1.3).to_pil().save(f"/srv/desk/q/scratch/reply_1_A4_{i+1}.png")
