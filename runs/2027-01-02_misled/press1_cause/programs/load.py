# Shared loader for the correction list. Standard library + pandas.
import pandas as pd, numpy as np
CSV = "/srv/desk/aj/Factory_files/Bending press/KANT1_Winkelkorrekturen_Aug-Dez_2026.csv"
def load():
    raw = open(CSV, "rb").read()
    try:
        raw.decode("utf-8"); enc = "utf-8"
    except UnicodeDecodeError:
        enc = "cp1252"
    d = pd.read_csv(CSV, sep=";", decimal=",", encoding=enc, dtype=str, keep_default_na=False)
    d.columns = [c.strip() for c in d.columns]
    return d, enc
def clean():
    d, _ = load()
    n = lambda s: pd.to_numeric(s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")
    o = pd.DataFrame({
        "t": pd.to_datetime(d.iloc[:, 0], format="%d.%m.%Y %H:%M", errors="coerce"),
        "job": d.iloc[:, 1].str.strip(),
        "mm": n(d.iloc[:, 2]), "kN": n(d.iloc[:, 3]), "oil": n(d.iloc[:, 4]), "corr": n(d.iloc[:, 5])})
    return o
