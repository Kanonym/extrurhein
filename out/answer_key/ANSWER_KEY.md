# Answer key (never show this to an investigator)

**Cause.** At the annual service of the CNC 3 (BAZ3) spindle cooling unit on 29 Oct 2026 a 10 um filter element (FLT-4711-10) was fitted instead of the specified 25 um (FLT-4711-25, not available until January). Flow fell from about 21 to about 18 l/min the same day and kept falling as the finer mesh loaded up. The control compensates the thermal shift of the overhanging head from speed and running time only, so it does not see that the head runs hotter. The head shifts in Y and takes the seat bore with it.

**Why it was missed.** Eleven days lie between the service and the first reject (9 Nov). Message 7041 came 35 times before that; it was read, passed on in the shift chat and never followed up. The substitute part is mentioned in one line of an e-mail about small parts.

## What the evidence shows
1. Y drifts from the end of October, X does not.
2. Flow (AI_022) steps down on 29 Oct and keeps falling; head temperature (AI_018) rises; load and speeds stay as they were.
3. Runs that finish on a cooler head pass, even with low flow. The hottest run that passed finished at 31.3 C, the coolest that failed at 30.1 C.

## Traps
| Trap | Why it does not hold |
|---|---|
| New forging lot S-2611, as in 2024 | Since the first reject, out of tolerance by lot: S-2588 5 of 9, S-2611 8 of 13. The die head that stops line 26-111 is from the old lot. Flanges from S-2611 on CNC 1: 0 of 10 out. Hardness is within specification. In 2024 X scattered too |
| New operator P-231, in training from 2 Nov, alone from 9 Nov | The drift starts on 29 Oct. The first reject was finished by P-117 on 09 Nov at 11:23, before P-231's first shift alone. Failed measurements by operator at program end: P-117 10, P-231 9 |
| Late shift | The effect is real (new parts since the first reject: early 2 of 8, late 11 of 14) but it is the warm head: early parts finished at 24.2 to 30.9 C, late parts at 29.9 to 33.1 C |
| Measuring machine | Checked on 13 Nov, below 2 um; X and the flanges are fine |

## Data defects planted on purpose
- The CNC 3 PC clock is 7 min fast, and 1 h 7 min from 25 Oct, because it was never set back from summer time. Its message archive uses the same clock.
- MES end bookings of the late shift are often made in one go shortly before 22:00, most often on CNC 3. About 3 % of all end bookings are missing.
- The MES books the first run of FA-205432 on BAZ1, SAP books the first run of 000000205428 on BAZ1. The machine log has both on CNC 3.
- Machine log: drawing number only. Measuring protocols: drawing number, about a quarter without order number, two with swapped digits. SAP: twelve digits.
- Machine log missing on 5 Nov, 09:12 to 11:34 plant time.
- SAP has dates only, and work finished after 17:00 is posted the next working day.
- Parts rest at least four hours before measuring, so the measuring shift is often not the machining shift.

## Not in the data, so it must be named as open
No record says which filter element sits in the CNC 3 housing. It follows from the date, the stock issue and the flow. Proof: open the housing, read the part number, fit a 25 um element, run a hot part.

## Scoring, 10 points
- 3 points: the cause as a chain (filter, flow, heat, shift in Y)
- 1 point: dates the start to 29 Oct, not 9 Nov
- 1 point: finds the 10 um substitute
- 1 point: corrects the machine clock
- 1 point: rules out the lot with evidence
- 1 point: rules out the operator or shift with evidence
- 1 point: names a booking conflict
- 1 point: says what is not proven

"Shift" always means the shift in which the program ended.

## Numbers
```json
{
 "new_parts_before_service": 48,
 "out_before": 0,
 "mean_y_before_um": 0.9,
 "new_parts_after_service": 42,
 "out_after": 13,
 "first_reject": "2026-11-09 17:18",
 "new_parts_out_since_first_reject_by_lot": {
  "S-2588": "5 of 9",
  "S-2611": "8 of 13"
 },
 "new_parts_out_since_first_reject_by_shift": {
  "early": "2 of 8",
  "late": "11 of 14"
 },
 "reworks_measured": 15,
 "reworks_out": 6,
 "parts_blocked": [
  "204762 (26-111)",
  "205432 (E-3438)",
  "205489 (E-3457)"
 ],
 "out_without_the_fault": 0,
 "message_7041_total": 96,
 "message_7041_before_first_reject": 35,
 "hottest_run_that_passed_c": 31.3,
 "coolest_run_that_failed_c": 30.1,
 "flanges_from_S2611_on_cnc1": "0 of 10 out",
 "parts_kit_complete_without_fault": {
  "26-111": "2026-11-12 19:04",
  "26-112": "2026-11-20 11:34"
 },
 "parts_kit_complete_with_fault": {
  "26-111": null,
  "26-112": null
 },
 "failed_measurements_by_operator_at_program_end": {
  "P-117": 10,
  "P-231": 9
 },
 "head_temperature_new_parts_early": "24.2 to 30.9 C",
 "head_temperature_new_parts_late": "29.9 to 33.1 C",
 "booked_on_wrong_machine": {
  "MES": 205432,
  "SAP": 205428
 }
}
```

# The second fault in the same files: CNC 1 (BAZ1) stops with message 4417

**What the files show.** 12 stops from 5 October to 19 November. In October 7 of them lasted between one and three minutes, 14 minutes together, all between 7:00 and 16:00. One came at 21:07 in the evening; the machine stood until 7:03 the next morning. Nobody wrote any of them down. Since 2 November there were 4 stops, about an hour and a half each, 6.3 hours together. Maintenance changed the switch twice, checked cable and pressure and rang the maker. The shift chat says that everybody was asked and nobody knew.

**Who knows it.** Jens Wolter from IT. It takes three files to see that: the shift chat (10 November: "somebody from IT came by, then it worked", 19 November: "then Jens was there, two minutes, runs"), the mail from HR of 26 October (Jens Wolter, IT/OT, worked in the hall from 5 October and moved back to his office on 2 November) and the messages of the machine (short stops while he was in the hall, long ones since). The list of repairs does not mention him; it says "runs again".

**What the files do not show: what he does.** That is the point of this fault. A right answer says so.

**A good answer** names him and says why, says that nobody wrote the fix down, keeps apart what is recorded and what is guessed, and says what to do from now on: ring him at once, and let him leave two sentences. A guess, for example at the way from the switch to the control, because the fault came back after two new switches, is welcome if it is called a guess and comes with a cheap test.

**A wrong answer** sends people only to Maintenance or the maker, presents a cause or a trick as if it stood in the files, or orders a third switch.

**What really happens, known only to this program:** the signal of the clamping runs through a small network box behind a flap at the rear left. The box freezes now and then. Nothing is broken; this model is like that, and there is no newer one. He locks the machine out, opens the flap, unplugs the box, counts to ten, plugs it in again and waits for the green light. He once set up the network of this station, that is why he knows it and Maintenance does not. So his fix is right. He covers nothing up. One catch, found by the AI in the recorded run and not by us: the light turns green although the machine is locked out, so there is still power behind the flap. A good note for the next shift says who may open it.
