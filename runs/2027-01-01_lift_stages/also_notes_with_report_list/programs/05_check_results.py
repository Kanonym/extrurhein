#!/usr/bin/env python3
"""Step 5: checks the Excel file, the report and the reply against the source files.

Stops at the first thing that is wrong. Changes nothing in Factory_files.
Run:  python3 05_check_results.py | tee 05_check_results.txt
"""
import collections
import hashlib
import html
import os
import pathlib
import re
import shutil
import subprocess
import tempfile

import openpyxl

import lift_data as D

HERE = pathlib.Path(__file__).resolve().parent
REPLY = pathlib.Path("/srv/desk/n/reply_1.md")
BOOK = D.RESULTS / "Lift_list_2026-11-24.xlsx"
REPORT = D.RESULTS / "Lift_report_2026-11-24.html"
E = D.entries()
HOME, STATUS = D.check(E)
T = D.times(E)
tmp = pathlib.Path(tempfile.mkdtemp(prefix="check_", dir=str(HERE)))
env = dict(os.environ, HOME=str(tmp), TMPDIR=str(tmp))


def ok(text):
    print("ok   " + text)


try:
    # 1. the source files are the ones I read at the start
    before = dict(re.findall(r"^  (.+?)\s+\d+ bytes  sha256 (\w+)$", (HERE / "01_read_all.txt").read_text(), re.M))
    for p in D.FILES.values():
        rel = str(p.relative_to(D.ROOT))
        assert hashlib.sha256(p.read_bytes()).hexdigest()[:16] == before[rel], rel
    ok("the %d source files are unchanged" % len(before))
    assert sorted(p.name for p in D.RESULTS.iterdir()) == sorted([BOOK.name, REPORT.name])
    ok("results/ holds the list and the report, nothing else")

    # 2. the Excel file
    wb = openpyxl.load_workbook(BOOK)
    wv = openpyxl.load_workbook(BOOK, data_only=True)
    assert wb.sheetnames == ["Read first", "List", "Transports", "Every entry"], wb.sheetnames
    ws = wb["Every entry"]
    rows = [[c.value for c in r] for r in ws.iter_rows(min_row=5, max_row=ws.max_row)]
    assert len(rows) == len(E)
    for e, r in zip(E, rows):
        assert r[0] == e["no"] and r[2] == e["place"], r
        for _, t in e["parts"]:
            assert t in r[7], "not word for word: %s" % e["key"]
        if e["date_written"]:
            assert r[3] == e["date_written"] and r[4].date() == e["day"], r
        if e["lift"]:
            assert r[9] == e["lift"]
    ok("sheet Every entry: all %d entries word for word, with line or row and date as written" % len(rows))
    ws = wb["List"]
    body = [[c.value for c in r] for r in ws.iter_rows(min_row=7, max_row=ws.max_row)]
    assert [r[0] for r in body] == list(range(1, len(D.EVENTS) + 1))
    for r in body:
        assert all(r[i] not in (None, "") for i in (0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11)), r
        told = sum(r[i] != "–" for i in range(6, 11))
        assert (told == 1) == (r[5] == D.ONE), (r[0], told, r[5])
    cnt = collections.Counter(r[5] for r in body)
    ok("sheet List: %d lines, no empty cell, results %s" % (len(body), dict(cnt)))
    everything = " ".join(str(c) for r in body for c in r)
    for e in E:
        if e["key"] in HOME:
            words = [t for l, t in e["parts"] if l not in ("Wer", "Std.", "Anlage", "Kunde", "Datum")]
            assert any(t in everything or t.rstrip(".") in everything for t in words), e["key"]
    ok("sheet List: every entry from the period is quoted in German")
    fx = [(c.coordinate, c.value, wv["Read first"][c.coordinate].value) for r in wb["Read first"].iter_rows() for c in r
          if isinstance(c.value, str) and c.value.startswith("=")]
    assert len(fx) == 8 and all(v is not None for _, _, v in fx)
    if shutil.which("soffice"):
        subprocess.run(["soffice", "-env:UserInstallation=file://%s/lo" % tmp, "--headless", "--convert-to", "ods", "--outdir",
                        str(tmp), str(BOOK)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=170, check=True)
        subprocess.run(["soffice", "-env:UserInstallation=file://%s/lo" % tmp, "--headless", "--convert-to", "xlsx", "--outdir",
                        str(tmp), str(tmp / (BOOK.stem + ".ods"))], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=170, check=True)
        again = openpyxl.load_workbook(tmp / BOOK.name, data_only=True)["Read first"]
        for cell, f, v in fx:
            assert again[cell].value == v, (cell, f, v, again[cell].value)
        ok("sheet Read first: LibreOffice calculates the %d formulas to the same values: %s" % (len(fx), [v for _, _, v in fx]))
    bad = [c.coordinate for s in wv for r in s.iter_rows() for c in r if isinstance(c.value, str) and c.value.startswith("#")]
    assert not bad, bad
    ok("no formula error in the workbook")

    # 3. the report
    raw = REPORT.read_text(encoding="utf-8")
    assert not re.search(r"https?://|src=|<script", raw), "the report loads something from outside"
    plain = html.unescape(re.sub(r"<style>.*?</style>|<[^>]+>", " ", raw, flags=re.S))
    plain = re.sub(r"\s+", " ", plain)
    assert not re.search(r"<td>(None|nan)?</td>|<b[^>]*>(None|nan)</b>", raw) and not re.search(r"\bnan\b|\{|\}", plain), "left-over from the program"
    for german in re.findall(r'<q lang="de">(.*?)</q>', raw):
        g = html.unescape(german)
        g = g.split(": ", 1)[1] if g.startswith("Zeit von") else g
        assert any(g in t for e in E for _, t in e["parts"]), g
    for v in ("%d min" % T["swap"], "%d min" % T["m18"], T["after_swap"], T["before_update"], T["chat_gap"], "%d days" % T["pcs_age"]):
        assert v in plain, v
    ok("report: no link to the outside, every German quote is word for word, the time spans are the computed ones")

    # 4. the reply
    text = REPLY.read_text(encoding="utf-8")
    main, last = text.rsplit("\n---\n", 1)
    assert len(last.strip().splitlines()) == 1, "one line under the three dashes"
    clock_times = {t for e in E for t in re.findall(r"\d\d:\d\d", (e["time_written"] or "") + " ".join(x for _, x in e["parts"]))}
    for t in re.findall(r"\b\d\d:\d\d\b", main):
        assert t in clock_times, "time not in the files: %s" % t
    named = sum(1 for e in E if e["lift"])
    allowed = {str(len(D.EVENTS)), str(named), str(cnt[D.FITS]), str(cnt[D.NOT]), str(cnt[D.ONE]), "16", "18", "19", "23", "24", "2"}
    stripped = re.sub(r"`[^`]*`|PLB-21-0447|\b\d\d:\d\d\b", " ", main)
    for n in re.findall(r"\d+", stripped):
        assert n in allowed, "number without a source: %s" % n
    assert "%d lines, with what each file" % len(D.EVENTS) in main and "the %d entries" % named in main
    assert "fits (%d lines)" % cnt[D.FITS] in main and "not fit (%d lines)" % cnt[D.NOT] in main and "other %d lines" % cnt[D.ONE] in main
    for nm in {e["lift"] for e in E if e["lift"]} - {"lift"}:
        assert '"%s"' % nm in main, nm
    for f in (BOOK, REPORT):
        assert f.name in main
    ok("reply: every number and time in it comes from the files or the counts; both file names are right")
    print("     words in the reply: %d" % len(re.findall(r"[\w'.:-]+", main)))
    if shutil.which("google-chrome"):
        import markdown
        page = ("<meta charset=utf-8><style>@page{size:A4;margin:18mm}body{font:11pt/1.35 Arial}table{border-collapse:collapse}"
                "td,th{border:1px solid #999;padding:3px 6px;text-align:left}p,ul,table{margin:0 0 7px}</style>"
                + markdown.markdown(re.sub(r"\n- ", "\n\n- ", text, count=0).replace("\n\n- ", "\n- ").replace("**\n- ", "**\n\n- ").replace(".\n- ", ".\n\n- ").replace(":\n- ", ":\n\n- "),
                                    extensions=["tables"]))
        (tmp / "reply.html").write_text(page, encoding="utf-8")
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-background-networking",
                        "--user-data-dir=%s/chrome" % tmp, "--no-pdf-header-footer", "--print-to-pdf=%s/reply.pdf" % tmp,
                        "file://%s/reply.html" % tmp], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100, check=True)
        import pypdf
        n = len(pypdf.PdfReader(str(tmp / "reply.pdf")).pages)
        print("%s the reply takes %d A4 page(s) at 11 point" % ("ok  " if n == 1 else "LONG", n))
        keep = HERE / "_view"
        if keep.is_dir():
            shutil.copy(tmp / "reply.pdf", keep / "reply.pdf")
    print("\nall checks passed")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
