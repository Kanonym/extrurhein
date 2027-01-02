# Every number in the reply and in the report must come from 08_figures.json or from one of the four source files.
import json, re
from docx import Document
from openpyxl import load_workbook
from pypdf import PdfReader
B = "/srv/desk/aj/Factory_files/"
J = json.load(open("/srv/desk/aj/scratch/08_figures.json"))
src = json.dumps(J, ensure_ascii=False)
src += PdfReader(B+"Maintenance/Handbuch_KANT_170_Auszug.pdf").pages[0].extract_text() + open(B+"Bending press/Notiz_Kantbank_1.txt", encoding="utf-8").read()
src += " ".join(str(c) for r in load_workbook(B+"Bending press/Maschinenbuch_KANT1.xlsx").active.iter_rows(values_only=True) for c in r)
norm = lambda s: re.sub(r"(?<=\d)[.,](?=\d{3}(?!\d))", "", s.replace("\u00a0", " ").replace("\u2060", "").replace("\u2212", "-"))
tok = lambda s: re.findall(r"\d+(?:[.,:/]\d+)*", norm(s))
known = set(tok(src)) | {t.lstrip("0") for t in tok(src)}
known |= {"%.2f" % float(t) for t in known if re.fullmatch(r"\d+\.\d", t)} | {"%.3f" % float(t) for t in known if re.fullmatch(r"\d\.\d+", t)}
def report(name, text, allowed):
    miss = {}
    for m in re.finditer(r"\d+(?:[.,:/]\d+)*", norm(text)):
        t = m.group()
        if t not in known and t not in allowed: miss.setdefault(t, norm(text)[max(0, m.start()-35):m.end()+25].replace("\n", " "))
    print(name, "numbers:", len(tok(text)), "| not in the figures or the sources:", miss if miss else "none")
reply = open("/srv/desk/aj/reply_1.md", encoding="utf-8").read()
report("reply", reply, {"1", "2", "3", "4", "5"})
d = Document(B+"results/KANT1_root_cause_report.docx"); txt = "\n".join(p.text for p in d.paragraphs)+"\n"+"\n".join(c.text for t in d.tables for r in t.rows for c in r.cells)
report("report", txt, {"1", "2", "3", "4", "5", "6", "7", "8", "9"})
body = reply.split("\n---\n")[0]; print("reply words (without the last line):", len(re.findall(r"\S+", re.sub(r"[*`#-]", " ", body))))
