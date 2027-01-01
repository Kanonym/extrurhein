"""Prints the tab Figures and the top of the other tabs as a reader sees them (values, not formulas)."""
import openpyxl
p = "/srv/desk/j/Factory_files/results/Lift_transports_16-24_Nov_2026.xlsx"
wb = openpyxl.load_workbook(p, data_only=True)
wf = openpyxl.load_workbook(p)
def show(c):
    v = c.value
    if v is None:
        return ""
    if "h" in (c.number_format or "") and isinstance(v, (int, float)):
        s = round(v * 86400)
        return "%d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60)
    return str(v)
ws = wb["Figures"]
for row in ws.iter_rows(min_row=4):
    print(" | ".join(show(c) for c in row))
for n in ("Read first", "Transports", "Other files", "Findings"):
    print("\n==", n, wb[n].dimensions)
    for row in wb[n].iter_rows(min_row=1, max_row=6):
        print("  ", [show(c) for c in row if c.value is not None][:12])
