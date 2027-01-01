# Shared loader. Reads the eight log files as they are, changes nothing in them.
import pandas as pd, pathlib
BASE = pathlib.Path("/srv/desk/o/Factory_files")
FMT = "%d.%m.%Y %H:%M:%S"
FLS = [BASE/"IT/Transportauftraege_KW47.csv", BASE/"IT/Transportauftraege_KW48.csv"]
ST = {"LASER1": [BASE/"Laser/LASER1_KW47.csv", BASE/"Laser/LASER1_KW48.csv"],
      "KANT2": [BASE/"Bending press/KANT2_KW47.csv", BASE/"Bending press/KANT2_KW48.csv"],
      "SCHWEISS1": [BASE/"Welding/SCHWEISS1_KW47.csv", BASE/"Welding/SCHWEISS1_KW48.csv"]}
T = lambda s: pd.Timestamp(s)
SWAP_A, SWAP_B = T("2026-11-23 15:42"), T("2026-11-23 17:20")      # service report: PC swap
UPD_A, UPD_B = T("2026-11-23 22:15"), T("2026-11-23 22:31")        # change list: FLS update, restart
POWER = T("2026-11-24 07:19")                                       # chat: lift switched off and on
NOW = T("2026-11-24 13:40")

def load_fls():
    out = []
    for f in FLS:
        d = pd.read_csv(f, sep=";", dtype=str, keep_default_na=False, encoding="utf-8")
        d["file"] = f.name; d["line"] = range(2, len(d)+2); out.append(d)
    d = pd.concat(out, ignore_index=True)
    for c in ["Start ab", "Gesendet", "Angenommen", "Fertig gemeldet"]:
        d[c+"_raw"] = d[c]
        d[c] = pd.to_datetime(d[c].where(d[c] != ""), format=FMT)
    return d.rename(columns={"Start ab": "start_ab", "Gesendet": "sent", "Angenommen": "acc", "Fertig gemeldet": "done"})

def load_st():
    out = []
    for k, fs in ST.items():
        for f in fs:
            d = pd.read_csv(f, sep=";", dtype=str, keep_default_na=False, encoding="utf-8")
            d["file"] = f.name; d["line"] = range(2, len(d)+2); d["station"] = k; out.append(d)
    d = pd.concat(out, ignore_index=True)
    d["t"] = pd.to_datetime(d["Zeit"], format=FMT)
    return d
def mmss(s):
    if pd.isna(s): return "-"
    s = int(round(s)); sg = "-" if s < 0 else ""; s = abs(s)
    return f"{sg}{s//60}:{s%60:02d}"
