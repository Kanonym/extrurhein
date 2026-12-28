"""Makes a folder with exactly the files one department may open, to test an AI fairly.

    python3 tools/case.py lead /tmp/case           what Factory management may open
    python3 tools/case.py lead /tmp/case holes     the same, plus what lies behind the closed doors of the question "holes"

Questions and who asks them: laser (make), gearbox (asm), voltage (buy), holes (lead), fix (make). The wording is in the README.
"""
import json, os, shutil, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); CO = f"{ROOT}/out/company"; sys.path.insert(0, f"{ROOT}/viewer/factory")
import asks
C = json.load(open(f"{ROOT}/out/company.json", encoding="utf-8")); RIGHTS = C["rights"]


def root(p):
    """the place whose access right counts for this file"""
    hit = [r for r in RIGHTS if p == r or p.startswith(r + "/")]
    return max(hit, key=len) if hit else None


def case(k, out, question=None):
    free = {root(d["clue"][0]) for a in asks.ASKS if a["k"] == question for d in a["doors"]}; n = more = 0
    if os.path.exists(out) and os.listdir(out): sys.exit(f"{out} is not empty")
    for r, _, F in os.walk(CO):
        for f in F:
            p = os.path.relpath(os.path.join(r, f), CO).replace(os.sep, "/"); a = root(p)
            if not a: continue                                   # the README of the data set stays out
            own = bool(RIGHTS[a][k])
            if own or a in free: os.makedirs(os.path.dirname(f"{out}/{p}"), exist_ok=True); shutil.copy(f"{CO}/{p}", f"{out}/{p}"); n += own; more += not own
    return n, more


if __name__ == "__main__":
    K = {d["k"]: d["n"] for d in C["depts"]}
    if len(sys.argv) < 3 or sys.argv[1] not in K: sys.exit(__doc__ + "\nDepartments: " + ", ".join(f"{k} ({n})" for k, n in K.items()))
    if len(sys.argv) > 3 and sys.argv[3] not in [a["k"] for a in asks.ASKS]: sys.exit("no such question")
    n, more = case(*sys.argv[1:4]); print(f"{n} files that {K[sys.argv[1]]} may open" + (f", {more} more from behind the doors" if more else ""))
