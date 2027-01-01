# First look: which event types, orders, lamps/faults, comment lines exist per log file
import glob, re, collections, os
base = "/srv/desk/i/Factory_files/The lift/"
for p in sorted(glob.glob(base + "*.log")):
    raw = open(p, "rb").read()
    txt = raw.decode("ascii")
    lines = txt.replace("\r\n", "\n").split("\n")
    c = collections.Counter(); odd = []
    for i, l in enumerate(lines, 1):
        if not l: continue
        f = l.split(";")
        if re.match(r"\d\d\.\d\d\.\d{4} \d\d:\d\d:\d\d$", f[0]) and len(f) == 5:
            c[f[1]] += 1
        else:
            odd.append((i, l))
    print(os.path.basename(p), "lines", len(lines), dict(c))
    for o in odd: print("   other:", o)
