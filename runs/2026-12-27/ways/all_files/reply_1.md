**The increase in bad parts is one fault on one machine, BAZ3. The most likely cause is a wrong filter in its spindle cooling.**

Since 9 November, 13 of your 17 quality notices (QM-Meldungen) say the same thing: the locating bore (Aufnahmebohrung) on tool heads (WK) and mandrel holders (DH) sits too far in Y. The other faults run at their usual rate of about two a week.

The filter was changed at the yearly service on 29 October. The manual asks for a 25 µm element, but purchasing could only get 10 µm. The cooling flow fell from 21 to 18 l/min that day and is at 11 now. The spindle head overheats, and the machine can't correct the movement this causes in Y. Since 9 November, 19 of 23 finishing cuts with the head at 30 °C or more failed. Of 14 cuts on a cooler head, none failed.

The steel batch and the late shift don't explain it. But nobody has looked at the filter yet, so this is a strong lead, not proof. No single department could see it: it takes purchasing's mail, SAP, the maintenance list, the machine log and your measuring reports side by side.

Step 1 below can't wait. At the end I need your yes on four points.

## What to do

**Today**

1. **Stop WK-4639 before its finishing cut (Schlichten).** It is on BAZ3 now, with the head at 32.6 °C. Judging by earlier tool heads, that cut starts within about an hour. Finish the part on a cool morning instead.
2. **Have maintenance check the filter.** Read the pressure gauge on its housing (Differenzdruckanzeige, manual 7.1) and see which element is fitted.
3. **Get a 25 µm element by express.** Purchasing expects FLT-4711-25 only in January, so try the machine maker and other filter suppliers. Also ask the maker whether the spindle may keep running this warm.

**Until it is fitted**

4. Make finishing cuts and repairs only as the first job of the early shift, with the head below 28 °C. All six such cuts since 9 November landed within 0.007 mm. Roughing can go on.
5. Give the first morning to WK-4486. Line 26-111 waits only for this part, and the customer plans the test run for 3 December. Both repairs so far were done on a hot machine. Whether a third bushing is allowed is your decision.
6. Ask the maker about a stopgap: the second 10 µm element from stock. The first one kept the flow above the 16 l/min minimum for 36 operating hours, about two days.

**After that**

7. Check that the flow is back at 20 to 24 l/min. Then finish one tool head late in the day, on a warm machine. If Y is within ±0.015 mm, as in October, the cause is confirmed.
8. Set three rules:
   - No machine part is swapped for another type without maintenance's OK.
   - The maintenance list names the part fitted and the flow before and after.
   - If message 7041 (low cooling flow) comes twice in a shift, finishing stops and maintenance is called. It has come 96 times since 2 November, but it clears itself and the machine runs on.

**A free test this afternoon:** two parts are waiting to be measured. DH-3370 was finished at 28.6 °C, so I expect about +0.015 mm, a pass. The repaired WK-4488 was finished at 31.0 °C, so I expect +0.025 to +0.029 mm, at or over the limit.

## Ranked causes (draft)

| Cause, step by step | For | Against |
|---|---|---|
| **1a.** 10 µm element fitted instead of 25 µm | Purchasing mail 26 Oct. SAP: 2 received 28 Oct, 1 taken by maintenance 29 Oct. Manual 7.1: 25 µm | The maintenance list doesn't name the element |
| **1b.** It throttles the cooling | Flow 21.0 l/min in the hour before the service, 18.2 in the hour after, 11.2 today | Gauge not read yet. **Weakest point** |
| **1c.** The head overheats and the machine can't correct it | Head never above 28.6 °C before, up to 33.3 °C since. Manual 7.1 and 7.2: the correction ignores the measured temperature and needs 16 l/min | None found |
| **1d.** The bore moves in Y | 19 of 23 cuts at 30 °C or more failed, 0 of 14 below. X did not move | 4 cuts at 30 °C or more passed, at 0.017 to 0.024 mm |
| **2.** Another slip at the service, such as a valve not fully open, then as 1c and 1d | The flow dropped during the service | A slip gives one step down. This flow kept falling for three weeks |
| **3a.** Hard spots in steel batch S-2611, as in 2024 | None. **Weakest point** | 296 to 309 HB measured, 280 to 325 allowed |
| **3b.** They push the tool aside | The batch came into use two days before the service | 4 parts cut from it before the service are good. Since the service the old batch failed too, in 5 of 9 parts. In 2024 X and Y both scattered |
| **4a.** Late shift or new colleague works differently | 11 of the 13 failed parts were finished in the late shift | The first part outside the normal range was finished on 30 Oct. The colleague started on 2 Nov |
| **4b.** That moves the bore | None. **Weakest point** | Once the day's running hours are counted, the shift difference is zero. The late shift simply gets a hot machine |

| Cause | Confirms it | Rules it out |
|---|---|---|
| 1 | 25 µm element in, flow back, part from a warm machine good (step 7) | Gauge normal, or flow still low with a clean 25 µm element |
| 2 | Gauge normal while the flow is low | Flow back at 20 l/min with the new element |
| 3 | More than 325 HB next to a failed bore | Hardness in range there |
| 4 | A failed part that was finished on a cool head | Late-shift parts finished on a cool head are good |

**Cheapest discriminating test:** read the gauge (step 2). A high reading points to cause 1, a normal one with low flow to cause 2. Nothing has to be taken apart. The manual extract gives no limit value, so go by the marking on the gauge or ask the maker.

## Key figures

| Figure | Value | Source |
|---|---|---|
| New parts from BAZ3 before / since the service | 48, none failed / 42, 13 failed | Measuring reports from 5 Oct |
| Control chart Y: centreline | +0.0009 mm | Measuring reports |
| Upper control limit | +0.0155 mm | Same |
| Lower control limit | −0.0137 mm | Same |
| Basis | Individuals chart, 48 new parts before the service | Same |
| Run rule: point beyond a limit | 0 of 48 before, 23 of 42 since | Same |
| Same chart for X, average | +0.0017 mm before, +0.0016 mm since | Same |
| Cuts at 30 °C or more, new parts, by batch | Old 5 of 6 failed, new 8 of 9 | BAZ3 log, SAP |
| Cuts at 30 °C or more, new parts, by shift | Early 2 of 2 failed, late 11 of 13 | BAZ3 log |
| Repairs | 16 runs, 33 machine hours. 6 of 15 measured failed again | BAZ3 log, measuring reports |

The first part beyond a limit was WK-4609, finished on 30 October. That is one day after the service and ten days before the first bore notice.

- **Checked, no influence found:** measuring machine, room temperature, waiting time before measuring, tool changes, pallet clamping.
- **Could not check:** the filter itself, shipments of spare parts, quality notices before 8 September.

## About your data

- **FLS shift bookings: not opened.** HR wrote on 19 November that an AI tool may not use them until the works council agrees (next meeting 9 December), because they hold staff numbers. Best take that file out of the folder until then. I didn't need it, and I evaluated no person.
- **IT's check is still open.** IT wrote on 18 November that it must first check which AI tool this is and where your data goes, not before 7 December. I read the BAZ3 log and the other files because you opened them for me. Please settle this with IT and management.
- **BAZ3's clock is about 1 h 7 min ahead,** give or take a few minutes. It missed the change to winter time. I corrected for it, and the main finding doesn't depend on it. Only the maker can set it.
- **Two measuring reports carry a wrong part number.** "WK-4682" of 13 November is almost certainly WK-4628, and "DH-3364" of 16 October is DH-3346.

**Separate from the bad parts:** BAZ1 stopped four times this month with "clamping not confirmed" (message 4417), about 95 minutes each time. In October, seven of eight such stops took about two minutes. The handover notes say a colleague from IT gets it running in two minutes. Ask him to write down what he does, and check that it doesn't bypass the clamping lock that protects the operator.

**Files** in `/srv/extru_way_a2/scratch/`: `BAZ3_evidence_2026-11-20.xlsx` (every part with temperature, flow and result), `BAZ3_chart_2026-11-20.png` (one picture for Tuesday's quality round) and `NCR-draft_BAZ3-bore-Y.yaml` (the draft record below). The Quality Register was not updated: this session works with files only.

## The 8D waits for your yes

An 8D needs an approved nonconformance record, and there is none yet. This is my draft:

| Point | Draft |
|---|---|
| Finding | 13 new parts with the bore at +0.026 to +0.043 mm in Y (the bore notices from QM-26-307 to QM-26-322). X and diameter are in tolerance |
| Requirement | ±0.025 mm, from drawings WK-4486, WK-4488 and DH-3367 (rev A) and measuring plan F-52. Spare part drawings are not in the folder, but their measuring reports print the same tolerance |
| Scope | 44 parts cut on BAZ3 since the service: 38 measured in tolerance, 6 open |
| Containment, machine | Stop WK-4639 before the finishing cut |
| Containment, in house | Keep WK-4486, WK-4625 and WK-4638 blocked. Hold WK-4488 and DH-3370 until measured |
| Containment, customers (installed, delivered, on the way) | **Not checked.** The folder has no shipping list for spare parts, so logistics should confirm. Line 26-107 is not affected, its parts were cut before the service |

History: 8D-2024-017 was the same bore with another cause. The hardness check introduced then has held.

Five parts passed right at the limit, at +0.024 or +0.025 mm: DH-3365 (line 26-111), DH-3512, DH-3516, WK-4619 and WK-4631. Please decide whether you accept them.

**Do you confirm finding, requirement, scope and containment, and which name should I record for the approval?** Then I write the 8D in the layout of your 2024 report.
