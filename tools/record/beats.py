"""python3 beats.py LOG [full] : turns the recorder's log into steps: a command, the files it opened, the files it saved"""
import re, sys
from datetime import datetime
# commands of the person who records, not of the run. They stand in the log because they name the same folder. Keep this list narrow: a word that a run may use too would hide a command of the run
MINE = ("# mine", "/srv/rev", "home/claude/extru", "/tmp/w/", "beats.py", "sleep 45; date", "date +%T", "######## $f", "echo ======", "| tee /srv/cases/", "/srv/cases/*", "wc -l /srv/cases", "wc -l < /srv/cases", "/srv/cases/lift.log", "/srv/cases/$n")
def read(log):
    ev = []
    for l in open(log, encoding="utf-8"):
        t, k, w = l.rstrip("\n").split("\t", 2); ev.append((datetime.fromisoformat(t), k, w))
    return ev
def cmd(w):
    m = re.search(r"&& eval '(.*?)' (?:\\< /dev/null|< /dev/null|&& pwd)", w, re.S) or re.search(r"eval '(.*)", w, re.S)
    if not m: return None
    return m[1].replace("'\"'\"'", "'").replace("\\n", "\n")
def steps(log):
    out = []; last = None
    for t, k, w in read(log):
        if k == "run":
            if not w.startswith("/bin/bash -c"): continue
            c = cmd(w)
            if c is None or any(m in c for m in MINE): continue
            if out and out[-1]["cmd"] == c and (t - out[-1]["t"]).total_seconds() < 5: continue
            out.append(dict(t=t, cmd=c, open=[], save=[]))
        else:
            if not out or (t - out[-1]["t"]).total_seconds() > 45 and k != "save" and not out[-1]["cmd"].startswith("("): out.append(dict(t=t, cmd="(reads or writes a file)", open=[], save=[]))
            s = out[-1]; L = s["save" if k in ("save", "new") else "open"]
            if not L or not any(q == w and (t - z).total_seconds() < 20 for q, z in L): L.append((w, t))
    return out
if __name__ == "__main__":
    S = steps(sys.argv[1]); full = len(sys.argv) > 2
    for s in S:
        print(f"{s['t']:%H:%M:%S}", repr(s["cmd"] if full else s["cmd"][:300])); 
        if s["open"]: print("     open:", len(s["open"]), "; ".join(p for p, _ in (s["open"] if full else s["open"][:12])))
        if s["save"]: print("     save:", "; ".join(p for p, _ in s["save"]))
