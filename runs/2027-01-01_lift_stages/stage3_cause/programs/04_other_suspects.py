"""Step 4: does any other suspect explain the standstills? Each check is a comparison of numbers.

 a  FLS update 23.11. 22:15 / restart 22:31 (the shift leader's question of 08:43)
 b  drive, chain, guide: are the runs slower?
 c  light barrier / place signal: does the lift notice a tray late?
 d  network between FLS and lift: are orders accepted late?
 e  planning in FLS: are start times planned later than before?
 f  one workplace only (new colleague at the laser, new tool in the bending press)?
 g  faults in the lift log
 h  restart of the lift 24.11. in the morning: did it change the clock?
 i  did the other clocks jump while the lift was off?
 j  overdue flag in FLS: why did FLS not warn?
"""
from load import *

OFFSET = timedelta(seconds=250)
log = lift_log()
L = lift_orders(log)
F = fls_orders()


def real(t):
    return t if t <= SWAP_OFF else t + OFFSET


def line(name, v, unit="s"):
    s = describe(v)
    print("   %-46s n=%4d  smallest %s  median %s  largest %s" % (name, s["n"], mmss(s["min"]), mmss(s["median"]), mmss(s["max"])))


runs = [d for d in L.values() if "fahrt" in d]
late = {d["id"]: secs(real(d["fahrt"]) - d["start"]) for d in runs}
P = {"before the swap": [d for d in runs if d["fahrt"] <= SWAP_OFF],
     "after swap, before FLS update": [d for d in runs if d["fahrt"] > SWAP_OFF and real(d["fahrt"]) < FLS_UPDATE],
     "after FLS update": [d for d in runs if real(d["fahrt"]) >= FLS_UPDATE]}

print("a) FLS update: start of run minus 'Start ab', order system time")
for k, v in P.items():
    line(k, [late[d["id"]] for d in v])
first = min(P["after swap, before FLS update"], key=lambda d: d["fahrt"])
print("   first late run TA-%s started %s, that is %s h before the update (22:15) and %s h before the FLS restart (22:31)" % (
    first["id"], real(first["fahrt"]).strftime(FMT), mmss(secs(FLS_UPDATE - real(first["fahrt"]))), mmss(secs(FLS_RESTART - real(first["fahrt"])))))
ld = [(d["id"], secs(F[d["id"]]["start"] - F[d["id"]]["sent"])) for d in runs]

print("b) drive: start of run until tray is put down")
for k, v in P.items():
    line(k, [secs(d["ab"] - d["fahrt"]) for d in v if "ab" in d])
print("   same routes only (from/to pairs that occur before and after the swap), median difference after minus before:")
routes = {}
for k, v in (("b", P["before the swap"]), ("a", P["after swap, before FLS update"] + P["after FLS update"])):
    for d in v:
        if "ab" in d:
            routes.setdefault((d["q"], d["z"]), {"a": [], "b": []})[k].append(secs(d["ab"] - d["fahrt"]))
diff = [median(x["a"]) - median(x["b"]) for x in routes.values() if x["a"] and x["b"]]
print("   %d routes, median difference %.1f s" % (len(diff), median(diff)))

print("c) place signal: lift log PLATZ_BELEGT minus machine 'Kassette ausgeschoben', clock error taken out")
for st, m in PLACE.items():
    E = [e for e in machine(m) if e["msg"] == "Kassette ausgeschoben"]
    v = []
    for r in log:
        if r["ev"] == "PLATZ_BELEGT" and r["info"] == st and r["t"] > SWAP_OFF:
            c = [e for e in E if e["kass"] == str(int(r["lhm"])) and abs(secs(e["t"] - real(r["t"]))) < 300]
            if c:
                v.append(secs(real(r["t"]) - c[0]["t"]))
    line(ENGLISH[m] + ", after the swap", v)

print("d) network: FLS 'Angenommen' minus 'Gesendet'")
for k, v in P.items():
    line(k, [secs(F[d["id"]]["acc"] - F[d["id"]]["sent"]) for d in v])

print("e) planning: 'Start ab' minus 'Gesendet' by kind of order")
for von, nach in (("KANT2", "PUFFER"), ("PUFFER", "KANT2"), ("SCHWEISS1", "PUFFER"), ("PUFFER", "SCHWEISS1"), ("LASER1", "PUFFER"), ("PUFFER", "LASER1")):
    for k, v in P.items():
        x = [secs(F[d["id"]]["start"] - F[d["id"]]["sent"]) for d in v if F[d["id"]]["von"] == von and F[d["id"]]["nach"] == nach and F[d["id"]]["start"].date() == F[d["id"]]["sent"].date()]
        if x:
            line("%s to %s, %s" % (ENGLISH[von], ENGLISH[nach], k), x)

print("f) by workplace: start of run minus 'Start ab', after the swap")
for st, m in PLACE.items():
    line(ENGLISH[m], [late[d["id"]] for d in runs if d["fahrt"] > SWAP_OFF and st in (d["q"], d["z"])])
print("   after the new press tool, before the swap (17.11. 21:51 to 23.11.), bending press runs:")
line("bending press", [late[d["id"]] for d in runs if ts("17.11.2026 21:51:00") < d["fahrt"] <= SWAP_OFF and "ST02" in (d["q"], d["z"]) and not (ts("18.11.2026 10:00:00") < d["fahrt"] < ts("18.11.2026 11:00:00"))])

print("g) faults (STOERUNG) in the lift log:")
for r in log:
    if r["ev"] in ("STOERUNG", "QUITTIERT"):
        print("   %s %s %s (%s line %d)" % (r["t"].strftime(FMT), r["ev"], r["info"], r["file"], r["line"]))
print("   STOERUNG after the swap: %d" % sum(r["ev"] == "STOERUNG" and r["t"] > SWAP_OFF for r in log))

print("h) restart of the lift on 24.11.: clock difference (lift minus FLS) of orders accepted")
RE = ts("24.11.2026 07:12:55")
for k, v in (("between the swap and the restart", [d for d in L.values() if SWAP_ON < d["ein"] < RE]), ("after the restart", [d for d in L.values() if d["ein"] > RE])):
    x = [secs(d["ein"] - F[d["id"]]["acc"]) for d in v]
    print("   %-36s n=%3d  from %d s to %d s" % (k, len(x), min(x), max(x)))
for r in log:
    if r["ev"] in ("PROGRAMMENDE", "PROGRAMMSTART") and r["t"] > SWAP_ON:
        print("   %s lift clock = %s order system time  %s" % (r["t"].strftime("%H:%M:%S"), real(r["t"]).strftime("%H:%M:%S"), r["ev"]))

print("i) did the time server jump while the lift was off? Jobs that ran across 15:50 to 17:05 on 23.11.")
for m in ("LASER1", "KANT2", "SCHWEISS1"):
    E = machine(m)
    jobs = {}
    for e in E:
        if e["msg"].startswith(("Start FA", "Fertig FA")):
            a, fa = e["msg"].split(" ")
            jobs.setdefault(fa, {})[a] = e["t"]
    dur = [secs(j["Fertig"] - j["Start"]) for j in jobs.values() if len(j) == 2 and j["Fertig"].date() == j["Start"].date()]
    sp = [(fa, j) for fa, j in jobs.items() if len(j) == 2 and j["Start"] < ts("23.11.2026 17:05:00") and j["Fertig"] > SWAP_OFF and j["Start"].date() == j["Fertig"].date()]
    s = describe(dur)
    for fa, j in sp:
        print("   %-14s %s %s to %s = %s   (all jobs: %s to %s, median %s)" % (ENGLISH[m], fa, j["Start"].strftime("%H:%M:%S"), j["Fertig"].strftime("%H:%M:%S"), mmss(secs(j["Fertig"] - j["Start"])), mmss(s["min"]), mmss(s["max"]), mmss(s["median"])))

print("j) FLS overdue flag ('ueberfaellig'): 'Fertig gemeldet' minus 'Start ab'")
fl = [(secs(o["done"] - o["start"]), o) for o in F.values() if o["done"] and o["msg"]]
nf = [(secs(o["done"] - o["start"]), o) for o in F.values() if o["done"] and not o["msg"]]
print("   flagged: %d orders, smallest %s, all on %s" % (len(fl), mmss(min(x for x, o in fl)), sorted({o["start"].strftime("%d.%m.") for x, o in fl})))
print("   not flagged: %d orders, largest %s (TA-%s)" % (len(nf), mmss(max(x for x, o in nf)), max(nf, key=lambda x: x[0])[1]["id"]))
for k, v in P.items():
    line("done minus Start ab, " + k, [secs(F[d["id"]]["done"] - F[d["id"]]["start"]) for d in v if F[d["id"]]["done"]])
