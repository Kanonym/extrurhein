**Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.** The lift stands still, but it is on and starts by itself. Nobody should reach in.

## What it is

Root cause: **the clock of the lift's control PC (Steuerungs-PC) is 4 minutes 10 seconds slow**, since work on that PC on Monday between 15:49 and 17:00.

The order computer gives every order a start time. The lift sets off only when its own clock reaches it (manual 3.2). So a tray now waits about 5 minutes instead of 1. For the lift this is normal waiting: green lamp, no alarm. The panel shows it only after the service login.

## How sure I am, and why

- **The lift waits for a clock that is 4:10 behind the order computer's: proven in the log.** The manual's rules explain all 1,316 trips. The last order before Monday's work fits, the first one after it is 4:10 off.
- **The wrong clock is the lift's, not the order computer's: very likely.** In the log each station has two quiet half hours a day, which I take for breaks. Since Monday evening people come back from them 2 to 3 minutes too early. Add 4:10, and it fits again.
- **Why: not known.** My guess: the time server comparison (manual 8.4) got lost on Monday.

Ruled out by the log: faults, drive, network, blocked stations. This morning's restart changed nothing.

## What I cannot see, and who would have it

| What | Who |
|---|---|
| Real time on the order computer | You |
| Real time and time server setting on the lift's PC | Whoever copied these logs (that needs the service password) |
| What was done on Monday | Service report: your maintenance or the maker, Ohlwein |

## What to do today

1. Tell everyone at the lift: it waits and starts by itself. No more restarts.
2. Compare both clocks with a phone. Without the service password: when the lift sets off for a waiting tray, its own clock is on a full or half minute. If your phone then shows about 10 or 40 seconds, the lift's clock is slow.
3. If so, whoever has the service password sets the clock and switches on the time server comparison. Ask Ohlwein for the steps. Use service mode and keep everyone away: waiting orders start at once after it.
4. Check that trays on ST02 and ST03 are fetched after about 1 minute again.
5. Ask for the report on Monday's work.

Please do not shift the order computer's times to make up for it. If nobody with the password can come today, the lift keeps working, 4:10 late on every trip.

**What do the two clocks show, and who read them?** Until then the diagnosis is not confirmed.

Details, and a draft check that your maintenance planner would have to approve: `/srv/desk/g/Factory_files/results/Lift_diagnosis_2026-11-24.html`. The downtime record for the production report is beside it.

---
This session's background notes mention an example case for this plugin at a made-up company; I did not open or use them.
