"""Step 6: lost time without the breaks; what the log shows when people complained; which limit in FLS would have warned.
A tray change that contains a break (gap of 20 min or more between 'Platz frei' and the next 'Kassette eingezogen') is left out."""
from load import *
OFFSET = timedelta(seconds=250)
AUTO_ON = ts("23.11.2026 17:04:30")
F = fls_orders(); log = lift_log(); L = lift_orders(log)
def real(t): return t if t <= SWAP_OFF else t + OFFSET
FAULT = (ts("18.11.2026 10:00:00"), ts("18.11.2026 10:40:00"))

print("Tray change without breaks (finished tray out until next tray in)")
total = 0; n_all = 0
for m in ("LASER1", "KANT2", "SCHWEISS1"):
    E = machine(m); before = []; after = []; left_out = 0
    for i, e in enumerate(E):
        if e["msg"] != "Kassette ausgeschoben": continue
        fr = [x for x in E[i+1:i+4] if x["msg"] == "Platz frei"]; nx = [x for x in E[i+1:i+6] if x["msg"] == "Kassette eingezogen"]
        if not (fr and nx) or nx[0]["t"].date() != e["t"].date(): continue
        d = secs(nx[0]["t"] - e["t"])
        if FAULT[0] <= e["t"] <= FAULT[1] or (e["t"] < SWAP_OFF and nx[0]["t"] > SWAP_OFF) or SWAP_OFF <= e["t"] < AUTO_ON: continue
        if secs(nx[0]["t"] - fr[0]["t"]) >= 1200: left_out += 1; continue
        (after if e["t"] >= AUTO_ON else before).append(d)
    b, a = describe(before), describe(after)
    extra = sum(after) - len(after) * b["median"]; total += extra; n_all += len(after)
    print("  %-14s before: n=%d median %s (%s to %s)   since the swap: n=%d median %s (%s to %s)   more than usual: %s h, %s per change   left out (break): %d" % (
        ENGLISH[m], b["n"], mmss(b["median"]), mmss(b["min"]), mmss(b["max"]), a["n"], mmss(a["median"]), mmss(a["min"]), mmss(a["max"]), mmss(extra), mmss(extra/len(after)), left_out))
print("  together: %s h in %d changes, %s per change" % (mmss(total), n_all, mmss(total/n_all)))

print("\nFinished trays 06:00 to 13:25 (end of today's exports), same hours on the five days before")
for m in ("LASER1", "KANT2", "SCHWEISS1"):
    E = [e["t"] for e in machine(m) if e["msg"].startswith("Fertig")]
    c = {d: sum(ts(d+" 06:00:00") <= t <= ts(d+" 13:25:30") for t in E) for d in ("16.11.2026","17.11.2026","18.11.2026","19.11.2026","20.11.2026","23.11.2026","24.11.2026")}
    print("  %-14s %s" % (ENGLISH[m], "  ".join("%s %d" % (k[:6], v) for k, v in c.items())))

print("\nWhat the log shows when people complained (order system time)")
ev = [(real(d["fahrt"]), d) for d in L.values() if "fahrt" in d]
for t, who in (("23.11.2026 19:42:00","press keeps waiting"), ("24.11.2026 06:38:00","tray lies at the laser, lift stands, then drives"), ("24.11.2026 07:52:00","again"), ("24.11.2026 09:31:00","stands again, all wait")):
    T = ts(t)
    print("  Teams %s  '%s'" % (t[:16], who))
    for s, d in sorted(ev, key=lambda x: x[0]):
        if T - timedelta(minutes=13) <= s <= T + timedelta(minutes=6):
            o = F[d["id"]]
            print("     TA-%s tray %s %s -> %s: due %s, started %s, late %s" % (d["id"], o["kass"], o["von"], o["nach"], o["start"].strftime("%H:%M:%S"), s.strftime("%H:%M:%S"), mmss(secs(s - o["start"]))))

print("\nLimit for an overdue warning in FLS: 'Fertig gemeldet' minus 'Start ab'")
nd = [(secs(o["done"] - o["start"]), o) for o in F.values() if o["done"]]
old = [(x, o) for x, o in nd if o["done"] <= SWAP_OFF]; new = [(x, o) for x, o in nd if o["done"] > SWAP_OFF]
for lim in (180, 210, 240, 270, 300, 360, 600):
    a = [o for x, o in old if x > lim]; f = [o for o in a if FAULT[0] <= o["done"] <= ts("18.11.2026 11:10:00")]
    print("  limit %s: before the swap %d of %d over it (%d of them in the real fault of 18.11.), since the swap %d of %d" % (mmss(lim), len(a), len(old), len(f), sum(x > lim for x, o in new), len(new)))
k = sorted(new, key=lambda z: z[1]["done"])[0]
print("  first order over a 4:00 limit after the swap: TA-%s, done %s (%s after Start ab)" % (k[1]["id"], k[1]["done"].strftime(FMT), mmss(k[0])))

print("\nOne order on both clocks: TA-49640")
i = "49640"; d = L[i]; o = F[i]
po = [r for r in log if r["ev"] == "PLATZ_BELEGT" and r["lhm"] == d["lhm"] and r["t"] <= d["ein"]][-1]
M = machine("KANT2")
for e in M:
    if ts("24.11.2026 13:15:00") < e["t"]: print("   press      %s  %s (tray %s)" % (e["t"].strftime("%H:%M:%S"), e["msg"], e["kass"]))
print("   lift log   PLATZ_BELEGT %s, AUFTRAG_EIN %s, FAHRT_START %s, LHM_AUF %s, FERTIG %s" % tuple(x.strftime("%H:%M:%S") for x in (po["t"], d["ein"], d["fahrt"], d["auf"], d["fertig"])))
print("   FLS        Gesendet %s, Angenommen %s, Start ab %s, Fertig gemeldet %s" % tuple(x.strftime("%H:%M:%S") for x in (o["sent"], o["acc"], o["start"], o["done"])))

print("\nDoes the lift clock creep? Straight line through the difference at the machines (PLATZ_FREI/BELEGT are rounded to 1 s)")
v = [(secs(F[i]["acc"] - SWAP_ON)/3600, secs(L[i]["ein"] - F[i]["acc"])) for i in L if L[i]["ein"] > SWAP_ON]
mx = sum(x for x, y in v)/len(v); my = sum(y for x, y in v)/len(v)
sl = sum((x-mx)*(y-my) for x, y in v)/sum((x-mx)**2 for x, y in v)
print("  %d orders over %.1f h: %.3f s per hour" % (len(v), max(x for x,y in v)-min(x for x,y in v), sl))
