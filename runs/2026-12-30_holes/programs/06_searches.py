"""Searches behind every 'not in the folder' sentence of the report.
Run: python3 06_searches.py | tee 06_searches.txt"""
import os, re, subprocess, openpyxl, docx
B = "/srv/cases/holes/CNC3_holes/"
def text(p):
    e = p.lower().rsplit(".", 1)[-1]
    if e == "pdf": return subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout
    if e == "xlsx": return "\n".join(" | ".join("" if c is None else str(c) for c in r) for ws in openpyxl.load_workbook(p) for r in ws.iter_rows(values_only=True))
    if e == "docx": return "\n".join(x.text for x in docx.Document(p).paragraphs)
    raw = open(p, "rb").read()
    if e == "eml":
        import email, email.policy; m = email.message_from_bytes(raw, policy=email.policy.default); return str(m["subject"]) + "\n" + m.get_content()
    try: return raw.decode("utf-8")
    except UnicodeDecodeError: return raw.decode("latin-1")
files = {}
for d, dirs, ff in os.walk(B):
    dirs[:] = [x for x in dirs if x != "results"]
    for f in ff: p = os.path.join(d, f); files[os.path.relpath(p, B)] = text(p)
print("files searched:", len(files))
kinds = {}
for f in files: kinds[os.path.dirname(f) or "(top)"] = kinds.get(os.path.dirname(f) or "(top)", 0) + 1
print("by folder:", kinds)
def find(label, pat, only=None):
    hits = [(f, l.strip()[:140]) for f, t in files.items() if not only or f.startswith(only) for l in t.splitlines() if re.search(pat, l, re.I)]
    print("\n%s | pattern %r | in %s | hits: %d" % (label, pat, only or "all files", len(hits)))
    for h in hits[:6]: print("   ", h)
find("release for the repair", r"freigab|freigegeben|sonderfreig|abweicherlaubnis|bauabweichung|konzession|concession")
find("delivery to a customer", r"lieferschein|versand|spedition|ausgeliefert|warenausgang|;601;|delivery note|shipped")
find("drawing file or revision", r"revision|rev\.|änderungsstand|zeichnungsstand|index [a-z]\b")
find("hardness check at goods-in, 2026", r"wareneingang|härte|hardness")
find("KF program on CNC 3", r";KF", "IT/BAZ3_LOG")
find("WK-4682 anywhere outside its report", r"WK-?4682")
find("DH-3364 anywhere outside its report", r"DH-?3364")
find("reports of WK-4639, DH-3370, WK-4628", r"WK-4639|DH-3370|WK-4628", "Measuring room")
print("\nfiles in Measuring room named WK-4488:", [f for f in files if "WK-4488" in f])
print("file names with 'zeichnung' or 'drawing':", [f for f in files if re.search("zeichn|drawing|dwg|dxf|step", f, re.I)] or "none")
find("seat hole or position in the 2026 quality list", r"Bohrungslage", "Quality/QM")
