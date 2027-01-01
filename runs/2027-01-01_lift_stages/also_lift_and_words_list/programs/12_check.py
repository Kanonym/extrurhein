"""Checks the finished files against the sources, with a second, separate way of reading the logs."""
import collections
import datetime as dt
import glob
import html
import os
import re
import subprocess

import openpyxl
import pandas as pd

B = "/srv/desk/j/Factory_files"
X = B + "/results/Lift_transports_16-24_Nov_2026.xlsx"
R = B + "/results/Lift_report_24_Nov_2026.html"
REPLY = "/srv/desk/j/reply_1.md"
ok = True


def check(name, good, more=""):
    global ok
    ok = ok and bool(good)
    print(("ok   " if good else "WRONG"), name, more)


# --- the logs, read a second time with pandas
parts = []
raw = {}
for p in sorted(glob.glob(B + "/The lift/LiftControl_*.log")):
    d = pd.read_csv(p, sep=";", skiprows=1, dtype=str, keep_default_na=False)
    d["day"] = os.path.basename(p)[12:20]
    d["line"] = range(3, 3 + len(d))
    raw[os.path.basename(p)[12:20]] = open(p, encoding="utf-8").read().splitlines()
    parts.append(d)
log = pd.concat(parts, ignore_index=True)
log["t"] = pd.to_datetime(log["Zeit"], format="%d.%m.%Y %H:%M:%S")
log["id"] = log["Auftrag"].str.replace("ID=", "")
piv = log[log["id"] != ""].pivot(index="id", columns="Ereignis", values="t")
info = log[log["Ereignis"] == "AUFTRAG_EIN"].set_index("id")["Angaben"].str.extract(r"Q=(\S+) Z=(\S+) START=(.+)")
info.columns = ["q", "z", "start"]
info["start"] = pd.to_datetime(info["start"], format="%d.%m.%Y %H:%M:%S")
tray = log[log["Ereignis"] == "AUFTRAG_EIN"].set_index("id")["Ladungstraeger"].str.replace("LHM=", "")

# --- the Excel file
wf, wv = openpyxl.load_workbook(X), openpyxl.load_workbook(X, data_only=True)
f, v = wf["Transports"], wv["Transports"]
last = f.max_row
ids = [f.cell(r, 1).value for r in range(3, last + 1)]
check("one line for each order number, none twice, none missing", sorted(map(str, ids)) == sorted(piv.index) and len(set(ids)) == len(ids), len(ids))
check("sorted by order number", ids == sorted(ids))
wrong = []
bl = log[log["Ereignis"].isin(["PLATZ_BELEGT", "PLATZ_FREI"])]
barrier = set(zip(bl["Ereignis"], bl["Ladungstraeger"].str[4:], bl["Angaben"], bl["t"]))
used_b = collections.Counter()
cells = 0
for r in range(3, last + 1):
    i = str(f.cell(r, 1).value)
    g = lambda c: f.cell(r, c).value
    exp = {6: piv.at[i, "AUFTRAG_EIN"], 7: info.at[i, "start"], 9: piv.at[i, "FAHRT_START"], 10: piv.at[i, "LHM_AUF"], 11: piv.at[i, "LHM_AB"], 12: piv.at[i, "FERTIG"]}
    for c, e in exp.items():
        cells += 1
        if pd.isna(e):
            if g(c) != "not yet":
                wrong.append((i, c, g(c), e))
        elif g(c) != e.to_pydatetime():
            wrong.append((i, c, g(c), e))
    if (g(3), g(4), g(5)) != (tray.at[i], info.at[i, "q"], info.at[i, "z"]) or not isinstance(g(3), str):
        wrong.append((i, "tray or places", g(3), g(4), g(5)))
    for c, ev, place in ((8, "PLATZ_BELEGT", g(4)), (13, "PLATZ_FREI", g(4) if g(4).startswith("ST") else g(5))):
        if isinstance(g(c), dt.datetime):
            k = (ev, g(3), place, pd.Timestamp(g(c)))
            used_b[k] += 1
            if k not in barrier:
                wrong.append((i, c, "not in the log", k))
check("all times, trays and places are exactly as printed in the logs", not wrong, "%d times compared, %s" % (cells, wrong[:3]))
check("every light barrier line is used once", len(used_b) == len(barrier) and max(used_b.values()) == 1, "%d of %d" % (len(used_b), len(barrier)))

# --- formulas
bad = []
nform = 0
for r in range(3, last + 1):
    for c, (a, b) in {15: (7, 6), 16: (9, 7), 17: (10, 8), 18: (12, 9)}.items():
        x = f.cell(r, c).value
        if isinstance(x, str) and x.startswith("="):
            nform += 1
            e = (f.cell(r, a).value - f.cell(r, b).value).total_seconds()
            got = v.cell(r, c).value
            got = got.total_seconds() if hasattr(got, "total_seconds") else (got.hour * 3600 + got.minute * 60 + got.second if hasattr(got, "hour") else got * 86400)
            if abs(got - e) > 0.6:
                bad.append((r, c, got, e))
check("calculated differences are right", not bad, "%d formulas, %s" % (nform, bad[:3]))
err = [(ws.title, c.coordinate, c.value) for ws in wv for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("#")]
emp = [(ws.title, c.coordinate) for ws in wf for row in ws.iter_rows() for c in row if c.data_type == "f" and wv[ws.title][c.coordinate].value is None]
check("no error values, no formula without a value", not err and not emp, "%s %s" % (err[:3], emp[:3]))

# --- log line numbers
seen = collections.Counter()
bad = []
for r in range(3, last + 1):
    i, t = str(f.cell(r, 1).value), f.cell(r, 3).value
    for part in f.cell(r, 25).value.split("; "):
        m = re.match(r"(\d\d)\.(\d\d)\.: (.+)$", part)
        day = "2026" + m.group(2) + m.group(1)
        for ln in map(int, m.group(3).split(", ")):
            s = raw[day][ln - 1]
            seen[(day, ln)] += 1
            if not ("ID=%s;" % i in s or (";PLATZ_" in s and "LHM=%s;" % t in s)):
                bad.append((i, day, ln, s))
need = {(d, l) for d, l in zip(log["day"], log["line"]) if raw[d][l - 1].split(";")[1] in
        ("AUFTRAG_EIN", "FAHRT_START", "LHM_AUF", "LHM_AB", "FERTIG", "PLATZ_BELEGT", "PLATZ_FREI")}
check("the named log lines are the right ones, each used once, none left out", not bad and set(seen) == need and max(seen.values()) == 1, "%d lines" % len(seen))

# --- texts of the other files are word for word
squash = lambda s: re.sub(r"\s+", " ", s)
chat = open(B + "/Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt", encoding="utf-8").read()
ws = openpyxl.load_workbook(B + "/Maintenance/Wartungsliste_2026_Lift.xlsx")["Lift"]
mlist = [[str(c or "") for c in row] for row in ws.iter_rows(min_row=2, values_only=True)]
pdf = {k: squash(subprocess.run(["pdftotext", "-layout", B + p, "-"], capture_output=True, text=True).stdout) for k, p in
       (("Service report", "/Maintenance/Servicebericht_20261123.pdf"), ("Manual (excerpt)", "/The lift/Handbuch_LiftControl_Auszug.pdf"))}
o = wv["Other files"]
bad, cnt = [], collections.Counter()
for r in range(4, o.max_row + 1):
    fn, where, when, who, text = [o.cell(r, c).value for c in range(1, 6)]
    cnt[fn] += 1
    if fn.startswith("Chat"):
        good = "[%s] %s: %s" % (when, who, text) == chat.splitlines()[int(where.split()[1]) - 1]
    elif fn.startswith("Maint"):
        m = mlist[int(where.split()[1]) - 2]
        good = text == m[2] + ("; Bemerkung: " + m[5] if m[5] else "") + "; %s Std." % m[4] and when.startswith(m[0]) and who == m[3]
    else:
        words = [w for w in re.split(r"[;,.:] ?| bis ", text) if w]
        good = all(w in pdf[fn] for w in words)
    if not good:
        bad.append((r, fn, text))
check("German texts are word for word as in the files", not bad, "%s %s" % (dict(cnt), bad[:3]))
quoted = [q for r in range(3, last + 1) for c in (20, 21) for q in re.findall("„(.+?)“", str(f.cell(r, c).value))]
allm = " ".join(" ".join(m) for m in mlist)
check("quotes in the list are word for word", all(q in chat or q in allm for q in quoted), "%d quotes" % len(quoted))

info = info.loc[piv.index]
# --- results by a second count
res = collections.Counter(f.cell(r, 2).value for r in range(3, last + 1))
swap = pd.Timestamp("2026-11-23 16:00")
check("transports since the swap", (piv["AUFTRAG_EIN"] > swap).sum() == res["Does not fit: clock"] + res["Open, and clock does not fit"], dict(res))
lead = (info["start"] - piv["AUFTRAG_EIN"]).dt.total_seconds()
same = info["start"].dt.date == piv["AUFTRAG_EIN"].dt.date
s1 = (info["q"] == "ST01") & same
a, b = lead[s1 & (piv["AUFTRAG_EIN"] < swap)], lead[s1 & (piv["AUFTRAG_EIN"] > swap)]
check("step of 250 s at ST01", b.median() - a.median() == 250, "%s -> %s" % (a.median(), b.median()))
s2 = info["q"].isin(["ST02", "ST03"]) & same
a, b = lead[s2 & (piv["AUFTRAG_EIN"] < swap)], lead[s2 & (piv["AUFTRAG_EIN"] > swap)]
check("step of 250 s at ST02 and ST03", b.median() - a.median() == 250, "%s -> %s" % (a.median(), b.median()))

# --- corrected times must not be in the list
plus = {t + pd.Timedelta(seconds=250) for t in piv.loc[piv["AUFTRAG_EIN"] > swap].stack()}
inlist = {pd.Timestamp(f.cell(r, c).value) for r in range(3, last + 1) for c in range(6, 14) if isinstance(f.cell(r, c).value, dt.datetime)}
orig = set(log["t"]) | set(info["start"])
check("no time in the list that is not printed in a log", inlist <= orig, "%d different times" % len(inlist))

# --- the report
h = open(R, encoding="utf-8").read()
text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<style>.*?</style>", "", h, flags=re.S)))
check("the report loads nothing from outside", not re.findall(r"https?://|src=|@import", h))
check("no open place holders in the report", not re.findall(r"\{[a-z_0-9]+\}|%[sd]", text))

# --- the reply
t = open(REPLY, encoding="utf-8").read()
words = len(re.findall(r"\S+", t))
print("\nreply: %d words, %d lines" % (words, t.count("\n")))
nums = set(re.findall(r"\d[\d,.:]*\d|\d", t))
have = set(re.findall(r"\d[\d,.:]*\d|\d", text)) | {"1", "2", "4"}
print("numbers in the reply that are not in the report:", sorted(nums - have))
print("\nsource files unchanged (size in bytes):", {os.path.basename(p): os.path.getsize(p) for p in sorted(glob.glob(B + "/*/*")) if "/results/" not in p})
print("\nALL CHECKS PASSED" if ok else "\nSOMETHING IS WRONG")
