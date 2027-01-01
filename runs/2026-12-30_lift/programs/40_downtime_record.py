# Writes the downtime record for the next production report, contract version 3 of the plugin, and reads it back.
import json, os, sys, yaml, importlib.util
sys.dont_write_bytecode = True
F = json.load(open("/srv/cases/lift/scratch/10_figures.json"))
OUT = "/srv/cases/lift/Lift/results/downtime-record_PLB-21-0447_2026-11-23.yaml"
d = F["diff_new"]
text = f"""# Downtime record for the next production report. Draft, cause not confirmed.
# started_at: start time of the first late order (TA-49356, Transportauftraege_KW48.csv line 132), on the FLS clock.
# The export carries no time zone. It matches the wall clock in Jens's notes, so it is read as German local time (+01:00).
# The lift still runs, but every trip starts at least 4:10 late. That is why there is no end and no length yet.
# The maintenance list has no order numbers, so cited_work_orders names rows of that list.
contract_version: 3
site: "ExtruRhein GmbH"
asset_id: "PLB-21-0447"
asset_id_verbatim: "Lift Pufferlager"
started_at: 2026-11-23T17:06:30+01:00
ended_at: null
duration_minutes: null
reason_code: null
reason_text: "Lift steht dauernd, keine Meldung"
production_wo: null
production_wo_verbatim: null
shift: "Spät"
production_day: 2026-11-23
source_system: breakdown_diagnosis
source_ref: "Lift_waits_2026-11-24.docx"
diagnosis_ref: "Lift_waits_2026-11-24.docx"
leading_cause: "Clock of the new lift PC is 4:10 minutes behind the FLS ({d['min']:.0f} to {d['max']:.0f} s in all {d['n']} orders since the PC swap), so every order starts too late"
leading_cause_confidence: high
cited_work_orders: ["Wartungsliste_2026_Lift.xlsx row 6 (23.11.26 PC swap)", "row 7 (24.11.26 off and on)", "row 8 (24.11.26 cause not found)"]
safety_flagged: true
safety_reason: "Switched off and on instead of repaired, fault still there (Wartungsliste 24.11.26: Aus- und wieder eingeschaltet, keine Änderung). The waiting lift is in automatic mode and starts by itself. Its log shows no manual or service mode on 24.11."
pm_adjustment_proposed: true
maintenance_wo: null
diagnosis_state: advisory
technician_step: pending
"""
open(OUT, "w", encoding="utf-8").write(text)
y = yaml.safe_load(open(OUT, encoding="utf-8"))
P = "PLUGIN/skills/morning-plant-pulse/scripts/pulse_compute.py"
sp = importlib.util.spec_from_file_location("pulse_compute", P); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
r = m.read_flat_yaml(OUT)
need = "contract_version site asset_id asset_id_verbatim started_at ended_at duration_minutes reason_code reason_text production_wo production_wo_verbatim shift production_day source_system source_ref diagnosis_ref leading_cause leading_cause_confidence cited_work_orders safety_flagged safety_reason pm_adjustment_proposed maintenance_wo diagnosis_state technician_step".split()
print("fields missing:", [k for k in need if k not in y or k not in r], "| extra:", [k for k in y if k not in need])
for k in need: print(k.ljust(26), repr(r[k]))
