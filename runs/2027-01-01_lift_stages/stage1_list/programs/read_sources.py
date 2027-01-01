"""Reads the two files in Factory_files and prints everything that is in them.
Changes nothing. Run:  python3 -I read_sources.py | tee read_sources.txt
"""
import hashlib
import re
from datetime import datetime
from pathlib import Path

import openpyxl

BASE = Path(__file__).resolve().parents[1] / "Factory_files"
CHAT = BASE / "Shift leaders" / "Teams-Export_Schichtuebergabe_Blech.txt"
MAINT = BASE / "Maintenance" / "Wartungsliste_2026_Lift.xlsx"
NOW = datetime(2026, 11, 24, 13, 40)          # given by the person

print("== 1. Files in the folder (without results) ==")
files = [p for p in sorted(BASE.rglob("*")) if p.is_file() and "results" not in p.parts]
for p in files:
    print(f"{p.relative_to(BASE)} | {p.stat().st_size} bytes | sha256 {hashlib.sha256(p.read_bytes()).hexdigest()[:16]}"
          f" | date on disk {datetime.fromtimestamp(p.stat().st_mtime):%d.%m.%Y %H:%M}")
print("files:", len(files))

print("\n== 2. Chat, line by line ==")
pat = re.compile(r"^\[(\d\d\.\d\d\.\d{4} \d\d:\d\d)\] ([^:]+): (.*)$")
msgs, other = [], []
for n, line in enumerate(CHAT.read_text(encoding="utf-8").splitlines(), 1):
    m = pat.match(line)
    if m:
        msgs.append((n, datetime.strptime(m[1], "%d.%m.%Y %H:%M"), m[2], m[3]))
    elif line.strip():
        other.append((n, line))
for n, t, who, text in msgs:
    print(f"line {n:2} | {t:%a %d.%m.%Y %H:%M} | {who} | {text}")
print("lines that are not messages:", other)
print("messages:", len(msgs), "| first", msgs[0][1], "| last", msgs[-1][1], "| age of the last at 13:40:", NOW - msgs[-1][1])
print("in time order:", all(a[1] <= b[1] for a, b in zip(msgs, msgs[1:])))
print("senders:", sorted({m[2] for m in msgs}))

print("\n== 3. Maintenance list, row by row ==")
wb = openpyxl.load_workbook(MAINT)
print("sheets:", [(ws.title, ws.dimensions, ws.sheet_state) for ws in wb])
print("saved (file property, UTC):", wb.properties.modified)
ws = wb.active
head = [c.value for c in ws[1]]
print("columns:", head)
rows = []
for r in range(2, ws.max_row + 1):
    vals = [ws.cell(r, c).value for c in range(1, len(head) + 1)]
    rows.append((r, vals))
    print(f"row {r} |", " | ".join("" if v is None else str(v) for v in vals),
          "| types:", {type(v).__name__ for v in vals if v is not None})
print("entries:", len(rows), "| comments in cells:", sum(1 for r in ws.iter_rows() for c in r if c.comment),
      "| hidden rows:", sum(1 for d in ws.row_dimensions.values() if d.hidden))

print("\n== 4. Does any text name a transport, an order or a tray number? ==")
texts = [(f"chat line {n}", t) for n, _, _, t in msgs]
texts += [(f"maintenance row {r}", " / ".join(str(v) for v in (vals[2], vals[5]) if v)) for r, vals in rows]
for label, rx in [
    ("word Transport, Fahrt, Fahrauftrag, Auftrag, Order", r"transport|fahrt|auftrag|order"),
    ("tray followed by a number (Kassette 12, Kassette Nr. 12)", r"kassette\w*\s*(nr\.?|no\.?|#)?\s*\d"),
    ("from/to (von ... nach ...)", r"\bvon\b.*\bnach\b"),
]:
    hits = [(w, t) for w, t in texts if re.search(rx, t, re.I)]
    print(f"{label}: {len(hits)} hits", hits)
print("every text with a number in it:")
for w, t in texts:
    for num in re.findall(r"\S*\d\S*", t):
        print(f"   {num!r:10} in {w}: {t}")
print("texts that mention a tray (Kassette):")
for w, t in texts:
    if re.search("kassette", t, re.I):
        print(f"   {w}: {t}")
print("column names of the maintenance list that could hold a transport number: none of", head)
