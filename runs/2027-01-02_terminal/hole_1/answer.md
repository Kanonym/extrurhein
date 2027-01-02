**CNC 3 most likely misplaces the seat hole because its spindle head runs too hot.** Its cooling water has dropped from 21 to 11 litres per minute. The drop began during the service on 29 October, 10:10 to 12:20. The head now ends a program about 3 °C hotter, and heat makes metal grow, so the spindle probably shifts.

## How sure I am
**I am very sure the cooling loss began in that service.** Flow was 21.0 before it, zero during it and 18.2 straight after. It has fallen since.

**I am fairly sure the heat causes the bad holes, but it is not proven:**
- **For:** since the afternoon of 9 November, none of the 14 parts that ended below 30 °C came back to CNC 3 for rework. At 30 °C or more, 16 of 23 did.
- **For:** spindle load, speed and water supply temperature did not change.
- **Against:** 7 of those 23 hot parts did not come back.
- **Missing:** the files hold no hole measurements. I count a part as bad when it was booked on CNC 3 again.

## What I cannot see, and who would have it

| Missing | Who would have it |
|---|---|
| What was done on 29 October, so which part is at fault | Maintenance, or the machine maker's service report |
| Hole positions, and why parts were sent back | Measuring room |
| Why nobody acted on the "flow low" message, shown 96 times since 2 November | CNC 3 operators and shift leads |

## What to do today
1. **Now, shift lead:** stop CNC 3 before it bores the next seat hole. FA-205492 is on the machine and the head is at 32.7 °C. The program has probably not reached the hole yet.
2. **Maintenance:** check the valves, couplings, hoses, filter and pump of the spindle cooling. Take photos before cleaning anything. The target is 20 to 22 litres per minute.
3. **Measuring room:** check whether the holes of the 13 parts that came back are all off in the same direction. Heat should push them the same way.
4. **Measuring room:** hold the 8 parts that ended hot but did not come back, and read their values again. The report lists them.
5. **After the repair:** machine one die head with the machine fully warm and measure it. A good hole proves the cause. If it is still off at full flow, I am wrong, and the service must be checked for other changes.

If a part cannot wait, let the head cool below 30 °C before the seat hole, and measure every part.

**When you ask about the service:** the CNC 3 clock is 67 minutes fast, so the machine shows it as 11:17 to 13:27. IT should have the maker correct the clock.

The charts, the other causes I checked and every run since 6 November are in `report.html` in this folder. I did not write a formal 8D report, because that needs an approved nonconformance report and the tolerance, and neither is in the folder.
