"""Structured record of the defect report for the next step (cause and 8D), in the shape of the plugin's
contracts ncr.md (version 4) and quality-register-record.md. Folder only: nothing was published.
Run: python3 09_record.py | tee 09_record.txt    (needs 07 run before). Writes ncr_record.yaml."""
import json, csv, yaml
S = "/srv/cases/holes/scratch/"
g = json.load(open(S + "report_data.json")); m = {r["file"][:-4]: r for r in csv.DictReader(open(S + "measurements.csv", encoding="utf-8"))}
rows = lambda p: [r for k, r in m.items() if r["part"] == p]
n = len; fin, op = g["fin14"], g["d_open"]
C = lambda loc, qty, checked, action, urg, ref: dict(location=loc, qty=qty, uom="each", checked=checked, action=action, urgency=urg, owner=None, customer=None, source_ref=ref)
ship = "Confirm with Shipping whether any of these %d finished parts has left the house: %s" % (n(fin), ", ".join(fin))
ncr = dict(
    contract_version=4, ncr_ref="not given yet; covers QM-26-307, 308, 310, 311, 313, 315 to 322", site="ExtruRhein (no site name in the files)",
    part_number="13 one-off parts, see rejected_parts", part_number_verbatim=", ".join(g["rej"]), part_revision=None, production_wo="one order per part, see report table 1", production_wo_verbatim=None,
    lot_number="S-2611 (8 parts), S-2588 (5 parts)", lot_number_verbatim="S-2611, S-2588", operation="OP20 on BAZ3 (CNC 3)", found_by="TK, measuring room, KMG 1", found_at="2026-11-09T17:18:00+01:00", disposition_pending=True,
    condition_found="Seat hole out of position in Y, +0.026 to +0.043 mm, limit +/-0.025 mm; X and diameter inside", is_subjective=False,
    measurements=[dict(characteristic="Position Aufnahmebohrung Y", part=p, measured=r["Y"], nominal="0,000", tolerance="± 0,025", uom="mm", gage="KMG 1", at=r["date"], source_ref="Measuring room/" + r["file"]) for p in g["rej"] for r in rows(p)],
    qty_found=n(g["rej"]), qty_found_reason=None, uom="each",
    requirement_cited=dict(source="internal drawing, quoted second-hand", document="measuring reports (all 128) and What_people_said.md; the drawing itself is not in the folder", locator="line 'Position Aufnahmebohrung Y', column 'Toleranz'", characteristic="position of the seat hole in Y", stated_value="± 0,025 mm"),
    requirement_not_locatable=False, open_before_approval="compare the limit with the drawing and name its revision",
    qty_suspect=n(g["doubt"]), qty_suspect_is_minimum=False, suspect_parts=g["doubt"], qty_in_window=n(g["window"]), cleared_by_measurement=g["groups"]["good"], repaired_and_inside=g["groups"]["repaired"],
    scope_basis="production_window", scope_reasoning="All %d WK and DH parts bored on CNC 3 from WK-4609 (bored 30 Oct, measured 2 Nov, first above the October values) until 20 Nov 14:00. Assumption: what moves the hole sits at CNC 3 and can hit every part bored there. Cleared: %d parts measured inside with more than 0.002 mm to spare, %d repaired parts measured inside. Not limited to a steel lot: rejects come from two lots. Each further part bored on CNC 3 adds to it." % (n(g["window"]), n(g["groups"]["good"]), n(g["groups"]["repaired"])),
    traceability_complete=False, traceability_reason="WK-4628 has no report under its number (report WK-4682, no order number); 32 of 128 reports carry no order number",
    containment=[C("installed_at_customer", 0, False, "Ask the customer if a part is there", "immediate", "not visible in the files"), C("at_customer", 0, False, ship, "immediate", "no delivery papers in the folder"), C("in_transit", 0, False, "Same check; stop the delivery if yes", "immediate", "no delivery papers in the folder"),
                 C("wip_at_machine", n(op), True, "Keep blocked or measure first: %s. No more seat holes or repairs on CNC 3 until Quality decides" % ", ".join(op), "immediate", "Planning/COOIS_FAUF_EXPORT.csv, FREI TRÜC"), C("finished_goods", n(fin), False, "Find and tag; booked as finished, place not confirmed", "same_day", "Planning/COOIS_FAUF_EXPORT.csv, RÜCK GLFT")],
    recurrence="no_searchable_history", recurrence_note="History was searched and one prior case read. Whether its fix held cannot be judged before the cause is known; this value is the closest the contract has.", prior_ncrs_found=1, history_searched=True,
    related_records=[dict(ref="8D-2024-017", date="2024-06-03", what_matched="same hole, same machine (BAZ3), die heads", fix_held=None, note="2024: scatter in X and Y; now Y only, one way")],
    escape_occurred=False, escape_possible=True, verify_shipment_action=ship, escape_detected_at=None, notification_drafted=False, notification_note="held back: the person asked to stop after the defect report", notification_deadline=None, affected_customers=[],
    approval_state="draft", approved_by=None, approved_at=None)
reg = dict(contract_version=1, record_key="ExtruRhein_(number not given yet)", stored=False, stored_note="Quality Register not updated: folder-only run, nothing is published", ncr_ref=ncr["ncr_ref"], site=ncr["site"], part_number=ncr["part_number"], found_at=ncr["found_at"], qty_found=ncr["qty_found"], uom="each",
           requirement_cited="± 0,025 mm in Y, measuring reports; drawing not seen", disposition_pending=True, summary=ncr["condition_found"], customers=[], status="awaiting_approval", approval_state="draft", containment_summary="5 of 5 places addressed; customer, installed and in transit not checked", escape_clock=None, escape_clock_unknown=False,
           owner=None, due_date=None, recurrence=ncr["recurrence"], prior_ncr_refs=["8D-2024-017"], previous_fix_held=None, eight_d_step=None, leading_cause=None, supplier_caused=None, effectiveness_check_due=None, closed_at=None, closed_by=None, last_written_by="ncr-writeup", last_written_at="2026-11-20T14:00:00+01:00", first_recorded_at="2026-11-20T14:00:00+01:00")
with open(S + "ncr_record.yaml", "w", encoding="utf-8") as f:
    f.write("# Draft, not approved. The report is results/Defect-report_CNC3_seat-hole_DRAFT.docx\n"); yaml.safe_dump_all([dict(ncr=ncr), dict(register_row=reg)], f, allow_unicode=True, sort_keys=False, width=140)
print("written: ncr_record.yaml | found", ncr["qty_found"], "| in doubt", ncr["qty_suspect"], "| measurements", len(ncr["measurements"]), "| approval", ncr["approval_state"], "| escape possible", ncr["escape_possible"])
