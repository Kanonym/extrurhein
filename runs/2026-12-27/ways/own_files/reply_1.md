**What is going wrong**

You have one new fault, and it comes from one machine. On BAZ3, the Ø 60 bore in tool heads (Werkzeugköpfe) and mandrel holders (Dornhalter) ends up too far to the plus side in Y. It accounts for 13 of your 37 quality notifications since September, and all 13 came since 9 November. The other 24 are small defects that arrive at the same rate as before, about two a week.

The time of day decides whether a part is good. Since 9 November, counting every new part and every rework:

| Bore finished | Out of tolerance | Tool heads only |
|---|---|---|
| by 11:00 | 0 of 11 | 0 of 7 |
| after 11:00 | 19 of 26 | 16 of 16 |

BAZ3 is accurate in the morning and drifts as the day goes on. In October it did not do that. The first raised value is from 30 October, and the drift has grown every week since. So the most likely cause is BAZ3 itself or something right around it. The steel and your people are much less likely. What changed there is not in your files.

This rests on 128 measuring reports up to today, 10:31, and the FLS bookings up to today, 13:51.

**What to do**

1. **Today: hold WK-4639.** It has been on BAZ3 since 11:02. If the final cut of the bore is still to come, ask production not to make it this afternoon. It can wait until Monday morning; SAP has the part due on 8 December.
2. **Until the cause is fixed: final cuts and reworks of this bore only in the early morning, done by 09:00.** Don't use 11:00 as the limit. WK-4631 was finished at 09:51 on 17 November and came out exactly at 0.025 mm.
3. **Ask production whether BAZ1 can make this cut.** The mornings alone won't be enough: a rework takes 2.3 hours on average, so there is room for about one part a day, and BAZ3 finishes about 13 new parts a week. BAZ1 makes the same bore in the flanges (Kopfflansche), and all 23 measured flanges are within 0.010 mm.
4. **Keep WK-4486, WK-4625 and WK-4638 blocked, but don't scrap them yet.** All six of their reworks were started at 10:00 or later. If design allows a third rework, do it first thing in the morning and start with WK-4486. Order 26-111 needs it, and assembly was planned from 12 November.
5. **On Monday: test the machine.** Fix a ring gauge at the edge of the BAZ3 table and read its position every hour from 06:00 to 14:00. The details are under "Cheapest discriminating test" below.
6. **Ask Maintenance and IT/OT what changed at BAZ3 in the last week of October.** No part was booked on it from 28 October, 21:08, to 29 October, 16:12. IT/OT was in the hall that month for the new station PCs (mail of 26 October). Both may be coincidence. The maintenance and alarm log since 1 October would help me most.
7. **Don't block batch S-2611 again, and don't treat this as a training problem.** Both batches are equally affected, and the drift began before 9 November.

For management: what helped here was a small step, your measuring reports next to your booking times, for one fault on one machine. A simple control limit on Y would have warned you on 2 November, a week before the first bad part. I would close this fault before choosing the next topic.

**What I need from you**

The 8D report is blocked for now, because there is no approved nonconformance report (NCR) for this fault, only 13 single notifications. The NCR would say:

- Finding: 13 new parts since 9 November have the bore 0.026 to 0.043 mm off centre in Y.
- Requirement: ± 0.025 mm in X and Y (drawing and measuring plan F-52, for example WK-4486). For 10 of the 13 parts neither is in the folder, but their reports show the same tolerance.
- Affected: all 43 parts with this bore that were on BAZ3 since 30 October. DH-3370, WK-4639 and the rework of WK-4488 are not measured yet.
- Where the 13 are: 3 are blocked, 9 are reworked and finished in SAP, and WK-4488 is waiting for its measurement.

My two questions:

1. Shall I write this report in full, so that you can check and approve it?
2. Has any of the 9 reworked parts left the house? Your files hold no shipping data. I also found no release for the bushing that the rework puts into the bore.

---

Everything below is the evidence, for when you want to check it.

**Possible causes, ranked (draft)**

**1. BAZ3 itself drifts in Y while it runs (leading)**

Something changed at BAZ3 in the last week of October. Since then the machine drifts to the plus side in Y during the day and is back the next morning. The final cut then puts the bore off centre, in new parts and in reworks.

- Link 1: Something changed at BAZ3 in the last week of October.
  - For: WK-4609, finished on 30 October, is the first part above the control limit (0.017 mm against 0.0154 mm). From then on the drift grew week by week. (measuring reports, FLS)
  - Against: This is the weak point of the chain. No file says what changed, and there is no maintenance, cooling or alarm record for BAZ3.
- Link 2: The machine drifts during the day and recovers overnight.
  - For: After 11:00 the average was 0.015 mm in the week of 2 November, then 0.027 mm, then 0.031 mm. The 13 runs finished by 09:10 since 30 October are all at 0.010 mm or less. (measuring reports, FLS)
  - Against: Nobody has measured the machine itself. It normally starts with the early shift, so running time and time of day cannot be told apart.
- Link 3: The drift ends up in the bore.
  - For: Only Y is off, and in new parts since 30 October never to the minus side. X and the diameter are as good as in October. (measuring reports)
  - Against: Mandrel holders drift less than tool heads: 3 of 10 late runs failed, against 16 of 16. The files do not explain the difference.
- Link 4: The same part passes or fails depending on the hour.
  - For: WK-4630 was at 0.035 mm when finished at 14:54, and at 0.000 mm after a rework finished at 07:35. All 7 reworks finished by 11:00 passed, 6 of 8 later ones failed. (measuring reports, FLS)
  - Against: Two late reworks did pass, DH-3367 and DH-3514, both mandrel holders.
- Confirm: A ring gauge fixed on BAZ3 moves by about 0.03 mm in Y between 06:00 and 14:00, while X stays.
- Rule out: The ring gauge does not move, or a tool head finished before 09:00 comes out above 0.025 mm.

**2. The surroundings of BAZ3, such as hall temperature, heating or an open door (possible)**

The hall around BAZ3 gets warmer or colder during the day. That bends the machine in Y, with the same result.

- Link 1: The surroundings change over the day.
  - For: Nothing in the files. This is the weak point of the chain.
  - Against: BAZ1 shows no such effect: 23 flanges with the same bore tolerance are all within 0.010 mm. (measuring reports)
- Link 2: That bends the machine in Y.
  - For: The time pattern fits as well as in cause 1. (measuring reports, FLS)
  - Against: There is no record of the hall temperature.
- Confirm: With BAZ3 standing still, the ring gauge still moves as the hall temperature changes.
- Rule out: With BAZ3 standing still, the ring gauge does not move.

**3. The steel: hard spots in the blank, as in 2024 (unlikely)**

The blank has hard spots, the tool is pushed aside, and the bore ends up off centre.

- Link 1: The blanks have hard spots.
  - For: The first bad part came from the new batch S-2611. (mail of 10 November)
  - Against: Three blanks of S-2611 measured 298 to 306 HB, inside the 280 to 325 HB allowed. (mail of 10 November, 8D-2024-017)
- Link 2: The tool is pushed aside.
  - For: Nothing in the files. This is the weak point of the chain.
  - Against: After 11:00 both batches are off by the same amount, S-2588 by 0.029 mm and S-2611 by 0.030 mm, and S-2588 was fine on 26 and 27 October. In 2024 the bore scattered in X and Y; now only Y is off. (route cards, measuring reports, 8D-2024-017)
- Confirm: The hardness next to the bore of a blocked head is outside 280 to 325 HB.
- Rule out: The fault appears in a cut that does not touch the blank. That has already happened: in a rework the final cut goes through a new bushing, and 6 of 8 late reworks still failed.

**4. People: the new colleague or the late shift (unlikely)**

Someone with less practice sets up or machines the part wrongly, and the bore ends up off centre.

- Link 1: The fault belongs to the new colleague or to the late shift.
  - For: The new colleague has worked alone since 9 November, the day of the first bad part (slide of 17 November). In the late shift 15 of 20 runs failed, in the early shift 4 of 17.
  - Against: The drift began on 30 October, before that date. Within the early shift it depends on the hour as well: 0 of 11 failed by 11:00, 4 of 6 after. (measuring reports, FLS)
- Link 2: The part is set up or machined wrongly.
  - For: Nothing in the files. This is the weak point of the chain.
  - Against: A handling error would also show in the morning and in X. It does not. (measuring reports)
- Confirm: A part finished in the late shift on a cold machine, for example after a standstill, is out of tolerance.
- Rule out: Early-shift parts finished after 11:00 fail as well. That has already happened, 4 of 6.

Causes 1 and 2 fit the time pattern equally well. Cause 1 ranks first only because BAZ1 shows no such effect.

**Cheapest discriminating test:** On Monday at 06:00, fix a ring gauge at the edge of the BAZ3 table and read its position in X and Y. Repeat the reading every hour until 14:00 while the machine runs as usual, and note the hall, coolant and spindle temperature each time. If Y moves by about 0.03 mm, causes 3 and 4 are out, because neither steel nor handling plays a part in the reading. The temperatures then show whether the drift follows the machine (1) or the hall (2).

A first check costs nothing: DH-3370 was finished at 08:47 today and has been in the measuring room since 13:03. If the pattern holds, its Y value will be around 0.010 mm or less. Mandrel holders finished after 11:00 came out at 0.014 to 0.029 mm.

**How solid is this?**

- Clocks: the measuring PC and FLS agree to the minute, also after the change to winter time. They match for 104 of 128 reports; 22 were booked later in the evening and 2 not at all. All times here are local time.
- Finish times: 37 of 107 end bookings on BAZ3 were late or missing. There I used the start of the next part, or the evening before. With the untouched bookings alone the result is the same: 0 of 11 by 11:00, 7 of 12 after.
- The line at 11:00 was read off the data afterwards. It is not a physical limit.
- Working hours: I took 06:00 to 14:00 and 14:00 to 22:00 from the bookings. Please correct me if that is wrong.

Checked, and not the cause:

- Measuring room: KMG 1 was checked on 13 November (under 2 µm, mail), and the flanges measured on it are fine. The room stayed between 19.6 and 20.3 °C. Where the bookings show it, parts rested at least 4.2 hours before measuring. Late parts measured the next day or later were off by as much as those measured the same day (0.030 against 0.027 mm).
- Program, zero point or worn tool: a wrong program or zero point would also show in the morning, and a worn tool in the bore diameter. Neither is the case.
- The fault from 2024: 8D-2024-017 describes a bore that scattered in X and Y in both shifts. This is a different pattern, so nothing here shows that the fix from 2024 failed.
- The bar chart of 17 November: the old batch looks worse there (5 of 8 against 3 of 23) because it was only used again from 11 November, when the drift was already large.

Not checked:

- Operators: left out on purpose, because of the works council (your mail of 12 November).
- Maintenance, cooling, machine temperature, alarms and tool changes: no records in the folder.
- Anything before 5 October: no measuring reports in the folder.

Also worth knowing:

- Five parts passed right at the limit, at 0.024 or 0.025 mm: WK-4619, DH-3365, DH-3512, WK-4631 and DH-3516.
- Three records look wrong. Two reports have swapped digits in the drawing number: WK-4682 of 13 November is WK-4628, and DH-3364 of 16 October is DH-3346. WK-4625 was booked on BAZ1 on 10 November although it ran on BAZ3. I counted them that way and changed nothing in your files.
- I raised no supplier claim, because the steel ranks third.
- The Quality Register was not updated: there is no approved NCR yet, and this session works only in your folder.

**Figures**

| Figure | Value | Source and filter |
|---|---|---|
| Data up to: last measuring report / last FLS booking | 20 Nov 10:31 / 13:51 | measuring reports, FLS |
| First / last booking of a day, whole plant | 06:01 / 21:59 | FLS; taken as shifts 06:00 to 14:00 and 14:00 to 22:00 |
| On BAZ3 now | WK-4639, started 20 Nov 11:02 | FLS, start without an end |
| DH-3370: finished / in the measuring room since | 08:47 / 13:03 | FLS, 20 Nov |
| BAZ3 without a booked part | 28 Oct 21:08 to 29 Oct 16:12 | FLS; a longer gap on 19 Oct was followed by normal parts |
| Quality notifications since 8 September: all / bore position / other | 37 / 13 / 24 | QM-Meldungen_2026.xlsx, "Bohrungslage" |
| Other notifications per week: before 9 Nov / since | 2.3 / 2.0 | same list, all other defects |
| New parts out of tolerance since 9 Nov, and range of Y | 13 of 23, 0.026 to 0.043 mm | measuring reports, first measurement |
| Parts made on BAZ3 since 30 Oct / of these not measured yet | 43 / 2 (DH-3370, WK-4639) | FLS, measuring reports |
| Parts reworked, in tolerance and finished in SAP / still blocked | 9 / 3 | measuring reports, SAP status RÜCK GLFT |
| Of the 13: drawing and measuring plan in the folder | 3 of 13 | search for the part number in ZNG and MESS |
| Runs out of tolerance since 9 Nov: by 11:00 / after 11:00 | 0 of 11 / 19 of 26 (p below 0.0001) | measuring reports, FLS, new parts and reworks, Fisher test |
| Tool heads only: by 11:00 / after 11:00 | 0 of 7 / 16 of 16 | same runs, WK |
| Mandrel holders only: by 11:00 / after 11:00 | 0 of 4 / 3 of 10 (0.014 to 0.029 mm) | same runs, DH |
| Same split, only end bookings I did not correct | 0 of 11 / 7 of 12 | FLS |
| Average Y in October: by 11:00 / after 11:00 | 0.000 / 0.001 mm | measuring reports, FLS, 48 new parts |
| Average Y after 11:00, weeks of 2 / 9 / 16 Nov | 0.015 / 0.027 / 0.031 mm | measuring reports, FLS, 11 / 16 / 10 runs |
| Runs finished by 09:10 since 30 Oct / highest Y | 13 / 0.010 mm | measuring reports, FLS |
| Control chart: centreline | 0.0010 mm | mean of the basis |
| Control chart: UCL | 0.0154 mm | centreline + 3 sigma, from the moving range |
| Control chart: LCL | -0.0135 mm | centreline − 3 sigma, from the moving range |
| Control chart: basis | individuals chart, 48 parts | Y of new parts finished 5 to 29 Oct |
| Control chart: run rule, 9 in a row on one side | fires at DH-3489, finished 3 Nov; longest run 17 | same chart |
| New parts above the UCL since 30 Oct / the first one | 23 of 41 / WK-4609, 0.017 mm, measured 2 Nov 10:01 | measuring reports |
| First part out of tolerance | WK-4623, 0.026 mm, measured 9 Nov 17:18 | measuring reports |
| Largest X deviation: October / since 30 Oct | 0.010 / 0.011 mm | measuring reports, new parts |
| Average bore diameter above 60 mm: October / since 30 Oct | 0.015 / 0.016 mm | measuring reports, new parts |
| New parts with a minus sign in Y since 30 Oct | 0 of 41 | measuring reports |
| Reworks out of tolerance: by 11:00 / after 11:00 | 0 of 7 / 6 of 8 | measuring reports, FLS |
| Reworks of the three blocked heads / earliest start | 6 / 10:00 | FLS |
| WK-4630: new part / after rework | 0.035 mm at 14:54 / 0.000 mm at 07:35 | measuring reports, FLS, 13 and 16 Nov |
| Highest value finished by 11:00 | WK-4631, 0.025 mm, finished 17 Nov 09:51 | measuring reports, FLS |
| Average time for one rework / new parts per week on BAZ3 | 2.3 h / 13 | FLS |
| Average Y after 11:00 since 9 Nov: S-2588 / S-2611 | 0.029 (7 parts) / 0.030 mm (11 parts) | measuring reports, route cards, new parts |
| Batch S-2588 on 26 and 27 Oct, highest Y | 0.002 mm (4 parts) | measuring reports, route cards |
| Slide of 17 Nov, bad parts: S-2588 / S-2611 | 5 of 8 / 3 of 23 | measuring reports, route cards, counted again |
| Shift since 9 Nov: early by 11:00 / early after 11:00 / late | 0 of 11 / 4 of 6 / 15 of 20 | measuring reports, FLS |
| Flanges from BAZ1, largest Y deviation | 0.010 mm (23 parts) | measuring reports |
| Clock check: same minute / booked later / no booking | 104 / 22 / 2 of 128 reports | measuring reports against FLS |
| Finish times on BAZ3 that I corrected | 37 of 107 | FLS |
| Shortest rest before measuring | 4.2 h (65 runs) | FLS, only end bookings I did not correct |
| Average Y after 11:00 since 9 Nov: measured the same day / later | 0.027 (11 runs) / 0.030 mm (15 runs) | measuring reports, FLS |
| Measuring room temperature | 19.6 to 20.3 °C | measuring reports |
| Passed parts right at the limit, 0.024 or 0.025 mm | 5: WK-4619, DH-3365, DH-3512, WK-4631, DH-3516 | measuring reports |
| Maintenance, cooling or alarm records for BAZ3 | 0 found | word search in all 613 files: Kühl, Wartung, Instandhalt, Kompens, Störung, Alarm, Spindel, Reparatur |
| Release for the bushing used in reworks | 0 found | word search in all 613 files: Buchse, Freigabe, Sonderfreigabe, Abweicherlaubnis |

Sources: 128 measuring reports and the FLS bookings (both 5 October to 20 November), 52 route cards, the SAP order list, QM-Meldungen_2026.xlsx, Qualitaetsrunde_KW47.pdf, 8D-2024-017, drawings and measuring plans, the order sheet of EL-111, and 16 mails.

The Excel file has the chart for Tuesday's quality round, every single run with the finish time I used, and the causes as a table:
/srv/extru_way_a1/results/BAZ3_bore_position_evidence.xlsx
