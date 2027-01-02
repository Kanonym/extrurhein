**Safety first.** Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment. When the lift stands with a green lamp, it is not off. It starts again by itself, so nobody reaches in, cleans a sensor or takes a tray out.

### What it is

Most likely the clock of the lift's new control computer runs some minutes behind the clock of the order computer (FLS). The lift then takes a new order as "not due yet" and waits until its own clock gets there. From its side nothing is wrong, so the lamp stays green. **This is not proven:** no file shows the two clocks. One look at both shows whether I am right.

### How sure, and why

- **Fairly sure: it came with the new control computer on Monday (15:42 to 17:20).** The chat mentions no such stop in the week before, and four since, the first at 19:42 that evening.
- **Likely, not proven: it is the clock.** The manufacturer, Ohlwein, set it by the hall clock. The new computer can reach only the FLS, so no time server corrects it. The test was five trips in manual mode, not on orders from the FLS. That the lift looks at the time in an order is my assumption.
- **Also possible:** a setting that was not loaded back, or orders that reach the lift late. From outside, both look the same as a wrong clock.
- **Unlikely:** the light barrier (cleaned again at 08:41, the lift stood again at 09:31), motor and chain (in order), or the new colleague at the laser (also new since Monday, but both shifts report it and the bending press waits too).

### What I cannot see, and who has it

| Missing | Who has it |
|---|---|
| Time on both computers at the same moment | Maintenance at the lift, you at the FLS |
| What the lift was waiting for: its own log | On the lift's computer, or Ohlwein |
| When each order was sent: FLS log, firewall log | You in IT |
| Which settings came back, how it uses order times | Ohlwein |
| Length of each stop, everything after 09:31 today | Shift leaders |

### What to do today

1. **Now, five minutes:** read both clocks at the same moment, with seconds. Change nothing yet.
2. **At the shift change:** tell the late shift not to reach in, and to note start, end and place of each stop.
3. **Save** the lift's log and settings and the FLS order log before anyone changes anything.
4. **Call Ohlwein again.** Nobody answered at 07:10, and the files show no call back.
5. **If the lift is behind by about as long as the stops last,** that is the cause. With Ohlwein's yes, maintenance secures the lift and sets its clock to FLS time. Test with real orders from the FLS. Then give both computers the same time source, or it comes back.
6. **If the clocks agree, or the lift is ahead,** my explanation does not hold. The report says how to go on.

**Please send me the two clock readings,** and both logs if you get them.

Details: `results/Lift_diagnosis_2026-11-24.docx`, with questions for Ohlwein and a note for the late shift in German. For the next production report: `results/Lift_downtime_record_2026-11-23.yaml`, cause marked as not confirmed.

---
My session's background (memory list, file and folder names) mentions ExtruRhein as an example case. I did not open or use it.
