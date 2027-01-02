# The growth got faster around mid-September, the weeks in which the seal kit passed 4,000 h. Sudden change or gradual?
import sys; sys.path.insert(0, "/srv/desk/aj/scratch")
from load import *
import statsmodels.api as sm
import json
J = json.load(open("/srv/desk/aj/scratch/08_figures.json")); b, c = J["b"], J["c"]
o = clean(); o["day"] = (o.t.dt.normalize()-pd.Timestamp("2026-08-03")).dt.days
o["adj"] = o["corr"]/(1+b*(o.kN-800)/100+c*(o.oil-38)/10); x = o.day/7; n = len(o)
def bic(ssr, k): return n*np.log(ssr/n)+k*np.log(n)
m1 = sm.OLS(o.adj, sm.add_constant(x)).fit(); print("straight line          ssr %.3f BIC %.1f" % (m1.ssr, bic(m1.ssr, 2)))
m2 = sm.OLS(o.adj, sm.add_constant(np.c_[x, x**2])).fit(); print("gradual speed-up (x^2) ssr %.3f BIC %.1f, slope week 0: %.3f, week 9: %.3f, week 18: %.3f" % (m2.ssr, bic(m2.ssr, 3), m2.params.iloc[1], m2.params.iloc[1]+18*m2.params.iloc[2], m2.params.iloc[1]+36*m2.params.iloc[2]))
S = []
for k in np.arange(2, 16.01, .5):
    r = sm.OLS(o.adj, sm.add_constant(np.c_[x, np.maximum(x-k, 0)])).fit(); S.append((r.ssr, k))
s0, k0 = min(S); print("one sudden bend        ssr %.3f BIC %.1f, best at %s" % (s0, bic(s0, 4), (pd.Timestamp("2026-08-03")+pd.Timedelta(days=7*k0)).date()))
ok = [k for s, k in S if n*np.log(s/s0) < 3.84]; d = lambda k: (pd.Timestamp("2026-08-03")+pd.Timedelta(days=7*k)).date()
print("bend dates that fit about as well (95%%): %s to %s" % (d(min(ok)), d(max(ok))))
