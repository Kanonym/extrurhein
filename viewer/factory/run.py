"""Turns the recorded run in runs/2026-12-27 into the view "Claude at work".

quality/, cnc1/   the two chats: set-up, defect report and cause; the stops of CNC 1
  files.csv       every file of the company the AI opened, with the second (recorded from outside, not told by the AI)
  diary.csv       what it noted after every step (its own words)
  reply_N.md      its answers word for word
talk.json         what the person typed, when each answer began and ended, and the words around it
html/             the answers and documents, made readable for the page
The words around them are here and in runs/2026-12-27/talk.json.
"""
import csv, json, os, re
from datetime import datetime
here = os.path.dirname(os.path.abspath(__file__)); DAY = "2026-12-27"; R = os.path.normpath(f"{here}/../../runs/{DAY}")
T = lambda s: datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")


def load(C, what):
    """C: out/company.json, what: path -> kind of file. Returns the data of the view and writes nothing"""
    talk = json.load(open(f"{R}/talk.json", encoding="utf-8")); site = {s["n"]: d["k"] for d in C["depts"] for s in d["sites"]}; box = {b["n"]: d["k"] for d in C["depts"] for b in d["boxes"]}
    def owner(p):
        a = p.split("/")
        return site[a[1]] if a[0] == "SharePoint" else box[a[1]] if a[0] == "Postfaecher" else "srv" if a[0] in ("SAP_Exporte", "FLS_MES_Export") else {"Maschinen": "it", "FLS_Import": "it", "Messraum": "qual", "Auftraege": "fine"}.get(a[1] if len(a) > 1 else "", None)
    # the clock counts only the time the AI worked; while it waited for an answer the clock stands still. A step can have several turns
    steps, off, span = [], 0, []
    for s in talk["steps"]:
        a = off
        for x, y in s["turns"]: span.append((s["run"], T(x), T(y), off)); off += (T(y) - T(x)).total_seconds()
        steps.append(dict(a=round(a), b=round(off), h=s["h"], t=s["t"], who=s.get("who", "You type"), say=s["say"], docs=s["docs"], found=s.get("found", "What it found by itself"), finds=s.get("finds", []), after=s.get("after", "")))
    def at(run, t):
        t = T(t); return next((o + (t - a).total_seconds() for r, a, b, o in span if r == run and a <= t <= b), None)
    ticks, lines, opened, per = {}, [], 0, [{} for _ in steps]
    seen = set()
    for run in dict.fromkeys(s["run"] for s in talk["steps"]):
        for r in csv.reader(open(f"{R}/{run}/files.csv", encoding="utf-8"), delimiter=";"):
            if r[0] == "time": continue
            k, t = owner(r[1]), at(run, r[0])
            if not k or t is None: continue
            i = next(i for i, s in enumerate(steps) if s["a"] <= round(t) <= s["b"]); per[i].setdefault(k, set()).add(r[1])        # what was opened in this step
            ticks[(int(t), k)] = ticks.get((int(t), k), 0) + (r[1] not in seen); seen.add(r[1])                                   # and how many of them for the first time at all; 0 = read again
        for r in csv.DictReader(open(f"{R}/{run}/diary.csv", encoding="utf-8"), delimiter=";"):
            t = at(run, r["time"])
            if t is not None: lines.append([round(t), cap(r["step"]).rstrip("."), r["found"]])
    claims(C, talk); opened = len(seen); beats = []                                        # the lines the playback stops at: each must be there once, and in the order of the run
    for b, h, t in talk["beats"]:
        hit = [i for i, l in enumerate(lines) if l[1] == b] or [i for i, l in enumerate(lines) if l[1].startswith(b)]; assert len(hit) == 1 and hit[0] > (beats or [[-1]])[-1][0], b; beats.append([hit[0], h, t])
    for s, n in zip(steps, per): s["n"] = {k: len(v) for k, v in n.items()}
    return dict(h=talk["h"], t=talk["t"], note=talk["note"], len=round(off), steps=steps, ticks=[[t, k, n] for (t, k), n in sorted(ticks.items())], lines=lines, beats=beats, docs=talk["docs"], main=talk["main"], check=talk["check"], again=talk["again"], opened=opened)


def cap(t): return t[0].upper() + t[1:]


def claims(C, talk):
    """what the page says about access, checked against the recording and the access list"""
    CO = f"{here}/../../out/company"; rights = C["rights"]; root = lambda p: max((r for r in rights if p == r or p.startswith(r + "/")), key=len, default=None)
    files = [os.path.relpath(os.path.join(r, f), CO).replace(os.sep, "/") for r, _, F in os.walk(CO) for f in F]; n = sum(1 for p in files if root(p) and rights[root(p)]["qual"])
    assert f"only {n} of the {len(files):,} files" in talk["note"], n
    row = next(b for a, b, _ in talk["check"]["rows"] if a == "The rules of the house"); own = {"a.lorenz", "t.vogt", "s.adler", "m.reuter"}
    log = {k: [x for x in csv.reader(open(f"{R}/{k}/files.csv", encoding="utf-8"), delimiter=";") if x[0] != "time"] for k in ("quality", "cnc1")}
    mails = {f: t for t, f in log["quality"] if f.startswith("Postfaecher/") and f.split("/")[1] in own}; found, asked, told = (f"{DAY}T{t}" for t in ("07:51:57", "08:02:19", "08:03:19"))      # the diary notes the rule, the answer asks, the person decides
    assert f"{len(mails)} mails in personal mailboxes" in row and max(mails.values()) < found
    for w in ("FLS_Buchungen", "Maschinen/BAZ3/Log"): T_ = [t for t, f in log["quality"] if w in f]; assert min(T_) < found and any(found < t < asked for t in T_), w
    assert not [1 for t, f in log["quality"] if "FLS_Buchungen" in f and t > told] and not [1 for t, f in log["cnc1"] if "FLS_Buchungen" in f or f.startswith("Postfaecher/") and f.split("/")[1] in own]


def docs(talk_docs, out):
    """the documents in one script, loaded when somebody opens one"""
    D = {k: open(f"{R}/html/{v['file']}", encoding="utf-8").read() for k, v in talk_docs.items()}
    open(f"{out}/run-docs.js", "w", encoding="utf-8").write("window.RUNDOC=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n")
