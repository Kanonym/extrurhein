"""Shared loader for the KANT1 investigation. Reads the person's files, changes nothing.

Every other script in this folder imports this one, so all figures come from the same rows.
Run any script from this folder:  python3 01_profile.py | tee 01_profile.txt
"""
import pathlib
import numpy as np
import pandas as pd

ROOT = pathlib.Path("/srv/desk/ae/Factory_files")
PRESS = ROOT / "Bending press"
MAINT = ROOT / "Maintenance"
LOGI = ROOT / "Logistics"

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 400)


def num(s):
    """German decimal comma -> float."""
    return pd.to_numeric(s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")


def raw(path):
    return pd.read_csv(path, sep=";", encoding="latin-1", dtype=str, keep_default_na=False)


def angles():
    d = raw(PRESS / "KANT1_Winkelkorrekturen_Aug-Dez_2026.csv")
    out = pd.DataFrame({
        "t": pd.to_datetime(d["Zeit"], format="%d.%m.%Y %H:%M", errors="coerce"),
        "job": d["Auftrag"],
        "mm": num(d["Blech mm"]),
        "kN": num(d["Presskraft kN"]),
        "oil": num(d["Öl Grad C"]),
        "corr": num(d["Korrektur von Hand Grad"]),
    })
    out["day"] = out["t"].dt.normalize()
    return out


def stops():
    d = raw(PRESS / "Stillstaende_KANT1_KANT2_Aug-Dez_2026.csv")
    out = pd.DataFrame({
        "asset": d["Platz"],
        "t": pd.to_datetime(d["Beginn"], format="%d.%m.%Y %H:%M", errors="coerce"),
        "min": num(d["Minuten"]),
        "reason": d["Grund"],
    })
    out["day"] = out["t"].dt.normalize()
    return out


def orders():
    d = raw(MAINT / "Instandhaltungsauftraege_2026.csv")
    out = pd.DataFrame({
        "order": d["Auftrag"], "asset": d["Anlage"], "work": d["Arbeit"], "kind": d["Art"],
        "planned": pd.to_datetime(d["Geplant"], format="%d.%m.%Y", errors="coerce"),
        "done": pd.to_datetime(d["Erledigt"], format="%d.%m.%Y", errors="coerce"),
        "plan_h": num(d["Plan-Stunden"]), "act_h": num(d["Ist-Stunden"]),
        "material": d["Material"], "status": d["Status"], "by": d["Rückgemeldet von"],
    })
    return out


def issues():
    d = raw(LOGI / "SAP_Entnahmen_Ersatzteile_2026.csv")
    out = pd.DataFrame({
        "doc": d["Beleg"], "date": pd.to_datetime(d["Datum"], format="%d.%m.%Y", errors="coerce"),
        "material": d["Material"], "qty": num(d["Menge"]), "move": d["Bewegung"],
        "order": d["Auftrag"], "store": d["Lagerort"],
    })
    return out


SEAL_ORDER = "IH-26-0977"
SEAL_DAY = pd.Timestamp("2026-10-02")
TODAY = pd.Timestamp("2026-12-08 07:30")
