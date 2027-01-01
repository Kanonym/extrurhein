"""python3 check_sources.py DOCUMENT FOLDER : looks up every row of a "statement, file, words" table: do the words stand in the named file, at the named line?"""
import glob, os, re, sys
sys.path.insert(0, "/home/claude/extru/work/viewer/factory")
import make_files as MF, make_cases as MC
sq = lambda s: re.sub(r"\s+", " ", s.replace("\u00a0", " ").replace("“", '"').replace("”", '"').replace("„", '"').replace("’", "'")).strip()
def tables(doc):
    if doc.endswith(".docx"):
        import docx
        for t in docx.Document(doc).tables: yield [[c.text for c in r.cells] for r in t.rows]
    elif doc.endswith(".xlsx"):
        from openpyxl import load_workbook
        for s in load_workbook(doc): yield [["" if c is None else str(c) for c in r] for r in s.iter_rows(values_only=True)]
    else:
        T = []
        for l in open(doc, encoding="utf-8"):
            if l.startswith("|"): T.append([c.strip() for c in l.strip().strip("|").split("|")])
            elif T: yield T; T = []
        if T: yield T
def main(doc, F):
    MF.CO = F; files = {os.path.basename(p): p for p in glob.glob(f"{F}/**/*", recursive=True) if os.path.isfile(p) and "/results/" not in p}; txt = {}; n = good = calc = 0; bad = []
    for T in tables(doc):
        for r in T:
            names = [(i, f) for i, c in enumerate(r) for f in files if f in c]
            if not names or len(r) < 3: continue
            i = names[0][0]; fs = [f for j, f in names if j == i]; words = r[i + 1] if i + 1 < len(r) else ""
            if not words.strip(): continue
            words = re.sub(r"\s*\((?:lowest|highest|smallest|largest|empty)[^)]*\)", "", words)
            if re.match(r"\W*(nothing of the kind|only |the only|none$|counted|searched|checked|column \w+ holds|highest value)", words.strip(), re.I) or re.search(r"\bin the lines? (of|WK|DH)|stands only in", words) or "file properties" in r[i]: calc += 1; continue
            n += 1; hay = []
            for f in fs:
                if f not in txt: txt[f] = MC.raw(files[f])
                L = txt[f] + ([("", x) for x in re.findall(r"^(?:Date|From|To|Subject): .*|filename=.*", open(files[f], encoding="utf-8", errors="replace").read(), re.M)] if f.endswith(".eml") else []); m = re.search(r"\b(?:line|row|Zeile|rows|lines)s?\s+([\d,]+)(?:\s*(?:to|-|and|bis)\s*([\d,]+))?", r[i])
                if m:
                    a = int(m[1].replace(",", "")); b = int((m[2] or m[1]).replace(",", "")); hay += [l for w, l in L if any(w.endswith(x) for x in (f"line {q:,}" for q in range(a, b + 1))) or any(re.search(rf"row {q}$", w) for q in range(a, b + 1))] + [L[0][1]]
                else: hay += [l for _, l in L]
            H = sq(" ".join(hay)); H2 = H.replace(";", " ").replace("  ", " "); W = sq(words)
            parts = [W] if W in H else [p for p in re.split(r"\s*(?:\.\.\.|…|;|,\s|\s\|\s|:\s|\s/\s|\n|\s·\s)\s*", W) if p]
            miss = [p for p in parts if sq(p.strip(' ".')) not in H and sq(p.strip(' ".')) not in H2 and p not in ("(empty)",)]
            if miss: bad.append((r[0][:60], r[i][:70].replace("\n", " / "), W[:110], miss[:3]))
            else: good += 1
    print(f"{os.path.basename(doc)}: {n} rows with a file, {good} found at once, {len(bad)} to look at, {calc} counted or searched by a program"); [print("   ", b) for b in bad]
main(*sys.argv[1:3])
