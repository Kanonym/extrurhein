> May still be down or under repair, so lock out before anyone works on them: CNC 1 (BAZ1) (Wartungsliste row 23 on 2026-11-19 records "wieder Spannung, Hersteller angerufen; Techniker frühestens KW 50").  
> Follow your plant's lockout procedure before anyone works on a machine. This is not a safety assessment, and a machine this report does not name is not cleared.  
> Safety status: not assessed (no breakdown diagnosis records in this drop).

**CNC 1 and CNC 2 are on plan. CNC 3 is not: 7 of the 10 parts checked this week failed their first check, all five tool heads among them. Decision 1 below cannot wait past about 15:15.**

| To Friday 14:00 (9 of 10 shifts) | CNC 1 | CNC 2 | CNC 3 |
|---|---|---|---|
| New parts made / plan so far | 6 / 6.3 | 5 / 4.5 | **10 / 12.6** |
| Good by now | 6 | 5 | 7, two still open |
| Usually made by now, weeks 41–46 | 5.5 | 4.2 | 12.0 |
| Right first time (target 97%) | 6 of 6 | 5 of 5 | **3 of 10** |
| Before: week 46, weeks 41–45 | 86%, 87% | 100%, 96% | 54%, 100% |
| Unplanned stops (week 46) | 1, 85 min (2, 200 min) | none reported | none |

**Cost.** Rework and stops: €4,564 so far, €3,814 last week, €213 the week before. €4,363 of it is CNC 3, where nine reworks took 21 of 72 hours. On top, three blocked tool heads are at risk, €5,340 at standard cost. All at Finance's 2026 rates.

**Likely cause on CNC 3: the spindle cooling. Not proven yet.** On the day of its yearly service, 29 October, a 10 µm filter was drawn from stock; the manual asks for 25 µm. Since then the cooling flow has dropped from 21 to 11 l/min (the manual's minimum is 16). All 23 bores finished since with the spindle below 29 °C were good. Of the 33 finished hotter, 19 failed.

**What I cannot work out, and who would have it**
- Which filter is in CNC 3, and what its gauge shows: Maintenance.
- What clears the clamping fault on CNC 1. In October it was mostly gone in two minutes, since 5 November it takes an hour and a half. Ask Jens: he had it running in two minutes on Thursday.
- What a late line 26-111 costs us: T. Vogt, its project lead.
- Real cutting time and short stops: shift leads and IT. CNC 2 gives no machine data at all.

**What you have to decide today**
1. **CNC 3, now:** have the shift lead stop tool head WK-4639 before its last pass, which can start from about 15:15. The spindle is at 32.7 °C; let it cool below 29 °C, about an hour, then finish. Same rule for every bore until the cooling works. The pause is untried, but all ten bores finished cold in the morning passed.
2. **Filter:** in that pause, Maintenance locks the machine out and reads the gauge and the filter number. Purchasing looks for a 25 µm element; its last word, on 26 October, was none before January.
3. **Line 26-111** waits only for tool head WK-4486. Ask Quality and Engineering for a third rework: start tonight, finish the bore Monday 06:00 with a cold spindle. WK-4630 passed that way last weekend.
4. **The trial run of 26-111 on 3 December does not hold,** shipping on 10 December is at risk. From Monday 8 working days are left; the last four lines needed 16 to 19. The customer is about to book flights: tell T. Vogt.
5. **CNC 1:** have Jens show Maintenance what he does. The clamping lock must not be bridged.

The report `CNC_week47_report.html` and all figures with their sources, `CNC_week47_figures.xlsx`, are in `/srv/desk/f/Factory_files/results/`.

One yes I need: two measuring protocols have swapped digits (WK-4682 for WK-4628, DH-3364 for DH-3346). May I count them as the same parts? Nothing above changes.

---
This session's background texts (a note, a memory list, project file names) mention this plant; I used none.
