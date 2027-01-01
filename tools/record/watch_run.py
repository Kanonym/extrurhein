"""python3 watch_run.py LOG FOLDER : from outside, writes down every file opened or saved below FOLDER and every command that works in it, with the time."""
import os, sys, threading, time
from datetime import datetime
from inotify_simple import INotify, flags
log, d0 = sys.argv[1], sys.argv[2]; place = os.path.dirname(d0.rstrip("/")); o = open(log, "a", buffering=1, encoding="utf-8"); L = threading.Lock(); now = lambda: f"{datetime.now():%Y-%m-%dT%H:%M:%S.%f}"[:-3]
def put(kind, what):
    with L: o.write(f"{now()}\t{kind}\t{what}\n")
def commands():
    seen = {int(p) for p in os.listdir("/proc") if p.isdigit()}
    while True:
        for p in os.listdir("/proc"):
            if not p.isdigit() or int(p) in seen: continue
            seen.add(int(p))
            try: c = open(f"/proc/{p}/cmdline", "rb").read().replace(b"\0", b" ").decode("utf-8", "replace").strip()
            except OSError: continue
            if place in c and "watch_run" not in c: put("run", c.replace("\n", "\\n")[:6000])
        time.sleep(.012)
threading.Thread(target=commands, daemon=True).start()
I = INotify(); W = {}; F = flags.OPEN | flags.CLOSE_WRITE | flags.CREATE | flags.MOVED_TO
def add(d):
    for r, D, _ in os.walk(d): W[I.add_watch(r, F)] = r
for d in (d0, place + "/scratch"): add(d)
print("watching", len(W), "folders", flush=True)
while True:
    for e in I.read(timeout=1000):
        p = os.path.join(W.get(e.wd, "?"), e.name); f = flags.from_mask(e.mask)
        if flags.ISDIR in f:
            if flags.CREATE in f:
                try: add(p)
                except OSError: pass
            continue
        if e.name: put("save" if flags.CLOSE_WRITE in f else "open" if flags.OPEN in f else "new", p[len(place) + 1:])
