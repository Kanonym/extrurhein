#!/usr/bin/env python3
"""Step 6: does the reply fit on one A4 page (Calibri 11, margins 2 cm)?

Run:  python3 06_one_page_test.py | tee 06_one_page_test.txt
Needs pandoc and LibreOffice. Works in a temporary folder and removes it again.
"""
import os
import pathlib
import shutil
import subprocess

import pypdf
from docx import Document
from docx.shared import Cm, Pt

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
T = HERE / "render"
T.mkdir(exist_ok=True)
env = dict(os.environ, HOME=str(T))


def pdf(path):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(T), str(path)],
                   env=env, check=True, capture_output=True)
    return len(pypdf.PdfReader(str(T / (pathlib.Path(path).stem + ".pdf"))).pages)


subprocess.run(["pandoc", str(ROOT / "reply_1.md"), "-o", str(T / "reply.docx")], check=True)
d = Document(str(T / "reply.docx"))
s = d.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7)
s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2)
for st in d.styles:
    if st.type == 1:
        st.font.name = "Calibri"
        h = st.name.startswith("Heading")
        st.font.size = Pt(13 if h else 11)
        st.paragraph_format.space_before, st.paragraph_format.space_after = Pt(8 if h else 2), Pt(3 if h else 4)
d.save(str(T / "reply.docx"))
print("pages of the reply :", pdf(T / "reply.docx"))
print("pages of the report:", pdf(ROOT / "Factory_files" / "results" / "Lift_diagnosis_2026-11-24.docx"))
if os.environ.get("KEEP") != "1":
    shutil.rmtree(T)
