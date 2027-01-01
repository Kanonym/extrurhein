# Where are the parts bored since the service? Order, status, later bookings, any shipping booking.
from common import *
import numpy as np
pd.set_option("display.width", 240); pd.set_option("display.max_rows", 400)
a = pd.read_pickle("/srv/desk/c/scratch/runs_lag.pkl"); f = load_fls(); co = load_cooi(); co["FA"] = "FA-" + co["Auftrag"].str[-6:]
S1 = pd.Timestamp("2026-10-29 12:20"); p = a[a.bore_t1 > S1].sort_values("bore_t1").groupby("part").tail(1)
o = co.set_index("FA"); p = p.assign(order=p.FA.map(o.Kundenauftrag), status=p.FA.map(o.Systemstatus))
lastb = f.sort_values("t").groupby("FA-Nr").tail(1).set_index("FA-Nr"); p["last_place"] = p.FA.map(lastb.Platz); p["last_art"] = p.FA.map(lastb.Art); p["last_t"] = p.FA.map(lastb.t)
print("parts bored on BAZ3 since the service:", len(p)); print(p[["part", "order", "status", "k", "y", "last_place", "last_art", "last_t"]].to_string(index=False))
print("\nplaces in FLS:", f.Platz.value_counts().to_dict())
v = f[f.Platz == "VERS"]; v = v.assign(zn=v["FA-Nr"].map(o.Zeichnung), txt=v["FA-Nr"].map(o.Materialkurztext), order=v["FA-Nr"].map(o.Kundenauftrag)); print("\nshipping bookings:"); print(v.to_string(index=False))
print("\nstatus counts of these parts:", p.status.value_counts().to_dict()); print("order types: spare-part orders (E-):", p.order.str.startswith("E-").sum(), " line orders:", p[~p.order.str.startswith("E-")].order.value_counts().to_dict())
print("\nSAP status texts overall:", co.Systemstatus.value_counts().to_dict())
print("\nline 26-111 and 26-112, die head group:"); print(co[co.Kundenauftrag.isin(["26-111", "26-112"]) & co.Zeichnung.str[:2].isin(["WK", "DH", "KF"])][["FA", "Zeichnung", "Kundenauftrag", "Systemstatus"]].to_string(index=False))
print("\nDH-3365 / DH-3358 etc. measured values for the lines:"); print(a[a.part.isin(["WK-4486", "DH-3365", "DH-3367", "WK-4488", "DH-3368", "DH-3370"])][["prg", "k", "bore_t1", "T_bore", "y"]].round(3).to_string(index=False))
