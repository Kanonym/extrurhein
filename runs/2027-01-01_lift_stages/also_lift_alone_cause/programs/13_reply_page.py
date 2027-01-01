#!/usr/bin/env python3
"""Checks that the reply fits on one A4 page (11 pt, 18 mm margins). Writes only to scratch/tmp."""
import html, re, subprocess, os
T = "/srv/desk/g/scratch/tmp/"; os.makedirs(T, exist_ok=True)
md = open("/srv/desk/g/reply_1.md", encoding="utf-8").read()
inl = lambda s: re.sub(r"`([^`]+)`", r"<code>\1</code>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s, quote=False)))
out, lst, tab = [], None, False
def close():
    global lst, tab
    if lst: out.append("</%s>" % lst); lst = None
    if tab: out.append("</table>"); tab = False
for l in md.splitlines():
    if l.startswith("## "): close(); out.append("<h2>%s</h2>" % inl(l[3:]))
    elif l == "---": close(); out.append("<hr>")
    elif l.startswith("|"):
        c = [x.strip() for x in l.strip("|").split("|")]
        if set("".join(c)) <= set("-: "): continue
        if not tab: close(); out.append("<table>"); tab = True
        out.append("<tr>%s</tr>" % "".join("<td>%s</td>" % inl(x) for x in c))
    elif re.match(r"- |\d+\. ", l):
        k = "ul" if l[0] == "-" else "ol"
        if lst != k: close(); out.append("<%s>" % k); lst = k
        out.append("<li>%s</li>" % inl(re.sub(r"^(- |\d+\. )", "", l)))
    elif l.strip(): close(); out.append("<p>%s</p>" % inl(l))
close()
css = "@page{size:A4;margin:18mm}body{font:11pt/1.32 Arial,sans-serif;margin:0}h2{font-size:12.5pt;margin:9pt 0 3pt}p{margin:4pt 0}ul,ol{margin:3pt 0;padding-left:16pt}li{margin:2pt 0}table{border-collapse:collapse}td{border-bottom:1px solid #ccc;padding:2pt 8pt 2pt 0;vertical-align:top}code{font-size:9pt}"
open(T+"reply.html", "w", encoding="utf-8").write("<!doctype html><meta charset=utf-8><style>%s</style>%s" % (css, "".join(out)))
env = dict(os.environ, HOME=T, TMPDIR=T)
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-background-networking", "--disable-component-update", "--disable-sync", "--no-first-run", "--user-data-dir="+T+"profile", "--no-pdf-header-footer", "--print-to-pdf="+T+"reply.pdf", "file://"+T+"reply.html"], env=env, capture_output=True, timeout=90)
print("pages:", re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", T+"reply.pdf"], capture_output=True, text=True).stdout).group(1), "| words:", len(re.findall(r"[A-Za-z0-9][^\s|]*", md)))
subprocess.run(["pdftoppm", "-r", "80", "-png", T+"reply.pdf", T+"reply"])
