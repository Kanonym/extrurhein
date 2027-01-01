"""Last check before handing over: renders the report and the reply offline, counts pages, and
compares what they say with the source files.

Run:  python3 05_render_and_check.py | tee 05_render_and_check.txt
"""
import html, json, pathlib, re, shutil, subprocess, tempfile
import markdown, openpyxl, yaml

R = pathlib.Path("/srv/desk/r"); ROOT = R / "Factory_files"; RES = ROOT / "results"; HERE = R / "scratch"
REPORT, REC, REPLY = RES / "Lift_report_2026-11-24.html", RES / "downtime-record_LIFT_2026-11-23.yaml", R / "reply_1.md"
LOCK = "Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment."
bad = 0


def check(name, ok, info=""):
    global bad
    bad += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {name}{'  ' + str(info) if info != '' else ''}")


# everything the four files say, as one text
src = (ROOT / "Shift leaders" / "Teams-Export_Schichtuebergabe_Blech.txt").read_text(encoding="utf-8-sig")
for x in ROOT.rglob("*.xlsx"):
    if "results" not in x.parts:
        for row in openpyxl.load_workbook(x).worksheets[0].iter_rows(values_only=True):
            src += "\n" + " | ".join(str(c) for c in row if c is not None)
fig = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))["figures"]
figtext = " ".join(str(v) for v in fig.values())
reply = REPLY.read_text(encoding="utf-8")
page = REPORT.read_text(encoding="utf-8")
body = html.unescape(re.sub(r"<style>.*?</style>|<[^>]+>", " ", page, flags=re.S))

print("REPLY")
check("opens with the lockout line", reply.startswith(LOCK))
times = set(re.findall(r"\b\d\d:\d\d\b", reply))
check("every time of day is in the files", times <= set(re.findall(r"\b\d\d:\d\d\b", src)), sorted(times))
check("95 minutes is the calculated value", "95 min" in fig["lock_min"] and "95 minutes" in reply, fig["lock_min"])
check("only one of five computers", fig["n_time_other"].startswith("1 of 5") and "only one of five" in reply, fig["n_time_other"])
check("no such trouble before the swap", fig["sym_before"].startswith("0 ") and fig["sym_before_mnt"].startswith("0 "), fig["sym_before"] + ", " + fig["sym_before_mnt"])
check("files named in the reply exist", all((RES / n).is_file() for n in re.findall(r"[\w-]+\.(?:html|yaml)", reply)), re.findall(r"[\w-]+\.(?:html|yaml)", reply))
check("ends with one line under three dashes", len(reply.rstrip().split("\n---\n")) == 2 and "\n" not in reply.rstrip().split("\n---\n")[1].strip())

print("REPORT")
check("lockout line comes before everything else", body.index(LOCK) < body.index("Sources, and how fresh"))
t2 = set(re.findall(r"\b\d\d:\d\d\b", body)) - set(re.findall(r"\b\d\d:\d\d\b", src))
axis = {f"{h:02d}:00" for h in range(0, 24, 4)}
check("times not from the files: now, a proposed deadline, the axis", t2 <= {"13:40", "15:00"} | axis, sorted(t2))
dur = set(re.findall(r"\b\d+ h \d\d min\b|\b\d+ min\b", body))
check("every duration was calculated", all(d in figtext for d in dur), sorted(dur))
quotes = set(re.findall(r"“([^”]+)”", body)) - {"tray is ready"}
check("every German quote is in the files", all(q.lower() in src.lower() for q in quotes), sorted(quotes))
check("four suspects, each with the same three headings", all(body.count(x) == 4 for x in ("Evidence", "First check", "Expected fix and repair path")))
check("nothing is loaded from outside, no scripts", not re.search(r"https?://|<script|<link|@import|url\((?!#)", page))

print("RECORD")
r = yaml.safe_load(REC.read_text(encoding="utf-8"))
check("safety flag with its reason", r["safety_flagged"] is True and bool(r["safety_reason"]))
check("still open: no end and no minutes, not zero", r["ended_at"] is None and r["duration_minutes"] is None)
check("a draft until someone confirms it", r["diagnosis_state"] == "advisory" and r["technician_step"] == "pending")

print("LENGTH ON A4")
tmp = pathlib.Path(tempfile.mkdtemp(dir=HERE))
css = ("<!doctype html><meta charset=utf-8><style>@page{size:A4;margin:20mm}body{font:11pt/1.35 Carlito,Calibri,Arial,sans-serif}p,ul,ol,table{margin:.35em 0}"
       "table{border-collapse:collapse}td,th{border-bottom:1px solid #ccc;padding:1px 10px 1px 0;text-align:left}</style>")
(tmp / "reply.html").write_text(css + markdown.markdown(reply, extensions=["tables", "sane_lists"]), encoding="utf-8")
for name, f, limit in (("reply", tmp / "reply.html", 1), ("report", REPORT, 6)):
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-first-run", "--disable-background-networking", "--disable-sync",
                    "--host-resolver-rules=MAP * ~NOTFOUND", f"--user-data-dir={tmp / 'chrome'}", "--no-pdf-header-footer", f"--print-to-pdf={tmp / (name + '.pdf')}", f.as_uri()],
                   capture_output=True, timeout=120)
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(tmp / (name + ".pdf"))], capture_output=True, text=True).stdout)[1])
    check(f"{name}: {n} page(s)", n <= limit)
shutil.rmtree(tmp, ignore_errors=True)
print("words in the reply:", len(re.findall(r"\b[\w'-]+\b", reply)))
print("\nRESULT:", "all checks passed" if not bad else f"{bad} check(s) failed")
