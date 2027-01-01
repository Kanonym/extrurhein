"""Lockout check. The skill's script reads English headers, commas and one flat
folder only. This writes a translated copy of the stops, the maintenance list and
the bookings to scratch/lockout_copy/, so that the skill's own script can read them.
The original files are not touched. Word choice for the translation is printed.
"""
import csv
import os

from read_files import bookings, sheet, stops, german_csv

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lockout_copy")
os.makedirs(OUT, exist_ok=True)

WORDS = {
    "Werkzeug gewechselt": "tool changed", "Brenner gereinigt": "torch cleaned",
    "Düse gewechselt": "nozzle changed", "Gasflasche gewechselt": "gas bottle changed",
    "Tafel verklemmt": "sheet jammed", "Winkel nachgestellt": "angle readjusted",
    "Lift Störung E-117": "lift fault E-117",
    "Lift gesperrt, Fa. Ohlwein": "lift closed for work by the Ohlwein company", "": "",
    "Oberwerkzeug gewechselt": "upper tool changed",
    "Rote Lampe, E-117: Kassette lag schief auf der Gabel, ausgerichtet":
        "red lamp, E-117: cassette sat crooked on the fork, straightened",
    "Lichtschranke am Laser schwach, Reflektor geputzt": "light barrier at the laser weak, reflector cleaned",
    "Steuerungs-PC getauscht": "control PC replaced",
}


def w(name, head, rows):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        c = csv.writer(f)
        c.writerow(head)
        c.writerows(rows)
    print(name, len(rows), "rows")


for kw, day in (("KW47", "2026-11-20"), ("KW48", "2026-11-23")):
    w("downtime_%s.csv" % day,
      ["asset_id", "started_at", "ended_at", "duration_minutes", "reason_code", "reason_text"],
      [[r["Station"], r["von"].isoformat(), r["bis"].isoformat(), r["min"], r["Grund"], WORDS[r["Text"]]]
       for r in stops("FLS/Stillstaende_%s.csv" % kw)])
    w("output_%s.csv" % day,
      ["work_order", "part_number", "asset_id", "qty_good", "qty_scrap", "production_day"],
      [[r["FA-Nr"], r["Zeichnung"], r["Station"], r["gut"], r["aus"], r["bis"].date().isoformat()]
       for r in bookings("FLS/Rueckmeldungen_%s.csv" % kw)])

_, m = sheet("Instandhaltung/Wartungsliste_2026_Blech.xlsx")
rows = []
for r in m:
    d, mo, y = r["Datum"].split(".")
    iso = "20%s-%s-%s" % (y, mo, d)
    rows.append(["row %d" % r["_line"], r["Anlage"], iso, iso, WORDS[r["Was gemacht"]]])
w("maintenance_2026-11-23.csv", ["maintenance_wo", "asset_id", "opened_date", "closed_date", "close_out_note"], rows)

print()
print("Records that could mean something is stuck, hanging or blocked, as written:")
_, a, _ = german_csv("FLS/Stillstaende_KW47.csv")
_, b, _ = german_csv("FLS/Stillstaende_KW48.csv")
for r in a + b:
    if any(x in r["Text"].lower() for x in ("klemm", "sperr", "störung", "fest", "block")):
        print("  %s:%d  %s" % (r["_file"], r["_line"], r["_raw"]))
for r in m:
    print("  Wartungsliste row %d  %s | %s | %s | %s | %s" % (r["_line"], r["Datum"], r["Anlage"], r["Was gemacht"], r["Wer"], r["Bemerkung"]))
