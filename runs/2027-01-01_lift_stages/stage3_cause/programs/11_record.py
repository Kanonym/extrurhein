"""Writes the downtime record for the next production report, in the shape of the plugin's contract
(shared/contracts/downtime-record.md, version 3). Times are FLS time. Logs and exports carry no zone.
The zone comes from the service report: it ends at 17:20 local time, and its file was made at 16:18 UTC."""
import re
from figures import *
f = build()
raw = open(BASE + "/Maintenance/Servicebericht_20261123.pdf", "rb").read()
m = re.search(rb"CreationDate \(D:(\d{14})([+-]\d\d)'(\d\d)'?\)", raw)
assert m.group(2) == b"+00", "file date is not UTC, look again"
utc = datetime.strptime(m.group(1).decode(), "%Y%m%d%H%M%S")
hours = round(secs(ts("23.11.2026 17:20:00") - utc) / 3600)     # end of the visit in the report, local time
zone = "%+03d:00" % hours
iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%S") + zone
ref = "diagnosis/2026-11-24/PLB-21-0447"
text = '''# Downtime record, contract version 3. Draft: nobody has confirmed the cause at the lift yet.
# Times are FLS time. Logs and exports carry no zone. {zone} follows from the service report: visit until 17:20 local time, file made at 16:18 UTC.
# The lift does not stand all the time: it starts every order at least 4:10 min late ({n} runs since the PC swap).
contract_version: 3
site: "ExtruRhein GmbH, Fertigung Blech"
asset_id: PLB-21-0447
asset_id_verbatim: "Pufferlager Blech, PLB-21-0447"
started_at: {start}   # planned start of the first late run, TA-{fid}; it started at {fs}
ended_at: null   # not repaired as of the last log line, {last} FLS time
duration_minutes: null
reason_code: null   # no plant code in the files
reason_text: "Steht zeitweise, keine Störung"   # maintenance list, 24.11.26
production_wo: null
production_wo_verbatim: null
shift: "Spät"   # late shift, per the shift chat; no shift pattern on file
production_day: 2026-11-23
source_system: breakdown_diagnosis
source_ref: "{ref}"

diagnosis_ref: "{ref}"   # results/Lift_standstill_report_2026-11-24.html
leading_cause: "Clock of the lift's control PC is 250 s behind the order system since the PC swap on 23 Nov 2026; time sync with srv-fls most likely not switched on again"
leading_cause_confidence: high
cited_work_orders:   # the maintenance list has no order numbers, so date and row are given
  - "Wartungsliste_2026_Lift.xlsx, row 6, 23.11.26: Steuerungs-PC getauscht"
  - "Wartungsliste_2026_Lift.xlsx, row 7, 24.11.26: Steht zeitweise, keine Störung. Aus- und wieder eingeschaltet"
  - "Wartungsliste_2026_Lift.xlsx, row 8, 24.11.26: Motor, Kette, Endschalter, Lichtschranken angesehen: in Ordnung"
  - "Servicebericht_20261123.pdf, Ohlwein Lifttechnik"
safety_flagged: true
safety_reason: "Restarted, not repaired, and it came back (maintenance list row 7, lift log 24 Nov 07:10:10 to 07:12:55 on the lift's clock). A standing lift is in automatic mode and starts by itself; no service mode in the log on 24 Nov although people worked on it."
pm_adjustment_proposed: true
maintenance_wo: null
diagnosis_state: advisory
technician_step: pending
'''.format(zone=zone, n=f["runs_new"], start=iso(f["first_plan"]), fid=f["first_id"], fs=f["first_start"].strftime("%H:%M:%S"), last=real(f["last_lift"]).strftime("%d %b %H:%M:%S"), ref=ref)
out = BASE + "/results/downtime-record_PLB-21-0447_2026-11-23.yaml"
open(out, "w", encoding="utf-8").write(text)
import yaml
d = yaml.safe_load(text)
need = ["contract_version", "site", "asset_id", "asset_id_verbatim", "started_at", "production_day", "source_system", "source_ref", "safety_flagged", "safety_reason", "diagnosis_state", "technician_step"]
print("written", out, "| fields", len(d), "| required fields missing:", [k for k in need if d.get(k) is None], "| started_at", d["started_at"], "| zone", zone)
