#!/usr/bin/env python3
"""Step 10, checks:
A. do the first calculation (steps 2 to 7, printed in the .txt files) and the second one (step 8) agree?
B. is every number in the report's text and in the reply covered by the figures table, or on the short list of numbers
   that are not computed (dates, manual sections, names, proposals)?"""
import json, os, re
from bs4 import BeautifulSoup
S = "/srv/desk/g/scratch/"; D = json.load(open(S+"figures.json")); n = D["aux"]["n"]; rd = lambda f: open(S+f, encoding="utf-8").read()
t2, t3, t4, t5, t6, t7 = (rd(f) for f in ("02_clock_offset.txt", "03_rule_check.txt", "04_homing_and_waits.txt", "05_other_causes.txt", "06_which_clock.txt", "07_third_clock_and_drift.txt"))
g = lambda pat, txt: re.search(pat, txt).groups()
ex = [int(x) for x in re.findall(r"(?:before|after) \{0: (\d+)", t3)]
pairs = [
 ("trips", g(r"trips replayed: (\d+)", t3)[0], n["trips"].replace(",", "")), ("exact", str(sum(ex)), n["exact"].replace(",", "")),
 ("late, all during the drive home", g(r"late departures: (\d+) \| START fell 0 to 20 s after a GRUNDSTELLUNG line: \1", t4)[0], n["late"]), ("unexplained", "0" if "not explained that way: []" in t4 else "?", n["odd"]),
 ("step", g(r"since the stop: (\d+) s", t7)[0], n["step_s"]), ("offset after, last value", g(r"AFTER: n=\d+ min -?\d+ median \S+ max (\d+)", t2)[0], n["step_s"]),
 ("wait before", "%s %s" % g(r"all\s+before\s+(\d+)\s+\S+\s+(\S+)", t4), n["nb"]+" "+n["wb"]), ("wait after", "%s %s %s %s" % g(r"all\s+after\s+(\d+)\s+(\S+)\s+(\S+)\s+\S+\s+(\S+)", t4), " ".join((n["na"], n["wa_min"], n["wa"], n["wa_max"]))),
 ("longer than 4 min", "%s %s" % g(r"longer than 4 min: before (\d+) of \d+, after (\d+)", t4), n["o4b"]+" "+n["o4a"]), ("longest idle", g(r"after\s+standstills.*?longest (\S+)", t4)[0], n["idle_max"]),
 ("recalculated waits", " ".join(re.findall(r"clock right: median (\S+?),", t4)), " ".join((n["fx1"], n["fx2"], n["fx3"]))),
 ("range from the breaks", "%s %s" % g(r"in a break:\s+\['(\S+) to (\S+?)'\]", t7), n["rg_lo"]+" "+n["rg_hi"]), ("breaks", "0 of %s, %s of 6" % g(r"before 0 of (\d+), since the stop (\d+) of 6", t7), n["br_b"]+", "+n["br_a"]),
 ("with 4:10 added", g(r"with 4:10 added\s+inside: (\d+)", t6)[0], n["br_c"][0]), ("drift", g(r"before n=378.*?drift (\S+) s per day", t7)[0], n["drift"]),
 ("starts on a half minute", "%s %s" % g(r"after\s+exactly on :00 or :30: (\d+), a few seconds later \(drive home in progress\): (\d+)", t5), "%s %d" % (n["half_ok"], int(n["half_all"])-int(n["half_ok"]))),
 ("trip times after", "%d %d" % tuple(float(x) for x in re.findall(r"after\s+n=\s*\d+\s+min\s+\d+\s+median\s+(\S+)", t5)[:2]), n["tu_a"]+" "+n["td_a"]), ("target free as last condition", g(r"last condition: (\d+) of", t5)[0], "0"),
 ("last order before, first after", "%s %s" % g(r"last order before the stop: \S+ (\S+) \| first order after it: \S+ (\S+)", t7), n["last_ok"]+" "+n["first_off"]), ("tray left today", "%s %s" % g(r"2026-11-24 ST01 tray 0110 brought (\S+), taken off (\S+)", t7), n["lb_in"]+" "+n["lb_out"]),
]
print("A. First against second calculation"); bad = 0
for name, a, b in pairs:
    ok = a == b; bad += not ok; print("   %-34s %-28s %-28s %s" % (name, a, b, "same" if ok else "DIFFERENT"))
print("   different:", bad)

print("\nB. Numbers in the text that are not in the figures table")
num = re.compile(r"(?<![\w.,:-])-?\d+(?:[:.,]\d+)*(?![\w])"); table = " ".join(" ".join(r) for r in D["figures"].values()); known = set(num.findall(table)) | set(x.lstrip("-") for x in num.findall(table))
soup = BeautifulSoup(open("/srv/desk/g/Factory_files/results/Lift_diagnosis_2026-11-24.html", encoding="utf-8").read(), "html.parser")
for x in soup(["style", "svg", "title"]): x.decompose()
for x in soup.find_all("section"):
    if x.h2 and x.h2.get_text().startswith("Every figure"): x.decompose()
texts = {"report": soup.get_text(" ")}
if os.path.exists("/srv/desk/g/reply_1.md"): texts["reply"] = open("/srv/desk/g/reply_1.md", encoding="utf-8").read()
for name, t in texts.items():
    miss = {}
    for m in num.finditer(t):
        if m.group() not in known: miss.setdefault(m.group(), []).append(" ".join(t[max(0, m.start()-45):m.end()+25].split()))
    print("  ", name, "numbers:", len(num.findall(t)), "| not in the table:", len(miss))
    for k, v in miss.items(): print("      %-9s %s" % (k, v[0]))
    if name == "reply": print("   words in the reply:", len(re.findall(r"[^\s|*#-][^\s|]*", t)))
