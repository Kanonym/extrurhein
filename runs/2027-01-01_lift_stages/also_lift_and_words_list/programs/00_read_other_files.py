"""Prints the files that are not logs, exactly as they are: chat, maintenance list, service report, manual."""
import os
import subprocess

import openpyxl

from lift_common import BASE

print("=== chat ===")
print(open(os.path.join(BASE, "Shift leaders", "Teams-Export_Schichtuebergabe_Blech.txt"), encoding="utf-8").read())
print("=== maintenance list ===")
wb = openpyxl.load_workbook(os.path.join(BASE, "Maintenance", "Wartungsliste_2026_Lift.xlsx"))
print("tabs:", wb.sheetnames, "| file last saved (UTC):", wb.properties.modified)
for row in wb["Lift"].iter_rows(values_only=True):
    print(row)
for p in ("Maintenance/Servicebericht_20261123.pdf", "The lift/Handbuch_LiftControl_Auszug.pdf"):
    print("===", p, "===")
    print(subprocess.run(["pdftotext", "-layout", os.path.join(BASE, p), "-"], capture_output=True, text=True).stdout)
