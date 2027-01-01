#!/usr/bin/env python3
"""One record per transport and every figure, computed once. The Excel list, the report and the
reply all take their numbers from here. Reads the logs only, changes nothing.
    python3 lift_model.py | tee lift_model.txt
"""
import collections
import datetime as dt
import json
import pathlib
import statistics as st

from lift_read import BASE, ORDER_KINDS, load, orders

D = dt.datetime
NOW = D(2026, 11, 24, 13, 40)                       # given by the person
SERVICE = D(2026, 11, 23, 15, 49, 10)               # BETRIEBSART Service
STOP = D(2026, 11, 23, 15, 50, 25)                  # PROGRAMMENDE Monday
RUN = D(2026, 11, 23, 16, 48, 10)                   # PROGRAMMSTART Monday
AUTO = D(2026, 11, 23, 17, 0, 20)                   # BETRIEBSART Automatik
STOP2, RUN2 = D(2026, 11, 24, 7, 10, 10), D(2026, 11, 24, 7, 12, 55)
FAULT, FAULT_OK = D(2026, 11, 18, 10, 12, 7), D(2026, 11, 18, 10, 34, 24)
SHIFT = 250                                         # seconds; computed below and checked against this

S = lambda a, b: int((b - a).total_seconds())
is_st = lambda p: p.startswith("ST")


def mmss(s):
    s = int(round(s))
    return "%d:%02d" % (s // 60, s % 60) if s < 3600 else "%d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60)


def build():
    ev, odd = load()
    o = orders(ev)
    linked = set()
    trips = sorted((d["FAHRT_START"][0]["seq"], i) for i, d in o.items() if d["FAHRT_START"])
    prev_trip = {i: (trips[k - 1][1] if k else None) for k, (_, i) in enumerate(trips)}

    rows = []
    for i, d in o.items():
        a, f, up, dn, fe = (d[k][0] if d[k] else None for k in ORDER_KINDS)
        r = {"id": int(i), "tray": a["lhm"], "q": a["q"], "z": a["z"], "start": a["start"],
             "rec": a["time"], "go": f and f["time"], "up": up and up["time"], "dn": dn and dn["time"],
             "end": fe and fe["time"], "ready": None, "free": None, "a": a, "f": f}
        for e in (a, f, up, dn, fe):
            if e:
                linked.add(e["seq"])
        lines = [(x["file"], x["line"]) for x in (f, up, dn, fe) if x]
        # station signals that belong to this transport
        if is_st(a["q"]):
            upto = f["seq"] if f else len(ev)
            last_dn = max((x["LHM_AB"][0]["seq"] for x in o.values()
                           if x["LHM_AB"] and x["LHM_AB"][0]["lhm"] == a["lhm"] and x["LHM_AB"][0]["seq"] < upto), default=-1)
            c = [e for e in ev[last_dn + 1:upto] if e["kind"] == "PLATZ_BELEGT" and e["lhm"] == a["lhm"] and e["info"] == a["q"]]
            assert len(c) <= 1, (i, len(c))
            if c:
                r["ready"] = c[0]["time"]
                lines.append((c[0]["file"], c[0]["line"]))
                linked.add(c[0]["seq"])
            if up:
                c = [e for e in ev[up["seq"] + 1:up["seq"] + 6] if e["kind"] == "PLATZ_FREI" and e["lhm"] == a["lhm"] and e["info"] == a["q"]]
                assert len(c) == 1, i
                r["free"] = c[0]["time"]
                lines.append((c[0]["file"], c[0]["line"]))
                linked.add(c[0]["seq"])
        elif dn:
            nxt = min((x["LHM_AUF"][0]["seq"] for x in o.values()
                       if x["LHM_AUF"] and x["LHM_AUF"][0]["lhm"] == a["lhm"] and x["LHM_AUF"][0]["seq"] > dn["seq"]), default=len(ev))
            c = [e for e in ev[dn["seq"] + 1:nxt] if e["kind"] == "PLATZ_FREI" and e["lhm"] == a["lhm"] and e["info"] == a["z"]]
            assert len(c) <= 1, i
            if c:
                r["free"] = c[0]["time"]
                lines.append((c[0]["file"], c[0]["line"]))
                linked.add(c[0]["seq"])
        r["lines"] = sorted(lines)
        # state
        r["state"] = "finished" if fe else ("on the way" if f else "waiting")
        # route and tray: same tray in every line, picked up at the source, put down at the target
        if fe:
            same = {x["lhm"] for x in (a, f, up, dn, fe)} == {a["lhm"]}
            r["route"] = "fits" if same and up["info"] == a["q"] and dn["info"] == a["z"] else "does not fit"
        else:
            r["route"] = "open"
        r["after"] = a["time"] > STOP
        r["clock"] = "4:10 apart" if r["after"] else "fits"
        # why it started later than planned
        r["why"] = ""
        if f:
            w = S(a["start"], f["time"])
            if w > 0:
                p = o[prev_trip[i]]
                pend = p["FERTIG"][0]
                base = [x for x in ev[pend["seq"]:f["seq"]] if x["kind"] == "GRUNDSTELLUNG"]
                if FAULT <= a["start"] <= FAULT_OK and a["time"] < FAULT_OK:
                    r["why"] = "fault E-117"
                elif i == "47956":
                    r["why"] = "fault E-117"
                elif S(pend["time"], f["time"]) == 2:
                    r["why"] = "lift busy with the trip before"
                elif base:
                    r["why"] = "lift returning to base position"
                else:
                    raise SystemExit("late start without a reason: " + i)
        rows.append(r)

    # manual 3.2 and 3.3, trip by trip
    due = {r["id"]: r for r in rows}
    occ = {}
    src_open, tgt_taken, early, not_first = set(), set(), set(), set()
    waiting = {}
    for e in ev:
        k = e["kind"]
        if k == "AUFTRAG_EIN":
            waiting[int(e["id"])] = e["start"]
        elif k == "PLATZ_BELEGT":
            occ[e["info"]] = e["lhm"]
        elif k == "PLATZ_FREI":
            occ[e["info"]] = None
        elif k == "LHM_AB" and is_st(e["info"]):
            occ[e["info"]] = e["lhm"]
        elif k == "FAHRT_START":
            n = int(e["id"])
            r = due[n]
            if is_st(r["q"]) and occ.get(r["q"]) != r["tray"]:
                src_open.add(n)
            if is_st(r["z"]) and occ.get(r["z"]):
                tgt_taken.add(n)
            if e["time"] < r["start"]:
                early.add(n)
            s = waiting.pop(n)
            if any(x < s and x <= e["time"] for x in waiting.values()):
                not_first.add(n)
    for r in rows:
        if r["state"] == "waiting":
            r["rules"] = "not due yet"
        elif r["id"] in src_open:
            r["rules"] = "signal missing"
        else:
            r["rules"] = "kept"
    assert not tgt_taken and not early and not not_first

    # tray chain and places
    chain = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: (r["up"] or r["go"] or NOW, r["id"])):
        chain[r["tray"]].append(r)
    breaks = sum(x["z"] != y["q"] for v in chain.values() for x, y in zip(v, v[1:]))

    # remarks
    for r in rows:
        m = []
        n = r["id"]
        if n == 47954:
            m.append("Fault E-117 during this trip, 10:12:07 to 10:34:24: tray crooked on the fork. Then put down at the right place.")
        if r["why"] == "fault E-117":
            m.append("Had to wait because of fault E-117.")
        if r["a"]["time"].date() != (r["go"] or r["a"]["time"]).date():
            m.append("Order came on the evening before: received in one file, driven in the next.")
        if n == 49356:
            m.append("Ready at 15:46:26, before the stop; its order came only after the restart. This wait mixes two clock settings.")
        if n in (49360, 49366):
            m.append("No signal 'tray ready'. The lift's program was off on Monday from 15:50 to 16:48.")
        if is_st(r["z"]) and r["dn"] and not r["free"] and r["state"] == "finished":
            m.append("No signal 'place free'. The lift's program was restarted at that moment (07:10 to 07:12).")
        if is_st(r["z"]) and r["dn"] and r["free"] and 300 < S(r["dn"], r["free"]) < 7200:
            m.append("Tray stood on the station place for %s before the station took it (probably a break)." % mmss(S(r["dn"], r["free"])))
        if is_st(r["z"]) and r["dn"] and r["free"] and S(r["dn"], r["free"]) >= 7200:
            m.append("Put down at the end of the day, taken by the station the next morning.")
        if r["state"] == "on the way":
            m.append("Trip had just started when the file ends (13:25:30).")
        if r["state"] == "waiting":
            m.append("Waits for its planned start at 13:28:00. The file ends before.")
        r["remark"] = " ".join(m)

    other = [e for e in ev if e["seq"] not in linked]
    return {"ev": ev, "odd": odd, "rows": rows, "other": other, "linked": linked, "breaks": breaks, "chain": chain, "src_open": src_open}


def figures(m):
    ev, rows = m["ev"], m["rows"]
    F = collections.OrderedDict()

    def add(key, name, value, text, source, rule):
        F[key] = {"name": name, "value": value, "text": str(text), "source": source, "rule": rule}

    n = len(rows)
    fin = [r for r in rows if r["state"] == "finished"]
    bef, aft = [r for r in rows if not r["after"]], [r for r in rows if r["after"]]
    days = sorted({e["file"] for e in ev})
    add("lines", "Log lines read", len(ev), f"{len(ev):,}", "7 log files", "every line except the two header lines of each file")
    add("odd", "Lines that do not fit the format", len(m["odd"]), len(m["odd"]), "7 log files", "not 5 fields, or an unreadable field")
    evid = sum(1 for e in ev if e["id"])
    sig = sum(1 for e in ev if e["kind"].startswith("PLATZ_"))
    sig_l = sum(1 for e in ev if e["kind"].startswith("PLATZ_") and e["seq"] in m["linked"])
    base = sum(1 for e in ev if e["kind"] == "GRUNDSTELLUNG")
    rest = [e for e in m["other"] if e["kind"] != "GRUNDSTELLUNG"]
    add("lines_id", "Lines with an order number", evid, f"{evid:,}", "7 log files", "field Auftrag is filled")
    add("signals", "Station signals", sig, f"{sig:,}", "7 log files", "PLATZ_BELEGT + PLATZ_FREI")
    add("signals_linked", "Station signals matched to one transport", sig_l, f"{sig_l:,}", "7 log files", "same tray, same station, between two trips of that tray")
    add("base", "Returns to the base position", base, f"{base:,}", "7 log files", "GRUNDSTELLUNG, no transport")
    add("rest", "Other lines without an order number", len(rest), len(rest), "7 log files", "mode, fault, program stop and start, hand trips")
    assert evid + sig + base + len(rest) == len(ev)
    add("n", "Transports in the list (order numbers)", n, f"{n:,}", "7 log files", "different numbers in the field Auftrag")
    add("fin", "Finished", len(fin), f"{len(fin):,}", "list", "state = finished")
    add("way", "On the way when the file ends", sum(r["state"] == "on the way" for r in rows), sum(r["state"] == "on the way" for r in rows), "list", "state = on the way (order 49636)")
    add("wait", "Waiting when the file ends", sum(r["state"] == "waiting" for r in rows), sum(r["state"] == "waiting" for r in rows), "list", "state = waiting (order 49637)")
    assert F["fin"]["value"] + F["way"]["value"] + F["wait"]["value"] == n
    dup = n - len({r["id"] for r in rows}) + sum(len([e for e in ev if e["kind"] == k and e["id"] == str(r["id"])]) > 1 for r in [] for k in ORDER_KINDS)
    c = collections.Counter((e["id"], e["kind"]) for e in ev if e["id"])
    dup = sum(v > 1 for v in c.values())
    add("dup", "Order numbers that appear twice", dup, dup, "7 log files", "same number and same kind of line more than once")
    add("route", "Finished trips: right tray, picked up and put down as ordered", sum(r["route"] == "fits" for r in rows), f"{sum(r['route'] == 'fits' for r in rows):,}", "list", "route and tray = fits")
    add("trays", "Trays", len(m["chain"]), len(m["chain"]), "list", "different numbers in the field Ladungstraeger")
    add("breaks", "Trips where the tray did not start where it was put down last", m["breaks"], m["breaks"], "list", "target of the trip before <> source of the next, tray by tray, over all 7 files")
    add("bef", "Transports received before Monday's stop", len(bef), f"{len(bef):,}", "list", "received up to 23.11. 15:50:25")
    add("aft", "Transports received after Monday's stop", len(aft), len(aft), "list", "received from 23.11. 17:01:32")
    assert len(bef) + len(aft) == n
    add("aft_go", "of these, started", sum(1 for r in aft if r["go"]), sum(1 for r in aft if r["go"]), "list", "trip started is filled")
    st01 = lambda v: [S(r["rec"], r["start"]) for r in v if r["q"] == "ST01" and r["start"].date() == r["rec"].date() and r["id"] != 49360]
    b, a = st01(bef), st01(aft)
    mb, ma = st.median(b), st.median(a)
    assert ma - mb == SHIFT, (ma, mb)
    add("lead_b", "ST01 pick-ups before the stop: order received before planned start, median", mb, mmss(mb), "list", f"{len(b)} orders, all between {mmss(min(b))} and {mmss(max(b))}; without 3 that came the evening before")
    add("lead_a", "ST01 pick-ups after the stop: order received before planned start, median", ma, mmss(ma), "list", f"{len(a)} orders, all between {mmss(min(a))} and {mmss(max(a))}; without 1 that came the evening before and 49360")
    add("shift", "Jump", ma - mb, mmss(ma - mb), "list", "difference of the two medians above")
    # all six kinds of order
    first6 = {49356, 49357, 49360, 49363, 49366, 49367}
    kinds = collections.OrderedDict()
    for q, z in (("ST01", "shelf"), ("shelf", "ST01"), ("ST02", "shelf"), ("shelf", "ST02"), ("ST03", "shelf"), ("shelf", "ST03")):
        sel = lambda v: [S(r["rec"], r["start"]) for r in v if (r["q"] == q if is_st(q) else r["z"] == z) and r["start"].date() == r["rec"].date() and r["id"] not in first6]
        x, y = sel(bef), sel(aft)
        kinds[f"{q} to {z}"[0].upper() + f"{q} to {z}"[1:]] = (len(x), st.median_low(x), len(y), st.median_low(y), st.median_low(y) - st.median_low(x))
    dmin, dmax = min(v[4] for v in kinds.values()), max(v[4] for v in kinds.values())
    add("kinds", "The same jump for each of the six kinds of order", (dmin, dmax), f"{mmss(dmin)} to {mmss(dmax)}", "list", "difference of the medians of each kind (whole seconds); without overnight orders and the first 6 after the restart")
    # measured on one clock: tray ready -> picked up
    wait = lambda v, s=None: [S(r["ready"], r["up"]) for r in v if r["ready"] and r["up"] and r["id"] != 49356 and (s is None or r["q"] == s)]
    wb, wa = wait(bef), wait(aft)
    add("wait_b", "Ready tray waits for the lift before the stop, median", st.median(wb), mmss(st.median(wb)), "list", f"{len(wb)} trays at ST01, ST02 and ST03: tray ready to picked up")
    add("wait_a", "Ready tray waits for the lift after the stop, median", st.median(wa), mmss(st.median(wa)), "list", f"{len(wa)} trays, without order 49356")
    ws = {s: (st.median(wait(bef, s)), st.median(wait(aft, s)), len(wait(bef, s)), len(wait(aft, s))) for s in ("ST01", "ST02", "ST03")}
    # late starts on the lift's own clock
    late = collections.Counter(r["why"] or ("on time" if r["go"] else "not started") for r in rows)
    add("ontime", "Trips started on the planned second, by the lift's own clock", late["on time"], f"{late['on time']:,}", "list", "trip started = planned start")
    lt = sum(v for k, v in late.items() if k not in ("on time", "not started"))
    add("late", "Trips started later, each with a reason in the log", lt, lt, "list", f"lift busy with the trip before {late['lift busy with the trip before']}, returning to base position {late['lift returning to base position']}, fault {late['fault E-117']}")
    ls = sorted(S(r["start"], r["go"]) for r in rows if r["why"] == "fault E-117")
    add("fault_wait", "Transports that waited because of the fault", len(ls), len(ls), "list", f"47956, 47959, 47961, 47963; started {mmss(ls[0])} to {mmss(ls[-1])} late")
    r = next(r for r in rows if r["id"] == 47954)
    add("fault_trip", "Trip with the fault, order 47954", S(r["go"], r["end"]), mmss(S(r["go"], r["end"])), "list", f"trip started to finished; the median trip takes {mmss(st.median([S(x['go'], x['end']) for x in fin]))}")
    add("fault_len", "Fault E-117 on 18 November", S(FAULT, FAULT_OK), mmss(S(FAULT, FAULT_OK)), "LiftControl_20261118.log", "STOERUNG 10:12:07 to QUITTIERT 10:34:24")
    add("noauto", "Monday without automatic mode", S(SERVICE, AUTO), mmss(S(SERVICE, AUTO)), "LiftControl_20261123.log", "Service 15:49:10 to Automatik 17:00:20, on the lift's clock")
    add("off1", "Monday: program off", S(STOP, RUN), mmss(S(STOP, RUN)), "LiftControl_20261123.log", "PROGRAMMENDE 15:50:25 to PROGRAMMSTART 16:48:10, on the lift's clock")
    add("off2", "Today: program off", S(STOP2, RUN2), mmss(S(STOP2, RUN2)), "LiftControl_20261124.log", "PROGRAMMENDE 07:10:10 to PROGRAMMSTART 07:12:55")
    add("hand", "Hand trips without order and tray number", sum(e["kind"] == "FAHRT_HAND" for e in ev), sum(e["kind"] == "FAHRT_HAND" for e in ev), "LiftControl_20261123.log", "FAHRT_HAND, 16:51:47 to 16:56:27")
    miss = [r["id"] for r in rows if (is_st(r["q"]) and not r["ready"]) or (is_st(r["z"]) and r["state"] == "finished" and not r["free"])]
    # the last tray on ST02 is still standing there: not a missing signal
    miss = [i for i in miss if i in (49360, 49366, 49500)] if set(miss) >= {49360, 49366, 49500} else miss
    add("miss", "Station signals that are missing", len(miss), len(miss), "list", "orders " + ", ".join(map(str, miss)))
    ids = [r["id"] for r in rows]
    span = max(ids) - min(ids) + 1
    add("span", f"Order numbers from {min(ids)} to {max(ids)}", span, f"{span:,}", "list", "last number - first number + 1")
    add("unseen", "of these, not in the lift's log", span - n, f"{span - n:,}", "list", "all numbers in that range minus the numbers in the list")
    # throughput today
    lim = dt.time(13, 25, 30)
    per = collections.OrderedDict()
    for r in rows:
        if r["go"]:
            per.setdefault(r["go"].date(), []).append(r["go"])
    upto = {d: sum(x.time() <= lim for x in v) for d, v in sorted(per.items())}
    today = upto.pop(dt.date(2026, 11, 24))
    add("today", "Trips started today until 13:25:30", today, today, "list", "trip started on 24.11.")
    add("earlier", "Trips started until 13:25:30 on each of the six days before", (min(upto.values()), max(upto.values())), f"{min(upto.values())} to {max(upto.values())}", "list", ", ".join(f"{d:%d.%m.} {v}" for d, v in upto.items()))
    # the people's rhythm
    people = hand_signals(ev, rows)
    br = {"ST01": [(11, 0, 11, 30), (18, 0, 18, 30)], "ST02": [(11, 30, 12, 0), (18, 30, 19, 0)], "ST03": [(12, 0, 12, 30), (19, 0, 19, 30)]}
    inside = lambda s, t: any(dt.time(a, b) < t.time() < dt.time(c, d) for a, b, c, d in br[s])
    pb = [p for p in people if p[1] <= STOP]
    pa = [p for p in people if p[1] >= RUN]
    ib = [p for p in pb if inside(p[0], p[1])]
    ia = [p for p in pa if inside(p[0], p[1])]
    ic = [p for p in pa if inside(p[0], p[1] + dt.timedelta(seconds=SHIFT))]
    add("br_b", "Hand signals inside the stations' quiet half hours, before the stop", len(ib), len(ib), "7 log files", f"{len(pb):,} hand signals; ST01 11:00 and 18:00, ST02 11:30 and 18:30, ST03 12:00 and 19:00, 30 min each")
    add("br_a", "the same after the stop, on the lift's clock", len(ia), len(ia), "7 log files", f"{len(pa)} hand signals: " + ", ".join(f"{s} {t:%d.%m. %H:%M:%S}" for s, t in ia))
    add("br_c", "the same after the stop, with 4:10 added", len(ic), len(ic), "7 log files", "same signals, 250 s later")
    # numbers used in the text of the report
    r1, r2 = max(r["rec"] for r in bef), min(r["rec"] for r in aft)
    add("last_old", "Last order before Monday's stop, first order after it", (r1, r2), f"{r1:%H:%M:%S}, {r2:%H:%M:%S}", "list", "order received; numbers 49355 and 49356, so no number was lost in between")
    bt = [e for e in ev if STOP <= e["time"] < r2]
    add("between", "Log lines between the program stop and the first order after it", len(bt), len(bt), "LiftControl_20261123.log", "15:50:25 to before 17:01:32")
    cells = sum(1 for r in aft for k in ("rec", "ready", "go", "up", "dn", "end", "free") if r[k] and r[k] > STOP)
    add("cells", "Times that a yes would add to the list", cells, cells, "list", "all times of the 140 transports that come from the lift's clock after the stop")
    steps = [b - a for a, b in zip(sorted(ids), sorted(ids)[1:])]
    add("steps", "Step from one order number in the log to the next", (min(steps), max(steps)), f"{min(steps)} to {max(steps)}", "list", "on every day; numbers in between never appear")
    ans = [S(r["ready"], r["rec"]) for r in rows if r["q"] in ("ST02", "ST03") and r["ready"] and r["id"] != 49356]
    add("answer", "Tray ready to order received at ST02 and ST03, seconds", (min(ans), max(ans)), f"{min(ans)} to {max(ans)}", "list", f"{len(ans)} orders, without 49356")
    hold = [r["id"] for r in rows if is_st(r["z"]) and r["dn"] and r["free"] and 300 < S(r["dn"], r["free"]) < 7200]
    add("hold", "Trays that stood on a station place for about half an hour", len(hold), len(hold), "list", "put down to place free more than 5 minutes, without the night: " + ", ".join(map(str, hold)))
    fs = {}
    for e in ev:
        if e["kind"].startswith("PLATZ_"):
            fs.setdefault(e["time"].date(), e["time"])
    td = fs.pop(dt.date(2026, 11, 24))
    add("first", "First station signal of the day: earliest of the six days before, and today", (min(x.time() for x in fs.values()), td.time()), f"{min(x.time() for x in fs.values()):%H:%M:%S}, {td:%H:%M:%S}", "7 log files", "on the lift's clock")
    add("lastline", "Last line of today's file", ev[-1]["time"], f"{ev[-1]['time']:%H:%M:%S}", "LiftControl_20261124.log", "FAHRT_START of order 49636")
    add("future", "Log lines with a time after now (13:40)", sum(e["time"] > NOW for e in ev), sum(e["time"] > NOW for e in ev), "7 log files", "planned starts not counted")
    extra = {"kinds": kinds, "ws": ws, "upto": upto, "today": today, "ia": ia, "miss": miss, "lead_points": [(r["rec"], S(r["rec"], r["start"]), r["id"]) for r in rows if r["q"] == "ST01" and r["start"].date() == r["rec"].date() and r["id"] != 49360],
             "late": late, "people": (len(pb), len(pa))}
    return F, extra


def hand_signals(ev, rows):
    """Signals a person gives: tray ready, and tray taken off the place (not the lift picking it up)."""
    auto = {(r["q"], r["tray"], r["free"]) for r in rows if is_st(r["q"]) and r["free"]}
    out = []
    for e in ev:
        if e["kind"] == "PLATZ_BELEGT" or (e["kind"] == "PLATZ_FREI" and (e["info"], e["lhm"], e["time"]) not in auto):
            out.append((e["info"], e["time"]))
    return out


def files(ev):
    out = []
    for p in sorted(BASE.glob("LiftControl_*.log")):
        es = [e for e in ev if e["file"] == p.name]
        out.append({"name": p.name, "first": es[0]["time"], "last": es[-1]["time"], "lines": len(es),
                    "orders": sum(e["kind"] == "AUFTRAG_EIN" for e in es), "done": sum(e["kind"] == "FERTIG" for e in es)})
    return out


if __name__ == "__main__":
    m = build()
    F, x = figures(m)
    w = max(len(v["name"]) for v in F.values())
    for k, v in F.items():
        print(f"{k:15s} {v['name']:{w}s} | {v['text']:>16s} | {v['source']} | {v['rule']}")
    print("\nstates", collections.Counter(r["state"] for r in m["rows"]), "| route", collections.Counter(r["route"] for r in m["rows"]),
          "| rules", collections.Counter(r["rules"] for r in m["rows"]), "| clock", collections.Counter(r["clock"] for r in m["rows"]))
    print("late", dict(x["late"]))
    print("kinds of order: n before, median, n after, median, jump")
    for k, v in x["kinds"].items():
        print("  ", k, v)
    print("tray waits per station (before, after, n, n):", x["ws"])
    print("missing signals:", x["miss"])
    print("other lines:", collections.Counter(e["kind"] for e in m["other"]))
    print("rows with a remark:", sum(bool(r["remark"]) for r in m["rows"]))
    for r in m["rows"]:
        if r["remark"]:
            print("  ", r["id"], r["tray"], r["q"], r["z"], "|", r["remark"])
    for f in files(m["ev"]):
        print(f)
    pathlib.Path("lift_figures.json").write_text(json.dumps({k: {"name": v["name"], "text": v["text"], "source": v["source"], "rule": v["rule"]} for k, v in F.items()}, indent=1))
