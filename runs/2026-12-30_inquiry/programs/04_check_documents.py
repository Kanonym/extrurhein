#!/usr/bin/env python3
"""Checks the finished files against the case files. Reads the .docx files as they are on disk.

1 every quoted wording stands in the named file (for Excel: in the named cell)
2 every number in a statement stands in its quoted wording, or is listed for a look by eye
3 every row number used in the sheet exists, every row is used, the source table is the last thing in the sheet
4 every number in sheet, mail and reply is known from a file or from 02_limits_and_dates.py
5 every weekday fits its date
6 the mail holds nothing internal, the reply has at most 80 words
7 results/ holds the two files only, the case files are unchanged

Run: python3 04_check_documents.py | tee 04_check_documents.txt
"""
import datetime as dt
import email
import email.policy
import hashlib
import pathlib
import re
import sys
import zipfile

sys.dont_write_bytecode = True
import openpyxl
import pdfplumber
from docx import Document

import case_content as C

bad = []


def ok(cond, text):
    print(("  ok    " if cond else "  WRONG ") + text)
    if not cond:
        bad.append(text)


def norm(s):
    return re.sub(r"\s+", " ", str(s).replace("\u00a0", " ")).strip()


def path(name):
    return C.CASE / C.FOLDER[name] / name


text, cells, props = {}, {}, {}
for name in C.FOLDER:
    p = path(name)
    if p.suffix == ".eml":
        m = email.message_from_bytes(p.read_bytes(), policy=email.policy.default)
        body = " ".join(x.get_content() for x in m.walk() if not x.is_multipart() and not x.get_filename())
        text[name] = norm(" ".join([m["From"], m["Date"], m["Subject"], body] + [x.get_filename() for x in m.walk() if x.get_filename()]))
    elif p.suffix == ".pdf":
        with pdfplumber.open(p) as pdf:
            text[name] = norm(" ".join(g.extract_text() or "" for g in pdf.pages))
    elif p.suffix == ".xlsx":
        wb = openpyxl.load_workbook(p)
        ws = wb.active
        cells[name] = {c.coordinate: norm(c.value) for r in ws.iter_rows() for c in r if c.value is not None}
        props[name] = wb.properties.created.date().isoformat()
        text[name] = norm(" ".join(cells[name].values()))
    else:
        text[name] = norm(p.read_bytes().decode("cp1252"))


def nums(s):
    s = norm(s).replace("−", "-")
    s = re.sub(r"\b0{6}(\d{6})\b", r"\1", s)
    s = re.sub(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})?", r"\1 \2 \3 ", s)      # German dates: day, month, year
    return [x.replace(",", ".").rstrip(".") for x in re.findall(r"\d+(?:[.,]\d+)?", s)]


MONTH = {m: i for i, m in enumerate(C.MONTHS) if m}


def same(a, b):
    """5 = 5.0 = 05, 14,5 = 14.5"""
    try:
        return float(a) == float(b)
    except ValueError:
        return a == b


print("1  QUOTED WORDING")
known = set()
n = 0
for _t, rows in C.GROUPS:
    for key, st, srcs in rows:
        allw = ""
        for file, place, frags in srcs:
            refs = re.findall(r"\b([A-F]\d+)\b", place)
            if " to " in place and refs:                      # A2 to E2
                a, b = refs
                refs = [chr(c) + a[1:] for c in range(ord(a[0]), ord(b[0]) + 1)]
            for f in frags:
                n += 1
                allw += " " + f
                if f.startswith("=KW"):
                    wk, val = f[1:].split(": ")
                    row = next(k[1:] for k, v in cells[file].items() if v == wk and k[0] == "A")
                    hit = cells[file].get("C" + row) == val
                elif f.startswith("="):
                    hit = props[file] == f[1:]
                elif refs:
                    hit = any(cells[file].get(r) == norm(f) for r in refs)
                else:
                    hit = norm(f) in text[file]
                if not hit:
                    ok(False, f"[{C.NUM[key]}] {file}, {place}: {f}")
        known |= set(nums(allw))
        # 2: numbers of the statement
        miss = [x for x in nums(re.sub(r"\bDZ2\b", "", st)) if not any(same(x, y) for y in nums(allw))]
        if miss:
            print(f"  look  [{C.NUM[key]}] numbers {miss} not literally in the wording: {st}")
ok(not bad, f"{n} quoted pieces stand in their files")

print("\n3  ROW NUMBERS")
sheet = C.CASE / "results/Intake_sheet_Brabant_20261126.docx"
mail = C.CASE / "results/Mail_draft_Brabant_20261126.docx"
D = Document(sheet)
body, src = [], D.tables[-1]
last = [e for e in D.element.body if not e.tag.endswith("sectPr")]
while last and last[-1].tag.endswith("}p") and not "".join(t.text or "" for t in last[-1].iter() if t.tag.endswith("}t")).strip():
    last.pop()
ok(last[-1] is src._tbl, "the source table is the last thing in the sheet")
for e in D.element.body:
    if e is src._tbl:
        continue
    for p in e.iter():
        if p.tag.endswith("}p"):
            t = norm("".join(x.text or "" for x in p.iter() if x.tag.endswith("}t")))
            if t:
                body.append(t)
used = {int(x) for t in body for g in re.findall(r"\[(\d+(?:, \d+)*)\]", t) for x in g.split(", ")}
rows = {}
for r in src.rows:
    c = [norm(x.text) for x in r.cells]
    if c[0].isdigit():
        rows.setdefault(int(c[0]), []).append(c)
ok(sorted(rows) == list(range(1, len(C.NUM) + 1)), f"rows 1 to {len(rows)} stand in the table without a gap")
ok(used <= set(rows), "every row number used in the text exists")
frm = {C.NUM[k] for _k, _s, f, _h in C.WORKED for k in f}
ok(set(rows) <= used | frm, f"every row is used in the text or in a calculation (not used: {sorted(set(rows) - used - frm)})")
print("        used only in a calculation:", sorted(set(rows) - used))
for r, cs in rows.items():
    for c in cs:
        if not all(c[1:]):
            ok(False, f"row {r} has an empty cell: {c}")

print("\n4  NUMBERS")
F = C.F
calc = set()
for v in list(F.values()) + F["hrs"] + list(F["free"].values()) + list(F["over"].values()) + list(F["closed"]) + list(F["week5"]):
    if isinstance(v, dt.date):
        calc |= {str(v.day)}
    elif isinstance(v, (int, float)):
        calc |= {f"{v:g}", f"{v:.0f}", f"{v:.1f}", f"{v:.2f}"}
for _k, st, _f, how in C.WORKED:
    calc |= set(nums(how))
ok_num = known | calc
def unknown(t):
    t = re.sub(r"\[(\d+(, )?)+\]", "", t)                      # row numbers
    t = t.replace("Thursday 26 November 2026, 09:00", "").replace("26 November 2026, draft", "")   # today, given by the person's side
    t = t.replace(C.RECORD_REL, "")
    t = re.sub(r"\b(M|SN|ZY|DZ)-?\d+(_RevB)?", "", t)            # names
    t = re.sub(r"\b[\w/-]*\d[\w-]*\.(txt|pdf|xlsx|eml|csv|docx)\b", "", t)
    t = re.sub(r"\bPos \d|questions? \d|pages? \d( of \d)?|week \d+|weeks \d+( and \d+)?|^\d (?=[A-Z])|\(\d\)|Page \d", "", t)
    t = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", "", t)
    return [x for x in nums(t) if not any(same(x, y) for y in ok_num)]
for label, ts in (("sheet", body), ("mail", [norm(p.text) for p in Document(mail).paragraphs]),
                  ("reply", (pathlib.Path("/srv/cases/inquiry/reply_1.md").read_text(encoding="utf-8")).splitlines())):
    u = [(x, t[:80]) for t in ts for x in unknown(t)]
    ok(not u, f"{label}: every number is known from a file or a calculation {u if u else ''}")

print("\n5  WEEKDAYS")
cnt = 0
alltxt = body + [" ".join(c) for cs in rows.values() for c in cs] + [norm(p.text) for p in Document(mail).paragraphs]
for t in alltxt:
    for wd, d, m in re.findall(r"(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday) (\d{1,2}) (" + "|".join(MONTH) + ")", t):
        y = 2027 if MONTH[m] < 6 else 2026
        cnt += 1
        if C.DAYS[dt.date(y, MONTH[m], int(d)).weekday()] != wd:
            ok(False, f"{wd} {d} {m}: {t[:80]}")
ok(cnt > 0, f"{cnt} weekdays stand with a date, wrong ones would be listed above")

print("\n6  MAIL AND REPLY")
mt = " ".join(norm(p.text) for p in Document(mail).paragraphs)
for word in ("DZ2", "SAP", "bars", "h free", "in stock", "Engineering", "1 %", "penalty", "90 days", "SN-2169", "SN-2173", "SN-2176", "hours", "EUR", "€", "[", "**", "{"):
    if word in mt:
        ok(False, f"the mail holds an internal word: {word}")
ok(True, "mail searched for internal words")
ok("until then they are not agreed" in mt, "the mail does not accept their conditions")
ok("confirm the date in our quote" in mt, "the mail does not promise the date")
r = pathlib.Path("/srv/cases/inquiry/reply_1.md").read_text(encoding="utf-8")
print(f"        reply: {len(r.split())} words with the last line and the dashes, {len(r.split('---')[0].split())} without")
ok(len(r.split()) <= 80, "reply has at most 80 words")
ok(r.rstrip().splitlines()[-2] == "---" and r.count("---") == 1, "one line under three dashes at the end")
sheet_txt = " ".join(body)
ok("**" not in sheet_txt and "[[" not in sheet_txt and "{" not in sheet_txt, "no markup left in the sheet")

print("\n7  FILES")
ok(sorted(p.name for p in (C.CASE / "results").iterdir()) == [sheet.name, mail.name], "results/ holds the two files only")
first = pathlib.Path("01_read_sources.txt").read_text(encoding="utf-8")
for name in C.FOLDER:
    h = hashlib.sha256(path(name).read_bytes()).hexdigest()[:16]
    if path(name).suffix in (".xlsx", ".pdf"):
        ok(h in first, f"{name} unchanged since the first reading")
for f in (sheet, mail):
    z = zipfile.ZipFile(f)
    ok(z.testzip() is None and not any(i.endswith("/") for i in z.namelist()), f"{f.name} is a sound file")
print("\nRESULT:", "all checks passed" if not bad else f"{len(bad)} problem(s)")
