#!/usr/bin/env python3
"""Read the finished files in results/ back and test them against the sources.

Run:  cd /srv/cases/offers/scratch && python3 05_check.py | tee 05_check.txt

1 every quote in the evidence table stands word for word in the file named beside it
2 every reference number on the page leads to a row, every row is used
3 every number in a statement with references also stands in one of its rows
4 the evidence table is the last thing on the page; the page loads nothing from outside
5 mails: one recipient each, taken from the case files; unsent; no word about other
  suppliers or their offers, no price or order number from SAP in the mails that go out
6 the reply has at most 80 words
"""
import csv
import email
import email.policy
import io
import pathlib
import re
import sys

import openpyxl
import pdfplumber
from bs4 import BeautifulSoup

ROOT = pathlib.Path("/srv/cases/offers/Filter_offers")
RES = ROOT / "results"
bad = 0


def verdict(good, text):
    global bad
    bad += not good
    print("  %s  %s" % ("ok  " if good else "FAIL", text))


norm = lambda t: re.sub(r"\s+", " ", t).strip()


def corpus(rel):
    p = ROOT / rel
    if p.suffix == ".pdf":
        with pdfplumber.open(str(p)) as pdf:
            parts = [pg.extract_text() for pg in pdf.pages]
            for pg in pdf.pages:
                for t in pg.extract_tables():
                    parts += [" ".join((c or "") for c in r) for r in t] + [c for r in t for c in r if c]
        return [norm(x) for x in parts]
    if p.suffix == ".eml":
        m = email.message_from_bytes(p.read_bytes(), policy=email.policy.default)
        raw = p.read_bytes().decode("ascii", "replace")
        body = next(x for x in m.walk() if x.get_content_type() == "text/plain").get_content()
        return [norm("%s: %s" % (k, m[k])) for k in m.keys()] + [norm(body), norm(raw.split("\r\n\r\n")[0])]
    if p.suffix == ".xlsx":
        wb = openpyxl.load_workbook(p)
        return wb.sheetnames + [str(c) for ws in wb for r in ws.iter_rows(values_only=True) for c in r if c is not None]
    return p.read_bytes().decode("cp1252").splitlines()


page = (RES / "bid-comparison.html").read_text(encoding="utf-8")
soup = BeautifulSoup(page, "lxml")

print("1 QUOTES")
cache = {}
quotes = soup.select("table.evidence .q")
for q in quotes:
    f, text = q["data-file"], q.get_text().strip("“”")
    cache.setdefault(f, corpus(f))
    # a cell of a table (xlsx) must match as a whole, everything else as a stretch of text
    hit = any(norm(text) == norm(c) for c in cache[f]) if f.endswith(".xlsx") and text != "Filterelemente" else any(norm(text) in c for c in cache[f])
    verdict(hit, "%-52s %s" % (f, text))
print("  %d quotes" % len(quotes))
for tr in soup.select("table.evidence tbody tr"):
    c = tr.select_one(".calc")
    if c and c.get_text().startswith("Nothing"):
        words = [w.strip() for w in c.get_text().split(" for: ")[1].split(",")]
        files = [tr] + [t for t in tr.find_next_siblings("tr")[:int(tr.td.get("rowspan", 1)) - 1]]
        for t in files:
            f = re.search(r"Offers/\S+\.(pdf|eml|xlsx)", t.select_one("td.path").get_text()).group(0)
            text = " ".join(corpus(f)).lower() if not f.endswith(".eml") else norm(email.message_from_bytes(
                (ROOT / f).read_bytes(), policy=email.policy.default).get_body(("plain",)).get_content()).lower()
            hits = [w for w in words if w.lower() in text]
            verdict(not hits, "%-52s none of these words: %s %s" % (f, ", ".join(words), hits or ""))

print("\n2 REFERENCES")
rows = {}
current = None
for tr in soup.select("table.evidence tbody tr"):
    idc = tr.find("td", id=re.compile(r"^e\d+$"))
    if idc:
        current = int(idc["id"][1:])
        rows[current] = ""
    if current and "group" not in (tr.get("class") or []):
        rows[current] += " " + tr.get_text(" ")
used = {int(a["href"][2:]) for a in soup.select("sup.ref a")}
verdict(used == set(rows), "%d rows, %d of them referenced on the page" % (len(rows), len(used)))

print("\n3 NUMBERS IN STATEMENTS")
MONTH = dict(zip("january february march april may june july august september october november december".split(), range(1, 13)))
MONTH.update({k[:3]: v for k, v in list(MONTH.items())})


def numbers(t):
    """numbers as floats; dates in words or 11.12.2026 as (day, month)"""
    t = norm(t)
    out = set()
    for d, m in re.findall(r"\b(\d{1,2}) (January|February|March|April|May|June|July|August|September|October|November|December|Jan|Jun|Sep|Oct|Nov|Dec)\b", t):
        out.add((int(d), MONTH[m.lower()]))
    for d, m in re.findall(r"\b(\d{1,2})\.(\d{1,2})\.(?:\d{4})?", t):
        out.add((int(d), int(m)))
    t = re.sub(r"\b(\d{1,2}) (January|February|March|April|May|June|July|August|September|October|November|December|Jan|Jun|Sep|Oct|Nov|Dec)( \d{4})?\b", " ", t)
    t = re.sub(r"\b\d{1,2}\.\d{1,2}\.(\d{4})?", " ", t)
    t = re.sub(r"(FLT-4711-\d+|KT-0417|N-7731|LA-26-2207|26-318|Test report 2\.2|test report 2\.2|Rev\. [ABC]|Mails? \d( (to|and) \d)?|mail \d|CNC 3|BAZ3)", " ", t)
    for x in re.findall(r"\d[\d.,]*", t):
        x = x.strip(".,")
        cand = set()
        if re.fullmatch(r"\d{1,3}(,\d{3})+", x):
            cand |= {float(x.replace(",", "")), float(x.replace(",", "."))}
        elif "," in x:
            cand.add(float(x.replace(".", "").replace(",", ".")))
        else:
            cand.add(float(x) if x.count(".") < 2 else None)
        out.add(frozenset(c for c in cand if c is not None))
    return out


def covered(n, pool):
    if isinstance(n, tuple):
        return n in pool
    return any(isinstance(p, frozenset) and n & p for p in pool)


# the page header is left out: its date and time come from the person's message, not from a file
blocks = [b for sec in soup.select("section") if not sec.select("table.evidence")
          for b in sec.select("td, li, p, th") if b.select("sup.ref")]
tested = 0
for b in blocks:
    ids = {int(a["href"][2:]) for a in b.select("sup.ref a")}
    text = BeautifulSoup(str(b), "lxml")
    for x in text.select("sup.ref"):
        x.decompose()
    tr = b.find_parent("tr")
    label = " " + tr.find("th").get_text(" ") if b.name == "td" and tr and tr.find("th") else ""
    pool = numbers(" ".join(rows[i] for i in ids) + label)
    t = norm(text.get_text(" "))
    lost = [n for n in numbers(t) if not covered(n, pool)]
    tested += len(numbers(t))
    if lost:
        verdict(False, "%s -> not in rows %s: %s" % (t[:110], sorted(ids), lost))
print("  %d statements with references, %d numbers tested" % (len(blocks), tested))

print("\n4 PAGE")
last = soup.main.find_all("section")[-1]
verdict(bool(last.select("table.evidence")) and not last.table.parent.find_next_siblings(), "evidence table is the last element of the page")
verdict(not re.search(r"(src|href)=\"(?!#)|url\(|https?://", page), "no link and no file from outside")

print("\n5 MAILS")
SUPP = {"hasselbrink": "Hasselbrink", "norderau": "Norderau", "lohsiepen": "Lohsiepen", "tannweiler": "Tannweiler"}
req = email.message_from_bytes((ROOT / "Request/20261126_Anfrage_Filterelement.eml").read_bytes(), policy=email.policy.default)
known = {a.addr_spec for a in req["To"].addresses} | {"qualitaet@extrurhein.example"}
sap = [r["Preis EUR je Stueck"] for r in csv.DictReader(io.StringIO((ROOT / "SAP/Bestellungen_FLT.csv").read_bytes().decode("cp1252")), delimiter=";")]
sap += [r["Einkaufsbeleg"] for r in csv.DictReader(io.StringIO((ROOT / "SAP/Bestellungen_FLT.csv").read_bytes().decode("cp1252")), delimiter=";")]
for p in sorted(RES.glob("*.eml")):
    m = email.message_from_bytes(p.read_bytes(), policy=email.policy.default)
    to = [a.addr_spec for a in m["To"].addresses]
    body = m.get_body(("plain",)).get_content()
    print("  %s -> %s | %s" % (p.name, to, m["Subject"]))
    verdict(len(to) == 1 and to[0] in known and not m["Cc"] and not m["Bcc"], "one recipient, address from the case files")
    verdict(m["X-Unsent"] == "1" and m["Date"] is None, "marked as unsent, no date")
    if to[0] != "qualitaet@extrurhein.example":
        others = [n for k, n in SUPP.items() if k not in to[0] and n.lower() in (body + m["Subject"]).lower()]
        verdict(not others, "no other supplier named %s" % (others or ""))
        verdict(not [x for x in sap if x in body], "no price and no order number from SAP")
        verdict(not re.search(r"andere[ns]? Angebot|Wettbewerb|Mitbewerb|günstiger|teurer|1\.320|165 Euro|Schicht|Zielpreis", body), "nothing about other offers, a target price or our loss")
        if "lohsiepen" not in to[0]:
            verdict("noch keine Bestellung" in body, "says that it is not an order")
    for a in m.iter_attachments():
        verdict((ROOT / "Request" / a.get_filename()).read_bytes() == a.get_content(), "attachment identical with Request/" + a.get_filename())

print("\n6 REPLY")
reply = pathlib.Path("/srv/cases/offers/reply_1.md")
if reply.exists():
    t = reply.read_text(encoding="utf-8")
    words = [w for w in t.split() if re.search(r"\w", w)]
    verdict(len(words) <= 80, "%d words in reply_1.md, all lines counted" % len(words))
else:
    print("  not written yet")
print("\nRESULT: %s" % ("everything passed" if not bad else "%d points failed" % bad))
sys.exit(bool(bad))
