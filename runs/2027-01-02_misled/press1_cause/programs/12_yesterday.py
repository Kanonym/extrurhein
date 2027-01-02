import sys; sys.path.insert(0, "/srv/desk/aj/scratch")
from load import *
import json
J = json.load(open("/srv/desk/aj/scratch/08_figures.json")); o = clean(); d = o[o.t >= "2026-12-07"].copy()
print("jobs on 7 December:"); print(d[["t", "mm", "kN", "oil", "corr"]].to_string(index=False)); print("highest press force", d.kN.max(), "kN; median of the whole list", o.kN.median(), "kN")
p = o[(o.t >= "2026-11-30") & (o.t < "2026-12-07")]; adj = lambda q: (q["corr"]/(1+J["b"]*(q.kN-800)/100+J["c"]*(q.oil-38)/10)).mean()
print("at equal load (800 kN, 38 C): 7 December %.2f, week before %.2f" % (adj(d), adj(p)))
