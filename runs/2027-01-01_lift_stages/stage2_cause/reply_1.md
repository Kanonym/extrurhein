**Safety first.** Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment. With a green lamp the lift is not off. It starts by itself a few minutes later.

## What it is

Most likely the clock in the lift's new PC is about 4 minutes 10 seconds behind your order server (FLS). Every transport order has an earliest start time ("Start ab"), and the lift waits until its own clock shows it. So the tray is there, nothing is broken, the lamp is green, and the lift leaves 4 minutes late.

The root cause would then be yesterday's PC swap. Ohlwein set the clock by hand from the hall clock (service report, item 3). The old PC took its time from the FLS server (your computer list).

## How sure I am

- **It came with the new PC: practically certain.** All 138 orders finished since the swap were about 4 minutes late, from the first one at 17:05 on. Of the 1,177 orders before it, only five were that late, all from the red-lamp fault on 18 November.
- **It is the clock: very likely, not proven.** The extra wait is the same at all three places, whether an order was sent 45 seconds or 8 hours ahead. But nobody has read the lift's clock yet. A fixed waiting time set in the new PC would look the same.
- **It is not the FLS update at 22:15.** 54 orders were late before it. Nor is it the motor, the light barriers or the network. A trip still takes 1 minute, and the lift PC answers within 3 seconds.

## What I cannot see in these files

| Missing | Who has it |
|---|---|
| The lift PC's time, time source and log | Ohlwein, only they have access |
| How far the hall clock is off | Anyone in the hall |
| Whether the new PC may get its time from srv-fls | You in IT |
| Whether a fixed waiting time is set | Ohlwein |

## What to do today

1. **Now, you and maintenance:** compare the time on the lift's screen with srv-fls, from outside the lift. About 4 minutes behind: confirmed. Same time: I am wrong, then ask Ohlwein about a fixed waiting time. No time on the screen: check the hall clock. 3 to 5 minutes behind would fit.
2. **Before the shift change, shift leaders:** tell both shifts that the lift starts by itself, 4 minutes late. Nobody reaches in. No more restarts or cleaning. Plan 4 extra minutes per tray change.
3. **Then, you or maintenance:** call Ohlwein again. The lift must take its time from srv-fls again, not be set by hand. Check in IT that the new PC is allowed to. Lock the lift before the fix, because waiting orders can start at once.
4. **After the fix, you:** check in FLS that "Fertig gemeldet" is again about 1 minute after "Start ab".

Leave the FLS update in place. Do not shift the start times in FLS either: once the clock is right, the lift would come 4 minutes too early.

The report has the evidence, a chart, the lost time and German texts for Ohlwein and the shift: `/srv/desk/o/Factory_files/results/Lift_report_2026-11-24.html`. Next to it is a downtime record for the production report.

**What do the two clocks show?**

---
This session's background also lists notes that call ExtruRhein an example case. I saw only that list, opened none of them and used nothing from it.
