import json
from .clock import *; from .plant import *
from .records import LO, m3_ops
def pack(P):
    out = []
    bad = {}
    for x in P.meas:
        if not x["ok"]: bad.setdefault(x["wo"].no, x["t"])
    for w in P.wos:
        lg = [l for l in w.log if l[0]]
        if not lg or (lg[-1][3] is not None and lg[-1][3] < LO): continue
        out.append(dict(n=w.no, k=w.kind, l=w.label, d=w.drawing, o=w.order, b=(bad.get(w.no) - LO) if w.no in bad else None, c=w.lot,
                        s=[[s, a - LO, None if b is None else b - LO, None if e is None else e - LO] for s, a, b, e in lg]))
    return out
def write(p, q, path):
    a, b = pack(p), pack(q)
    m = [dict(t=x["t"] - LO, y=round(x["y"], 1), ok=x["ok"], r=x["try_"], n=x["wo"].no) for x in p.meas if x["wo"].kind != "gear" and LO <= x["t"] < END]
    fl = {}; H = 160
    for t, pr, l, dT, qf, _ in p.spindle.rows:
        if LO <= t < END and pr and pr != "WARTUNG": fl.setdefault((t - LO) // H * H + H // 2 if not FILTER_CHANGE - H <= t < FILTER_CHANGE + H else (SERVICE[0] - LO if t < SERVICE[0] else FILTER_CHANGE - LO + 1), []).append(qf)
    json.dump(dict(end=END - LO, day=DAY, start=str(SHOW_FROM), wos=a, base=b, meas=m, flow={k: round(sum(v) / len(v), 1) for k, v in sorted(fl.items())}), open(path, "w"), separators=(",", ":"))
