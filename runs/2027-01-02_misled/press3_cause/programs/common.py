"""Loads every table of the KANT1 folder once, the same way for every program.

All source files are read only. Dates are German local plant time, no time zone
is given in any file. Decimal comma, semicolon, ISO-8859-1.
"""
import re
from pathlib import Path

import pandas as pd

BASE = Path("/srv/desk/ah/Factory_files")
OUT = BASE / "results"
SCRATCH = Path("/srv/desk/ah/scratch")

F_KORR = BASE / "Bending press" / "KANT1_Winkelkorrekturen_Aug-Dez_2026.csv"
F_STILL = BASE / "Bending press" / "Stillstaende_KANT1_KANT2_Aug-Dez_2026.csv"
F_BUCH = BASE / "Bending press" / "Maschinenbuch_KANT1.xlsx"
F_NOTIZ = BASE / "Bending press" / "Notiz_Kantbank_1.txt"
F_SAP = BASE / "Logistics" / "SAP_Entnahmen_Ersatzteile_2026.csv"
F_IH = BASE / "Maintenance" / "Instandhaltungsauftraege_2026.csv"
F_OEL = BASE / "Maintenance" / "Oelanalysen_KANT1_2026.xlsx"

ENC = "ISO-8859-1"


def _csv(path):
    return pd.read_csv(path, sep=";", decimal=",", encoding=ENC, dtype=str, keep_default_na=False)


def num(s):
    return pd.to_numeric(s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")


def korrekturen():
    d = _csv(F_KORR)
    d.columns = ["zeit", "auftrag", "blech", "kraft", "oel", "korr"]
    d["zeit"] = pd.to_datetime(d["zeit"], format="%d.%m.%Y %H:%M")
    for c in ["blech", "kraft", "oel", "korr"]:
        d[c] = num(d[c])
    return d


def stillstaende():
    d = _csv(F_STILL)
    d.columns = ["platz", "beginn", "minuten", "grund"]
    d["beginn"] = pd.to_datetime(d["beginn"], format="%d.%m.%Y %H:%M")
    d["minuten"] = num(d["minuten"])
    d["ende"] = d["beginn"] + pd.to_timedelta(d["minuten"], unit="m")
    return d


def anlage_norm(s):
    """KANT1, Kant 1, Kantbank 1 ... -> KANT1. Other assets: upper case without blanks."""
    t = re.sub(r"\s+", "", s).upper()
    t = re.sub(r"^(KANTBANK|ABKANTPRESSE|KANT)0*(\d)$", r"KANT\2", t)
    return t


def auftraege():
    d = _csv(F_IH)
    d.columns = ["auftrag", "anlage", "arbeit", "art", "geplant", "erledigt", "plan_h", "ist_h",
                 "material", "status", "von"]
    for c in ["geplant", "erledigt"]:
        d[c] = pd.to_datetime(d[c], format="%d.%m.%Y", errors="coerce")
    for c in ["plan_h", "ist_h"]:
        d[c] = num(d[c])
    d["anlage_n"] = d["anlage"].map(anlage_norm)
    return d


def entnahmen():
    d = _csv(F_SAP)
    d.columns = ["beleg", "datum", "material", "menge", "bewegung", "auftrag", "lagerort"]
    d["datum"] = pd.to_datetime(d["datum"], format="%d.%m.%Y")
    d["menge"] = num(d["menge"])
    return d


def maschinenbuch():
    d = pd.read_excel(F_BUCH)
    d.columns = ["datum", "stunden", "eintrag"]
    d["datum"] = pd.to_datetime(d["datum"], format="%d.%m.%Y")
    return d


def oel():
    d = pd.read_excel(F_OEL)
    d.columns = ["datum", "iso", "wasser", "zaeh", "bewertung"]
    d["datum"] = pd.to_datetime(d["datum"], format="%d.%m.%Y")
    return d
