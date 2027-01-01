"""python3 harvest.py NAME FOLDERNAME : a finished run from /srv/cases/NAME into work/runs/2026-12-30_NAME (files.csv, programs, results, replies)"""
import csv, json, os, re, shutil, sys
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beats
name, fold = sys.argv[1:3]; src = f"/srv/cases/{name}"; dst = os.environ.get("DST") or f"/home/claude/extru/work/runs/2026-12-30_{dict(folder='four_lists').get(name, name)}"
S = [s for s in beats.steps(f"/srv/cases/{name}.log")]
start = datetime.fromisoformat(open(f"/srv/cases/{name}.start").read().strip())
S = [s for s in S if s["t"] >= start]
two = f"/srv/cases/{name}.start2"; two = datetime.fromisoformat(open(two).read().strip()) if os.path.exists(two) else None      # a second message: its pause does not count
R = sorted(f for f in os.listdir(src) if re.match(r"reply_\d+\.md", f)); ends = [round(os.path.getmtime(f"{src}/{f}") - start.timestamp()) for f in R]
pause = (two - start).total_seconds() - ends[0] if two else 0
def sec(t):
    s = (t - start).total_seconds()
    return round(s - pause) if two and t >= two else round(s)
if two: ends = ends[:1] + [round(e - pause) for e in ends[1:]]
S = [s for s in S if sec(s["t"]) <= ends[-1] + 1]
typed = open(f"{dst}/typed.md", encoding="utf-8").read() if os.path.exists(f"{dst}/typed.md") else None
shutil.rmtree(dst, ignore_errors=True); os.makedirs(f"{dst}/programs")
if typed: open(f"{dst}/typed.md", "w", encoding="utf-8").write(typed)
def short(c):
    """a command as it was typed, without the text that is fed into it (<<'EOF' ... EOF): the programs that run after that text stay visible"""
    out, end = [], None
    for l in c.split("\n"):
        if end:
            if l.strip() == end: end = None
            continue
        m = re.search(r"<<-?\s*[\'\"]?(\w+)", l); out.append(l + (" ..." if m else "")); end = m[1] if m else None
    x = re.sub(r"\s+", " ", " ; ".join(l for l in out if l.strip())); return x[:600] + (" ..." if len(x) > 600 else "")
PLUG = re.compile(r"/root/\.claude/plugins/[^/\s\"']+(?:/[0-9a-f-]{8,}[\w-]*)*")          # the plugin's folder: its path holds numbers of an account
UUID = re.compile(r"/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"); priv = lambda x: UUID.sub("", PLUG.sub("PLUGIN", x))
clean = lambda c: re.sub(r"/srv/cases/%s/%s/?" % (name, fold), "", re.sub(r"/srv/cases/%s/scratch/?" % name, "", c)).replace(src + "/", "").replace(src, ".")
with open(f"{dst}/files.csv", "w", encoding="utf-8", newline="") as o:
    w = csv.writer(o, delimiter=";", lineterminator="\n"); w.writerow(["seconds", "what", "detail"])
    for s in S:
        t = sec(s["t"])
        if not s["cmd"].startswith("(reads"): w.writerow([t, "runs", short(clean(priv(s["cmd"])))])
        for k, L in (("opens", s["open"]), ("saves", s["save"])):
            for p, z in L:
                if sec(z) > ends[-1] + 1: continue
                if "__pycache__" in p or p.startswith("scratch/") and not re.fullmatch(r"scratch/[\w.-]+\.(py|txt|json|csv|js|md)", p): continue
                w.writerow([sec(z), k, (p[len(fold) + 1:] if p.startswith(fold + "/") else p.replace("scratch/", "programs/", 1))])
for r, _, F in os.walk(f"{src}/scratch"):
    if "__pycache__" in r: continue
    for f in F:
        if (f.endswith((".py", ".js", ".txt", ".json", ".csv", ".yaml", ".md")) or f.startswith("chart") and f.endswith(".png")) and os.path.getsize(f"{r}/{f}") < 400000: shutil.copy(f"{r}/{f}", f"{dst}/programs/{f}")
shutil.copytree(f"{src}/{fold}/results", f"{dst}/results")
for f in sorted(os.listdir(src)):
    if f.endswith(".md"): shutil.copy(f"{src}/{f}", f"{dst}/{f}")
for r, _, F in os.walk(dst):                                      # nothing of the account in any file
    for f in F:
        if f.endswith((".py", ".js", ".txt", ".json", ".csv", ".yaml", ".md", ".html", ".eml")):
            x = open(f"{r}/{f}", "rb").read(); y = priv(x.decode("latin-1")).encode("latin-1")
            if x != y: open(f"{r}/{f}", "wb").write(y); print("  path of the plugin shortened:", f)
json.dump(dict(start=start.isoformat(), replies=ends, **(dict(pause=round(pause)) if two else {})), open(f"{dst}/times.json", "w"))
print(name, "start", start.time(), "steps", len(S), "end", S[-1]["t"].time(), "|", sorted(os.listdir(dst)), sorted(os.listdir(f"{dst}/programs")), sorted(os.listdir(f"{dst}/results")))
