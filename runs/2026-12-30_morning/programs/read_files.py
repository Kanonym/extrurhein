"""Reads the raw files of the folder exactly as they were saved. Changes nothing.

Used by all other programs in this folder. Every row keeps its file name and
its line (CSV) or row (XLSX), so that each figure can be traced back.
"""
import csv
import io
import os
from datetime import datetime, date

import openpyxl

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Sheet_metal_Monday")
DAY = date(2026, 11, 23)

# Spellings that differ between the plan and the shop floor system (FLS).
# Proposed matches, nobody at the plant has confirmed them yet.
STATION = {"Laser 1": "LASER1", "Kantbank 2": "KANT2", "Schweißplatz 1": "SCHWEISS1"}
STATIONS = ["LASER1", "KANT2", "SCHWEISS1"]


def ts(s):
    return datetime.strptime(s.strip(), "%d.%m.%Y %H:%M")


def german_csv(rel):
    raw = open(os.path.join(ROOT, rel), "rb").read()
    try:
        text, enc = raw.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        text, enc = raw.decode("cp1252"), "cp1252"
    lines = text.replace("\r\n", "\n").split("\n")
    rows = []
    head = lines[0].split(";")
    for n, line in enumerate(lines[1:], start=2):
        if not line.strip():
            continue
        cells = next(csv.reader(io.StringIO(line), delimiter=";"))
        r = dict(zip(head, cells))
        r["_file"], r["_line"], r["_raw"], r["_cells"] = rel, n, line, len(cells)
        rows.append(r)
    return head, rows, enc


def bookings(rel):
    _, rows, _ = german_csv(rel)
    for r in rows:
        r["von"], r["bis"] = ts(r["Beginn"]), ts(r["Ende"])
        r["gut"], r["aus"] = int(r["Gut"]), int(r["Ausschuss"])
    return rows


def stops(rel):
    _, rows, _ = german_csv(rel)
    for r in rows:
        r["von"], r["bis"], r["min"] = ts(r["Von"]), ts(r["Bis"]), int(r["Minuten"])
        diff = int((r["bis"] - r["von"]).total_seconds() // 60)
        r["diff"] = diff
        r["flag"] = "end_before_start" if diff < 0 else ("duration_mismatch" if abs(diff - r["min"]) > 1 else "")
    return rows


def sheet(rel, name=None):
    wb = openpyxl.load_workbook(os.path.join(ROOT, rel), data_only=True)
    ws = wb[name] if name else wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    head = rows[0]
    out = []
    for n, r in enumerate(rows[1:], start=2):
        d = dict(zip(head, r))
        d["_file"], d["_sheet"], d["_line"] = rel, ws.title, n
        out.append(d)
    return head, out


def plan():
    _, rows = sheet("Planung/Tagesplan_2026-11-23.xlsx", "Mo 23.11.")
    for r in rows:
        r["station"] = STATION[r["Platz"]]
        r["fa"] = "FA-" + str(r["Auftrag"])
        r["zeichnung"] = r["Zeichnung"].replace(" ", "-")
        r["std"] = float(str(r["Richtwert min"]).replace(",", "."))
    return rows


def costs():
    _, rows, _ = german_csv("SAP/Standardkosten_Blech.csv")
    return {r["Material"]: (float(r["Standardkosten"].replace(",", ".")), r["_line"], r["_raw"]) for r in rows}


def rates():
    _, rows = sheet("Finanzen/Maschinenstundensaetze_2026.xlsx")
    return {STATION[r["Platz"]]: (r["EUR je Stunde"], r["_line"], r["Freigegeben"]) for r in rows}
