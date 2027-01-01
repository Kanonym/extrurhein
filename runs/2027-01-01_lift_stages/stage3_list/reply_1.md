The list is ready: 1,317 transports, one line each, with what every file says. I corrected nothing.

**Look first at the clock of the lift's new PC.** Since yesterday's PC change it is 4 min 10 s behind your server and the PCs at the laser, bending press and welding place. The lift starts a trip only when its own clock reaches the start time from your server (handbook 3.2). So every trip now starts more than 4 minutes late, with a green lamp and no fault.

**Tell the hall now:** a lift that stands with a green lamp is only waiting, and it starts again by itself. Maintenance checked it today, but the lift log shows no hand or service mode. Please ask how it was secured.

What to do, in this order:
1. Compare the hall clock with your server time. The technician set the new PC by the hall clock.
2. Check whether the lift PC can get its time from `srv-fls`. Your computer list says the old PC did.
3. Ask Ohlwein to set the clock and switch on the time sync. Only they have access. Keep people away from the lift meanwhile, because waiting trips can start at once.

Last night's server update is not the cause: 54 trips were already late before it.

**DECISION REQUIRED: APPROVE OR REJECT**

To put the files side by side, I read these as the same:

| No. | Rule | Touches |
|---|---|---|
| 1 | Transport `TA-47011` = `ID=47011` | all 1,317 |
| 2 | Tray `K109` = `109` | all 1,317 |
| 3 | Tray `0109` = `109` | all 1,317 |
| 4 | `LASER1` = `ST01`, `KANT2` = `ST02`, `SCHWEISS1` = `ST03`, `PUFFER` = shelf | all 1,317 |
| 5 | Workplace lines have no transport number: matched by place, tray, sequence | 3,288 lines |
| 6 | Lift time since the PC change + 4:10 = server time | 140 transports |

I found no exception, but no file states rules 4 and 5. With a yes, the lines in 1 to 5 count as joined, and 6 adds a column with the shifted time. With a no, they stay marked as proposed. The original values stay either way. Please answer per number, and tell me which name to record.

**What fits:** number, tray, places and start time are the same in server list and lift log, for all transports. Every workplace line finds its transport. Four files agree on the fault of 18 November (E-117).

**What does not fit:** the lift's clock, for 140 transports since yesterday 17:05. Your computer list still shows the old lift PC. Your server marked none of the 138 late trips since then as `ueberfaellig`.

**What I cannot match:**

| What | Missing file |
|---|---|
| Production order of each transport (only derived, rule 5) | FLS list: production order per tray |
| Time settings of the old and new lift PC | Ohlwein's settings backup of yesterday |
| TA-49636 and TA-49637, not finished yet | New export of server list and lift log |
| 3 workplace lines (lift program off), 5 test trips by hand | None, nothing more was recorded |

Both files are in `/srv/desk/l/Factory_files/results/`: `Lift_transports_16-24_Nov_2026.xlsx` (list) and `Lift_report_24_Nov_2026.html` (details).

---
My surroundings (an account memory summary and a list of project files) mention a case with this company's name; I did not open or use any of it.
