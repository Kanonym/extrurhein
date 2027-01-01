"""Does the reply fit on one A4 page (11 pt)?  python3 page_test.py | tee page_test.txt"""
import html, re
import os
from playwright.sync_api import sync_playwright
os.makedirs("tmp", exist_ok=True)
t = open("/srv/desk/h/reply_1.md", encoding="utf-8").read()
out, lst, tab = [], False, []
inl = lambda s: re.sub(r"`(.+?)`", r"<code>\1</code>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s, quote=False)))
for l in t.split("\n") + [""]:
    if l.startswith("|"):
        if not re.match(r"^\|[-|]+\|$", l): tab.append([inl(c.strip()) for c in l.strip("|").split("|")])
        continue
    if tab:
        out.append("<table>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in tab) + "</table>"); tab = []
    if l.startswith("- "):
        if not lst: out.append("<ul>"); lst = True
        out.append("<li>" + inl(l[2:]) + "</li>"); continue
    if lst: out.append("</ul>"); lst = False
    if l == "---": out.append("<hr>")
    elif l.strip(): out.append("<p>" + inl(l) + "</p>")
css = "body{font:11pt/1.35 Arial;margin:0}p{margin:0 0 6pt}ul{margin:0 0 6pt;padding-left:16pt}table{border-collapse:collapse;margin:0 0 6pt}td{border:1px solid #bbb;padding:2pt 5pt;vertical-align:top}code{font-size:9.5pt}"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(); pg.set_content(f"<style>{css}</style>" + "".join(out))
    pg.pdf(path="tmp/reply.pdf", format="A4", margin={"top": "18mm", "bottom": "18mm", "left": "20mm", "right": "20mm"})
    b.close()
import subprocess
print(subprocess.run(["pdfinfo", "tmp/reply.pdf"], capture_output=True, text=True).stdout.split("Pages:")[1].split("\n")[0].strip(), "page(s)")
