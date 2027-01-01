#!/usr/bin/env python3
"""Step 14: lists every number in the report text that is not a value of the figures
block, so that it can be traced by eye (dates, clock times, rule and chapter numbers).
Run: python3 14_check_report.py | tee 14_check_report.txt
"""
import html, re
s = open("/srv/desk/l/Factory_files/results/Lift_report_24_Nov_2026.html", encoding="utf-8").read()
body = s[s.index("<body>"):]
fig = body[body.index("<details>"):]
vals = {html.unescape(re.sub("<[^>]+>", "", x)) for x in re.findall(r'<td class="num">(.*?)</td>', fig)}
prose = re.sub(r"<svg.*?</svg>", " ", body[:body.index("<details>")], flags=re.S)
prose = html.unescape(re.sub(r"<[^>]+>", " ", prose))
known = set()
for v in vals:
    known |= set(re.findall(r"\d[\d,]*(?:\.\d+)?", v))
ctx = {}
for m in re.finditer(r"(?<![\w.:/-])\d[\d,]*(?:\.\d+)?(?![\w:-]|\.\d)", prose):
    n = m.group(0).rstrip(",")
    if n not in known:
        ctx.setdefault(n, []).append(" ".join(prose[max(0, m.start() - 28):m.end() + 22].split()))
print("figures in the block:", len(vals), "different values")
for n, c in sorted(ctx.items(), key=lambda x: (len(x[0]), x[0])):
    print("%8s  %dx  %s" % (n, len(c), " || ".join(c[:3])))
