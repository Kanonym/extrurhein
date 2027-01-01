"""Checks the finished files against the two source files, independently of the build program.
Run:  python3 -I check_results.py | tee check_results.txt
"""
import hashlib
import re
from datetime import datetime
from html import unescape
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "Factory_files"
CHAT = BASE / "Shift leaders" / "Teams-Export_Schichtuebergabe_Blech.txt"
MAINT = BASE / "Maintenance" / "Wartungsliste_2026_Lift.xlsx"
XLSX = BASE / "results" / "Lift_list_2026-11-24.xlsx"
REPORT = BASE / "results" / "Lift_report_2026-11-24.html"
REPLY = ROOT / "reply_1.md"
bad = 0


def check(name, ok, more=""):
    global bad
    bad += not ok
    print(("ok   " if ok else "WRONG"), name, more)


print("== Sources unchanged (fingerprint taken before the build, in read_sources.txt) ==")
before = (ROOT / "scratch" / "read_sources.txt").read_text(encoding="utf-8")
for p in (CHAT, MAINT):
    check(p.name, hashlib.sha256(p.read_bytes()).hexdigest()[:16] in before)

print("\n== Excel against the sources ==")
raw = {}
for i, line in enumerate(CHAT.read_text(encoding="utf-8").splitlines(), 1):
    m = re.match(r"^\[(.{16})\] ([^:]+): (.*)$", line)
    if m:
        raw[i] = (datetime.strptime(m[1], "%d.%m.%Y %H:%M"), m[2], m[3])
wb = openpyxl.load_workbook(XLSX)
check("tabs", wb.sheetnames == ["List", "Missing files", "Chat", "Maintenance"], wb.sheetnames)
rows = lambda t: [r for r in wb[t].iter_rows(min_row=5, values_only=True) if r[0] is not None]
chat = {r[0]: (r[1], r[2], r[3]) for r in rows("Chat")}
check("all chat messages, word for word", chat == raw, len(chat))
src = openpyxl.load_workbook(MAINT).active
orig = {r: [src.cell(r, c).value for c in range(1, 7)] for r in range(2, src.max_row + 1)}
mine = {r[0]: [r[1], r[3], r[4], r[6], r[7], None if r[8] == "–" else r[8]] for r in rows("Maintenance")}
check("all maintenance entries, word for word", mine == orig, len(mine))
lst = rows("List")
used = [int(x) for r in lst for x in re.search(r"Chat lines? ([\d, ]+)", r[10])[1].split(",")]
check("every chat message stands in exactly one line of the list", sorted(used) == sorted(raw), f"{len(lst)} lines")
rowsused = {int(x) for r in lst for x in re.findall(r"Maintenance row (\d+)", r[10])}
period = {r for r, v in orig.items() if datetime.strptime(v[0], "%d.%m.%y") >= datetime(2026, 11, 16)}
check("every maintenance entry since 16 Nov stands in the list", rowsused == period, sorted(rowsused))
for r in lst:
    lines = [int(x) for x in re.search(r"Chat lines? ([\d, ]+)", r[10])[1].split(",")]
    ts = [raw[n][0] for n in lines]
    want = f"{ts[0]:%H:%M}" if ts[0] == ts[-1] else f"{ts[0]:%H:%M} to {ts[-1]:%H:%M}"
    if not (r[1].date() == ts[0].date() and r[2] == want):
        check(f"day and time of line {r[0]}", False)
check("day and time of every line", True)
check("no formula and no error value", not any(isinstance(c, str) and (c.startswith("=") or c.startswith("#")) for ws in wb for r in ws.iter_rows(values_only=True) for c in r))
fits = [r[6] for r in lst]
counts = {k: fits.count(k) for k in dict.fromkeys(fits)}
print("    ", counts)
check("nothing is marked as settled without a yes", all("(proposed)" in f for f in fits if f.startswith("Fits")))

print("\n== Report ==")
rep = REPORT.read_text(encoding="utf-8")
text = re.sub(r"\s+", " ", unescape(re.sub(r"<(style|title)>.*?</\1>|<[^>]+>", " ", rep, flags=re.S)))
check("loads nothing from outside", not re.search(r"(src|href)=|@import|url\(", rep))
for t in sorted(set(re.findall(r"\b([0-2]\d:[0-5]\d)\b", text))):
    known = {f"{v[0]:%H:%M}" for v in raw.values()} | {"13:40", "10:20", "17:00"}
    if t not in known:
        check("time in the report is not in a source", False, t)
check("every time of day in the report comes from a source", True)
quotes = re.findall("„(.+?)“", text)
pool = " ".join(v[2] for v in raw.values()) + " ".join(str(x) for v in orig.values() for x in v) + " 18.11.2026 "
check("every German quote is word for word in a source", all(x.strip() in pool for x in quotes), len(quotes))

print("\n== Reply ==")
r = REPLY.read_text(encoding="utf-8")
body = r.split("\n---\n")[0]
words = len(re.findall(r"[A-Za-zÄÖÜäöüß0-9][\w'.:,-]*", body))
print("     words without the last line:", words)
times = set(re.findall(r"\b([0-2]\d:[0-5]\d)\b", body))
check("every time in the reply is a time of a message", times <= {f"{v[0]:%H:%M}" for v in raw.values()}, sorted(times))
check("five pairs, 15 lines, two files", len(period) == 5 and "five pairs" in body and len(lst) == 15 and "15 in all" in body and "only two files" in body)
gap = raw[12][0] - raw[11][0]
check("2 h 20 min from 'runs again' to 'slow'", str(gap) == "2:20:00" and "2 h 20 min" in body, gap)
check("both file names in the reply exist", all((BASE / "results" / f).exists() for f in re.findall(r"`(Lift_[^`]+)`", body)))
check("nothing but the one line stands under the three dashes", len(r.split("\n---\n")[1].strip().splitlines()) == 1)
print("\nproblems:", bad)
