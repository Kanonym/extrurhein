#!/usr/bin/env python3
"""Step 13: checks the reply: words, pages on A4, and every number against the
figures block or a raw file. Run: python3 13_check_reply.py reply_1.md | tee 13_check_reply.txt
"""
import html, re, subprocess, sys
from figures import FIG
P = "/srv/desk/l/" + (sys.argv[1] if len(sys.argv) > 1 else "reply_1.md")
T = "/srv/desk/l/scratch/render"
import os
os.makedirs(T, exist_ok=True)
txt = open(P, encoding="utf-8").read()
plain = re.sub(r"[|*`#-]+", " ", txt)
print("words:", len(plain.split()))
# very small markdown to html
def inl(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
out, mode = [], None
def close():
    global mode
    if mode: out.append({"ul": "</ul>", "ol": "</ol>", "tb": "</table>"}[mode])
    mode = None
for l in txt.split("\n"):
    if re.match(r"\|[-| ]+\|$", l): continue
    k = "ul" if l.startswith("- ") else "ol" if re.match(r"\d+\. ", l) else "tb" if l.startswith("|") else None
    if k != mode:
        close()
        if k: out.append({"ul": "<ul>", "ol": "<ol>", "tb": "<table>"}[k])
        mode = k
    if k in ("ul", "ol"): out.append("<li>" + inl(re.sub(r"^(- |\d+\. )", "", l)) + "</li>")
    elif k == "tb": out.append("<tr>" + "".join("<td>%s</td>" % inl(c.strip()) for c in l.strip("|").split("|")) + "</tr>")
    elif l == "---": out.append("<hr>")
    elif l: out.append("<p>" + inl(l) + "</p>")
close()
open(T + "/reply.html", "w", encoding="utf-8").write("<!DOCTYPE html><meta charset=utf-8><style>@page{size:A4;margin:15mm 18mm}body{font:10.5pt/1.32 Arial}p,ul,ol,table{margin:0 0 5pt}li{margin:0}td{border-bottom:.5pt solid #bbb;padding:1.5pt 8pt 1.5pt 0;vertical-align:top}table{border-collapse:collapse}code{font:9.5pt Consolas,monospace}hr{margin:4pt 0}</style>" + "\n".join(out))
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-background-networking", "--disable-component-update", "--disable-sync", "--no-first-run", "--user-data-dir=" + T + "/chrome_profile", "--no-pdf-header-footer", "--print-to-pdf=" + T + "/reply.pdf", "file://" + T + "/reply.html"], capture_output=True, timeout=90)
info = subprocess.run(["pdfinfo", T + "/reply.pdf"], capture_output=True, text=True).stdout
print("A4 pages:", re.search(r"Pages:\s+(\d+)", info).group(1))
subprocess.run(["pdftoppm", "-r", "70", "-png", T + "/reply.pdf", T + "/reply"])
known = {("{:,}".format(v[1]) if isinstance(v[1], int) else str(v[1])) for v in FIG.values()}
nums = set(re.findall(r"(?<![\w./-])\d[\d,]*(?:\.\d+)?(?![\w./-]*\w)", re.sub(r"`[^`]*`", "", txt)))
print("numbers in the reply that are not a value of the figures block:", sorted(nums - known))
