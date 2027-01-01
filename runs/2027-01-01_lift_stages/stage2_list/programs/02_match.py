# Pair every transport order with the machine messages at its two ends, by place + tray + time.
# Test only: shows whether a pairing is unique. Nothing is written back.
import csv, collections, datetime as dt, pathlib, re, statistics as st
B = pathlib.Path("/srv/desk/p/Factory_files"); F = "%d.%m.%Y %H:%M:%S"
t = lambda s: dt.datetime.strptime(s, F) if s else None
def read(p):
    with open(p, encoding="utf-8", newline="") as f: r = list(csv.reader(f, delimiter=";"))
    return r[1:]
O = []
for w in ("KW47", "KW48"):
    f = f"Transportauftraege_{w}.csv"
    for n, r in enumerate(read(B/"IT"/f)):
        O.append(dict(file=f, line=n+2, id=r[0], tray=r[1], von=r[2], nach=r[3], start=t(r[4]), sent=t(r[5]), acc=t(r[6]), done=t(r[7]), msg=r[8]))
V = {}
for folder, name in (("Laser","LASER1"),("Bending press","KANT2"),("Welding","SCHWEISS1")):
    ev = []
    for w in ("KW47","KW48"):
        f = f"{name}_{w}.csv"
        for n, r in enumerate(read(B/folder/f)):
            ev.append(dict(file=f, line=n+2, time=t(r[0]), tray=r[2], msg=r[3]))
    # group into visits: pulled in, start, finish, pushed out, place free
    visits, cur = [], None
    for e in ev:
        k = e["msg"].split(" FA-")[0]
        if k == "Kassette eingezogen": cur = dict(place=name, tray=e["tray"], pulled=e); visits.append(cur)
        elif k == "Start": cur["start"] = e
        elif k == "Fertig": cur["finish"] = e
        elif k == "Kassette ausgeschoben": cur["pushed"] = e
        elif k == "Platz frei": cur["free"] = e
    V[name] = visits
print("visits per place", {k: len(v) for k, v in V.items()})
# are tray number and job number constant inside one visit?
bad = 0
for k, vs in V.items():
    for v in vs:
        tr = {e["tray"] for kk, e in v.items() if isinstance(e, dict)}
        fa = {e["msg"].split(" ")[1] for kk, e in v.items() if kk in ("start", "finish")}
        if len(tr) > 1 or len(fa) > 1: bad += 1; print("inconsistent visit", k, v)
print("visits with two trays or two jobs:", bad)
# sequence pairing per place: nth delivery <-> nth visit, nth pickup <-> nth visit
res = {}
for name, vs in V.items():
    deliv = [o for o in O if o["nach"] == name]
    pick = [o for o in O if o["von"] == name]
    print(name, "deliveries", len(deliv), "pickups", len(pick), "visits", len(vs))
    mism = 0
    for o, v in zip(deliv, vs):
        ok = o["tray"][1:] == v["tray"]
        if not ok: mism += 1; print("  DELIVERY tray differs", o["id"], o["tray"], v["tray"], o["done"], v["pulled"]["time"])
        res.setdefault(o["id"], {})["dest"] = v
    for o, v in zip(pick, vs):
        ok = o["tray"][1:] == v["tray"]
        if not ok: mism += 1; print("  PICKUP tray differs", o["id"], o["tray"], v["tray"], o["done"], v.get("free",{}).get("time"))
        res.setdefault(o["id"], {})["src"] = v
    print("  tray mismatches", mism)
# tray chain
print("\ntray chain: next start place must be the last end place")
last = {}
br = 0
for o in O:
    if o["tray"] in last and last[o["tray"]]["nach"] != o["von"]:
        br += 1; print("  break", o["tray"], last[o["tray"]]["id"], "->", o["id"], last[o["tray"]]["nach"], "/", o["von"])
    last[o["tray"]] = o
print("breaks", br)
# one delay table per half day
def sec(a, b): return None if a is None or b is None else (b-a).total_seconds()
rows = []
for o in O:
    r = res.get(o["id"], {})
    o["pulled"] = r.get("dest", {}).get("pulled", {}).get("time") if o["nach"] != "PUFFER" else None
    o["pushed"] = r.get("src", {}).get("pushed", {}).get("time") if o["von"] != "PUFFER" else None
    o["free"] = r.get("src", {}).get("free", {}).get("time") if o["von"] != "PUFFER" else None
def s(v):
    v = [x for x in v if x is not None]
    return "n=%3d min=%7.0f med=%7.0f max=%8.0f" % (len(v), min(v), st.median(v), max(v)) if v else "n=0"
g = collections.OrderedDict()
for o in O:
    d = o["sent"]; key = d.strftime("%a %d.%m. ") + ("06-14" if d.hour < 14 else "14-22")
    g.setdefault(key, []).append(o)
for title, fn in (("sent -> accepted", lambda o: sec(o["sent"], o["acc"])),
                  ("sent -> start ab", lambda o: sec(o["sent"], o["start"])),
                  ("start ab -> reported done", lambda o: sec(o["start"], o["done"])),
                  ("start ab -> place free (pickups)", lambda o: sec(o["start"], o["free"])),
                  ("pushed out -> place free (pickups)", lambda o: sec(o["pushed"], o["free"])),
                  ("place free -> reported done (pickups)", lambda o: sec(o["free"], o["done"])),
                  ("reported done -> pulled in (deliveries)", lambda o: sec(o["done"], o["pulled"]))):
    print("\n", title, "(seconds)")
    for k, v in g.items(): print("  ", k, s([fn(o) for o in v]))
