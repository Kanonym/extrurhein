"""Step 7: does the workbook say the right thing? Fill copies with made-up values and let LibreOffice calculate.

The made-up values live only in scratch/list_test, never in the results folder.
Run:  python3 07_test_list.py | tee 07_test_list.txt
"""
import os
import subprocess

import openpyxl
import pandas as pd

SRC = "/srv/desk/ai/Factory_files/results/AL-2207_test-and-remeasure-list.xlsx"
T = "/srv/desk/ai/scratch/list_test/"
os.makedirs(T + "calc", exist_ok=True)
can = pd.read_pickle("/srv/desk/ai/scratch/canada.pkl").sort_values("sn").reset_index(drop=True)
blk = can[can.result != "i.O."].head(5)
# scenario: (shift of station 2 against station 1, real size of the Canada seats minus reading, master readings)
SC = {
    "gauge": dict(d_can=0.007, d_st=0.007, m=(24.993, 25.007)),
    "steel": dict(d_can=0.0, d_st=0.0, m=(25.000, 25.000)),
    "mixed": dict(d_can=0.0035, d_st=0.0035, m=(24.9965, 25.0035)),
    "empty": None,
}
for name, k in SC.items():
    wb = openpyxl.load_workbook(SRC)
    if k:
        w = wb["Test today"]
        w["C11"], w["C12"] = k["m"]
        for i in range(10):
            r = 16 + i
            x = blk.iloc[i] if i < 5 else None
            l2, r2 = (float(x.left), float(x.right)) if i < 5 else (25.009 + k["d_st"], 25.008 + k["d_st"])
            dd = k["d_can"] if i < 5 else k["d_st"]
            w[f"E{r}"], w[f"F{r}"], w[f"C{r}"], w[f"D{r}"] = l2, r2, round(l2 - dd, 4), round(r2 - dd, 4)
        m = wb["Measure again (112)"]
        for i, x in can.iterrows():
            off = 0.007 if name == "gauge" else 0.0
            m[f"E{9+i}"], m[f"F{9+i}"], m[f"G{9+i}"] = round(float(x.left) - off, 3), round(float(x.right) - off, 3), float(x.length)
    wb.save(T + name + ".xlsx")
subprocess.run(["soffice", "-env:UserInstallation=file:///srv/desk/ai/scratch/lo_profile", "--headless", "--convert-to", "xlsx", "--outdir", T + "calc"]
               + [T + n + ".xlsx" for n in SC], capture_output=True)
for n in SC:
    wb = openpyxl.load_workbook(T + "calc/" + n + ".xlsx", data_only=True)
    w, m, q = wb["Test today"], wb["Measure again (112)"], wb["Compare (quality)"]
    err = [f"{s.title}!{c.coordinate}={c.value}" for s in wb for row in s.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("#")]
    flags = pd.Series([q[f"K{7+i}"].value for i in range(112)]).fillna("").value_counts().to_dict()
    print(f"{n:6s} masters {w['F11'].value!r}/{w['F12'].value!r}  mean Canada {w['C28'].value}  stock {w['C29'].value}  verdict {w['C31'].value!r}")
    print(f"       list: measured {m['G4'].value}, i.O. {m['G5'].value}, n.i.O. {m['G6'].value}; compare {flags}; formula errors {err}")
