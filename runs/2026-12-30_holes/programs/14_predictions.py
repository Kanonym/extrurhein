"""A free test of the cause: two holes are bored but not measured (DH-3370, repair of WK-4488). What should KMG 1 show?
Line fitted on the 57 measured holes after the service (12_heat_and_hole.py). Also: how fast does the flow fall?
Run: python3 14_predictions.py | tee 14_predictions.txt    (needs 12 and 13 run before). Writes predictions.json."""
import csv, json, math, datetime as dt, statistics as st
import numpy as np
S = "/srv/cases/holes/scratch/"; num = lambda s: float(s.replace(",", "."))
H = list(csv.DictReader(open(S + "holes.csv", encoding="utf-8")))
new = [h for h in H if h["Y"] and h["finish"] > "2026-10-29 10:10"]; x = np.array([float(h["excess"]) for h in new]); y = np.array([num(h["Y"]) for h in new])
b, a = np.polyfit(x, y, 1); s = math.sqrt(sum((y - a - b * x) ** 2) / (len(x) - 2)); sx = sum((x - x.mean()) ** 2)
print("line: Y = %+.4f %+.4f mm per degree above expected | %d holes | scatter %.4f mm" % (a, b, len(x), s)); res = {}
for h in H:
    if h["Y"]: continue
    e = float(h["excess"]); p = a + b * e; w = 2 * s * math.sqrt(1 + 1 / len(x) + (e - x.mean()) ** 2 / sx)
    print("  %s%s: end of the run %s, head %s, expected %s, above %s, flow %s -> Y about %+.3f, between %+.3f and %+.3f (95 %%)" % (h["part"], " repair" if h["n"] != "0" else "", h["finish"], h["head"], h["expected"], h["excess"], h["flow"], p, p - w, p + w)); res[h["part"]] = dict(y=p, lo=p - w, hi=p + w, head=float(h["head"]), finish=h["finish"])
# leave-one-out: how good are such predictions on the measured holes?
err = []
for i in range(len(x)): m = np.arange(len(x)) != i; bb, aa = np.polyfit(x[m], y[m], 1); err.append(y[i] - aa - bb * x[i])
print("  each measured hole predicted from the others: error on average %.4f mm, largest %.4f mm" % (st.mean(abs(e) for e in err), max(abs(e) for e in err)))
d = json.load(open(S + "checks.json"))["flow"]["daily"]; q = [(dt.date.fromisoformat(k), v) for k, v in d.items() if k > "2026-10-29"]
print("daily mean flow since the service:", ", ".join("%s %.1f" % (k.strftime("%d.%m."), v) for k, v in q))
r = [(k, v) for k, v in q if k >= dt.date(2026, 11, 9)]; bb, aa = np.polyfit([(k - r[0][0]).days for k, _ in r], [v for _, v in r], 1); print("since 9 Nov the flow falls by %.2f l/min per day" % -bb)
res["line"] = dict(a=a, b=b, s=s, n=len(x), mean_err=st.mean(abs(e) for e in err)); json.dump(res, open(S + "predictions.json", "w"), indent=1)
