**Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.** The lift looks stopped, but it starts again by itself. Nobody should reach for a tray while it stands.

## What it is
Most likely, the clock of the lift's new control PC is about 4 minutes slow. The manufacturer, Ohlwein, swapped this PC on Monday between 15:42 and 17:20, and the technician set the time by hand from the hall clock.

Every order from FLS, your order system, has a planned start time. The lift waits until its own clock shows that time. For the lift nothing is wrong, so the lamp is green and there is no alarm.

## How sure I am
- **Certain: the delay began with the PC swap.** Before it, a drive was done about 1 minute after its planned start. Since then it takes about 5 minutes, on all 138 finished drives.
- **Very sure: the lift is waiting, not slow.** The extra time is always about 4:10 min, on every route. Drives directly after each other are as fast as before.
- **High, but not proven: the clock is the reason.** Your computer list says the lift took its time from srv-fls, but the new PC was set by hand. Nobody has compared the clocks yet. A start delay set in the new lift software would look the same in these files.
- **Not the cause: last night's FLS update.** It came about five hours after the first late drive. Restarting the lift and cleaning the sensor changed nothing either.

## What I cannot see, and who has it
- **The time on the lift PC now:** anyone at the lift screen, if it shows the time; otherwise Ohlwein.
- **The lift's own log and settings, and whether the new PC takes its time from srv-fls:** Ohlwein.
- **Whether your network lets the lift PC get the time from srv-fls:** IT/OT. The service report says only the FLS connection is open.
- **Whether the hall clock is slow:** anyone in the hall with a phone.

## What to do today
1. **Compare the clocks.** Read the lift screen and PC-LASER-1 at the same moment. I expect the lift to be about 4:10 min behind.
2. **If it is behind, call Ohlwein again.** Only they have access to this PC. Say: "Since your PC swap the lift clock is slow. Please correct it and take the time from srv-fls again."
3. **If the clock is right, I am wrong about the clock.** Then ask Ohlwein what start delay or other setting is different on the new PC.
4. **Correct the clock only with the lift stopped and nobody near it.** Waiting orders may start at once.
5. **Check the next ten drives.** They should be done about 1 minute after the planned start. Restart the PC once and check again.

Until then, tell the shifts that every tray comes about 4 minutes late. Do not change the time on srv-fls, and do not undo the FLS update.

The charts, the other causes I checked and the effect on production are in `report.html` in this folder.
