"""Looks for names of people in the files: text and metadata. Metadata is only shown, never used as a name for a yes.
Run:  python3 03_metadata_and_names.py | tee 03_metadata_and_names.txt
"""
import pathlib
import re
import zipfile

ROOT = pathlib.Path("/srv/cases/folder/One_folder")
with zipfile.ZipFile(ROOT / "IT/Rechner_und_Netz_Blech.xlsx") as z:
    print("xlsx parts:", z.namelist())
    for n in ("docProps/core.xml", "docProps/app.xml"):
        if n in z.namelist():
            print(n, re.sub(r"<[^>]+>", " ", z.read(n).decode("utf-8")).split())
for p in sorted(ROOT.rglob("*.pdf")):
    b = p.read_bytes()
    print(p.name, "pages:", len(re.findall(rb"/Type\s*/Page[^s]", b)), "info:", [m.decode("latin-1") for m in re.findall(rb"/(?:Author|Creator|Producer|Title|CreationDate)\s*\([^)]*\)", b)])
for p in sorted(ROOT.rglob("*")):
    if p.suffix in (".md", ".eml"):
        t = p.read_text(encoding="utf-8")
        print(p.name, "| lines with a sender, a greeting or a signature:", [l for l in t.splitlines() if re.search(r"^(From|To):|Hallo|Guten Tag|Gru|Betriebsrat$|Service$|Ohlwein Lifttechnik$|Jens", l)])
