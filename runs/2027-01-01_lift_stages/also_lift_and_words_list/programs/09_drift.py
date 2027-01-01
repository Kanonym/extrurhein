"""Did the old clock drift against the order computer? Does the new one?
ST01 pick-up orders are sent a fixed time before their planned start, so they work like a time signal."""
import collections
import statistics as st
from lift_common import read_logs, parse_order, hms

rows, _ = read_logs()
d = collections.defaultdict(list)
for r in rows:
    if r["event"] == "AUFTRAG_EIN":
        q, z, s = parse_order(r["info"])
        if q == "ST01":
            lead = (s - r["t"]).total_seconds()
            if 600 < lead < 3600:
                half = "old PC" if r["t"].strftime("%Y%m%d%H") < "2026112316" else "new PC"
                d[(r["t"].date(), half)].append(lead)
print("day         PC       n  min   mean     max   (seconds between arrival and planned start)")
for k in sorted(d):
    v = d[k]
    print(k[0], k[1], "%4d %5.0f %7.2f %5.0f" % (len(v), min(v), st.mean(v), max(v)))
print("\nlight barrier lines while the technician worked (16:48 to 17:01 on 23 Nov):",
      [r["raw"] for r in rows if r["event"].startswith("PLATZ") and r["t"].strftime("%Y%m%d%H%M") >= "202611231550" and r["t"].strftime("%Y%m%d%H%M") <= "202611231706"])
b = [r for r in rows if r["event"] == "STOERUNG"]
print("fault lines in all logs:", [r["raw"] for r in b])
heads = set()
import glob, os
from lift_common import LOGDIR
for p in sorted(glob.glob(os.path.join(LOGDIR, "LiftControl_*.log"))):
    heads.add(open(p, encoding="utf-8").readline().strip())
print("first line of the logs:", heads)
