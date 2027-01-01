# Manual 3.2: an order runs when (a) system time has reached START, (b) source occupied, (c) destination free.
# For every automatic trip: when was each condition fulfilled (lift clock), and which one came last?
import sys; sys.path.insert(0, "/srv/desk/i/scratch")
from liftlog import *
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
ev = events(); o = orders(ev)
o = o[o.fahrt.notna()].sort_values("fahrt").reset_index(drop=True)

# station state from the log: occupied from LHM_AB at the station or PLATZ_BELEGT, free from PLATZ_FREI
st = []
for r in ev.itertuples():
    if r.ev == "LHM_AB" and r.info.startswith("ST"): st.append((r.t, r.info, "occ", r.lhm, "lift"))
    if r.ev == "PLATZ_BELEGT": st.append((r.t, r.info, "occ", r.lhm, "worker"))
    if r.ev == "PLATZ_FREI": st.append((r.t, r.info, "free", r.lhm, ""))
st = pd.DataFrame(st, columns=["t", "st", "state", "lhm", "by"])

def occupied_since(place, lhm, before):
    s = st[(st.st == place) & (st.t <= before)]
    if s.empty or s.iloc[-1].state != "occ": return None
    return s.iloc[-1].t
def free_since(place, before):
    s = st[(st.st == place) & (st.t <= before)]
    if s.empty: return None                       # never used before in these files
    if s.iloc[-1].state != "free": return "OCCUPIED"
    return s.iloc[-1].t

modes = ev[ev.ev.isin(["BETRIEBSART", "STOERUNG"])][["t", "info"]]
rows = []
prev_fertig = None
for r in o.itertuples():
    src = occupied_since(r.q, r.lhm, r.fahrt) if r.q.startswith("ST") else None
    dst = free_since(r.z, r.fahrt) if r.z.startswith("ST") else None
    rows.append(dict(id=r.id, src_ok=src, dst_ok=dst, prev=prev_fertig))
    prev_fertig = r.fertig
c = pd.DataFrame(rows); o = o.merge(c, on="id")
print("trips where the source station was NOT occupied at departure:", int((o.q.str.startswith("ST") & o.src_ok.isna()).sum()))
print("trips where the destination station was occupied at departure:", int((o.dst_ok == "OCCUPIED").sum()))
print("trips that left BEFORE their START on the lift clock:", int((o.fahrt < o.start).sum()))
o["late"] = (o.fahrt - o.start).dt.total_seconds()
print("trips that left exactly at START (0 s):", int((o.late == 0).sum()), "of", len(o))

o["dst_t"] = pd.to_datetime(o.dst_ok.where(o.dst_ok != "OCCUPIED"))
o["src_t"] = pd.to_datetime(o.src_ok)
# lift is free 2 s after the previous FERTIG (read from the log: smallest gap FERTIG -> FAHRT_START)
gap = (o.fahrt - o.prev).dt.total_seconds()
print("smallest gap between FERTIG and next FAHRT_START:", gap.min(), "s")
o["lift_t"] = o.prev + timedelta(seconds=2)
auto = ev[(ev.ev == "BETRIEBSART") & (ev["info"] == "Automatik")].t.tolist()
def auto_since(t):
    s = [a for a in auto if a <= t]
    return s[-1] if s else pd.NaT
o["auto_t"] = [auto_since(t) for t in o.fahrt]
o["ready"] = o[["ein", "src_t", "dst_t", "lift_t", "auto_t"]].max(axis=1)      # everything except the clock
o["only_clock"] = (o.start - o.ready).dt.total_seconds().clip(lower=0)          # seconds in which ONLY START was missing
o["rest"] = (o.fahrt - o[["ready", "start"]].max(axis=1)).dt.total_seconds()    # left over, not explained by rule 3.2
o["phase"] = "old PC"; o.loc[o.fahrt > SWAP_NEW, "phase"] = "new PC"
print("\nunexplained rest (departure minus last fulfilled condition), s:"); print(o.groupby("phase").rest.describe().round(1).to_string())
print("\ntrips with a rest above 2 s:"); print(o[o.rest > 2][["id", "ein", "q", "z", "start", "ready", "fahrt", "rest"]].to_string())
o.to_pickle("/srv/desk/i/scratch/trips.pkl")
