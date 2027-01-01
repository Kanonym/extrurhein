# Does the reply fit on one page? A4, 11 pt, 2 cm margins.
import os, re, subprocess
from docx import Document
from docx.shared import Pt, Cm
d = Document(); s = d.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(2)
n = d.styles["Normal"]; n.font.name = "Calibri"; n.font.size = Pt(11); n.paragraph_format.space_after = Pt(5); n.paragraph_format.line_spacing = 1.0
for l in open("/srv/desk/c/reply_1.md").read().split("\n"):
    if not l.strip(): continue
    st = "List Bullet" if l.startswith("- ") else ("List Number" if re.match(r"\d\. ", l) else None); l = re.sub(r"^(- |\d\. )", "", l); p = d.add_paragraph(style=st)
    if st: p.paragraph_format.space_after = Pt(2)
    for i, x in enumerate(l.replace("`", "").split("**")): r = p.add_run(x); r.bold = bool(i % 2)
os.makedirs("/srv/desk/c/scratch/render", exist_ok=True); d.save("/srv/desk/c/scratch/render/reply_page_test.docx")
subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", "/srv/desk/c/scratch/render", "/srv/desk/c/scratch/render/reply_page_test.docx"], capture_output=True)
print(subprocess.run(["pdfinfo", "/srv/desk/c/scratch/render/reply_page_test.pdf"], capture_output=True, text=True).stdout.split("Pages:")[1].split()[0], "page(s)")
