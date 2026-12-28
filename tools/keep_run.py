"""Takes the log of the folder watcher and keeps what the page needs: every opening of a file of the company, one line per file and second.

    python3 tools/keep_run.py watcher.log /srv/extru_run/ExtruRhein/company/ runs/2026-12-27/quality/files.csv [2026-12-27T08:06:24 ...]

Seconds named at the end are left out: in them we copied the whole folder ourselves.
"""
import sys
log, root, out, *own = sys.argv[1:]; seen = set()
with open(out, "w", encoding="utf-8") as w:
    w.write("time;file\n")
    for l in open(log, encoding="utf-8"):
        t, k, p = l.rstrip("\n").split(";", 2)
        if k == "open" and p.startswith(root) and t[:19] not in own and (t[:19], p) not in seen: seen.add((t[:19], p)); w.write(f"{t[:19]};{p[len(root):]}\n")
