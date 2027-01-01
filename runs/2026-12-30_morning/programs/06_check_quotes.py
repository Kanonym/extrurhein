"""Second look at the finished report, independent of the program that built it.

1. Takes the evidence table out of report.html (the source of the PDF) and looks for
   every copied piece of text in the named file, at the named line or row.
2. Checks that the PDF holds the same table and has two pages.
Uses its own small file reader, not read_files.py.
"""
import html
import os
import re
import unicodedata

import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), "Sheet_metal_Monday")
PDF = os.path.join(ROOT, "results", "Morning_report_sheet_metal_2026-11-23.pdf")

files = {}
for d, _, names in os.walk(ROOT):
    if os.path.basename(d) == "results":
        continue
    for f in names:
        p = os.path.join(d, f)
        if f.endswith(".xlsx"):
            wb = openpyxl.load_workbook(p, data_only=True)
            files[f] = {ws.title: {i: " | ".join("" if v is None else str(v) for v in r) for i, r in enumerate(ws.iter_rows(values_only=True), 1)} for ws in wb}
        else:
            b = open(p, "rb").read()
            try:
                t = b.decode("utf-8")
            except UnicodeDecodeError:
                t = b.decode("cp1252")
            files[f] = {"": dict(enumerate(t.replace("\r\n", "\n").split("\n"), 1))}

src = open(os.path.join(HERE, "report.html"), encoding="utf-8").read()
table = src[src.index('<table class="ev">'):]
rows = re.findall(r'<tr><td class="n">(\d+)</td><td>(.*?)</td><td class="f">(.*?)</td><td>(.*?)</td></tr>', table, re.S)
pdf = PdfReader(PDF)
pdftext = re.sub(r"\s+", "", unicodedata.normalize("NFC", "".join(p.extract_text() for p in pdf.pages)))


def numbers(place):
    out = set()
    for a, b in re.findall(r"(\d+) to (\d+)", place):
        out |= set(range(int(a), int(b) + 1))
    rest = re.sub(r"\d+ to \d+", "", re.sub(r"^\d+ of the ", "", place))
    return out | set(map(int, re.findall(r"\b\d+\b", rest)))


def look(piece, f, place):
    """lines or rows of the named file that hold this piece"""
    hits = []
    want = numbers(place) if re.search(r"\b(lines?|rows?)\b", place) else set()
    for sheet, content in files[f].items():
        for i, line in content.items():
            if want and i not in want:
                continue
            if piece in line or piece in line.replace(" | ", ";"):
                hits.append(i)
    return hits


bad = total = 0
for n, statement, where, words in rows:
    named = []
    for part in where.split("<br>"):
        part = html.unescape(part)
        if ", _KW48.csv" in part:
            named += [("Rueckmeldungen_KW47.csv", ""), ("Rueckmeldungen_KW48.csv", "")]
            continue
        f, _, place = part.partition(", ")
        assert f in files, f
        named.append((f, place))
    quotes = [html.unescape(re.sub("<.*?>", "", x)) for x in re.findall(r'<span class="q">(.*?)</span>', words, re.S)]
    for quote in quotes:
        pieces = [p.strip() for p in quote.split("…") if p.strip()]
        ok = None
        for f, place in named:
            sets = [set(look(p, f, place)) for p in pieces]
            same = set.intersection(*sets) if sets else set()
            if same:
                ok = (f, sorted(same)[:3], len(same))
                break
        total += 1
        inpdf = re.sub(r"\s+", "", quote) in pdftext
        if not ok or not inpdf:
            bad += 1
        print("%2s  %-7s %s  <- %s" % (n, "ok" if ok and inpdf else "MISSING", quote, ok))
print()
print("evidence rows", len(rows), "| copied pieces", total, "| not found", bad, "| pages in the PDF", len(pdf.pages), "| page size mm",
      [round(float(x) / 72 * 25.4) for x in pdf.pages[0].mediabox[2:]])
