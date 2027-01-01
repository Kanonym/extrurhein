"""Follow each tray through the shelf: is it picked up where it was last put down?
Is a slot ever used twice? Does a tray ever jump?"""
import collections
from lift_common import read_logs, parse_order, hms

rows, _ = read_logs()
where = {}            # tray -> place
slot = {}             # slot -> tray
first = {}
problems = []
for r in rows:
    if r["event"] == "LHM_AUF":
        known = where.get(r["lhm"])
        if known is None:
            first[r["lhm"]] = r
        elif known != r["info"]:
            problems.append(("tray was last put at %s, picked up at %s" % (known, r["info"]), r))
        if r["info"] in slot and slot[r["info"]] not in (None, r["lhm"]):
            problems.append(("slot %s should hold %s" % (r["info"], slot[r["info"]]), r))
        slot[r["info"]] = None
        where[r["lhm"]] = "on the lift"
    elif r["event"] == "LHM_AB":
        if slot.get(r["info"]):
            problems.append(("slot %s is already taken by %s" % (r["info"], slot[r["info"]]), r))
        slot[r["info"]] = r["lhm"]
        where[r["lhm"]] = r["info"]
    elif r["event"] == "PLATZ_FREI":
        if r["lhm"] in where and where[r["lhm"]] == r["info"]:
            where[r["lhm"]] = "taken from " + r["info"]
            slot[r["info"]] = None
    elif r["event"] == "PLATZ_BELEGT":
        known = where.get(r["lhm"])
        if known and known != "taken from " + r["info"]:
            problems.append(("tray put on %s, but last known: %s" % (r["info"], known), r))
        if known is None:
            first[r["lhm"]] = r
        where[r["lhm"]] = r["info"]
        slot[r["info"]] = r["lhm"]
print("problems:", len(problems))
for p, r in problems[:60]:
    print("   ", p, "|", r["file"], r["line"], r["raw"])
print("trays seen:", len(where))
print("first sight:", {k: (v["event"], v["info"]) for k, v in sorted(first.items())})
print("last place:", dict(sorted(where.items())))
