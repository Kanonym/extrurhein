#!/usr/bin/env python3
"""Step 3: the downtime record for the next production report.

Run:  python3 03_downtime_record.py | tee 03_downtime_record.txt
Shape: the plugin's contract "downtime-record", version 3. The record is a
draft: the cause is marked as advisory, the technician step as pending.
"""
import json
import pathlib

import yaml

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "Factory_files" / "results" / "Lift_downtime_record_2026-11-23.yaml"
d = json.loads((HERE / "02_timeline_and_figures.json").read_text(encoding="utf-8"))
v = d["values"]


def q(s):
    return json.dumps(s, ensure_ascii=False)


lines = [
    "contract_version: 3",
    "site: " + q("ExtruRhein GmbH"),
    "asset_id: " + q("PLB-21-0447"),
    "asset_id_verbatim: " + q("Pufferlager Blech, PLB-21-0447"),
    "started_at: " + d["first_report"],
    "ended_at: null",
    "duration_minutes: null",
    "reason_code: null",
    "reason_text: " + q("Steht zeitweise, keine Störung (Wartungsliste 24.11.26). First report: "
                        + d["first_text"] + " (Chat 23.11.2026 19:42)"),
    "production_wo: null",
    "production_wo_verbatim: null",
    "shift: " + q(d["first_shift"]),
    "production_day: " + d["first_report"][:10],
    "source_system: breakdown_diagnosis",
    "source_ref: " + q("diagnosis/2026-11-24/PLB-21-0447"),
    "",
    "diagnosis_ref: " + q("results/Lift_diagnosis_2026-11-24.docx"),
    "leading_cause: " + q("Clock of the new lift control computer does not agree with the clock of the order "
                          "computer (FLS), so the lift waits until its own clock reaches the time of the order"),
    "leading_cause_confidence: medium",
    "cited_work_orders: [" + ", ".join(q(x) for x in (
        "Wartungsliste 23.11.26 (Steuerungs-PC getauscht)",
        "Wartungsliste 24.11.26 (aus- und eingeschaltet, keine Änderung)",
        "Wartungsliste 24.11.26 (Motor, Kette, Endschalter, Lichtschranken in Ordnung)")) + "]",
    "safety_flagged: true",
    "safety_reason: " + q("Repeating fault answered with a restart, not fixed (Chat 24.11.2026 %s and %s); the lift "
                          "starts again by itself with a green lamp (Chat 24.11.2026 06:38); fork and tray may be "
                          "raised while it waits, position not recorded" % (v["switched"], v["switched_next"])),
    "pm_adjustment_proposed: true",
    "maintenance_wo: null",
    "diagnosis_state: advisory",
    "technician_step: pending",
]
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")

rec = yaml.safe_load(OUT.read_text(encoding="utf-8"))
required = ["contract_version", "site", "asset_id", "asset_id_verbatim", "started_at", "production_day",
            "source_system", "source_ref", "safety_flagged", "safety_reason", "diagnosis_state", "technician_step"]
missing = [k for k in required if rec.get(k) in (None, "")]
print("written:", OUT)
print("required fields missing:", missing or "none")
print("start carries a time zone:", d["first_report"][-6:])
print("empty on purpose:", [k for k, x in rec.items() if x is None])
print("  ended_at, duration_minutes : it comes and goes, no stop has a written end")
print("  reason_code                : the files show no code of the plant for this")
print("  production_wo              : the files name no order")
print("  maintenance_wo             : the maintenance list has no order numbers")
print()
print(OUT.read_text(encoding="utf-8"))
