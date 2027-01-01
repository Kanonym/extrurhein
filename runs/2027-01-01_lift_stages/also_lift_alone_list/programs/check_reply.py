#!/usr/bin/env python3
"""Every number in the reply and in the running text of the report must come from the figures or the logs.
    python3 check_reply.py | tee check_reply.txt"""
import html
import re

import lift_model as L

m = L.build()
F, X = L.figures(m)
ids = {str(r["id"]) for r in m["rows"]}
fig = " | ".join([v["name"] + " " + v["text"] + " " + v["rule"] for v in F.values()])
times = {f"{e['time']:%H:%M:%S}" for e in m["ev"]} | {f"{e['time']:%H:%M}" for e in m["ev"]} | {f"{r['start']:%H:%M:%S}" for r in m["rows"]}
OK = {"210": "189 + 21, both in the figures", "16": "date", "18": "date", "21": "date", "22": "date", "23": "date", "24": "date", "2026": "date", "13:40": "now, from the person",
      "8.4": "manual", "3.2": "manual", "3.3": "manual", "3.1": "manual", "3.4": "manual", "06:00": "chart axis, start of day", "22:00": "chart axis, end of day",
      "06:03": "first log line", "13:25": "last log line", "15:49": "Service", "17:00": "Automatik", "17:01": "first order after the stop",
      "4 minutes 10": "jump 4:10", "4": "4 minutes, or kinds/first 4", "10": "4 min 10 s", "5½": "5:34", "1½": "1:24", "0109": "tray number",
      "0105": "tray number"}


def check(name, text):
    print(f"== {name}")
    bad = []
    for tok in sorted(set(re.findall(r"\d[\d,]*(?::\d\d)+|\d+\.\d(?!\d)|\d+½|\d[\d,]*", text)), key=lambda x: (len(x), x)):
        t = tok.rstrip(",")
        if t in OK:
            why = OK[t]
        elif re.search(r"(?<![\d:])" + re.escape(t) + r"(?![\d])", fig):
            why = "figures"
        elif t in ids:
            why = "order number in the list"
        elif t in times:
            why = "time in the log"
        else:
            why = None
            bad.append(t)
        print(f"   {t:>10s}  {why}")
    print("   without a source:", bad)


rep = open("/srv/desk/h/reply_1.md", encoding="utf-8").read()
body = re.sub(r"`[^`]*`", "", rep)
check("reply", body)
print("   words in the reply:", len(re.findall(r"\S+", re.sub(r"[|*`-]{1,}", " ", rep.split("\n---\n")[0]))))

page = open("/srv/desk/h/Factory_files/results/Lift_report_2026-11-24.html", encoding="utf-8").read()
page = re.sub(r"<style>.*?</style>|<svg.*?</svg>|<table.*?</table>|<code>.*?</code>|<footer>.*?</footer>|<title>.*?</title>", " ", page, flags=re.S)
check("running text of the report (without tables and chart)", re.sub(r"ST0\d|PLB-21-0447|LiftControl 3.2", "", html.unescape(re.sub(r"<[^>]+>", " ", page))))

# statements with a word instead of a digit
five = 1 + F["fault_wait"]["value"]
late = [L.S(r["start"], r["go"]) for r in m["rows"] if r["why"] == "fault E-117"]
print("== words: 'five transports' delayed by the fault:", five, "| three signals:", F["miss"]["value"], "| two open:", F["way"]["value"] + F["wait"]["value"],
      "| 5½ and 1½ min:", round(F["wait_a"]["value"] / 60, 2), round(F["wait_b"]["value"] / 60, 2), "| 139 trips since the stop:", F["aft_go"]["value"])
print("   faults in the log after Monday's stop:", sum(e["kind"] == "STOERUNG" and e["time"] > L.STOP for e in m["ev"]))
