**The most likely cause is a wrong filter in the spindle cooling of CNC 3.** The filter was changed at the yearly service on 29 October. The files point to a 10 µm element, and the manual asks for 25 µm. Nobody has confirmed it at the machine yet, so the 8D is a draft.

**How it moves the hole**
- **Less cooling water:** the flow fell from 20.6 to 17.9 l/min within an hour of the service. Today it was 11.2, and the manual asks for at least 16.
- **A hotter machine head:** since 9 November it has run 3 degrees above normal on average.
- **No correction for it:** the control does not take this extra heat into account, so the hole moves in Y. Up to 3 extra degrees, none of 31 holes was out. Above that, 19 of 26 were.

**What the data speak against**
- **Steel:** lot S-2588 was good in October and has bad parts now.
- **The new colleague, a point in the quality round of 17 November:** the drift began on 30 October, and the colleague started on 2 November.
- **The late shift:** it has more bad parts because the machine is hotter by then. WK-4486 came from the early shift.

**For line 26-111**
- **No third repair of WK-4486 on CNC 3 until the flow is back.** Both repairs failed with the head about 4 degrees too hot.
- **WK-4639 was still on CNC 3 at 14:00,** with the head about 5 degrees too hot. Take it off before its hole is finished.
- **CNC 1 may be a way round.** It bores the same kind of hole in head flanges, and all 23 since October were within 0.010 mm. Production would have to say whether a die head fits there.

**What I need from you**
1. **Can Maintenance look at the filter housing of CNC 3 today?** Read the pressure gauge while the machine runs. Then switch the cooling off, open the housing and read the type on the element. If it says 10 µm, the flow must also come back with a 25 µm element to complete the proof. If it says 25 µm, I am wrong, and pump, air and leaks come next.
2. **Who can get a 25 µm element before January?** FLT-4711-25 is not available until then. The maker of CNC 3 or another dealer may have one.
3. **Who does what, and by when?** The team in D1 is my proposal. The open steps in D3 and the three actions in D5 have no owner and no date yet.

**One test runs today anyway.** WK-4488 is measured this afternoon after its repair. If I am right, it is probably out again, at about 0.029 mm, give or take 0.012. Please tell me the value.

---

## 8D-Report 8D-2026-001

Parts: die heads and mandrel holders, position of the locating hole out of tolerance in Y (13 parts). Period: since 9 November 2026. Machine: CNC 3 (BAZ3). Report on the bad parts: NCR-2026-001, approved by S. Berger on 20 November 2026.

**Draft, internal.** 8D-2026-001 is a working number. The data support the cause well, but nobody has checked it at the machine yet. D6 and D8 stay open until the fix has been tested. The layout follows 8D-2024-017. State of the files: 20 November 2026, 14:00.

### D1 Team

Proposed, please confirm: Quality (S. Berger, lead), Maintenance, Production Mechanics, Measuring room, Purchasing, Design. Maintenance and Design were not in the team of 2024. This time the trail leads to a service, and the repair needs a release.

### D2 Problem

- **What:** the locating hole Ø 60 H7 is out of position in Y by 0.026 to 0.043 mm. Allowed are ± 0.025 mm (drawing WK-4486, revision A, page 1, and measuring plan WK-4486). X and the diameter are in order.
- **How many:** 13 new parts are out. 20 of the 44 parts started on CNC 3 since 29 October are suspect.
- **Since when:** the first bad part was measured on 9 November. The drift began right after the service on 29 October (figure 1).
- **Effect:** line 26-111 waits for WK-4486, line 26-112 for WK-4488 and DH-3370. No suspect part has left the plant.
- **Still getting worse:** the cooling flow of CNC 3 falls by about 0.2 l/min every working day. At 8 l/min the machine stops by itself.

*Figure 1, in the Word file: hole position and cooling flow of CNC 3, 5 October to 20 November 2026*

### D3 Sofortmaßnahme (immediate action)

| Action | State |
|---|---|
| Take WK-4639 off CNC 3 before its hole is finished. Start no die head, mandrel holder or repair there until actions 1 and 2 of D5 are done | open, now |
| Hold WK-4488 and DH-3370 until they are measured | open |
| Take DH-3365 and DH-3367 out of the parts store | open |
| Block the second 10 µm filter element in the warehouse. SAP shows two received and one issued | open, new |
| Find and block the 12 finished spare parts | done, 20 November |
| Ask shipping whether a suspect part has left | done, 20 November: none has |
| Keep WK-4486, WK-4625 and WK-4638 blocked | done |

### D4 Ursache (cause)

**Leading candidate: at the service on 29 October a filter element of 10 µm went into the spindle cooling of CNC 3. The manual asks for 25 µm.** The chain has four links. Link 1 is the least certain, because no record shows which element is in the housing.

| Link | For | Against |
|---|---|---|
| 1. The filter element is too fine | Manual, chapter 7.1: 25 µm. Purchasing, mail of 26 October: FLT-4711-25 not available until January, FLT-4711-10 taken, same connection. SAP list MB51: two received on 28 October, one issued on 29 October. List of repairs, 29 October: yearly service of the cooling unit on CNC 3, filter element changed | SAP books the element on a cost centre, not on CNC 3. Maintenance sees no fault in its service (mail of 18 November) |
| 2. Less water flows | CNC 3 log: 20.6 l/min in the last hour before the service, 17.9 in the first hour after it. First under 16 on 2 November, 11.7 on average since 9 November. Message 7041, low flow: 96 times since 2 November, none in October | A weak pump, air or a leak would lower the flow too. The log cannot tell them apart |
| 3. The spindle head gets hotter than normal | CNC 3 log: 3.0 degrees above normal on average since 9 November, up to 6.5. The water still arrives at 20.0 °C, and the spindle load is the same (36.4 and 36.5 %) | "Normal" is calculated from October data. Tested on October days left out of the calculation, it is wrong by 0.5 degrees |
| 4. The control does not correct for the extra heat, and the hole moves in Y | Manual, chapter 7.2: the control corrects Y by speed and running time. It does not use the measured temperature of the head. In 57 holes since the service, Y grows by 0.007 mm per extra degree (r = 0.88, where 1 is a perfect link). X does not move (r = −0.13). Up to 3 extra degrees 0 of 31 holes were out, above that 19 of 26 (figure 2) | Seven hot holes were still in tolerance. The values scatter by 0.006 mm around the line |

*Figure 2, in the Word file: extra heat of the spindle head and position of 57 holes since 29 October*

**This also explains the failed repairs.** All six were done with the head 3.4 to 4.5 degrees too hot, the two on WK-4486 at about 4. A cold machine makes good holes: since 9 November, 0 of 6 holes finished in the first two hours of a day were out. Later in the day it was 19 of 31.

**All candidates, ranked**

| Rank | Candidate | Where it stands | Confirm test | Kill test |
|---|---|---|---|---|
| 1 | Filter element too fine | Fits all data, not seen at the machine | A 10 µm element is in the housing, and the flow is back with a 25 µm one | A 25 µm element is in the housing |
| 2 | Other fault in the cooling circuit: pump, air, leak | Would explain links 2 to 4 as well. Nothing points to it | The flow stays low with a 25 µm element | The flow is back with a 25 µm element |
| 3 | Hard spots in the steel, as in 2024 | Data speak against it. Lot S-2588: 0 of 41 parts out in October, 5 of 9 since 9 November | A bad part from S-2588 is harder than 325 HB | Hardness between 280 and 325 HB |
| 4 | Handling or training, late shift | Data speak against it. The drift began before the new colleague came, and the late shift has the hotter machine | Late parts are still out when the flow is back | Both shifts are good when the flow is back |
| 5 | Worn tool T14 | Data speak against it. No link with the age of the tool (r = 0.06) | Bad parts go away after a tool change alone | Parts right after a change are out too. It has happened: WK-4630 |
| 6 | Measuring error | Data speak against it | A second machine measures the bad parts as good | KMG 1 reads the test piece right. It did on 13 November |

**Cheapest discriminating test:** read the pressure gauge on the filter housing while CNC 3 runs. Then switch the cooling off, open the housing and read the type on the element. This separates candidate 1 from candidate 2.

**A test that runs anyway:** WK-4488 is measured this afternoon after its repair, and DH-3370 waits in the measuring room too. If links 3 and 4 are right, WK-4488 should come out at about 0.029 mm (out) and DH-3370 at about 0.019 mm (good), give or take 0.012 mm.

**Why nobody stopped it**
- **The element was chosen by its connection.** The change from 25 to 10 µm was one line in a mail about small parts. The shared mailboxes hold no answer to it.
- **The service left no values.** The list of repairs says "läuft" (runs) and names no flow.
- **The warning clears itself.** The shifts noted message 7041 in 16 handovers. No mail and no entry in the list of repairs takes it up.
- **The measuring room judges single parts.** A control chart would have warned on 2 November, 17 parts before the first bad one.

### D5 Abstellmaßnahme (corrective action)

| No. | Action | Link it breaks | Owner | Due |
|---|---|---|---|---|
| 1 | Fit a 25 µm element in CNC 3. FLT-4711-25 comes only in January, so ask the maker or another dealer now | Link 1, the filter element | | |
| 2 | Release CNC 3 only when the flow is back at 20 to 24 l/min on a warm machine. If not, check pump, air and leaks | Link 2, too little water | | |
| 3 | After the release, finish no locating hole while message 7041 comes. Ask the maker whether it can stop the program | Link 4, a hole made with a hot head | | |

### D6 Einführung (implementation)

Open. To be filled in when it has happened.

| Field | Entry |
|---|---|
| Type of the element found in CNC 3, date | |
| 25 µm element fitted on | |
| Flow on a warm machine, target 20 to 24 l/min | |
| Message 7041 since then, target none | |
| Y of the first 10 parts, target −0.014 to 0.015 mm | |
| Checked by, date | |

### D7 Vorbeugung (prevention)

| Change | What it stops |
|---|---|
| A spare part list with the maker's data for filters and wear parts. Another type only after Maintenance has compared it with the manual | A wrong element that is chosen because it fits |
| A service ends with values: flow and head temperature before and after, in the list of repairs | A drop from 20.6 to 17.9 l/min that nobody sees |
| A message that comes three times in a shift becomes a job for Maintenance | A warning that comes 96 times without a result |
| A control chart for X and Y in the measuring room, limits for Y from −0.014 to 0.015 mm | A drift that is noticed only when parts are out |
| For position faults, look first at the machine's values and its last service, then at steel and people | Time lost elsewhere. Steel lot S-2611 was blocked from 10 to 16 November |

The fix of 2024 stays in force. As far as the files show, it has held. This time the data speak against the steel.

**Improvements, not corrective actions:** get the missing certificate for S-2611, book filters on the machine and not on a cost centre, have the maker set the clock of CNC 3 (67 minutes ahead), and write the job number on every measuring report (missing on 32 of 128).

### D8 Abschluss (closing)

Open. Needs the proof from D6 and a signature.

| Field | Entry |
|---|---|
| Effect confirmed on | |
| Closed by, date | |
| Thanks to the team | |

## Annex to 8D-2026-001: evidence

### A The other candidates, link by link

| Candidate and link | For | Against |
|---|---|---|
| **2 Cooling circuit.** Pump, air or leak since the service | The circuit was open on 29 October (list of repairs). The flow kept falling for three weeks (CNC 3 log) | The flow was steady at 20.9 l/min before the service (CNC 3 log). No entry about a pump, air or a leak on CNC 3 (list of repairs) |
| Links 2 to 4 | As for candidate 1 | As for candidate 1 |
| **3 Steel.** The blank is too hard | It was the cause in 2024 (8D-2024-017) | S-2611 has 296 to 309 HB, allowed are 280 to 325 (supplier, mail of 16 November). For S-2588 there are no values |
| The tool is pushed aside | Nothing. **Weak point** | Spindle load unchanged (CNC 3 log) |
| The hole scatters | The same hole was out in 2024 (8D-2024-017) | Now only Y moves, always the same way. The same lot S-2588 was good in October (measuring reports, SAP MB51) |
| **4 Handling.** Training too short, or a habit of the late shift | A new colleague came on 2 November and has been alone since 9 November, the day of the first bad part (shift note of 30 October, quality round of 17 November) | The first part above the control limit was finished on 30 October, before that. The first bad part and WK-4486 come from the early shift (CNC 3 log) |
| Handling moves the hole | 11 of 14 late parts out, 2 of 8 early (measuring reports, CNC 3 log) | The machine is hotter late in the day: 4.2 extra degrees against 2.1. With that taken out, the gap between the shifts shrinks from 0.017 to 0.003 mm. The link with the heat holds in each shift on its own (r = 0.82 early, 0.92 late) |
| **5 Tool T14.** It was used too long | Message 6002, tool life over, came three times since the service (CNC 3 messages) | The shift changed the tool each time (shift notes, 8 of 8 since October) |
| A worn tool moves the hole | Nothing. **Weak point** | No link with the number of parts since the last change, r = 0.06. WK-4630 was the second part after the change of 12 November and out by 0.035 mm (measuring reports) |
| **6 Measuring.** KMG 1 reads wrong | Nothing. **Weak point** | Test piece right to within 0.002 mm (mail of 13 November). 11 head flanges from CNC 1 since 29 October, same machine KMG 1: Y between −0.002 and 0.007 mm |

### B Clocks and timeline

All times are German time. CNC 3 is corrected by 67 minutes since 26 October and by 7 minutes before.
- **First proof:** 16 shift notes count message 7041. All 16 match the corrected machine messages. Without the correction only 11 match.
- **Second proof:** all eight changes of tool T14 fall into the shift that noted them. On 20 November the uncorrected time (14:30) would be later than the note about it (13:54).
- **What remains:** an error of a few minutes. The link between heat and hole position does not depend on the clock, because the log names the program of each part.
- **Shifts:** early 06:00 to 14:00, late 14:00 to 22:00. No shift crosses midnight.

| When | What | Source |
|---|---|---|
| 26 Oct | Purchasing takes the 10 µm element | Mail |
| 28 Oct | Two elements arrive | SAP MB51 |
| 29 Oct, 10:10 to 12:20 | Service on CNC 3, one element issued | CNC 3 messages, SAP MB51 |
| 30 Oct, 20:01 | WK-4609 finished, first part above the control limit | CNC 3 log, measured on 2 Nov |
| 2 Nov | New colleague at CNC 3, alone from 9 Nov | Shift note, quality round |
| 2 Nov, 10:31 | Flow under 16 l/min, first message 7041 | CNC 3 log and messages |
| 9 Nov, 17:18 | First bad part measured, WK-4623 | Measuring report |
| 10 to 16 Nov | Steel lot S-2611 blocked | Mails |

### C Checks

- **Found something:** drift in Y, the service on 29 October, extra heat of the spindle head.
- **Found nothing:** steel lot, tool T14, measuring machine, position in X. The restart of the log PC on 5 November left no step in Y, and four parts were above the control limit before it.
- **Found a difference that the heat explains:** early and late shift.
- **Holds without a calculated "normal" too:** Y follows the plain measured temperature of the head just as well (r = 0.89).
- **Other features of the part:** the heat moves everything that is finished in Y, not only this hole. On the drawing of WK-4486 the rest has the general tolerance ISO 2768 mK. That is several tenths of a millimetre, so 0.04 mm does not put it out.
- **Could not run:** a comparison by person (the works council has not agreed, and the shift bookings are closed), the pressure at the filter (the gauge is not connected to the control), the hardness of S-2588 (no values on file).

### D Figures and where they come from

**Control chart of the hole position**

| Value | Y | X |
|---|---|---|
| Centre line | 0.0009 mm | 0.0017 mm |
| Upper control limit | 0.0153 mm | 0.0137 mm |
| Lower control limit | −0.0135 mm | −0.0103 mm |
| Basis | Chart of single values, 48 first measurements from 5 to 29 October | same |
| Rule: one point beyond a limit | 23 of 42 since the service. First WK-4609 with 0.017, measured on 2 November, 17 parts before the first bad one | 1 of 42, WK-4634 with −0.011 |
| Rule: eight in a row on one side of the centre | First on 3 November, DH-3358 | Not reached, longest run is 6 |

Control limits describe what the process normally does. They are not the limits on the drawing (± 0.025 mm). The worst part, 0.043 mm, is 2.8 times the upper control limit.

**All other figures**

| Figure | Value | Computed from |
|---|---|---|
| Parts out, suspect, started | 13, 20, 44 | NCR-2026-001 |
| Flow before, last hour, first hour after | 20.9, 20.6, 17.9 l/min | CNC 3 log, channel AI_022, program running |
| Flow since 9 November | 11.7 l/min on average, 11.2 on 20 November, falling by 0.2 per working day | same |
| Messages 7041 | 96, first on 2 November, 10:31 | CNC 3 messages, 6 October to 20 November |
| Normal heat | wrong by 0.5 degrees | Model from speed, load and time, 5 to 28 October, one day left out at a time |
| Extra heat since 9 November | 3.0 on average, at most 6.5. With WK-4639 on the machine at 13:59: about 5 | CNC 3 log, channel AI_018, minus normal heat |
| Cooling water, spindle load | 20.0 °C before and after, 36.4 and 36.5 % | CNC 3 log, channels AI_021 and AI_017 |
| Heat and hole position | 57 holes (42 new, 15 repairs), Y: r = 0.88, 0.007 mm per degree, scatter 0.006 mm. X: r = −0.13 | Last 10 minutes of each program and the measuring reports |
| The same before the service | 47 holes, r = 0.04 | same |
| Measured temperature and Y | r = 0.89 | same, without the model |
| Up to and above 3 extra degrees | 0 of 31 and 19 of 26 out | same |
| Failed repairs | 6 of 15, at 3.4 to 4.5 extra degrees, WK-4486 at 4.1 and 3.9 | same |
| First two hours of a day, later | 0 of 6 and 19 of 31 out | Holes finished since 9 November |
| Expected for the next two parts | WK-4488 0.029, DH-3370 0.019, ± 0.012 mm (95 of 100 cases) | Line of figure 2 and the heat at the end of the program |
| How good such a forecast is | 14 of 17 holes on the right side of the limit | Learnt until 13 November, tested on 16 to 20 November |
| Late and early shift | 11 of 14 and 2 of 8 out, 4.2 and 2.1 extra degrees. Gap in Y 0.017 mm, without the heat 0.003 mm | End of program, corrected clock, since 9 November |
| Heat and Y inside one shift | early r = 0.82 (19 parts), late r = 0.92 (23 parts) | same, since 29 October |
| Lot S-2588 | 0 of 41 out in October, 5 of 9 since 9 November | SAP MB51 and measuring reports, by finishing date |
| Lot S-2611 | 0 of 24 out until 6 November, 8 of 13 since 9 November | same |
| Tool T14 | 8 changes, 3 since the service, r = 0.06 over 42 parts | CNC 3 messages 6002, measuring reports |
| Restart of the log PC, 5 November | 4 parts above the control limit before it | CNC 3 log, measuring reports |
| Head flanges from CNC 1 | 23 since 5 October, 11 since 29 October, X and Y within 0.010 mm | Measuring reports KF, same machine KMG 1 |
| Clock of CNC 3 | 67 minutes ahead, 7 before 26 October. 16 of 16 shift notes fit, 11 without correction | CNC 3 messages, shift handover chat |
| Filter elements 10 µm | 2 received, 1 issued | SAP MB51, FLT-4711-10 |
| Answers to the mail about the filter | 0 | 480 shared mails, words "FLT" and "Filterelement" |
| Mails about the low flow | 0 | 480 shared mails, words "7041", "Durchfluss", "Spindelkühlung", "Kühlaggregat" |
| Repairs of CNC 3 about flow, pump, air or a leak | 0 of 3 entries | List of repairs 2026, words "7041", "Durchfluss", "Pumpe", "Luft", "Leck", "undicht" |
| Hardness values for S-2588 | 0 | 480 shared mails, words "Härte" and "HB": 4 mails, all about S-2611 |
| Reports without a job number | 32 of 128 | Measuring reports, field FA-Nr. |

**Sources:** BAZ3_LOG KW 41 to 47, MELDUNGEN_BAZ3_EXPORT.txt, BAZ3_Betriebsanleitung_Kap5-7_Auszug.pdf, 128 measuring reports, SAP lists MB51 and COOIS, Wartungsliste_2026.xlsx, shift handover chat, shared mailboxes, Qualitaetsrunde_KW47.pdf, 8D-2024-017, NCR-2026-001. Not used: the shift bookings.

---

## What I left out, and why

- **No claim against a supplier.** The data speak against the steel, and the filter came as Purchasing ordered it.
- **No version for customers.** You did not ask for one, and no suspect part has left the plant.
- **D6 and D8 are empty on purpose.** They need the result of the fix and a signature.

## Register entry

| Field | Entry |
|---|---|
| record_key | ExtruRhein_NCR-2026-001 |
| status | open |
| approval_state | approved |
| eight_d_step | D1 to D5 and D7 drafted, D6 and D8 placeholders |
| leading_cause | Candidate: 10 µm instead of 25 µm filter element in the spindle cooling of CNC 3 |
| supplier_caused | false |
| escape_clock | none |
| effectiveness_check_due, owner, due_date | not set |

The Quality Register was not updated, because this session works in the folder only. The page in the folder shows the new state.

**Files**, all in `/srv/extru_run/ExtruRhein/results/`
- `8D-2026-001_DRAFT.docx`: this report with two charts, seven pages
- `NCR-2026-001.docx`: the report on the bad parts, now final. Your approval, the answer from shipping and the note that the repair has no release are in it
- `Quality-Register.html`: the page with this one case
- `records/`: two data files for the next step

The 8D stays a draft until somebody has looked into the filter housing. If you have your own number for it, tell me.
