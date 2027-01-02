The report is finished, and here is my answer.

**Do this first:** WK-4639 is on CNC 3 now with the spindle head at about 32.6 °C. Stop it before the seat hole is cut, or it will very likely fail too.

## What it is
CNC 3's spindle head runs too hot, and that moves the hole in Y. The cause is most likely a wrong filter in the spindle cooling.

1. **Filter:** the manual asks for 25 µm. Purchasing could not get that until January and bought a 10 µm one. It was issued to Maintenance on 29 October, the day the cooling unit was serviced.
2. **Coolant flow:** it dropped from 21.0 to 18.2 l/min during that service and is now about 11. The manual's minimum is 16.
3. **Hole position:** the control does not use the measured head temperature, so it does not correct for the extra heat. The error began growing right after the service and first passed the limit on 9 November.

## How sure I am
- **Heat moves the hole: very sure.** Since 9 November, 19 of 25 measurements failed when the head was at 30 °C or more. Below 30 °C, none of 13 failed.
- **The lost coolant flow causes the heat: very sure.** Both changed from the service on, and the coolant still arrives at 20 °C.
- **The filter caused the lost flow: about 90 %, my judgement.** Nobody wrote down which filter was fitted. A valve, air or the pump could also do it.
- **It is not the steel:** 8 of 14 parts failed from the new lot and 5 of 9 from the old one.
- **It is not the new colleague or the late shift:** the drift began before the colleague worked alone, and the late shift simply runs with a hotter head.

## What I cannot see, and who has it
- **Which filter is fitted, the reading on its pressure gauge, and what else was done at the service:** Maintenance ("Ha" in the maintenance list).
- **How soon a 25 µm filter can come:** Purchasing and the machine manufacturer.
- **Whether the blocked heads may be reworked a third time:** Engineering and Quality.

## What we do today
1. **Maintenance:** read the gauge on the filter housing and check the filter's part number. This settles the open point.
2. **Purchasing:** ask the manufacturer for a 25 µm filter, and whether the spare 10 µm one may run for a few days. A fresh one gave about 18 l/min, but fell below 16 two working days later.
3. **Shift lead:** until the flow is back, finish seat holes only first thing in the early shift, with the head below 29 °C. All 10 finished that cool since 9 November were good. This applies to reworks too.
4. **Quality:** expect WK-4488 to fail again this afternoon, because it was reworked hot. DH-3370 will probably pass.
5. **Sales:** do not confirm the 3 December test run for 26-111 yet. It is waiting for WK-4486, which is still blocked after two reworks.

CNC 3's computer clock is also about an hour ahead, because it never changed to winter time. I corrected for that.

The evidence, all parts and the steps to stop this coming back are in `report.html` in this folder.
