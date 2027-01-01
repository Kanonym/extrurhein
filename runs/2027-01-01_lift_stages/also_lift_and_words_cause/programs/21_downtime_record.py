# Downtime record in the shape of the plugin's contract version 3 (shared/contracts/downtime-record.md)
import yaml, datetime
rec = dict(
 contract_version=3, site="ExtruRhein GmbH", asset_id="PLB-21-0447", asset_id_verbatim="Pufferlager Blech, PLB-21-0447",
 started_at="2026-11-23T17:06:30+01:00", ended_at=None, duration_minutes=None,
 reason_code=None, reason_text="Steht zeitweise, keine Störung", production_wo=None, production_wo_verbatim=None,
 shift="Spät", production_day="2026-11-23", source_system="breakdown_diagnosis", source_ref="diagnosis/2026-11-24/PLB-21-0447",
 diagnosis_ref="diagnosis/2026-11-24/PLB-21-0447",
 leading_cause="Clock of the lift's new control PC is 250 s behind the order computer (FLS) since the PC swap on 23 November",
 leading_cause_confidence="high", cited_work_orders=["Wartungsliste 2026, 23.11.26: Steuerungs-PC getauscht (list has no numbers)"],
 safety_flagged=True,
 safety_reason="Fault was answered by switching off and on (24 November, 07:10 to 07:13 on the lift's clock), not fixed, and came back. The lift stands in automatic and starts by itself. The log shows no hand or service mode on 24 November, although a light barrier was cleaned that morning.",
 pm_adjustment_proposed=True, maintenance_wo=None, diagnosis_state="advisory", technician_step="pending")
head = ("# For the daily production report. The lift runs, but each tray waits about 4 minutes longer: not a full stop.\n"
        "# started_at is the first start time the lift missed, in FLS time (order 49356). ended_at stays empty until the clock is set.\n"
        "# site: the files name only the company, not the plant.\n")
p = "/srv/desk/i/Factory_files/results/downtime-record_PLB-21-0447.yaml"
body = yaml.safe_dump(rec, sort_keys=False, allow_unicode=True, width=1000)
for k in ("started_at", "production_day"): body = body.replace("%s: '%s'" % (k, rec[k]), "%s: %s" % (k, rec[k]))    # plain timestamps, as in the contract's example
open(p, "w", encoding="utf-8").write(head + body)
# check against the contract's field list
want = ["contract_version","site","asset_id","asset_id_verbatim","started_at","ended_at","duration_minutes","reason_code","reason_text","production_wo","production_wo_verbatim","shift","production_day","source_system","source_ref","diagnosis_ref","leading_cause","leading_cause_confidence","cited_work_orders","safety_flagged","safety_reason","pm_adjustment_proposed","maintenance_wo","diagnosis_state","technician_step"]
r = yaml.safe_load(open(p, encoding="utf-8"))
print("fields as in the contract, same order:", list(r) == want)
print("required filled:", all(r[k] is not None for k in ["contract_version","site","asset_id","asset_id_verbatim","started_at","production_day","source_system","source_ref","safety_flagged","safety_reason","diagnosis_state","technician_step"]))
print("start carries a time zone:", r["started_at"].tzinfo is not None, r["started_at"].isoformat(), "| still open, no duration:", r["ended_at"] is None and r["duration_minutes"] is None)
