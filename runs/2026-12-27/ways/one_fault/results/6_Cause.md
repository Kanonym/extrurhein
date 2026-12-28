# The cause, on one page

For whoever has this fault next. Written on 20 November 2026.

**Look here first.** All holes off in Y, the same way? Check the spindle cooling: flow 20 to 24 l/min (AI_022 in the log), the gauge on the filter housing, a 25 µm filter. Only Maintenance opens the housing: unit off, locked, without pressure. Holes off in all directions, with load peaks? Check the steel, as in 2024.

- **Fault:** The seat hole of parts from CNC 3 is more than 0.025 mm off, always in plus Y. 13 bad parts.
- **From when to when:** From 9 November 2026, the first bad part, until now. The wrong filter is still in.
- **Cause:** At the yearly service on 29 October a 10 µm filter went into the spindle cooling. The manual asks for 25 µm. The fine filter clogs, too little cooling flows, the spindle head gets warmer than the control assumes, and the hole moves.
- **How we know:** Kö read the gauge on the filter housing: at its upper end. Filter type: FLT-4711-10, 10 µm. The log fits: 21 l/min before the service, 18 after, 11 now. Bad holes with the head below 30 °C: 0 of 33, above: 19 of 26.
- **Not proven yet:** That the holes are right again with 25 µm. Once it is in, check the flow and a hole cut late in the day.
- **What we did:** WK-4639 stopped. Until the 25 µm filter comes, in January or sooner, seat holes are cut first thing in the morning. All 8 finished before 9:00 since 9 November were good.
- **What we suspected first, and why it was wrong:** The steel, because of 2024. But two lots were hit, and the same steel is good on CNC 1. Then the new colleague. But the holes began to drift before the colleague came. Message 7041 showed the low flow from 2 November on, but it clears itself and looked harmless.
- **Who knows it:** Kö, Maintenance (filter). S. Berger, quality manager (parts).
- **Days from the first bad part to this page:** 11. In 2024 it was 45.
