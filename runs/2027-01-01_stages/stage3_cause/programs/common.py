# Shared loaders. Reads only /srv/desk/c/Factory_files. All times returned are as written in the source.
import csv, glob, io, os, re, subprocess
import pandas as pd
ROOT = "/srv/desk/c/Factory_files"

def load_log():
    """BAZ3 one-minute log, all weeks, machine clock as written."""
    fr = []
    for p in sorted(glob.glob(ROOT + "/IT/Machine data/BAZ3_LOG_2026_KW*.csv")):
        d = pd.read_csv(p, sep=";", decimal=",", encoding="latin-1", dtype={"PRG": str})
        d["file"] = os.path.basename(p)
        fr.append(d)
    d = pd.concat(fr, ignore_index=True)
    d["tm"] = pd.to_datetime(d["ZEIT"], format="%d.%m.%Y %H:%M:%S")
    d = d.rename(columns={"AI_016": "rpm", "AI_017": "load", "AI_018": "thead", "AI_021": "tsupply", "AI_022": "flow"})
    d["PRG"] = d["PRG"].fillna("")
    return d

def load_msgs(machine="BAZ3"):
    rows = []
    with open(f"{ROOT}/IT/Machine data/MELDUNGEN_{machine}_EXPORT.txt", encoding="latin-1") as f:
        for l in f:
            m = re.match(r"(\d{8}) (\d{6})\s+(\d{4})\s+(\S+(?: \S+)?)\s{2,}(.*)$", l.rstrip())
            if m:
                rows.append((pd.to_datetime(m[1] + m[2], format="%Y%m%d%H%M%S"), m[3], m[4], m[5].strip()))
    return pd.DataFrame(rows, columns=["tm", "nr", "art", "text"])

def load_fls():
    d = pd.read_csv(ROOT + "/IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv", sep=";", encoding="latin-1", dtype=str)
    d["t"] = pd.to_datetime(d["Buchung"], format="%d.%m.%Y %H:%M")
    return d

def load_ap():
    return pd.read_csv(ROOT + "/IT/MES (FLS)/FLS_Arbeitspakete.csv", sep=";", encoding="latin-1", dtype=str)

def load_mb51():
    d = pd.read_csv(ROOT + "/Logistics/MB51_Materialbelege.csv", sep=";", encoding="latin-1", dtype=str)
    return d

def load_cooi():
    return pd.read_csv(ROOT + "/Factory management/SAP/COOIS_FAUF_EXPORT.csv", sep=";", encoding="latin-1", dtype=str)

def load_rueck():
    return pd.read_csv(ROOT + "/Factory management/SAP/CO_Rueckmeldungen.csv", sep=";", encoding="latin-1", dtype=str)

def num(s):
    return float(s.replace(",", ".").replace("−", "-"))

def load_cmm():
    """Every measuring report in the folder, one row per PDF, parsed from its text layer."""
    rows = []
    for p in sorted(glob.glob(ROOT + "/Measuring room/*.pdf")):
        t = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout
        g = lambda rx: (re.search(rx, t) or [None, None])[1]
        b = os.path.basename(p)[:-4]
        r = {"pdf": b,
             "part": g(r"Teil / Zeichnung\s+(\S+)"),
             "when": g(r"Datum\s+(\d\d\.\d\d\.\d{4} \d\d:\d\d)"),
             "fa": g(r"FA-Nr\.\s+(FA-\d+)"),
             "kind": g(r"Benennung\s+(\S+)"),
             "room": g(r"Raumtemperatur\s+(\S+) °C"),
             "insp": g(r"Prüfer\s+(\S+)"),
             "x": g(r"Aufnahmebohrung X\s+0,000\s+± 0,025\s+(-?\d+,\d+)"),
             "y": g(r"Aufnahmebohrung Y\s+0,000\s+± 0,025\s+(-?\d+,\d+)"),
             "y_rating": g(r"Aufnahmebohrung Y\s+0,000\s+± 0,025\s+-?\d+,\d+\s+(\S+)"),
             "x_rating": g(r"Aufnahmebohrung X\s+0,000\s+± 0,025\s+-?\d+,\d+\s+(\S+)"),
             "d": g(r"Durchmesser Aufnahmebohrung\s+Ø 60 H7\s+\S+ / 0\s+(-?\d+,\d+)"),
             "d_rating": g(r"Durchmesser Aufnahmebohrung\s+Ø 60 H7\s+\S+ / 0\s+-?\d+,\d+\s+(\S+)"),
             "total": g(r"Gesamtbewertung:\s+(.*)")}
        r["suffix"] = b.split("_")[2] if b.count("_") == 2 else ""
        rows.append(r)
    d = pd.DataFrame(rows)
    for c in ("x", "y", "d", "room"):
        d[c] = d[c].map(lambda s: num(s) if isinstance(s, str) else float("nan"))
    d["tmeas"] = pd.to_datetime(d["when"], format="%d.%m.%Y %H:%M")
    return d
