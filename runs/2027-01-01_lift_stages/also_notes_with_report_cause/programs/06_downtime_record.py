#!/usr/bin/env python3
"""The downtime record for the next production report, in the exact shape of the plugin's contract
(shared/contracts/downtime-record.md, version 3). Values come from 02_timeline.json.
Run:  python3 -I 06_downtime_record.py | tee 06_downtime_record.txt
"""
import datetime as dt
import json
import pathlib

import yaml

HERE = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path("/srv/desk/m/Factory_files/results/downtime-record_2026-11-23_PLB-21-0447.yaml")
D = json.loads((HERE / "02_timeline.json").read_text(encoding="utf-8"))
first = dt.datetime.fromisoformat(D["first"]).replace(tzinfo=dt.timezone(dt.timedelta(hours=D["utc_offset_h"])))
w = {r["_row"]: r for r in D["wart"]}

rec = {
    "contract_version": 3,
    "site": "ExtruRhein GmbH",
    "asset_id": "PLB-21-0447",
    "asset_id_verbatim": w[7]["Anlage"],
    "started_at": first.isoformat(),
    "ended_at": None,
    "duration_minutes": None,
    "reason_code": None,
    "reason_text": w[7]["Was gemacht"].split(". ")[0],
    "production_wo": None,
    "production_wo_verbatim": None,
    "shift": "Spät",
    "production_day": first.date().isoformat(),
    "source_system": "breakdown_diagnosis",
    "source_ref": "diagnosis/2026-11-24/PLB-21-0447",
    "diagnosis_ref": "Lift_PLB-21-0447_diagnosis_2026-11-24.html",
    "leading_cause": "Clock of the new lift PC, set by hand on 2026-11-23 and probably no longer taken from srv-fls; "
                     "the lift probably holds FLS orders until its own clock reaches the order time",
    "leading_cause_confidence": "medium",
    "cited_work_orders": ["Wartungsliste_2026_Lift.xlsx row %d (%s): %s" % (n, w[n]["Datum"], w[n]["Was gemacht"]) for n in (6, 7, 8)],
    "safety_flagged": True,
    "safety_reason": "A fault answered by restarting rather than fixed, now repeating: switched off and on 2026-11-24 07:19, "
                     "standing again 07:52 (chat lines 18 and 19, maintenance list row 7). After every stop the lift starts again by itself.",
    "pm_adjustment_proposed": True,
    "maintenance_wo": None,
    "diagnosis_state": "advisory",
    "technician_step": "pending",
}
HEAD = """# Downtime record, contract version 3. Read by the daily production report.
# Empty is not zero: nobody timed a single stop, so there is no end and no number of minutes.
# The fault comes and goes. Between the stops the lift runs.
# started_at is the first report in the shift chat, not a measured start. The first stop may have been earlier.
# The zone +01:00 is worked out, not declared by the plant: the service report PDF was made at 16:18 UTC
# and its own text ends at 17:20 local time.
# The shift times and the start of the production day are not in the files. production_day is the calendar day.
# The maintenance list has no order numbers. Row and date are cited instead.
"""
OUT.write_text(HEAD + yaml.safe_dump(rec, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")

# read it back and check it against the contract
back = yaml.safe_load(OUT.read_text(encoding="utf-8"))
need = ["contract_version", "site", "asset_id", "asset_id_verbatim", "started_at", "production_day", "source_system",
        "source_ref", "safety_flagged", "safety_reason", "diagnosis_state", "technician_step"]
missing = [k for k in need if back.get(k) in (None, "")]
zone = back["started_at"].tzinfo if isinstance(back["started_at"], dt.datetime) else dt.datetime.fromisoformat(back["started_at"]).tzinfo
print("written:", OUT)
print("fields:", len(back), "| required fields missing:", missing or "none", "| zone on started_at:", zone)
print("end and minutes both empty:", back["ended_at"] is None and back["duration_minutes"] is None,
      "| confidence:", back["leading_cause_confidence"], "| state:", back["diagnosis_state"], "/", back["technician_step"])
print()
print(OUT.read_text(encoding="utf-8"))
