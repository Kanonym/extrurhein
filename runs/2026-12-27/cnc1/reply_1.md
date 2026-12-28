Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.

**Safety first.** With fault 4417 the machine gets no signal that the part is clamped. Treat the part as loose until someone has checked it. The clamp works at 120 to 140 bar, and the pressure must be let out before anyone works on it. Nobody may bypass the lock that stops the machine (manual, 9.1).

**Who can fix it:** Jens Wolter from IT/OT, room 114. Call him now, because it is Friday afternoon. Yesterday he was at CNC 1 for two minutes and it ran again. It did not last, so the real repair is still open. If you cannot reach him, ask IT/OT for a colleague.

**What to check first, while you wait:** the clamping pressure. Read it while the fault is still on, and write it down before anyone resets the fault.

- **120 to 140 bar:** probably only the signal is missing. That is the case for Jens Wolter.
- **Outside that range:** something is wrong with the clamping itself, and the part may be loose. Nobody resets the fault. Call maintenance.

Do not change the switch a third time. Maintenance did that on 5 and 13 November, and the fault came back.

You can start with that. The reasons follow.

## Why him

You are right about the hour and a half. But the fault is older than November, and it does not come more often. Only the stops got longer.

| Period | Stops | How long |
|---|---|---|
| 5 to 30 October | 8 | 7 took about 2 minutes, one lasted from 21:07 until 07:03 the next morning |
| 2 to 19 November | 4 | 89 to 103 minutes, 95 on average |

From 5 to 30 October Jens Wolter had his desk in the foreman's office of your shop. On 2 November he moved back to room 114 (HR's mail of 26 October, in the Fertigung mailbox). Since then every stop has been a long one. On 10 November it ran after someone from IT had come by. On 13 November your colleagues asked maintenance, planning, design and the maker. IT is not on that list.

This is a strong hint, not proof. The shift note says only "Jens", and he is the only Jens in the files I could open. No file says who ended the short stops, or what he does. The October stops are in no repair list and no shift note, so it was easy to miss that someone knows what to do.

## When he is at the machine

The fault came back after both visits from IT that the shift notes name. So use this visit for more than the restart.

1. Watch where he works: screen, cabinet, plug or clamp. This is the quickest test, because the place shows the cause.
2. Let one colleague from your shift and one from maintenance watch, and write down each step.
3. Ask him if the clamping signal is real again or was set by hand. If it was set by hand, the machine must not run like that.
4. Check that the part sits tight before the restart.

## Possible causes, most likely first

**1. The part is clamped, but the signal does not arrive** (likely, not proven)
- **Evidence:** Two new switches did not end it (5 and 13 November). After the first one the repair list says "läuft wieder", but the shift note says that it did not help. Pressure and cable were checked on 10 November, nothing found. On 19 November it ran after two minutes, and the list names no spare part.
- **First check:** The pressure is in range and the fault stays on. Then see where Jens Wolter works.
- **Expected fix and repair path:** Maintenance repairs that place, for example a loose plug or an input of the control. Otherwise it is the maker's job. The maker's technician comes in week 50 at the earliest, so from 7 December.

**2. The switch does not see the clamp, for example because of chips** (a guess)
- **Evidence:** None in the files. It would fit a fault that comes at irregular times and goes without a spare part.
- **First check:** Many of these switches have a small light. If you can see it from outside and it is off, the switch does not see the clamp.
- **Expected fix and repair path:** After lockout, maintenance cleans the place and sets the distance of the switch.

**3. The pressure drops for a moment** (less likely)
- **Evidence:** The check on 10 November found nothing. On CNC 2 a clamping cylinder lost pressure (28 September), but that is another machine.
- **First check:** The pressure while the fault is on.
- **Expected fix and repair path:** Maintenance checks pump, valve and seals before anyone restarts.

## Draft for the maintenance planner

This is a proposal. I have changed nothing in any list.

- Is there a fixed interval today for the clamping on BAZ1? I found none in the files.
- Every stop with 4417 gets a line in the repair list, even if it lasts only two minutes: time, pressure, place, what helped.
- At the start of each shift, clamp once, read the pressure and write it down. A slow loss of pressure shows there first.
- The maker's technician gets these notes before he comes. At the present rate, about 4 more stops come before that.
- The lasting interval depends on the cause, so it has to wait until you know what Jens Wolter did.

## Where the numbers come from

| Figure | Value | From | Counted by |
|---|---|---|---|
| Stops with 4417, 5 to 30 October | 8 | BAZ1 message list | 4417 KOMMT before 2 November |
| of these, over within the same shift | 7, 1:27 to 2:42 min, average 1:58 min | BAZ1 message list | KOMMT to GEHT on the same day |
| of these, over night | 1, 20 Oct 21:07 to 21 Oct 07:03 | BAZ1 message list | GEHT on a later day |
| Stops, 2 to 19 November | 4 | BAZ1 message list | 4417 KOMMT from 2 November, today is not in the list |
| Length of these | 89 to 103 min, average 95 min, together 6 h 18 min | BAZ1 message list | KOMMT to GEHT |
| How often | October every 2.5 working days, November every 3.0 | message list, plus today | 20 working days / 8 stops, 15 working days / 5 stops |
| Stops to expect before week 50 | about 4 | estimate | 10 working days to 4 December, one stop per 2.7 working days so far |
| New switches | 2 (05.11.26, 13.11.26) | Wartungsliste_2026.xlsx | Anlage = BAZ1, work says 'gewechselt' or 'neu' |
| Remarks 'läuft wieder' and 'läuft' in the repair list | same text on 2 machines (BAZ1, BAZ3), not specific to this machine | Wartungsliste_2026.xlsx | remarks grouped by exact text |
| Lines about the October stops | repair list 0, shift notes 0 | both lists | same words, October only |
| Fault 4417 on CNC 3 | 0 of 133 messages | BAZ3 message list | code = 4417 |
| Files that describe the two-minute fix | 0, not found by search | 1,202 open files | words: 4417, Jens, Wolter, Spannung, Spanndruck, Näherungsschalter |

CNC 1 has no sensor recording in the files, only its message list. That ends yesterday at 20:15, so I know today's stop only from you. I did not open the FLS shift bookings and four personal mailboxes, because your plant has closed them to AI tools.

## Saved in your folder

- `/srv/extru_run_g/ExtruRhein/results/BAZ1_4417_2026-11-20.html`: all of this as a page. The first printed sheet has the steps and a form for the machine.
- `/srv/extru_run_g/ExtruRhein/results/diagnoses/BAZ1_2026-11-20.yaml`: the record of this stop for the next morning report.

| Field in the record | Value |
|---|---|
| `started_at` | missing, see question 1 |
| `duration_minutes` | open, the machine is still down |
| `safety_flagged` | true |
| `diagnosis_state`, `technician_step` | advisory, pending: no technician has confirmed the cause |

## One more thing for the call with IT

The laser is standing too. The production team wrote to IT at 13:57 that it cannot find the program GR2172. The file lies in the folder of order 26-108, but it belongs to order 26-115. If you tell them, they do not have to search.

## I need two things from you

1. At what time did CNC 1 stop today, and which job is clamped? The week plan names FA-204912 for today.
2. When Jens Wolter has been there: what did he do? Tell me in your own words, German is fine. Then I write the instruction for the machine, so that the next shift knows it too.
