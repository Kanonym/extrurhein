**Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.** A green lamp does not mean off: the lift starts again by itself, without warning. Nobody reaches in or cleans a light barrier while it waits.

### What it is

Most likely the clock in the lift's new control PC. The manufacturer, Ohlwein, swapped the PC yesterday, 15:42 to 17:20, and set the time by hand, from the hall clock. Your computer list says the old PC took its time from the order server, srv-fls. If the new clock is minutes behind, a fresh FLS order looks as if it were for later. The lift waits until its own clock gets there, then drives. To the lift this is normal: green lamp, no alarm.

### How sure I am, and why

- **The PC swap started it: high.** The first complaint came at 19:42, 2 h 22 min after the swap. I found no stop with a green lamp before it.
- **The clock is the reason: medium.** It also explains why switching off and on did not help (a PC keeps its clock), and why Ohlwein's test was fine: it ran in manual mode, without FLS orders. But nobody has read the lift's clock, and no file says how the lift uses the order time.
- **Very unlikely: the FLS update.** It came 2 h 33 min after the first complaint.
- **Unlikely: light barriers and mechanics.** They were checked and found in order.

### What I cannot see, and who has it

| Missing | Who has it |
|---|---|
| What the lift's clock shows | Its screen, or Ohlwein |
| The lift's log and its old settings | Only Ohlwein |
| FLS order times since Monday, also to clear the update for good | You, on srv-fls |
| How long each stop lasts (nobody timed one) | Shift leaders |
| Anything after 09:31 today | You and the shift leaders |

### What we do today

1. **Now, about 5 minutes:** read three clocks at the same moment: the lift's screen (from outside the lift area), srv-fls and the hall clock. Lift behind by minutes: almost certainly the clock. Equal or ahead: my explanation is wrong, and the other settings of the new PC are next.
2. **At the next stops:** note the order time in FLS and when the lift starts. No wait should be longer than the gap between the clocks.
3. **Call Ohlwein again.** Only they have access to the PC. They should make srv-fls the time source again, not just set the clock. Please check that your network lets this through. No help today? Then Maintenance decides about manual mode.
4. **Clear the lift area before the clock is changed.** Waiting orders can start at once. Then test in automatic mode and watch one full shift.

Please do not roll back the update or change the clock of srv-fls. The other PCs share its time.

**Please send me the three clock times.** Then I can confirm the clock or drop it.

Report with a German message to Ohlwein, and beside it the downtime record (not confirmed yet): `/srv/desk/m/Factory_files/results/Lift_PLB-21-0447_diagnosis_2026-11-24.html`

---
This chat's memory index, project file names and a folder name show this company as an example case; I did not open or use any of it.
