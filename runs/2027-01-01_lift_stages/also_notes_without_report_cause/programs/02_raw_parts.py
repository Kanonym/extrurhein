"""Second look at the spreadsheets: the raw parts, so that nothing stays unseen that a normal
reader would skip (cell colours, styles, notes, links, pictures)."""
import pathlib, re, zipfile
ROOT = pathlib.Path("/srv/desk/r/Factory_files")
for p in sorted(ROOT.rglob("*.xlsx")):
    if "results" in p.relative_to(ROOT).parts:
        continue
    with zipfile.ZipFile(p) as z:
        print("=" * 100); print(p.relative_to(ROOT))
        names = z.namelist()
        extra = [n for n in names if re.search(r"comment|drawing|media|external|hyperlink|vml|custom", n, re.I)]
        print("  comments, drawings, pictures, links:", extra or "none")
        st = z.read("xl/styles.xml").decode("utf-8")
        print("  fills:", re.findall(r"<fill>.*?</fill>", st))
        print("  cell styles:", len(re.findall(r"<xf ", st)), " conditional formats:", "conditionalFormatting" in z.read("xl/worksheets/sheet1.xml").decode("utf-8"))
        print("  app.xml :", z.read("docProps/app.xml").decode("utf-8")[:400])
        print("  core.xml:", z.read("docProps/core.xml").decode("utf-8")[:700])
