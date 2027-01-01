"""First look: are the lines complete, in order, and does each order have its five events?"""
import collections
import datetime as dt
from lift_common import read_logs, parse_order, hms

rows, rejects = read_logs()
print("log lines read:", len(rows), "| lines that could not be read:", len(rejects), rejects[:5])
print("events:", dict(collections.Counter(r["event"] for r in rows)))

# time order within and across files
back = [(a, b) for a, b in zip(rows, rows[1:]) if b["t"] < a["t"]]
print("\nlines whose time is earlier than the line before:", len(back))
for a, b in back:
    print("   ", a["file"], a["line"], a["raw"], "->", b["file"], b["line"], b["raw"])

# the date in a line against the date in the file name
wrong = [r for r in rows if r["t"].strftime("%Y%m%d") not in r["file"]]
print("lines whose date is not the date of the file:", len(wrong), [r["raw"] for r in wrong[:5]])

# exact duplicates
c = collections.Counter((r["raw"]) for r in rows)
print("identical lines:", [(k, v) for k, v in c.items() if v > 1][:10])

by = collections.defaultdict(list)
for r in rows:
    if r["id"] is not None:
        by[r["id"]].append(r)
print("\ndifferent order numbers:", len(by), "from", min(by), "to", max(by))
pat = collections.Counter(tuple(e["event"] for e in v) for v in by.values())
for k, v in pat.most_common():
    print("   ", v, "x", " > ".join(k))
for i, v in by.items():
    k = tuple(e["event"] for e in v)
    if k != ("AUFTRAG_EIN", "FAHRT_START", "LHM_AUF", "LHM_AB", "FERTIG"):
        print("   not the usual five:", i)
        for e in v:
            print("        ", e["file"], e["line"], e["raw"])

# tray the same in all events, places as ordered
bad = 0
for i, v in by.items():
    if len({e["lhm"] for e in v}) != 1:
        bad += 1
        print("tray differs:", i, [(e["event"], e["lhm"]) for e in v])
    q = z = None
    for e in v:
        if e["event"] == "AUFTRAG_EIN":
            q, z, s = parse_order(e["info"])
    for e in v:
        if e["event"] == "LHM_AUF" and q and e["info"] != q:
            bad += 1
            print("picked up somewhere else:", i, "ordered", q, "picked", e["info"], e["file"], e["line"])
        if e["event"] == "LHM_AB" and z and e["info"] != z:
            bad += 1
            print("put down somewhere else:", i, "ordered", z, "put", e["info"], e["file"], e["line"])
print("orders with a different tray or place than ordered:", bad)

# number range
ids = sorted(by)
gaps = collections.Counter(b - a for a, b in zip(ids, ids[1:]))
print("\nsteps between neighbouring order numbers:", sorted(gaps.items()))
print("order of arrival against number: ", sum(1 for a, b in zip([r for r in rows if r['event']=='AUFTRAG_EIN'], [r for r in rows if r['event']=='AUFTRAG_EIN'][1:]) if b['id'] < a['id']), "times a smaller number came after a larger one")

kinds = collections.Counter()
for r in rows:
    if r["event"] == "AUFTRAG_EIN":
        q, z, s = parse_order(r["info"])
        kinds[("ST" if q.startswith("ST") else "Fach", "ST" if z.startswith("ST") else "Fach")] += 1
print("kinds of transport:", dict(kinds))
print("trays:", sorted({r["lhm"] for r in rows if r["lhm"]}))
print("places:", sorted({p for r in rows if r["event"] == "AUFTRAG_EIN" for p in parse_order(r["info"])[:2]}))
