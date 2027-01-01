# Do the FLS server and the three station PCs agree on the time, before and after the PC swap?
# Anchor A: station says "Kassette ausgeschoben" -> FLS sends the collect order (no lift involved).
# Anchor B: lift reports done in FLS -> station says "Platz frei" (collect) or "Kassette eingezogen" (deliver).
from common import *
d = load_fls(); s = load_st()
s["kas"] = "K" + s.Kassette
def period(t):
    if t < SWAP_A: return "1 before swap"
    if t < SWAP_B: return "2 during swap"
    if t < UPD_B:  return "3 after swap, before FLS update"
    if t < POWER:  return "4 after FLS update, before power cycle"
    return "5 after power cycle"
# match each order with its station event
rows = []
ev = {(k, m): g.sort_values("t") for (k, m), g in s.groupby(["station", "Meldung"]) if not m.startswith(("Start", "Fertig"))}
for i, r in d.iterrows():
    pick = r.Nach == "PUFFER"
    st = r.Von if pick else r.Nach
    # next matching physical event after sent time
    g = ev[(st, "Platz frei" if pick else "Kassette eingezogen")]
    c = g[(g.kas == r.Kassette) & (g.t >= r.sent - pd.Timedelta("2min"))]
    phys = c.t.iloc[0] if len(c) else pd.NaT
    out = pd.NaT
    if pick:
        g2 = ev[(st, "Kassette ausgeschoben")]
        c2 = g2[(g2.kas == r.Kassette) & (g2.t <= r.sent + pd.Timedelta("20min"))]
        out = c2.t.iloc[-1] if len(c2) else pd.NaT
        nx = g2[(g2.kas == r.Kassette) & (g2.t > r.sent - pd.Timedelta("2min"))]
        out = nx.t.iloc[0] if len(nx) else pd.NaT
    rows.append((st, "collect" if pick else "deliver", phys, out))
d[["station", "dir", "phys", "out"]] = rows
d["period"] = d.sent.map(period)
d["sent_minus_out"] = (d.sent - d.out).dt.total_seconds()
d["phys_minus_done"] = (d.phys - d.done).dt.total_seconds()
d["ack"] = (d.acc - d.sent).dt.total_seconds()
d.to_pickle("/srv/desk/o/scratch/orders.pkl")
q = lambda x: pd.Series({"n": x.notna().sum(), "min": x.min(), "p5": x.quantile(.05), "median": x.median(), "p95": x.quantile(.95), "max": x.max()})
print("FLS 'sent' minus station 'Kassette ausgeschoben', collect orders, seconds")
print(d[d.dir=="collect"].groupby(["station","period"]).sent_minus_out.apply(q).unstack().to_string())
print("\nstation physical event minus FLS 'done', seconds (collect: 'Platz frei'; deliver: 'Kassette eingezogen')")
print(d.groupby(["dir","station","period"]).phys_minus_done.apply(q).unstack().to_string())
print("\n'Angenommen' minus 'Gesendet' (lift PC answers), seconds")
print(d.groupby("period").ack.apply(q).unstack().to_string())
