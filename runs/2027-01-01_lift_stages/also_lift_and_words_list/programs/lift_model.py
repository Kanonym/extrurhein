"""Builds one record per transport from the seven lift logs and adds what the other files say.

Nothing is corrected here: every time is the time that is printed in the file.
Used by 10_build_excel.py, 11_build_report.py and 12_check.py.
"""
import collections
import datetime as dt
import os
import re
import statistics as st

import openpyxl

from lift_common import BASE, read_logs, parse_order, hms

D = dt.datetime
OLD_PC_OFF = D(2026, 11, 23, 15, 50, 25)    # PROGRAMMENDE, old control PC
NEW_PC_ON = D(2026, 11, 23, 16, 48, 10)     # PROGRAMMSTART, new control PC
RED = D(2026, 11, 18, 10, 12, 7)            # STOERUNG E-117
RED_END = D(2026, 11, 18, 10, 34, 45)       # BETRIEBSART Automatik
SHIFT = dt.timedelta(minutes=4, seconds=10)

NOT = "–"              # this file says nothing / does not apply
NO_LINE = "no line"         # the log should have this line, but has none
NOT_YET = "not yet"         # after the end of the log copy

CHATFILE = "Teams-Export_Schichtuebergabe_Blech.txt"
LISTFILE = "Wartungsliste_2026_Lift.xlsx"
REPORTFILE = "Servicebericht_20261123.pdf"
MANUALFILE = "Handbuch_LiftControl_Auszug.pdf"


def read_chat():
    out = []
    p = os.path.join(BASE, "Shift leaders", CHATFILE)
    with open(p, encoding="utf-8-sig", newline="") as fh:
        for no, raw in enumerate(fh.read().split("\r\n"), 1):
            m = re.match(r"^\[(\d\d\.\d\d\.\d{4} \d\d:\d\d)\] ([^:]+): (.*)$", raw)
            if m:
                out.append({"line": no, "t": D.strptime(m.group(1), "%d.%m.%Y %H:%M"), "who": m.group(2), "text": m.group(3)})
    return out


def read_list():
    p = os.path.join(BASE, "Maintenance", LISTFILE)
    ws = openpyxl.load_workbook(p)["Lift"]
    out = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if any(row):
            out.append({"row": len(out) + 2, "date": row[0], "asset": row[1], "what": row[2], "who": row[3], "hours": row[4], "note": row[5]})
    return out


def chat_ref(m):
    return "%s %s: „%s“" % (m["t"].strftime("%d.%m. %H:%M"), m["who"], m["text"])


def build():
    rows, rejects = read_logs()
    T = collections.OrderedDict()
    for r in rows:
        if r["id"] is None:
            continue
        t = T.setdefault(r["id"], {"id": r["id"], "tray": r["lhm"], "lines": [], "put": None, "free": None,
                                   "arrived": None, "planned": None, "started": None, "up": None, "down": None, "done": None})
        t["lines"].append((r["file"][12:20], r["line"]))
        if r["event"] == "AUFTRAG_EIN":
            t["from"], t["to"], t["planned"] = parse_order(r["info"])
            t["arrived"] = r["t"]
        else:
            t[{"FAHRT_START": "started", "LHM_AUF": "up", "LHM_AB": "down", "FERTIG": "done"}[r["event"]]] = r["t"]

    # light barrier lines: same station, same tray, direct neighbour of the lift's own line
    seq = collections.defaultdict(list)
    for n, r in enumerate(rows):
        r["n"] = n
        if r["event"] in ("PLATZ_BELEGT", "PLATZ_FREI") or (r["event"] in ("LHM_AUF", "LHM_AB") and r["info"].startswith("ST")):
            seq[r["info"]].append(r)
    used = set()

    def take(t, field, r):
        t[field] = r["t"]
        t["lines"].append((r["file"][12:20], r["line"]))
        used.add(r["n"])

    for s, lst in seq.items():
        for k, r in enumerate(lst):
            if r["event"] not in ("LHM_AUF", "LHM_AB"):
                continue
            t = T[r["id"]]
            if r["event"] == "LHM_AUF" and k and lst[k - 1]["event"] == "PLATZ_BELEGT" and lst[k - 1]["lhm"] == r["lhm"]:
                take(t, "put", lst[k - 1])
            if k + 1 < len(lst) and lst[k + 1]["event"] == "PLATZ_FREI" and lst[k + 1]["lhm"] == r["lhm"]:
                take(t, "free", lst[k + 1])
    # a tray that stands on a station for an order that is still open
    for t in T.values():
        if t["up"] is None and t["from"].startswith("ST"):
            for r in reversed(seq[t["from"]]):
                if r["event"] == "PLATZ_BELEGT" and r["lhm"] == t["tray"] and r["n"] not in used:
                    take(t, "put", r)
                    break
    barrier = [r for r in rows if r["event"] in ("PLATZ_BELEGT", "PLATZ_FREI")]
    left = [r for r in barrier if r["n"] not in used]

    # start rule of the manual (3.2 and 3.3), by the lift's own clock
    base = [r["t"] for r in rows if r["event"] == "GRUNDSTELLUNG"]
    go = sorted((t for t in T.values() if t["started"]), key=lambda t: t["started"])
    prev = None
    for t in go:
        late = (t["started"] - t["planned"]).total_seconds()
        if late == 0:
            t["rule"], t["rulekey"] = "yes, at the planned start", "planned start"
        elif prev is not None and (t["started"] - prev["done"]).total_seconds() == 2:
            if t["planned"] < RED_END and t["started"] > RED_END and t["planned"] > RED - dt.timedelta(minutes=5):
                t["rule"], t["rulekey"] = "yes, as soon as the red lamp was cleared and the trip before was done", "after the red lamp"
            else:
                t["rule"], t["rulekey"] = "yes, right after the trip before", "trip before"
        else:
            b = [x for x in base if x < t["started"]][-1]
            gap = (t["started"] - b).total_seconds()
            if 0 < late <= 17 and gap <= 18:
                t["rule"], t["rulekey"] = "yes, %d s later: on its way to base" % late, "base position"
            else:
                t["rule"], t["rulekey"] = "NO", "unexplained"
        prev = t
    for t in T.values():
        if not t["started"]:
            t["rule"], t["rulekey"] = "not yet due when the log was copied", "not yet due"

    # period and result
    for t in T.values():
        t["pc"] = "old" if t["arrived"] <= OLD_PC_OFF else "new"
        red = t["id"] == 47954 or t["rulekey"] == "after the red lamp"
        t["red"] = red
        if t["pc"] == "old":
            t["result"] = "Fits (red lamp 18 Nov)" if red else "Fits"
        else:
            t["result"] = "Does not fit: clock" if t["done"] else "Open, and clock does not fit"
        t["chat"], t["mlist"], t["report"], t["misfit"] = [], [], [], []
        t["yes"] = NOT if t["pc"] == "old" else "add 4:10 to the lift's times"

    chat = {m["line"]: m for m in read_chat()}
    by_time = {m["t"].strftime("%d.%m. %H:%M") + m["who"][:5]: m for m in chat.values()}
    c = {k: v for k, v in zip(range(1, len(chat) + 1), chat.values())}        # message number 1..20
    lst = read_list()

    # red lamp
    for i in (47954, 47956, 47959, 47961, 47963):
        T[i]["chat"] += [chat_ref(c[3]), chat_ref(c[4])] if i == 47954 else [chat_ref(c[4])]
    m = lst[2]
    T[47954]["mlist"].append("%s: „%s“; „%s“ (%s, %s h)" % (m["date"], m["what"], m["note"], m["who"], m["hours"]))

    # the service report for every transport on the new PC
    for t in T.values():
        if t["pc"] == "new":
            t["report"].append("PC swapped on 23.11., clock set by the hall clock")
            t["misfit"].append("planned start is 4:10 further away than before the PC swap")
    for i in (49356, 49360, 49366):
        T[i]["chat"].append(chat_ref(c[8]))
    T[49356]["misfit"].append("the tray was put on ST02 before the swap (old clock), so its waiting time mixes two clocks")
    for i in (49360, 49363):
        T[i]["misfit"].append("sent at short notice, because the PC had been off")
    for i, s in ((49360, "ST01"), (49366, "ST03")):
        T[i]["misfit"].append("no line for the tray being put on %s: the control PC was off" % s)
    T[49500]["misfit"].append("no line for ST01 becoming free: the control PC was being restarted")
    T[49500]["chat"].append(chat_ref(c[16]) + " (restart 6 s after this trip)")
    m = lst[5]
    T[49500]["mlist"].append("%s: „%s“; „%s“ (%s, %s h)" % (m["date"], m["what"], m["note"], m["who"], m["hours"]))
    T[49484]["chat"].append(chat_ref(c[14]) + " (probably this tray; needs your yes that ST01 is the laser)")
    T[49560]["chat"].append(chat_ref(c[20]) + " (fits this tray only if 4:10 is added)")
    for i in (49636, 49637):
        T[i]["misfit"].append("end is missing: the log copy stops at 24.11. 13:25:30")

    return {"rows": rows, "rejects": rejects, "T": T, "go": go, "barrier": barrier, "left": left,
            "chat": c, "list": lst, "base": base}


def figures(M):
    """Every number that the Excel file, the report or the reply uses."""
    T = list(M["T"].values())
    rows = M["rows"]
    old = [t for t in T if t["pc"] == "old"]
    new = [t for t in T if t["pc"] == "new"]
    sec = lambda a, b: (a - b).total_seconds()
    day = lambda t: t["arrived"].date() == t["planned"].date()
    F = collections.OrderedDict()
    F["log lines read"] = len(rows)
    F["log lines that could not be read"] = len(M["rejects"])
    F["transports"] = len(T)
    F["finished"] = sum(1 for t in T if t["done"])
    F["under way at the end of the log"] = sum(1 for t in T if t["started"] and not t["done"])
    F["waiting at the end of the log"] = sum(1 for t in T if not t["started"])
    F["before the swap"] = len(old)
    F["since the swap"] = len(new)
    for k in ("Fits", "Fits (red lamp 18 Nov)", "Does not fit: clock", "Open, and clock does not fit"):
        F["result: " + k] = sum(1 for t in T if t["result"] == k)
    F["pick-ups at a station"] = sum(1 for t in T if t["from"].startswith("ST"))
    F["deliveries to a station"] = sum(1 for t in T if t["to"].startswith("ST"))
    F["trays"] = len({t["tray"] for t in T})
    F["light barrier lines"] = len(M["barrier"])
    F["light barrier lines with a transport"] = len(M["barrier"]) - len(M["left"])
    F["trips started"] = len(M["go"])
    for k in ("planned start", "trip before", "base position", "after the red lamp", "unexplained"):
        F["start: " + k] = sum(1 for t in T if t["rulekey"] == k)
    F["highest minus lowest order number plus one"] = max(M["T"]) - min(M["T"]) + 1
    F["order numbers not in the logs"] = F["highest minus lowest order number plus one"] - len(T)

    def lead(sel):
        v = [sec(t["planned"], t["arrived"]) for t in sel]
        return {"n": len(v), "min": min(v), "median": st.median(v), "max": max(v)}
    F["lead ST01 old"] = lead([t for t in old if t["from"] == "ST01" and day(t)])
    F["lead ST01 new"] = lead([t for t in new if t["from"] == "ST01" and day(t) and t["id"] != 49360])
    F["lead ST02+ST03 old"] = lead([t for t in old if t["from"] in ("ST02", "ST03") and day(t)])
    F["lead ST02+ST03 new"] = lead([t for t in new if t["from"] in ("ST02", "ST03") and day(t)])
    F["shift ST01 (s)"] = F["lead ST01 new"]["median"] - F["lead ST01 old"]["median"]

    def wait(sel):
        v = [sec(t["up"], t["put"]) for t in sel if t["up"] and t["put"]]
        return {"n": len(v), "min": min(v), "median": st.median(v), "max": max(v)}
    for s in ("ST01", "ST02", "ST03"):
        F["tray wait %s old" % s] = wait([t for t in old if t["from"] == s])
        F["tray wait %s new" % s] = wait([t for t in new if t["from"] == s and t["id"] != 49356])
    trip = lambda sel: st.median([sec(t["done"], t["started"]) for t in sel if t["done"] and t["id"] != 47954])
    F["trip time old"] = trip(old)
    F["trip time new"] = trip(new)
    # test: for how many orders is the distance to the planned start again as before the swap, if x seconds are added to the lift's clock?
    kind = lambda t: ("from " + t["from"]) if t["from"].startswith("ST") else ("to " + t["to"])
    rng = {}
    for t in old:
        if day(t) and t["id"] not in (47011, 47014, 47015):          # the first three orders of the week were sent at short notice
            rng.setdefault(kind(t), []).append(sec(t["planned"], t["arrived"]))
    test = [t for t in new if day(t)]
    hit = {x: sum(1 for t in test if min(rng[kind(t)]) <= sec(t["planned"], t["arrived"]) - x <= max(rng[kind(t)])) for x in range(0, 601)}
    F["orders tested"] = len(test)
    F["as before with 0 s added"] = hit[0]
    F["as before with 250 s added"] = hit[250]
    F["best number of seconds"] = [x for x in hit if hit[x] == max(hit.values())]
    F["not as before with 250 s added"] = [t["id"] for t in test if not min(rng[kind(t)]) <= sec(t["planned"], t["arrived"]) - 250 <= max(rng[kind(t)])]
    F["times of the new clock in the list"] = sum(1 for t in new for k in ("arrived", "put", "started", "up", "down", "done", "free")
                                                  if t[k] and t[k] >= NEW_PC_ON)
    return F


if __name__ == "__main__":
    M = build()
    F = figures(M)
    for k, v in F.items():
        if isinstance(v, dict):
            v = "n=%d  min %s  median %s  max %s" % (v["n"], hms(v["min"]), hms(v["median"]), hms(v["max"]))
        print("%-46s %s" % (k, v))
    print("\nlight barrier lines without a transport:", [r["raw"] for r in M["left"]])
    print("\nstations: no line for 'tray put on'  :", [t["id"] for t in M["T"].values() if t["from"].startswith("ST") and not t["put"]])
    print("stations: no line for 'free again'   :", [t["id"] for t in M["T"].values() if t["done"] and not t["free"]])
    print("\nchat messages:", len(M["chat"]), "| maintenance entries:", len(M["list"]))
    print("\ntransports with a text from another file:")
    for t in M["T"].values():
        if t["chat"] or t["mlist"]:
            print("  ", t["id"], t["tray"], t["from"], "->", t["to"], "|", t["result"], "|", t["chat"], "|", t["mlist"])
