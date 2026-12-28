This time it is not the steel. The spindle head of CNC 3 has had too little cooling since the service on 29 October, most likely because the new filter is too fine. One thing cannot wait: at 13:59 WK-4639 was on CNC 3 with a hot head, and I would stop it before the seat hole.

The page is saved in `5_Answers` as `2026-11-20_Open_case_2026_cause_and_first_check.docx`. Here is its full text; only the two charts are missing.

---

## CNC 3: why the seat hole is off, and what to check first

Open case since 9 November 2026. For S. Berger, quality manager. Written by Claude (AI), 20 November 2026

**Since the yearly service on 29 October the spindle head of CNC 3 gets too little cooling, most likely because the new filter is too fine.** The flow fell from 21 to 18 l/min that day and is at 11 now. So the head gets up to 33 °C warm, before the service 28.6 at most. The control corrects Y by speed and running time, not by the measured temperature, so the hole ends up off in Y. The store issued a 10 µm filter that day. The manual asks for 25 µm. No file says which one is fitted.

*(Two charts are in the file: the cooling flow per day, and each hole against the head temperature)*

| Step | What speaks for it | What speaks against it |
|---|---|---|
| 1. Too little flow since the service | 21.0 l/min right before, 18.2 right after. Below 16 all the time since 3 November, message 7041 or not | First bad part 11 days later: the flow fell slowly |
| 2. The new filter holds it back | 10 µm issued that day, the manual says 25. The steady fall fits a filter that clogs | Booked to no machine. Could also be a valve or a hose |
| 3. The head gets too warm | 33.3 °C at most, before 28.6. At the old flow the same work would give 28 (my calculation) | The machine also runs longer: 90% of the time, before 74% |
| 4. The warm head moves the hole | Bad holes: 0 of 32 below 30 °C, 19 of 25 above. Only Y. WK-4630: bad at 31 °C, good at 26 °C | 6 holes passed above 30 °C |

### Other suspects

**Steel: no.** 5 bad parts come from lot S-2588, 8 from S-2611. The 11 flanges of the same steel from CNC 1 are good. Unlike 2024 there are no load peaks, and all holes are off the same way. **New colleague or shift: no.** Y began to climb on 30 October, before the colleague came. 11 of the 13 bad parts were finished after 14:00, when the head is warm. With a cool head neither shift made one. **Tool T14: no.** Changed on 12 November, the fault went on.

### Check first at the machine

**Safety first:** only Maintenance opens the filter housing, with the unit off, locked and without pressure. The gauge can be read without opening anything.

**1.** With the machine running, read the pressure gauge on the filter housing of the spindle cooling unit. No file holds its value, our manual excerpt gives no limit. **2.** Read the filter type: 10 or 25 µm?

High pressure, 10 µm: the filter is the cause. Fit 25 µm, the spare is 10 µm too. High pressure, 25 µm: dirt in the circuit. Normal pressure: not the filter, but valves, hose or pump.

**Until then:** at 13:59 WK-4639 was on CNC 3, head at 32.7 °C. All 8 holes cut at 31.5 °C or more were bad. I would stop it before the seat hole. Do repairs first in the morning: all 6 finished before 10:00 passed, 6 of the 9 later ones failed.

### Not proven

- That the 10 µm filter is in CNC 3. The store booking names no machine.
- That the filter slows the flow, and not a valve or a hose.
- That the holes come right once the flow is back. Nobody has tried it.

Basis: all files of the open case. Holes include repairs. The clock of CNC 3 runs 67 minutes ahead (no winter time); corrected, all 16 counts of 7041 in the shift notes fit. The log does not mark the seat hole: I took the last ten minutes of each program. Control chart for Y, single values, limits from the 47 holes before the service: −0.0136 to +0.0155 mm around +0.0009, none outside, longest row on one side 5. Since then 32 of 57 outside, the first a week before the first bad part.

---

**Beyond the page**

- **You can test me this afternoon, without touching the machine.** Two parts wait for the measuring room. DH-3370 was cut this morning at 29 °C and should be good, about +0.017 mm in Y. WK-4488 was repaired at 31 °C, can be measured from 14:35, and is more likely bad than good, about +0.027.
- **If it is the 10 µm filter,** the next question is why it was ordered. Two came on 28 October, one day before the service.
- **To correct:** the clock of CNC 3 is 67 minutes ahead. Two measuring reports have swapped digits: DH-3364 is DH-3346, WK-4682 is WK-4628. I counted them that way and changed nothing in `3_Data`.
- **From the first page:** AI_017 is the spindle load, the manual says so. The six parts from S-2307 that passed stay an open point, as your report does not say they were tested.
- **Not done:** no 8D and no entry in the Quality Register, because the folder has no approved defect report. No claim against the steel supplier, because the steel is not the cause.

Can Maintenance read the gauge and the filter type today? Tell me the result and who read it, and I'll enter it in `5_Check.md`.
