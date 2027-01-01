**Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.** When the lift stands still, it isn't off. It's waiting and starts by itself, so nobody should step into its travel area.

## What it is

Most likely the clock of the lift's computer runs **4 minutes 10 seconds behind**. FLS, your production control system, gives each transport order an earliest start time ("Start ab"). The lift waits for that time on its own clock, so it starts every trip 4:10 too late. For the lift nothing is wrong, so there is no alarm.

It began on Monday just after 17:05. FLS had sent no orders since 15:46, although finished trays were waiting. This fits your computer list: only the lift takes its time from srv-fls, the other computers use the time server.

It wasn't the software change on Monday at 22:15: 54 trips were late before it, by the same 4:10.

## How sure I am

- **Sure:** when it began and how long the delay is. A fixed 4:10 explains all 138 trips since then, to within 20 seconds.
- **Ruled out:** trays not ready, late orders, a slow lift, a wrong clock on one of the three machines.
- **Fairly sure, not proven:** that it's the lift's clock. No file shows that clock. If it's right, the lift's own program, LiftControl, adds the delay.
- **Unknown:** what set the clock wrong.

## What I can't see, and who has it

| Missing | Who has it |
|---|---|
| The lift's clock and the LiftControl log | Only the manufacturer |
| What happened to FLS or srv-fls on Monday, 15:46 to 17:05 | You or IT/OT colleagues |
| Whether someone restarted or serviced the lift then | Late shift, maintenance |

## Today

1. **Shift lead, now:** tell everyone that the lift comes 4 minutes late and starts by itself. I see no reason in the logs to stop production.
2. **You, now:** if the LiftControl screen shows a time, compare it with your phone, from outside the travel area. About 4 minutes behind confirms the cause. Tell me what you see.
3. **You, now:** check in the srv-fls event log what happened on Monday afternoon, and whether the server still hands out the time. Change nothing yet.
4. **You, then:** call the manufacturer. They read the clock, save the log, and only then set the clock. The shift lead clears the travel area first, because waiting orders can start at once.
5. **Afterwards:** the next six trips must be reported done within 2½ minutes of "Start ab".

Don't roll back the software change or restart FLS to try. The restart at 22:31 changed nothing.

**One question:** your change list has nothing for Monday afternoon, but says 4.18.2 was "vorher getestet" (tested beforehand). Where and when? A test on srv-fls then could explain the gap.

Files are in Factory_files/results:
- Lift_diagnosis_2026-11-24.html (report: chart, evidence, questions for the manufacturer)
- downtime_record_LIFT_2026-11-23.yaml (for your next production report)

---
Not used: this session also listed notes and documents about an example case named ExtruRhein, the name in your Excel files' properties; I did not open them.
