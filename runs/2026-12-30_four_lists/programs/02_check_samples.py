"""Checks the four sample lists: format, names for cassette and place, personnel numbers, clocks.
Run:  python3 02_check_samples.py | tee 02_check_samples.txt
"""
import csv
import pathlib
import re
import statistics as st
from datetime import datetime

S = pathlib.Path("/srv/cases/folder/One_folder/Samples")
T = "%d.%m.%Y %H:%M:%S"


def rows(name, skip=0):
    raw = (S / name).read_bytes()
    enc = "utf-8"
    try:
        txt = raw.decode("utf-8")
    except UnicodeDecodeError:
        enc, txt = "cp1252", raw.decode("cp1252")
    print(f"{name}: {len(raw)} bytes, {enc}, BOM={raw[:3] == b'\xef\xbb\xbf'}, CRLF={b'\r\n' in raw}, "
          f"non-ASCII bytes={sum(b > 127 for b in raw)}, ends with newline={raw.endswith(b'\n')}")
    lines = txt.splitlines()[skip:]
    return list(csv.DictReader(lines, delimiter=";"))


print("=== 1. Files")
fls = rows("FLS_Transportauftraege_KW48.csv")
rm = rows("FLS_Rueckmeldungen_KW48.csv")
las = rows("LASER1_KW48.csv")
lift = rows("Lift_LiftControl_20261124.log", skip=1)
print("first line of the lift file:", (S / "Lift_LiftControl_20261124.log").read_text().splitlines()[0])

print("\n=== 2. Columns, rows, first and last time")
for n, r, c in [("FLS_Transportauftraege", fls, "Gesendet"), ("LASER1", las, "Zeit"), ("Lift", lift, "Zeit")]:
    t = sorted(datetime.strptime(x[c], T) for x in r)
    print(f"{n}: columns={list(r[0])} rows={len(r)} from {t[0]} to {t[-1]}")
print(f"FLS_Rueckmeldungen: columns={list(rm[0])} rows={len(rm)}")

print("\n=== 3. Which list has a column for a person")
for n, r in [("FLS_Transportauftraege", fls), ("FLS_Rueckmeldungen", rm), ("LASER1", las), ("Lift", lift)]:
    hit = [c for c in r[0] if re.search("person|name|bediener", c, re.I)]
    val = sum(bool(re.search(r"\bP-\d+", str(v))) for x in r for v in x.values())
    print(f"{n}: columns about a person={hit}, cells that look like a personnel number={val}")

print("\n=== 4. Names for a cassette and for a place")
print("FLS cassette all match K + 3 digits:", all(re.fullmatch(r"K\d{3}", x["Kassette"]) for x in fls), "| example", fls[0]["Kassette"])
print("LASER1 cassette all match 3 digits:", all(re.fullmatch(r"\d{3}", x["Kassette"]) for x in las), "| example", las[0]["Kassette"])
lhm = [x["Ladungstraeger"] for x in lift if x["Ladungstraeger"]]
print("Lift cassette all match LHM=0 + 3 digits:", all(re.fullmatch(r"LHM=0\d{3}", v) for v in lhm), "| example", lhm[0], "| rows without:", sum(not x["Ladungstraeger"] for x in lift))
print("FLS places:", sorted({x["Von"] for x in fls} | {x["Nach"] for x in fls}))
print("LASER1 places:", sorted({x["Platz"] for x in las}))
print("Lift places:", sorted(set(re.findall(r"ST\d\d", " ".join(x["Angaben"] for x in lift)))))
print("Lift shelf places:", sorted(set(re.findall(r"\b\d-\d\d\b", " ".join(x["Angaben"] for x in lift)))))
print("FLS order numbers:", fls[0]["Auftrag"], "to", fls[-1]["Auftrag"])
ids = sorted({x["Auftrag"] for x in lift if x["Auftrag"]})
print("Lift order numbers:", ids)
overlap = {x["Auftrag"][3:] for x in fls} & {i[3:] for i in ids}
print("order numbers found in both lists:", overlap or "none")
common = {x["Gesendet"][:10] for x in fls} & {x["Zeit"][:10] for x in lift}
print("days covered by both the FLS list and the lift list:", common or "none")
common2 = {x["Gesendet"][:10] for x in fls} & {x["Zeit"][:10] for x in las}
print("days covered by both the FLS list and the LASER1 list:", common2 or "none")

print("\n=== 5. Does K102 in the FLS list mean 102 in the LASER1 list? (same day, 23.11.)")


def d(s):
    return datetime.strptime(s, T)


ok = bad = 0
gaps_in, gaps_out = [], []
for x in fls:
    num = x["Kassette"][1:]
    if x["Nach"] == "LASER1":
        ev = [y for y in las if y["Meldung"] == "Kassette eingezogen" and y["Kassette"] == num and abs((d(y["Zeit"]) - d(x["Fertig gemeldet"])).total_seconds()) < 120]
        g = [(d(y["Zeit"]) - d(x["Fertig gemeldet"])).total_seconds() for y in ev]
        gaps_in += g
    elif x["Von"] == "LASER1":
        ev = [y for y in las if y["Meldung"] == "Platz frei" and y["Kassette"] == num and abs((d(y["Zeit"]) - d(x["Fertig gemeldet"])).total_seconds()) < 120]
        g = [(d(y["Zeit"]) - d(x["Fertig gemeldet"])).total_seconds() for y in ev]
        gaps_out += g
    else:
        continue
    print(x["Auftrag"], x["Kassette"], x["Von"], "->", x["Nach"], "FLS done", x["Fertig gemeldet"][11:], "| LASER1", [(y["Kassette"], y["Zeit"][11:], y["Meldung"]) for y in ev], "seconds apart", g)
    ok += len(ev) == 1
    bad += len(ev) != 1
print(f"orders at LASER1 with exactly one matching entry: {ok}, without: {bad}")
print("seconds from 'done' to 'pulled in':", gaps_in)
print("seconds from 'done' to 'place free':", gaps_out)

print("\n=== 6. Hint about the lift's clock: how long before its start time does an order arrive?")
print("FLS list, 23.11., clock of srv-fls: Start ab minus Gesendet")
lead = {}
for x in fls:
    k = (x["Von"], x["Nach"])
    lead.setdefault(k, []).append((d(x["Start ab"]) - d(x["Gesendet"])).total_seconds())
for k, v in sorted(lead.items()):
    print("  ", k, "n =", len(v), "min", min(v), "max", max(v), "mean", round(st.mean(v), 1))
print("Lift list, 24.11., clock of the lift: START minus time of AUFTRAG_EIN")
for x in lift:
    if x["Ereignis"] == "AUFTRAG_EIN":
        m = re.search(r"Q=(\S+) Z=(\S+) START=(.+)$", x["Angaben"])
        print("  ", x["Auftrag"], m.group(1), "->", m.group(2), (d(m.group(3)) - d(x["Zeit"])).total_seconds())
print("Does the lift start exactly at START by its own clock?")
start = {x["Auftrag"]: d(re.search(r"START=(.+)$", x["Angaben"]).group(1)) for x in lift if x["Ereignis"] == "AUFTRAG_EIN"}
for x in lift:
    if x["Ereignis"] == "FAHRT_START" and x["Auftrag"] in start:
        print("  ", x["Auftrag"], "START", start[x["Auftrag"]].time(), "FAHRT_START", x["Zeit"][11:], "seconds later", (d(x["Zeit"]) - start[x["Auftrag"]]).total_seconds())
print("FLS list, 23.11.: Gesendet to Angenommen, seconds:", sorted({(d(x['Angenommen']) - d(x['Gesendet'])).total_seconds() for x in fls}))
