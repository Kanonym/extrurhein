"""All figures used in the report, the Excel file and the record, computed once.
Same definitions as 01 to 08. Run alone it prints the list."""
import openpyxl
from load import *

OFFSET = timedelta(seconds=250)
AUTO_ON = ts("23.11.2026 17:04:30")     # 17:00:20 on the lift clock + 4:10
FAULT = (ts("18.11.2026 10:00:00"), ts("18.11.2026 11:10:00"))
log = lift_log()
L = lift_orders(log)
F = fls_orders()
M = {m: machine(m) for m in PLACE.values()}


def real(t):
    """Lift log time -> order system time."""
    return t if t <= SWAP_OFF else t + OFFSET


def build():
    f = {}
    # clocks
    d_old = [secs(L[i]["ein"] - F[i]["acc"]) for i in L if L[i]["ein"] <= SWAP_OFF]
    d_new = [secs(L[i]["ein"] - F[i]["acc"]) for i in L if L[i]["ein"] > SWAP_OFF]
    f["orders_lift"], f["orders_fls"], f["orders_both"] = len(L), len(F), len(set(L) & set(F))
    f["n_old"], f["d_old_min"], f["d_old_max"] = len(d_old), min(d_old), max(d_old)
    f["n_new"], f["d_new_min"], f["d_new_max"] = len(d_new), min(d_new), max(d_new)
    pl_old, pl_new = [], []
    for r in log:
        if r["ev"] not in ("PLATZ_FREI", "PLATZ_BELEGT"):
            continue
        names = ("Kassette ausgeschoben",) if r["ev"] == "PLATZ_BELEGT" else ("Platz frei", "Kassette eingezogen")
        exp = 0 if r["t"] <= SWAP_OFF else 250
        c = [e for e in M[PLACE[r["info"]]] if e["kass"] == str(int(r["lhm"])) and e["msg"] in names and abs(secs(e["t"] - r["t"])) < 900]
        if c:
            e = min(c, key=lambda e: abs(secs(e["t"] - r["t"]) - exp))
            (pl_old if r["t"] <= SWAP_OFF else pl_new).append(secs(r["t"] - e["t"]))
    f["pl_old_n"], f["pl_old_min"], f["pl_old_max"] = len(pl_old), min(pl_old), max(pl_old)
    f["pl_new_n"], f["pl_new_min"], f["pl_new_max"] = len(pl_new), min(pl_new), max(pl_new)
    v = [(secs(F[i]["acc"] - SWAP_ON) / 3600, secs(L[i]["ein"] - F[i]["acc"])) for i in L if L[i]["ein"] > SWAP_ON]
    mx, my = sum(x for x, y in v) / len(v), sum(y for x, y in v) / len(v)
    f["drift"] = sum((x - mx) * (y - my) for x, y in v) / sum((x - mx) ** 2 for x, y in v)
    f["drift_h"] = max(x for x, y in v) - min(x for x, y in v)

    # replay of the start rule
    import contextlib
    import io
    import importlib.util
    spec = importlib.util.spec_from_file_location("replay", __file__.replace("figures.py", "02_replay.py"))
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    f["rows"] = mod.rows
    f["runs"] = len(mod.rows)
    f["runs_exact"] = sum(r["err1"] == 0 for r in mod.rows)
    f["runs_home"] = sum(r["err1"] != 0 and r["home"] for r in mod.rows)
    f["runs_unexpl"] = sum(r["err1"] != 0 and not r["home"] for r in mod.rows)
    new = [r for r in mod.rows if r["new"]]
    f["runs_new"] = len(new)
    f["runs_new_onsecond"] = sum(r["t0"] == r["d"]["start"] for r in new)

    # how late
    runs = [d for d in L.values() if "fahrt" in d]
    late = {d["id"]: secs(real(d["fahrt"]) - d["start"]) for d in runs}
    f["late"] = late
    a = [late[d["id"]] for d in runs if d["fahrt"] > SWAP_OFF]
    b = [late[d["id"]] for d in runs if d["fahrt"] <= SWAP_OFF]
    f["late_new"], f["late_old"] = describe(a), describe(b)
    f["late_old_nofault"] = max(late[d["id"]] for d in runs if d["fahrt"] <= SWAP_OFF and not FAULT[0] <= d["fahrt"] <= FAULT[1])
    u1 = [late[d["id"]] for d in runs if d["fahrt"] > SWAP_OFF and real(d["fahrt"]) < FLS_UPDATE]
    u2 = [late[d["id"]] for d in runs if real(d["fahrt"]) >= FLS_UPDATE]
    f["upd_before"], f["upd_after"] = describe(u1), describe(u2)
    first = min((d for d in runs if d["fahrt"] > SWAP_OFF), key=lambda d: d["fahrt"])
    f["first_id"], f["first_plan"], f["first_start"] = first["id"], first["start"], real(first["fahrt"])
    f["first_to_update"] = secs(FLS_UPDATE - f["first_start"])
    f["late_place"] = {m: describe([late[d["id"]] for d in runs if d["fahrt"] > SWAP_OFF and st in (d["q"], d["z"])]) for st, m in PLACE.items()}

    # other suspects
    trip = lambda s: describe([secs(d["ab"] - d["fahrt"]) for d in runs if "ab" in d and s(d)])
    f["trip_old"], f["trip_new"] = trip(lambda d: d["fahrt"] <= SWAP_OFF), trip(lambda d: d["fahrt"] > SWAP_OFF)
    rt = {}
    for d in runs:
        if "ab" in d:
            rt.setdefault((d["q"], d["z"]), ([], []))[d["fahrt"] > SWAP_OFF].append(secs(d["ab"] - d["fahrt"]))
    df = [median(x[1]) - median(x[0]) for x in rt.values() if x[0] and x[1]]
    f["routes_n"], f["routes_diff"] = len(df), median(df)
    sig = []
    for r in log:
        if r["ev"] == "PLATZ_BELEGT" and r["t"] > SWAP_OFF:
            c = [e for e in M[PLACE[r["info"]]] if e["msg"] == "Kassette ausgeschoben" and e["kass"] == str(int(r["lhm"])) and abs(secs(e["t"] - real(r["t"]))) < 300]
            sig += [secs(real(r["t"]) - c[0]["t"])] if c else []
    f["sig"] = describe(sig)
    f["acc_old"] = describe([secs(F[i]["acc"] - F[i]["sent"]) for i in L if L[i]["ein"] <= SWAP_OFF])
    f["acc_new"] = describe([secs(F[i]["acc"] - F[i]["sent"]) for i in L if L[i]["ein"] > SWAP_OFF])
    f["faults_new"] = sum(r["ev"] == "STOERUNG" and r["t"] > SWAP_OFF for r in log)
    re_ = ts("24.11.2026 07:12:55")
    f["restart_before"] = describe([secs(L[i]["ein"] - F[i]["acc"]) for i in L if SWAP_ON < L[i]["ein"] < re_])
    f["restart_after"] = describe([secs(L[i]["ein"] - F[i]["acc"]) for i in L if L[i]["ein"] > re_])

    # shelf positions
    where, ok, bad = {}, 0, 0
    for r in log:
        if r["ev"] == "LHM_AUF" and r["info"] not in PLACE:
            if r["t"] > SWAP_OFF and where.get(r["lhm"]):
                ok, bad = ok + (where[r["lhm"]] == r["info"]), bad + (where[r["lhm"]] != r["info"])
            where[r["lhm"]] = None
        elif r["ev"] == "LHM_AB" and r["info"] not in PLACE:
            where[r["lhm"]] = r["info"]
    f["shelf_ok"], f["shelf_bad"] = ok, bad

    # workplaces
    f["wp"] = {}
    for m in ("LASER1", "KANT2", "SCHWEISS1"):
        E, be, af = M[m], [], []
        for i, e in enumerate(E):
            if e["msg"] != "Kassette ausgeschoben":
                continue
            fr = [x for x in E[i + 1:i + 4] if x["msg"] == "Platz frei"]
            nx = [x for x in E[i + 1:i + 6] if x["msg"] == "Kassette eingezogen"]
            if not (fr and nx) or nx[0]["t"].date() != e["t"].date():
                continue
            if FAULT[0] <= e["t"] <= ts("18.11.2026 10:40:00") or (e["t"] < SWAP_OFF < nx[0]["t"]) or SWAP_OFF <= e["t"] < AUTO_ON:
                continue
            if secs(nx[0]["t"] - fr[0]["t"]) >= 1200:      # 30 min break in between
                continue
            (af if e["t"] >= AUTO_ON else be).append(secs(nx[0]["t"] - e["t"]))
        ends = [e["t"] for e in E if e["msg"].startswith("Fertig")]
        cnt = lambda day: sum(ts(day + " 06:00:00") <= t <= ts(day + " 13:25:30") for t in ends)
        usual = [cnt(d) for d in ("16.11.2026", "17.11.2026", "18.11.2026", "19.11.2026", "20.11.2026", "23.11.2026")]
        f["wp"][m] = {"old": describe(be), "new": describe(af), "extra": sum(af) - len(af) * median(be), "n": len(af),
                      "usual": (min(usual), max(usual)), "today": cnt("24.11.2026")}
    f["extra_total"] = sum(x["extra"] for x in f["wp"].values())
    f["changes_total"] = sum(x["n"] for x in f["wp"].values())

    # overdue mark in FLS
    done = [(secs(o["done"] - o["start"]), o) for o in F.values() if o["done"]]
    f["mark_n"] = sum(bool(o["msg"]) for o in F.values())
    f["mark_min"] = min(x for x, o in done if o["msg"])
    f["mark_days"] = sorted({o["start"].strftime("%d.%m.") for x, o in done if o["msg"]})
    f["nomark_max"] = max(x for x, o in done if not o["msg"])
    f["lim_old"] = sum(x > 240 for x, o in done if o["done"] <= SWAP_OFF)
    f["lim_old_fault"] = sum(x > 240 for x, o in done if o["done"] <= SWAP_OFF and FAULT[0] <= o["done"] <= FAULT[1])
    f["lim_old_n"] = sum(o["done"] <= SWAP_OFF for x, o in done)
    f["lim_new"] = sum(x > 240 for x, o in done if o["done"] > SWAP_OFF)
    f["lim_new_n"] = sum(o["done"] > SWAP_OFF for x, o in done)
    f["done_old"] = describe([x for x, o in done if o["done"] <= SWAP_OFF])
    f["done_new"] = describe([x for x, o in done if o["done"] > SWAP_OFF])

    # prediction for TA-49637
    v1 = [x for x, o in done if o["von"] == "PUFFER" and o["nach"] == "LASER1" and o["done"] > SWAP_OFF]
    v0 = [x for x, o in done if o["von"] == "PUFFER" and o["nach"] == "LASER1" and o["done"] <= SWAP_OFF and not o["msg"]]
    s = F["49637"]["start"]
    f["pred"] = {"plan": s, "usual": s + timedelta(seconds=median(v0)), "now": s + timedelta(seconds=median(v1)),
                 "lo": s + timedelta(seconds=min(v1)), "hi": s + timedelta(seconds=max(v1)), "n": len(v1)}

    # maintenance list
    ws = openpyxl.load_workbook(BASE + "/Maintenance/Wartungsliste_2026_Lift.xlsx")["Lift"]
    hd = [c.value for c in ws[1]]
    rows = [dict(zip(hd, [c.value for c in r]), row=r[0].row) for r in ws.iter_rows(min_row=2) if any(c.value for c in r)]
    f["mn"], f["mn_texts"] = len(rows), len({r["Was gemacht"] for r in rows})
    f["mn_remark"], f["mn_assets"] = sum(bool(r["Bemerkung"]) for r in rows), len({r["Anlage"] for r in rows})
    f["mn_timeserver"] = sum(w in "%s %s" % (r["Was gemacht"], r["Bemerkung"]) for r in rows for w in ("Zeitserver", "Uhr", "Systemzeit"))
    # operating mode today
    f["today_modes"] = [(r["t"], r["ev"], r["info"]) for r in log if r["t"] >= ts("24.11.2026 00:00:00") and r["ev"] in ("BETRIEBSART", "STOERUNG", "FAHRT_HAND")]
    f["last_lift"] = log[-1]["t"]
    return f


if __name__ == "__main__":
    for k, v in build().items():
        if k not in ("rows", "late"):
            print("%-20s %s" % (k, v))
