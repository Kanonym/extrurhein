"""python3 tools/pack.py FOLDER [word ...]  ->  the zips to hand over. Needs git, but creates no repository and sends nothing anywhere.

ExtruRhein_GitHub.zip      exactly what git would take, by the rules in .gitignore. Unzip it and publish the folder with GitHub Desktop
ExtruRhein_Website.zip     only the pages: index.html, two_ways.html, data/, start/. Fewer than 100 files, so they can be dragged into GitHub in the browser
ExtruRhein_Simulation.zip  the whole project with the notes for the owner. Not for GitHub

The words are looked for in everything that would become public (names, e-mail addresses). It stops if it finds one.
"""
import os, re, shutil, subprocess, sys, tempfile, zipfile
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); STAMP = (2026, 12, 28, 14, 0, 0)
SITE = """# ExtruRhein, the website

Only the page and the files to download. An invented factory, to try out what an AI can do with a manufacturer's files.
Open `index.html` in a browser, or switch on GitHub Pages for this repository: Settings, Pages, "Deploy from a branch", `main`, `/ (root)`, Save.
"""


def files(root, skip=()):
    for r, D, F in os.walk(root):
        D[:] = sorted(d for d in D if d not in skip)
        for f in sorted(F):
            if not f.endswith(".pyc") and f != ".DS_Store": yield os.path.relpath(os.path.join(r, f), root).replace(os.sep, "/")


def pack(out, top, names, src, extra={}):
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in names:
            i = zipfile.ZipInfo(f"{top}/{n}", STAMP); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; z.writestr(i, extra[n] if n in extra else open(f"{src}/{n}", "rb").read())
    print(f"{os.path.basename(out)}: {len(names)} files, {os.path.getsize(out) / 1e6:.1f} MB, {zipfile.ZipFile(out).testzip() or 'readable'}")


def text(path):
    """what can be read in a file, Office files and PDFs unpacked"""
    b = open(path, "rb").read()
    if path.endswith((".xlsx", ".docx", ".pptx", ".zip")):
        with zipfile.ZipFile(path) as z: b = b"\n".join(i.filename.encode() + b"\n" + z.read(i) for i in z.infolist())
    elif path.endswith(".pdf"): b += subprocess.run(["pdftotext", path, "-"], capture_output=True).stdout
    return b.decode("utf-8", "ignore").lower() + b.decode("latin-1").lower()


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        d = f"{t}/p"; shutil.copytree(ROOT, d, ignore=shutil.ignore_patterns("__pycache__", ".git")); g = lambda *a: subprocess.run(["git", "-c", "core.quotepath=off", "-c", "safe.directory=*", *a], cwd=d, capture_output=True, text=True, check=True).stdout
        g("init", "-q"); g("add", "-A"); public = g("ls-files", "-z").split("\0")[:-1]
    assert not [n for n in public if n in ("HANDOVER.md", "WEBSITE.md", "VIDEO.md")] and "index.html" in public
    site = [f"viewer/factory/{n}" for n in ["index.html", "two_ways.html", *(f"{d}/{f}" for d in ("data", "font") for f in files(f"{ROOT}/viewer/factory/{d}"))]] + [f"start/{f}" for f in files(f"{ROOT}/start")]
    assert len(site) < 99 and all(os.path.getsize(f"{ROOT}/{n}") < 25 * 2 ** 20 for n in public), len(site)
    for w in sys.argv[2:]:
        hit = [n for n in public if w.lower() in n.lower() or w.lower() in text(f"{ROOT}/{n}")]; assert not hit, (w, hit[:5])
    mail = {m for n in public if n.endswith((".md", ".py", ".html", ".js", ".json", ".txt", ".csv", ".eml")) for m in re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", open(f"{ROOT}/{n}", encoding="utf-8", errors="ignore").read())}
    assert all(re.search(r"\.example\b", m) for m in mail if not m.startswith("claude")), [m for m in mail if ".example" not in m][:9]
    pack(f"{out}/ExtruRhein_GitHub.zip", "extrurhein", sorted(public), ROOT)
    with tempfile.TemporaryDirectory() as t:
        for n in site: q = f"{t}/{n.replace('viewer/factory/', '')}"; os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copy(f"{ROOT}/{n}", q)
        open(f"{t}/README.md", "w", encoding="utf-8").write(SITE); pack(f"{out}/ExtruRhein_Website.zip", "extrurhein-website", sorted(files(t)), t)
    pack(f"{out}/ExtruRhein_Simulation.zip", "extrurhein-sim", list(files(ROOT, ("__pycache__", "_tmp", "pictures"))), ROOT)
