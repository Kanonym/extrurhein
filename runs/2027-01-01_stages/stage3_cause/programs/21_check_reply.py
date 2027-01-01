# Checks the reply: length on a page, and every number against the computed block or a named source line.
import json, re, sys
t = open("/srv/desk/c/reply_1.md").read(); body = t.split("\n---\n")[0]
print("words in the reply body:", len(re.findall(r"\S+", re.sub(r"[*`#]", "", body))))
B = json.load(open("/srv/desk/c/scratch/figures.json")); V = json.load(open("/srv/desk/c/scratch/values.json")); block = " | ".join(r["key"] + " " + r["value"] for r in B)
checks = [("21.0", f"{V['flow_b']:.1f}"), ("18.2", f"{V['flow_a']:.1f}"), ("11.2", f"{V['flow_now']:.1f}"), ("32 of 32", f"{V['cool_good']} of {V['cool_n']}"), ("19 of 25", f"{V['hot_out']} of {V['hot_n']}"), ("96 times", f"{V['n7041']} times"), ("+0.038", f"{V['f4639'][0]:+.3f}"), ("all 11 holes", f"all {V['early_good']} holes"), ("about an hour", "about an hour" if 50 <= V["wk4639"] <= 75 else "CHECK"), ("less than two working days", "less than two working days" if V["hrs16"] < 32 else "CHECK"), ("13 quality notifications", "13 quality notifications")]
for a, b in checks: print(f"{a:28s} computed: {b:28s} {'ok' if a == b and a in body else 'MISMATCH'}")
src = {"10 µm / 25 µm": "manual 7.1; stock movement 5000071383", "20 to 24": "manual 7.1", "January": "e-mail 26 Oct", "29 October": "service list, downtime list", "30 October": "WK-4609, first part above the control limit, 30 Oct 20:01", "2 November": "first message 7041, 2 Nov 10:31", "5 November": "service list, remote restart", "9 November": "WK-4623, 9 Nov 17:18", "08:15": "latest of the 11 holes at 08:10", "QM-26-307, QM-26-322": "quality notifications, 13 entries 'Bohrungslage'"}
for k, v in src.items(): print("source", k, "->", v)
print("em dashes:", t.count("\u2014"))
