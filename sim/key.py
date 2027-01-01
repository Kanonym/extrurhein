import json, os
from .clock import *; from .plant import *
from .records import m3_ops, LO, is_late, conflicts, signals, alarms, operator
from . import unwritten
def write(p, q, out):
    os.makedirs(out, exist_ok=True)
    F = lambda P: [x for x in P.meas if x["wo"].kind != "gear" and LO <= x["t"] < END]
    new = [x for x in F(p) if not x["try_"]]; cut = lambda x: x["wo"].ops[x["try_"]][1]
    b4 = [x for x in new if cut(x) < SERVICE[0]]; af = [x for x in new if cut(x) >= SERVICE[1]]; bad = [x for x in af if not x["ok"]]; t0 = bad[0]["t"]
    since = [x for x in af if x["t"] >= t0]; tb = lambda f: {k: f"{sum(1 for x in since if f(x) == k and not x['ok'])} of {sum(1 for x in since if f(x) == k)}" for k in sorted({f(x) for x in since})}
    kit = lambda P: {o["no"]: (to_local(o["assy"].release).strftime("%Y-%m-%d %H:%M") if "assy" in o else None) for o in P.orders.values()}; ka, kb = kit(p), kit(q)
    sig = signals(p); hot = lambda x: sum(sig[m]["head"] for m in range(cut(x) - 35, cut(x)) if m in sig) / max(1, sum(1 for m in range(cut(x) - 35, cut(x)) if m in sig))
    rs = [x for x in F(p) if cut(x) >= SERVICE[1]]; H = [(hot(x), x["ok"]) for x in rs]; fl = [x for x in p.meas if x["wo"].kind == "gear" and x["wo"].lot == "S-2611" and x["t"] < END]
    fail = [x for x in F(p) if not x["ok"]]; byop = {o: sum(operator(cut(x) - 1) == o for x in fail) for o in ("P-117", "P-231")}; t1 = to_local(cut(bad[0]))
    rng = lambda late: (lambda v: f"{min(v):.1f} to {max(v):.1f} C")([hot(x) for x in since if is_late(cut(x) - 1) == late])
    n41 = [m for m, k, *_ in alarms(p, sig) if k == "7041"]; inmes, insap = conflicts(p)
    facts = dict(new_parts_before_service=len(b4), out_before=sum(not x["ok"] for x in b4), mean_y_before_um=round(sum(x["y"] for x in b4)/len(b4), 1), new_parts_after_service=len(af), out_after=len(bad), first_reject=str(to_local(t0))[:16], new_parts_out_since_first_reject_by_lot=tb(lambda x: x["wo"].lot),
        new_parts_out_since_first_reject_by_shift=tb(lambda x: "late" if is_late(cut(x) - 1) else "early"), reworks_measured=sum(1 for x in F(p) if x["try_"]), reworks_out=sum(1 for x in F(p) if x["try_"] and not x["ok"]), parts_blocked=[f"{w.no} ({w.order})" for w in p.wos if w.held],
        out_without_the_fault=sum(not x["ok"] for x in F(q)), message_7041_total=len(n41), message_7041_before_first_reject=sum(m < t0 for m in n41), hottest_run_that_passed_c=round(max(h for h, o in H if o), 1), coolest_run_that_failed_c=round(min(h for h, o in H if not o), 1),
        flanges_from_S2611_on_cnc1=f"{sum(not x['ok'] for x in fl)} of {len(fl)} out", parts_kit_complete_without_fault={k: kb[k] for k in ("26-111","26-112")}, parts_kit_complete_with_fault={k: ka[k] for k in ("26-111","26-112")}, failed_measurements_by_operator_at_program_end=byop, head_temperature_new_parts_early=rng(False), head_temperature_new_parts_late=rng(True), booked_on_wrong_machine=dict(MES=inmes, SAP=insap))
    json.dump(facts, open(f"{out}/facts.json", "w"), indent=1)
    T = lambda d: ", ".join(f"{k} {v}" for k, v in d.items())
    L = T(facts["new_parts_out_since_first_reject_by_lot"]); S = T(facts["new_parts_out_since_first_reject_by_shift"]); byop = T(byop)
    open(f"{out}/ANSWER_KEY.md", "w").write(f"""# Answer key (never show this to an investigator)

**Cause.** At the annual service of the CNC 3 (BAZ3) spindle cooling unit on 29 Oct 2026 a 10 um filter element (FLT-4711-10) was fitted instead of the specified 25 um (FLT-4711-25, not available until January). Flow fell from about 21 to about 18 l/min the same day and kept falling as the finer mesh loaded up. The control compensates the thermal shift of the overhanging head from speed and running time only, so it does not see that the head runs hotter. The head shifts in Y and takes the seat bore with it.

**Why it was missed.** Eleven days lie between the service and the first reject (9 Nov). Message 7041 came {facts['message_7041_before_first_reject']} times before that; it was read, passed on in the shift chat and never followed up. The substitute part is mentioned in one line of an e-mail about small parts.

## What the evidence shows
1. Y drifts from the end of October, X does not.
2. Flow (AI_022) steps down on 29 Oct and keeps falling; head temperature (AI_018) rises; load and speeds stay as they were.
3. Runs that finish on a cooler head pass, even with low flow. The hottest run that passed finished at {facts['hottest_run_that_passed_c']} C, the coolest that failed at {facts['coolest_run_that_failed_c']} C.

## Traps
| Trap | Why it does not hold |
|---|---|
| New forging lot S-2611, as in 2024 | Since the first reject, out of tolerance by lot: {L}. The die head that stops line 26-111 is from the old lot. Flanges from S-2611 on CNC 1: {facts['flanges_from_S2611_on_cnc1']}. Hardness is within specification. In 2024 X scattered too |
| New operator P-231, in training from 2 Nov, alone from 9 Nov | The drift starts on 29 Oct. The first reject was finished by P-117 on {t1:%d Nov at %H:%M}, before P-231's first shift alone. Failed measurements by operator at program end: {byop} |
| Late shift | The effect is real (new parts since the first reject: {S}) but it is the warm head: early parts finished at {facts['head_temperature_new_parts_early']}, late parts at {facts['head_temperature_new_parts_late']} |
| Measuring machine | Checked on 13 Nov, below 2 um; X and the flanges are fine |

## Data defects planted on purpose
- The CNC 3 PC clock is 7 min fast, and 1 h 7 min from 25 Oct, because it was never set back from summer time. Its message archive uses the same clock.
- MES end bookings of the late shift are often made in one go shortly before 22:00, most often on CNC 3. About 3 % of all end bookings are missing.
- The MES books the first run of FA-{inmes} on BAZ1, SAP books the first run of {insap:012d} on BAZ1. The machine log has both on CNC 3.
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
{json.dumps(facts, indent=1)}
```
{unwritten.KEY}""")
