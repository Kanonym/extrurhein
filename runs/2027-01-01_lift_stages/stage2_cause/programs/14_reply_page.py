# Does the reply fit on one A4 page (Arial 10.5 pt, 2 cm margins)? Small Markdown to HTML, then print with Chrome, then count pages.
import re, html, subprocess, pathlib
t = pathlib.Path("/srv/desk/o/reply_1.md").read_text(encoding="utf-8"); out, mode = [], None
inl = lambda s: re.sub(r"`(.+?)`", r"<code>\1</code>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s, quote=False)))
def close():
    global mode
    if mode: out.append({"ul": "</ul>", "ol": "</ol>", "table": "</table>"}[mode]); mode = None
def open_(m):
    global mode
    if mode != m: close(); out.append(f"<{m}>"); mode = m
for l in t.splitlines():
    if l.startswith("## "): close(); out.append(f"<h2>{inl(l[3:])}</h2>")
    elif l.startswith("- "): open_("ul"); out.append(f"<li>{inl(l[2:])}</li>")
    elif re.match(r"\d\. ", l): open_("ol"); out.append(f"<li>{inl(l[3:])}</li>")
    elif l.startswith("|---"): pass
    elif l.startswith("|"): open_("table"); out.append("<tr>" + "".join(f"<td>{inl(c.strip())}</td>" for c in l.strip("|").split("|")) + "</tr>")
    elif l == "---": close(); out.append("<hr>")
    elif l.strip(): close(); out.append(f"<p>{inl(l)}</p>")
close()
css = "@page{size:A4;margin:2cm}body{font:10.5pt/1.3 Arial,sans-serif;margin:0}h2{font-size:12.5pt;margin:9pt 0 3pt}p,ul,ol{margin:4pt 0}li{margin:2pt 0}table{border-collapse:collapse;margin:4pt 0}td{border:1px solid #999;padding:2pt 6pt}code{font-size:9.5pt}"
d = pathlib.Path("/srv/desk/o/scratch/preview"); d.mkdir(exist_ok=True); (d/"reply.html").write_text(f"<meta charset=utf-8><style>{css}</style>" + "\n".join(out), encoding="utf-8")
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-background-networking", "--no-first-run", f"--user-data-dir={d}/profile", "--proxy-server=127.0.0.1:9", "--no-pdf-header-footer", f"--print-to-pdf={d}/reply.pdf", f"file://{d}/reply.html"], capture_output=True, timeout=60)
print("words:", len(t.split()), "| pages:", re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", f"{d}/reply.pdf"], capture_output=True, text=True).stdout).group(1))
