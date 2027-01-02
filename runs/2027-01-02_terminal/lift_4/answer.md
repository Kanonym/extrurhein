The report is finished and checked, so here is my answer.

**Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.** When the lift "stands", it is still in automatic mode and drives off by itself. Nobody should reach in or clean a light barrier then.

## What it is
**The lift's clock is 4 minutes 10 seconds slow.** Each transport order has a planned start time, and the lift waits until its own clock shows that time. So every trip starts at least 4:10 late. For the lift this is normal waiting, so the lamp stays green and there is no alarm.

The error came with the new control PC that the manufacturer, Ohlwein, installed on Monday afternoon. Their report says the time was set by the hall clock.

## How sure I am
- **The slow clock causes the stops: very sure.** The order system (FLS) and all three machines show the same 4:10. The lift manual describes this waiting rule. A finished tray now typically waits 5:34 minutes, before it was 1:26.
- **It came with the PC swap: very sure.** The clock was still right at 15:48 on Monday, and 4:10 slow at the first order afterwards, at 17:05.
- **Automatic time sync is off: fairly sure.** Your computer list says the lift gets its time from `srv-fls`, but the manual says sync is off by default. Nobody has checked the setting yet.
- **It is not last night's FLS update.** That came at 22:15, after 54 late trips. Light barriers, motor and network also look fine in the data.

## What I cannot see

| Missing | Who would have it |
|---|---|
| Time and sync settings on the lift PC | Ohlwein (service password) |
| Whether the hall clock is slow | Anyone in the hall, with a phone |
| Whether the lift PC can reach `srv-fls` for the time | Your network or firewall colleagues |

## What to do today
1. **Confirm it:** note the "Start ab" time of the next order in FLS. If no other trip is waiting, the lift should start 4:10 later by your PC clock.
2. **Call Ohlwein again** and ask: "Set the control PC to our server time and switch on time sync with `srv-fls` (manual 8.4)." Setting only the time is not enough, because the clock can drift again.
3. **Check the network:** make sure the lift PC can get the time from `srv-fls`. Ohlwein's report says only the connection to FLS is open.
4. **Correct the clock safely:** put the lift in service mode with nobody near it. Waiting orders can become due at once, and it may drive immediately.
5. **Until then, tell both shifts** that the lift will come, about 4 minutes late. Do not roll back the FLS update or change the clock on `srv-fls`.

If Ohlwein cannot help today, ask whoever looks after FLS if it can send the lift's start times 4:10 earlier. I cannot see if that is possible. It must be undone at the moment the clock is corrected.

The charts, the other causes I checked and how to prevent this are in `report.html` in this folder.
