# Coolant flow: when exactly did it change, how fast is it falling, when did the machine warn?
from common import *
import numpy as np
from scipy.optimize import curve_fit
pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
d = pd.read_pickle("/srv/desk/c/scratch/log_exp.pkl"); m = load_msgs()
CH = pd.Timestamp("2026-10-25 03:00"); m["t"] = m.tm - pd.to_timedelta(np.where(m.tm < CH, 7, 67), unit="min")
S0, S1 = pd.Timestamp("2026-10-29 10:10"), pd.Timestamp("2026-10-29 12:20")
on = d[d.ST != 9]
bef = on[(on.t < S0) & (on.t >= S0 - pd.Timedelta("2h"))]; aft = on[(on.t > S1) & (on.t <= S1 + pd.Timedelta("2h"))]
print("flow in the last 2 h before the service: %.1f l/min (n=%d min)   first 2 h after: %.1f (n=%d)   step %.1f l/min = %.0f %%" % (bef.flow.mean(), len(bef), aft.flow.mean(), len(aft), aft.flow.mean() - bef.flow.mean(), 100 * (aft.flow.mean() / bef.flow.mean() - 1)))
print("last value before service", d[d.t < S0].iloc[-1][["t", "flow"]].tolist(), " first after", d[(d.t > S1) & (d.ST != 9)].iloc[0][["t", "flow"]].tolist())
pre = on[on.t < S0]; print("5 Oct to service: mean %.1f, min %.1f, max %.1f; minutes below 20: %d of %d; minutes below 16: %d" % (pre.flow.mean(), pre.flow.min(), pre.flow.max(), (pre.flow < 20).sum(), len(pre), (pre.flow < 16).sum()))
post = on[on.t > S1]; print("after service: max %.1f, minutes at or above 20: %d of %d; minutes below 16: %d" % (post.flow.max(), (post.flow >= 20).sum(), len(post), (post.flow < 16).sum()))
day = on.groupby("day").flow.mean(); print("\ndaily mean flow:"); print(day.round(1).to_string())
pd_ = day[[x for x in day.index if x < S0.date()]]; x = np.arange(len(pd_)); s = np.polyfit(x, pd_.values, 1); print("trend before the service: %.3f l/min per working day" % s[0])
f16 = post[post.flow < 16].t.iloc[0]; h = post.set_index("t").flow.rolling("60min").mean(); f16h = h[h < 16].index[0]
print("first minute below 16 l/min:", f16, "; first hour with mean below 16:", f16h, "; last minute at or above 16:", post[post.flow >= 16].t.iloc[-1])
# fall after the service: exponential approach to a floor, by machine-on hours since the service
p = post.copy(); p["h"] = np.arange(len(p)) / 60; g = p.groupby((p.h // 2)).agg(h=("h", "mean"), flow=("flow", "mean"))
fn = lambda h, A, B, tau: A + B * np.exp(-h / tau)
po, _ = curve_fit(fn, g.h, g.flow, p0=[10, 8, 60]); print("fit flow = %.1f + %.1f*exp(-h/%.0f h of power-on time); residual SD %.2f" % (*po, np.std(g.flow - fn(g.h, *po))))
last5 = day.iloc[-5:]; print("mean flow in the last 5 days", last5.round(1).tolist(), " lowest minute", post.flow.min(), " -> cut-out at 8 l/min (message 7042) not reached:", (m.nr == "7042").sum(), "messages")
k = m[m.nr == "7041"]; print("\nmessage 7041 (flow low): first", k.t.min(), " last", k.t.max(), " total", len(k), " before the service", (k.t < S0).sum())
print("per day:", k.groupby(k.t.dt.date).size().to_dict())
n1 = k[k.t < pd.Timestamp("2026-11-09 17:18")]; print("7041 messages before the first rejected measurement (9 Nov 17:18):", len(n1), " lead time:", pd.Timestamp("2026-11-09 17:18") - k.t.min())
print("supply temperature, mean/min/max before %.2f/%.1f/%.1f  after %.2f/%.1f/%.1f (manual: 20 +-0.5)" % (pre.tsupply.mean(), pre.tsupply.min(), pre.tsupply.max(), post.tsupply.mean(), post.tsupply.min(), post.tsupply.max()))
print("head temperature, daily maximum:"); print(d.groupby("day").thead.max().to_string())
