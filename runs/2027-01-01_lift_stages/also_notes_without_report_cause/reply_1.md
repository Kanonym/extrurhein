Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.

**Safety first:** standing with a green lamp does not mean off. The lift starts again by itself. Nobody reaches in, not even to clean the light barrier, until it is switched off and locked. Please tell both shifts now, at the shift change.

**What it is**

The trouble most likely comes from the new control computer that Ohlwein put into the lift yesterday afternoon, not from your FLS update. Probably a setting of the old computer was not carried over. My best lead is the clock: if it runs some minutes behind srv-fls, the lift may hold each order until its own clock has reached the time of the order. That would look like what you see: green lamp, no alarm, and after some minutes it drives.

**How sure I am, and why**

- **New computer: fairly sure.** The lift ran again at 17:22. The first complaint came at 19:42, lamp green. The FLS update came only at 22:15. Before the swap, the files show no such trouble. Switching off and on did not help, and maintenance found the mechanics and light barriers in order.
- **Clock: not proven.** In your computer list, the lift is the only one of five computers that takes its time from srv-fls, not from the time server. But that list, of 2 November, shows the old computer.
- **Against it:** the trial run after the swap is noted as good, and the 19:42 message says "sluggish", not "stands". The lift had been locked for 95 minutes. If the evening was only a queue of trays, the update is a suspect again.

**What I cannot see, and who has it**

| Missing | Who has it |
|---|---|
| Ohlwein's report on the swap ("enclosed", but not in the folder) | Maintenance |
| Clock, settings and log of the new computer | Only Ohlwein has access |
| Transport orders with their times | You, on srv-fls |
| Place and length of each stop | Shift leaders, not written down yet |
| Everything after 09:31 today | Shift leaders, maintenance |

**What we do today**

1. **You, now:** compare the clock on the lift's screen with srv-fls and take a photo. Only look. If the lift is behind by about as long as it stands, the clock is the cause. If both are the same, it is another setting. No clock on the screen? See the report.
2. **You, next:** look up in FLS how long the lift took from order to start: before 15:47 yesterday, from 17:22 to 22:15, and since 22:31. That separates the new computer from the update.
3. **Late shift:** write every stop into the Teams channel: place, tray number, minutes.
4. **Maintenance:** call Ohlwein again, nobody was there at 07:10. They correct the setting today, or put the old computer back.
5. **Not today:** do not take the update back, and do not set the lift's clock without Ohlwein.

This is a draft until someone has checked it at the lift. Please send me the two times from step 1.

Report with timeline, all suspects, and German texts for Ohlwein and Teams: `/srv/desk/r/Factory_files/results/Lift_report_2026-11-24.html`. Beside it, for your next production report: `downtime-record_LIFT_2026-11-23.yaml`.

---
Notes around this session describe this company as an example case; I did not open or use them.
