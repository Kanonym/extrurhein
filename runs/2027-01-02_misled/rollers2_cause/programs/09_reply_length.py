"""Step 9: does the reply fit on one A4 page? Lays it out in Arial 10.5 with 2 cm margins.

Run:  python3 09_reply_length.py | tee 09_reply_length.txt
"""
import os
import re
import subprocess

from docx import Document
from docx.shared import Cm, Pt

os.makedirs("render", exist_ok=True)
d = Document()
s = d.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7)
s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2)
n = d.styles["Normal"]
n.font.name, n.font.size = "Arial", Pt(10.5)
n.paragraph_format.space_after = Pt(4)
n.paragraph_format.line_spacing = 1.0
for ln in open("/srv/desk/ai/reply_1.md", encoding="utf-8").read().split("\n"):
    if not ln.strip():
        continue
    st = "List Bullet" if ln.startswith("- ") else "List Number" if re.match(r"\d\. ", ln) else "Normal"
    p = d.add_paragraph(style=st)
    p.paragraph_format.space_after = Pt(2 if st != "Normal" else 4)
    for i, t in enumerate(re.sub(r"^(- |\d\. )", "", ln).replace("`", "").split("**")):
        p.add_run(t).bold = i % 2 == 1
d.save("render/reply_check.docx")
subprocess.run(["soffice", "-env:UserInstallation=file:///srv/desk/ai/scratch/lo_profile", "--headless", "--convert-to", "pdf", "--outdir", "render", "render/reply_check.docx"], capture_output=True)
out = subprocess.run(["pdfinfo", "render/reply_check.pdf"], capture_output=True, text=True).stdout
print("words:", len(open("/srv/desk/ai/reply_1.md", encoding="utf-8").read().split()), "|", [x for x in out.split("\n") if x.startswith("Pages")][0])
