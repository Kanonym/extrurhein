"""ExtruRhein: discrete-event model of the shop floor.

A customer order is one extrusion line. It releases part work orders that run through the stations on
their routing slip and wait in the supermarket until the line's parts are complete; then one assembly
work order runs to shipping. Spare-part and tooling orders share the same machines.
"""
import heapq, random
from dataclasses import dataclass, field
from datetime import date
from .clock import DAY, from_date, to_local

# id: (name, parallel capacity)
STATIONS = {
    "GI": ("Goods in", 1), "LA": ("Laser cell", 1), "PB": ("Press brakes", 1), "RW": ("Robot welding", 1),
    "M1": ("CNC 1 portal mill", 1), "M2": ("CNC 2 turn-mill", 1), "M3": ("CNC 3 five-axis", 1),
    "MR": ("Measuring room", 1), "OT": ("Surface treatment", 1), "SM": ("Parts supermarket", 10**6),
    "VM": ("Pre-assembly", 1), "EM": ("Final assembly", 3), "TR": ("Extrusion line test run", 1), "VS": ("Shipping", 1)}

# part type: (label, German text, drawing prefix, [(station, mean minutes), ...])
PARTS = {
    "frame":   ("Base frame", "Grundrahmen", "GR", [("GI",60),("LA",190),("PB",170),("RW",760),("M1",430),("MR",70),("OT",520),("SM",0)]),
    "barrel":  ("Barrel", "Zylinder", "ZY", [("GI",45),("M2",980),("MR",60),("SM",0)]),
    "screw":   ("Screw", "Schnecke", "SN", [("GI",45),("M2",1150),("MR",60),("SM",0)]),
    "die":     ("Die head body", "Werkzeugkopf", "WK", [("GI",40),("M3",310),("MR",75),("SM",0)]),
    "mandrel": ("Mandrel holder", "Dornhalter", "DH", [("GI",40),("M3",240),("MR",70),("SM",0)]),
    "tank":    ("Calibration tank", "Kalibriertank", "KT", [("GI",60),("LA",230),("PB",220),("RW",820),("MR",60),("OT",420),("SM",0)]),
    "haul":    ("Haul-off frame", "Abzugsrahmen", "AZ", [("GI",45),("LA",150),("PB",160),("RW",520),("M1",330),("OT",420),("SM",0)]),
    "guard":   ("Guards and panels", "Schutzverkleidung", "SV", [("LA",190),("PB",260),("OT",330),("SM",0)]),
    "gear":    ("Head flange", "Kopfflansch", "KF", [("GI",30),("M1",300),("MR",50),("SM",0)]),
}
LINE_BOM = ["frame","frame","barrel","screw","die","mandrel","mandrel","tank","tank","haul","guard","guard","guard","gear","gear"]
ASSY = [("VM",2600),("EM",11500),("TR",2700),("VS",900)]

FILTER_CHANGE = from_date(date(2026, 10, 29), 12, 20)      # machine back in service
SERVICE = (from_date(date(2026, 10, 29), 10, 10), FILTER_CHANGE)
LOT_RECEIPT = date(2026, 10, 27)
HOLD_NEW_LOT = (from_date(date(2026, 11, 10), 8, 30), from_date(date(2026, 11, 16), 12))
END = from_date(date(2026, 11, 20), 14)                       # exports are pulled at the end of the early shift
TOL = 0.025
SOAK = 240                                                   # shift minutes a part rests before it is measured

@dataclass
class WO:
    no: int; kind: str; label: str; de: str; drawing: str; order: str; route: list
    due: float; release: float
    step: int = 0; log: list = field(default_factory=list)     # [station, arrive, start, end]
    lot: str = ""; ncr: str = ""; tries: int = 0; held: bool = False; ready: float = 0; ops: list = field(default_factory=list)

class Spindle:
    """Spindle head of CNC 3: heats while a program runs (set per program phase, not derived from the logged speed), cooled by a filtered coolant loop.
    One heat node with assumed constants. What the control does not compensate shifts the overhanging head in Y."""
    TAU, RISE, UM_PER_K, COMP = 62.0, 7.2, 7.8, 6.9              # min, K at full speed and 22 l/min, um/K, K compensated
    def __init__(self, fault):
        self.fault, self.dT, self.last, self.rows, self.wander = fault, 0.0, 0, [], 0.0
        self.r = random.Random(5)
    def flow(self, m, rng):
        if m % DAY == 0: self.wander = .6 * self.wander + self.r.gauss(0, .28)
        q = 21.0 - .35 * m / FILTER_CHANGE                          # filter at the end of its year
        if m >= FILTER_CHANGE:
            days = (m - FILTER_CHANGE) / DAY
            q = 17.9 - 7.4 * (1 - 2.718281828 ** (-days / 6.0)) if self.fault else 22.0
        return max(8.5, q + self.wander + rng.gauss(0, 0.2))
    def step(self, m, heat, prog, rng, load=0.0, rpm=0):
        if m // DAY != self.last // DAY:                            # night: the head cools down
            gap = 480 if m // DAY - self.last // DAY == 1 and (m // DAY) % 5 else 3360
            self.dT *= 2.718281828 ** (-gap / 140)
        self.last = m
        off = prog == "WARTUNG"
        q = self.flow(m, rng); k = (22.0 / q) ** 0.85
        self.dT += (self.RISE * heat * k - self.dT) / (self.TAU * k)
        self.rows.append((m, prog, load, self.dT, 0.0 if off else q, rpm))
        return self.dT

class Plant:
    def __init__(self, fault=True, seed=23):
        self.fault = fault
        self.rng = random.Random(seed); self.rng2 = random.Random(seed + 7); self.rng3 = random.Random(seed + 9); self.noise = random.Random(seed + 1)
        self.t = 0; self.ev = []; self.n = 0
        self.q = {s: [] for s in STATIONS}; self.busy = {s: 0 for s in STATIONS}
        self.wos, self.orders = [], {}
        self.spindle = Spindle(fault); self.meas = []; self.ncrs = []
        self.dcount = {}
        self._orders()
    def push(self, t, fn, *a):
        self.n += 1; heapq.heappush(self.ev, (t, self.n, fn, a))
    def dur(self, mean, spread=.18):
        return max(8, int(self.rng.gauss(mean, mean * spread)))
    def new(self, kind, order, release, due, wide=.18):
        lab, de, pre, route = PARTS[kind]
        self.dcount[pre] = self.dcount.get(pre, {"WK":4460,"DH":3310}.get(pre, 2100)) + self.rng.randint(1, 4)
        w = WO(204300 + len(self.wos) * 3 + self.rng.randint(0, 2), kind, lab, de, f"{pre}-{self.dcount[pre]}", order,
               [(s, self.dur(m, wide) if m else 0) for s, m in route], due, release)
        self.wos.append(w); self.push(release, self.arrive, w); return w
    def _orders(self):
        r, m, k = self.rng, 0, 0
        while m < END:                                              # one extrusion line about every six working days
            k += 1; no = f"26-{100 + k}"
            due = m + 42 * DAY
            self.orders[no] = dict(no=no, release=m, due=due, parts=[], ship=None)
            for kind in LINE_BOM:
                lag = {"frame":0,"tank":2,"haul":4,"barrel":3,"screw":4,"die":11,"mandrel":11,"guard":8,"gear":7}[kind]
                self.orders[no]["parts"].append(self.new(kind, no, m + int((lag + r.random() * 5) * DAY), m + 25 * DAY))
            m += int(r.gauss(4.4, .6) * DAY)
        m = 2 * DAY; s = 0
        while m < END:                                              # spare parts and extra tooling
            s += 1
            kind = r.choices(["die","mandrel","screw","barrel","gear","guard"], [40,34,12,8,8,6])[0]
            self.new(kind, f"E-{3300 + s}", m, m + 14 * DAY)
            m += int(r.expovariate(1 / (.36 * DAY))) + 30
    # ---- flow
    def arrive(self, w):
        s, _ = w.route[w.step]
        w.log.append([s, self.t, None, None])
        if s == "SM":
            w.log[-1][2] = self.t
            self.kit(w); return
        if s == "MR" and w.kind in ("die", "mandrel"):
            w.ready = self.t + SOAK; self.push(w.ready, self.start, s)
        self.q[s].append(w); self.start(s)
    def start(self, s):
        if s == "M3" and SERVICE[0] <= self.t < SERVICE[1]:
            self.push(SERVICE[1], self.start, s); return
        while self.busy[s] < STATIONS[s][1]:
            ready = [w for w in self.q[s] if w.ready <= self.t]
            if not ready: return
            w = min(ready, key=lambda w: (w.tries == 0, w.due, w.no))
            self.q[s].remove(w); self.busy[s] += 1
            d = w.route[w.step][1]; w.log[-1][2] = self.t
            if s == "M3":
                cut, w.pos = self.machine(w, d); d = cut + self.rng2.randint(11, 27)       # unloading and set-up
                w.ops.append((self.t, self.t + cut, self.t + d))
            self.push(self.t + d, self.finish, w)
    def idle(self, upto):
        for m in range(self.spindle.last + 1, upto):
            self.spindle.step(m, 0.02, "WARTUNG" if SERVICE[0] <= m < SERVICE[1] else "", self.noise)
    def machine(self, w, d):
        """returns (minutes under program, uncompensated Y shift of the finished bore)"""
        self.idle(self.t); heat0 = .93 if w.kind == "die" else .82
        tail, m, n = [], self.t - 1, self.noise
        change = 0; nxt = n.randint(9, 24); base = .5; speed = 1200; T = self.rng3
        for i in range(d):
            m += 1
            while SERVICE[0] <= m < SERVICE[1]:                     # maintenance: machine stopped
                self.spindle.step(m, 0.0, "WARTUNG", n); m += 1
            f = i / d; nxt -= 1
            if nxt <= 0:
                change = 2; nxt = n.randint(9, 24); base = n.uniform(.42, .68) if f < .5 else n.uniform(.2, .34) if f < .8 else n.uniform(.06, .13)
                speed = T.choice([950, 1150, 1400, 1700]) if f < .5 else T.choice([2600, 3800, 5200, 6800]) if f < .8 else T.choice([6400, 7800, 8900]) if f < .9 else 1050   # last tool: boring head, dia 60
            change -= 1
            load = 0.0 if change > 0 else max(.03, base + n.gauss(0, .035))
            rpm = 0 if change > 0 else int(speed * (1 + n.gauss(0, .003)) // 10 * 10)
            heat = heat0 * (.55 if f < .06 else 1.0 if f < .8 else .88) + n.gauss(0, .03)
            dT = self.spindle.step(m, max(.1, heat), w.drawing, n, load, rpm)
            if i >= d - 35: tail.append(dT)
        return m + 1 - self.t, Spindle.UM_PER_K * max(0, sum(tail) / len(tail) - Spindle.COMP * .93)
    def finish(self, w):
        s = w.route[w.step][0]; w.log[-1][3] = self.t
        self.busy[s] -= 1
        if s == "GI" and w.kind in ("die", "mandrel", "gear"):     # forging batch, first in first out
            held = HOLD_NEW_LOT[0] <= self.t < HOLD_NEW_LOT[1]
            w.lot = "S-2588" if self.t < from_date(LOT_RECEIPT, 13) or held else "S-2611"
        if s == "MR" and w.kind in ("die", "mandrel", "gear"): self.inspect(w)
        if w.held:                                                  # two reworks failed: stays blocked
            w.log.append(["HO", self.t, self.t, None]); self.start(s); return
        w.step += 1
        if w.step < len(w.route): self.push(self.t + self.rng2.randint(8, 34), self.arrive, w)
        self.start(s)
    def inspect(self, w):
        y = 2.0 + getattr(w, "pos", 0) + self.noise.gauss(0, 4.2); x = self.noise.gauss(1.0, 3.6)
        dia = self.noise.gauss(6, 4.2)
        y, x = round(y), round(x)                                   # the protocol shows 0.001 mm, and that value is judged
        ok = abs(y) <= 1000 * TOL and abs(x) <= 1000 * TOL
        self.meas.append(dict(wo=w, t=self.t, x=x, y=y, dia=dia, ok=ok, try_=w.tries))
        if ok: return
        if w.tries >= 2:
            w.held = True; self.ncrs.append(dict(no=w.ncr, wo=w, t=self.t, y=y, again=True)); return
        w.tries += 1
        nm = f"QM-26-{311 + len(self.ncrs)}"
        self.ncrs.append(dict(no=nm, wo=w, t=self.t, y=y)); w.ncr = w.ncr or nm
        # bore opened up and sleeved: short job on the same machine, then measured again
        w.route[w.step + 1:w.step + 1] = [("M3", self.dur(135)), ("MR", self.rng2.randint(38, 66))]
    def kit(self, w):
        o = self.orders.get(w.order)
        if not o:
            w.log[-1][3] = self.t + 300; return                      # spare part: picked and sent
        if all(p.log and p.log[-1][0] == "SM" for p in o["parts"]):
            for p in o["parts"]: p.log[-1][3] = self.t
            a = WO(208800 + int(o["no"][3:]), "line", "Extrusion line", "Extrusionslinie", f"EL-{o['no'][3:]}", o["no"],
                   [(s, self.dur(m, .12)) for s, m in ASSY], o["due"], self.t)
            o["assy"] = a; self.wos.append(a); self.push(self.t + 20, self.arrive, a)
    def run(self, until=END):
        while self.ev and self.ev[0][0] <= until:
            self.t, _, fn, a = heapq.heappop(self.ev); fn(*a)
        self.t = until; self.idle(until)
        for o in self.orders.values():
            a = o.get("assy")
            if a and a.log and a.log[-1][0] == "VS" and a.log[-1][3]: o["ship"] = a.log[-1][3]
        return self
