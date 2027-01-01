# Maintenance list: coverage, template check (same text on several machines?), searches for earlier clock or PC entries
import openpyxl, collections
ws = openpyxl.load_workbook("/srv/desk/i/Factory_files/Maintenance/Wartungsliste_2026_Lift.xlsx", data_only=True)["Lift"]
rows = [[c.value for c in r] for r in ws.iter_rows(min_row=2)]
print("entries:", len(rows), "| machines:", sorted({r[1] for r in rows}), "| with text:", sum(bool(r[2]) for r in rows), "| with remark:", sum(bool(r[5]) for r in rows))
g = collections.Counter(r[2] for r in rows); print("same text used more than once:", [k for k, v in g.items() if v > 1] or "none")
print("column names:", [c.value for c in ws[1]], "-> no work order numbers, no maintenance interval in the list")
for word in ("uhr", "zeit", "clock", "ntp", "pc", "netz", "motor", "kette", "lichtschranke"):
    hit = [r[0] + ": " + r[2] for r in rows if word in (r[2] + " " + (r[5] or "")).lower()]
    print("search '%s':" % word, len(hit), hit)
