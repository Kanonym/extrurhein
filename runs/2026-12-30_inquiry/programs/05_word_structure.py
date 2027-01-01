#!/usr/bin/env python3
"""Checks the order of XML elements that Word is strict about, in both files.
Run: python3 05_word_structure.py | tee 05_word_structure.txt"""
import pathlib
import zipfile
from lxml import etree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ORDER = {
    "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook".split(),
    "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark".split(),
    "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange".split(),
    "rPr": "rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath".split(),
}
SETTINGS = "footnotePr endnotePr compat docVars rsids mathPr attachedSchema themeFontLang clrSchemeMapping doNotIncludeSubdocsInStats shapeDefaults decimalSymbol listSeparator".split()
bad = 0
for f in sorted(pathlib.Path("/srv/cases/inquiry/Inquiry_Brabant/results").glob("*.docx")):
    z = zipfile.ZipFile(f)
    for part in ("word/document.xml", "word/styles.xml", "word/header1.xml", "word/footer1.xml"):
        if part not in z.namelist():
            continue
        root = etree.fromstring(z.read(part))
        for tag, order in ORDER.items():
            for el in root.iter(W + tag):
                names = [c.tag.replace(W, "") for c in el if c.tag.startswith(W)]
                idx = [order.index(n) if n in order else -1 for n in names]
                if idx != sorted(idx) or -1 in idx or len(set(names)) != len(names):
                    bad += 1
                    print("  WRONG", f.name, part, tag, names)
    s = [c.tag.split("}")[1] for c in etree.fromstring(z.read("word/settings.xml"))]
    pos = [SETTINGS.index(n) for n in s if n in SETTINGS]
    if pos != sorted(pos):
        bad += 1
        print("  WRONG settings order", s)
    d = etree.fromstring(z.read("word/document.xml"))
    for t in d.iter(W + "tbl"):
        grid = [int(g.get(W + "w")) for g in t.find(W + "tblGrid")]
        width = int(t.find(W + "tblPr").find(W + "tblW").get(W + "w"))
        if abs(sum(grid) - width) > 12:
            bad += 1
            print("  WRONG grid", grid, width)
    print(f"{f.name}: {len(list(d.iter(W + 'tbl')))} tables, {len(list(d.iter(W + 'p')))} paragraphs checked")
print("RESULT:", "order is right" if not bad else f"{bad} problem(s)")
