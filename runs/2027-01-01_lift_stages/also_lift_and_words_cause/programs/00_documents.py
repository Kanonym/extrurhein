# Text of the two PDFs, the maintenance list and the chat export, as quoted in the report
import subprocess, openpyxl
B = "/srv/desk/i/Factory_files/"
for f in ("The lift/Handbuch_LiftControl_Auszug.pdf", "Maintenance/Servicebericht_20261123.pdf"):
    print("=====", f); print(subprocess.run(["pdftotext", "-layout", B + f, "-"], capture_output=True, text=True).stdout)
print("===== Maintenance/Wartungsliste_2026_Lift.xlsx")
for row in openpyxl.load_workbook(B + "Maintenance/Wartungsliste_2026_Lift.xlsx", data_only=True)["Lift"].iter_rows(values_only=True): print(row)
print("===== Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt"); print(open(B + "Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt", encoding="utf-8").read())
