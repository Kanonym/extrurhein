**CNC 3 is cutting the seat hole while its spindle head is too hot, because the head no longer gets enough coolant.** The coolant flow dropped during the yearly service of the cooling unit on 29 October and has kept falling since. Nobody has yet looked at what is holding the flow back, so that part is still open.

## How sure I am, and why
- **Certain: the flow fell at the service.** It was 21.0 litres per minute in the hour before and 18.2 in the hour after. Today it is about 11.
- **Very sure: bad holes go with a hot head.** Since 9 November, all 14 cuts that ended below 30 °C were good. Of the 24 at 30 °C or more, 19 were bad. On cool mornings the same machine still cuts good holes.
- **Very likely: the low flow makes the head hot.** On equally busy days it now runs 2 to 4 °C hotter than in October, with the same cutting load. The extra rework adds some heat.
- **Not proven: that the heat moves the hole.** I have no measured positions, and five hot cuts were still good.
- **Not known: the fault itself.** A clogging filter or line fits the slow fall. A valve or hose left wrong at the service fits the sudden drop. It could be both.

I found no sign that tool wear, pallet locking, order data, shift or part type is the cause.

## What I cannot see, and who would have it

| Missing | Who would have it |
|---|---|
| What was done on 29 October, and the state of filter, valves and hoses | Maintenance or the service company |
| How far off the holes are, and in which direction | Measuring room (protocols on server fs01) |
| Changes to zero point or program | CNC 3 operators, NC programming |
| Why low flow gives only a notice (96 since 2 November) and does not stop the machine | Machine manufacturer |

## What to do today
1. **Stop CNC 3 now**, before the seat hole of WK-4639 is finished. At 13:59 it was still running, with the head at 32.7 °C.
2. **Have maintenance open the spindle cooling circuit** and check the flow with a second meter. The target is about 21 litres per minute.
3. **Get the service report** and call whoever did the work.
4. **Have the measuring room check DH-3370 and WK-4488**, and pull the positions of all 13 bad parts. If I am right, DH-3370 is good and the reworked WK-4488 is probably bad again.
5. **Do no more rework on the hot machine.** WK-4486 (holding up line 26-111), WK-4625 and WK-4638 stay blocked.

**Before you release CNC 3:** the flow is back, the head stays below 29 °C through a full day, and a die head cut at the end of that day measures good. If the repair takes longer, finish seat holes only while the head is below 29 °C.

The CNC 3 computer clock is 67 minutes ahead because it missed the change to winter time. I corrected for that; the manufacturer has to reset it.

The report with charts and details is `report.html` in this folder.
