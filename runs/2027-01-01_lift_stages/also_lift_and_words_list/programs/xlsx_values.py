"""openpyxl writes formulas without their results. This lets LibreOffice calculate a copy
and puts only the results into the file, so that every viewer shows them."""
import os
import re
import shutil
import subprocess
import zipfile

import openpyxl
from lxml import etree

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def fill_values(path, work, text_numbers=None):
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    subprocess.run(["soffice", "-env:UserInstallation=file://%s/profile" % work, "--headless", "--calc", "--convert-to", "xlsx",
                    "--outdir", work + "/out", path], check=True, capture_output=True, timeout=300)
    calc = openpyxl.load_workbook(os.path.join(work, "out", os.path.basename(path)), data_only=True)
    z = zipfile.ZipFile(path)
    book = etree.fromstring(z.read("xl/workbook.xml"))
    rels = {r.get("Id"): r.get("Target") for r in etree.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    parts = {}
    n, errors, empty = 0, [], []
    for s in book.find("m:sheets", NS):
        target = rels[s.get(RID)]
        part = target.lstrip("/") if target.startswith("/") else "xl/" + target
        root = etree.fromstring(z.read(part))
        ws = calc[s.get("name")]
        for c in root.iter("{%s}c" % NS["m"]):
            fx = c.find("m:f", NS)
            if fx is None:
                continue
            n += 1
            v = ws[c.get("r")].value
            raw = v
            if hasattr(v, "total_seconds"):          # durations come back as timedelta
                raw = v.total_seconds() / 86400
            elif hasattr(v, "hour") and not hasattr(v, "year"):   # or as a time of day
                raw = (v.hour * 3600 + v.minute * 60 + v.second + v.microsecond / 1e6) / 86400
            elif hasattr(v, "year"):
                raw = openpyxl.utils.datetime.to_excel(v)
            old = c.find("m:v", NS)
            if old is None:
                old = etree.SubElement(c, "{%s}v" % NS["m"])
            if raw is None:
                empty.append(s.get("name") + "!" + c.get("r"))
                continue
            if isinstance(raw, str):
                if raw.startswith("#"):
                    errors.append(s.get("name") + "!" + c.get("r") + " " + raw)
                c.set("t", "str")
                old.text = raw
            else:
                c.attrib.pop("t", None)
                old.text = repr(float(raw)) if not float(raw).is_integer() else str(int(raw))
        ref = (text_numbers or {}).get(s.get("name"))
        if ref:                                       # tray numbers such as 0109 are text on purpose
            tag = "{%s}" % NS["m"]
            ie = etree.Element(tag + "ignoredErrors")
            etree.SubElement(ie, tag + "ignoredError", sqref=ref, numberStoredAsText="1")
            after = [root.find(tag + k) for k in ("colBreaks", "rowBreaks", "headerFooter", "pageSetup", "pageMargins")]
            next(a for a in after if a is not None).addnext(ie)
        parts[part] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as out:
        for i in z.infolist():
            out.writestr(i, parts.get(i.filename, z.read(i.filename)))
    z.close()
    os.replace(tmp, path)
    shutil.rmtree(work, ignore_errors=True)
    return {"formulas": n, "errors": errors, "without result": empty}
