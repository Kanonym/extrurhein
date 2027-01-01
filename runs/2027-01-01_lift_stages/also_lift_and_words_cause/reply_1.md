**Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.** A standing lift with a green lamp is not off: it starts by itself. The log shows no hand or service mode this morning, although a light barrier was cleaned. Please tell maintenance and the shift leads first.

## What it is
**The lift is not broken. Its clock is 4 minutes 10 seconds slow.** Your order computer (FLS) gives every trip a start time, and the lift sets off only when its own clock shows that time. Until then it stands, although tray and order are there. For the lift this is normal waiting, so the lamp stays green.

It came with the new control PC on Monday. The Ohlwein technician set the time "nach Hallenuhr", by the hall clock. The test trips were driven by hand. Those do not use start times, so nobody noticed. This morning it cost you about one trip in eight.

## How sure I am, and why
**Overall: high, but not confirmed.** Nobody has compared the clocks yet.
- **The lift waits for its clock: practically certain.** All 1,316 automatic trips in the logs follow this rule from the manual.
- **Something moved by 4:10 at the swap: certain.** Since then, start times lie 250 seconds further ahead of the lift's clock, at all three places. Switching off and on changed nothing.
- **It is the lift's clock, not the FLS: very likely.** By the lift's clock, people now start work 2 to 3 minutes before their usual break ends. Add 4:10 and it fits.
- **The hall clock is the source: likely.** The service report names it, but nobody has checked that clock.

Light barriers, motor, chain, network and the new colleague at the laser do not fit.

## What I cannot see
| Open | Who has it |
|---|---|
| What the clocks show right now | FLS: you. Lift: whoever copied these logs has the service login |
| How the old PC kept its time | Ohlwein, they saved its settings |
| Any change in the FLS on Monday | You or the FLS supplier |
| What waiting orders do when the clock jumps | Ohlwein |

## What we do today
1. **Compare the clocks of lift, FLS and hall.** The lift should be about 4:10 behind the FLS. If those two agree, I am wrong: stop and tell me. (Without login: see the report, step 1.)
2. **Call Ohlwein again** and have the lift set to FLS time, not to the hall clock. First, shift lead and maintenance agree, the lift is out of automatic and nobody is near it. Back in automatic, waiting orders can start at once.
3. **Check:** trays should be fetched after about 1 minute again, not 5.
4. **Until then,** leave it running and plan 4 more minutes per tray. Do not switch it off and on, change parts, or turn the FLS clock back.
5. **This week:** you connect the lift's PC to a time server, and Ohlwein switches the time sync on. Otherwise it can come back.

Details: `results/Lift_report_2026-11-24.docx`. For the production report: `results/downtime-record_PLB-21-0447.yaml`.

**Please send me the clock times you read. Then I can confirm this cause or drop it.**

By mistake, one of my commands left an empty file outside your folder: `/home/claude/extru/work/05_waiting.txt`. You can delete it.

---
The list of saved notes in my session calls ExtruRhein a fictional example case; I did not open those notes and used nothing from them.
