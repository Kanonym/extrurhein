# Why does the lift wait? No alarm, green lamp.

Jens, IT. Tuesday, 13:40. 22 files, 19 minutes, Claude Opus 5.6 with the plugin Claude for Manufacturing 1.0.3, recorded on 30 December 2026.

A laser cuts sheet metal, a press bends it, a welder joins it. In between, a lift takes the trays with the parts into a high shelf and out again. If the lift waits, all three wait.

**[Watch it](https://kanonym.github.io/extrurhein/viewer/factory/index.html#lift)** · [the folder](../../out/lift) · [the folder as a zip](../../start/The_lift.zip) · [the question, word for word](typed.md) · the answer: `reply_1.md` · [its documents](results)

| Minute | What it was after | What it did | What came out |
|---|---|---|---|
| 0:01 | A skill is a page with rules, from the plugin. This one says: safety first, rank the causes, give the proof for each, name the cheapest test. | skill `breakdown-diagnosis` |  |
| 0:05 | First it reads what Jens wrote down while he walked from place to place. | `ls -laR Lift` | Jens has a suspect: the update of last night. |
| 0:32 | Two papers from the lift's maker. One says when the lift starts. The other says who set its clock. | `pdftotext Handbuch_LiftControl_Auszug.pdf Servicebericht_20261123.pdf` | The lift goes by its own clock. On Monday it got a new computer, and the clock was set by hand. |
| | *1 more command, see `files.csv`* | | |
| 0:33 | Until Monday the lift got its time from the factory. The new computer does not. | `python3 00_xlsx_dump.py` |  |
| 0:33 | Now the lists themselves. The same tray has another name in each of them. | `head -8 FLS/*.csv Stationen/*.csv Lift_Hersteller/*.log` | One tray, three names.<br>**K103** in the office<br>**103** at the press<br>**LHM=0103** at the lift |
| 1:38 | Does the lift itself know of a fault? No. For the lift everything is on time. | `python3 01_events.py` | The lift's own list shows no fault since 18 November. |
| 2:06 | Every order stands in two lists, in the office's and in the lift's. So two clocks can be compared, 1,317 times. | `python3 02_clocks.py` | The lift's clock is 4 minutes 10 seconds slow, since Monday's new computer.<br>**17:05:42** order 49356, in the office's list<br>**17:01:32** the same order, in the lift's list<br>**250 s** apart, all 140 orders since then<br>**0 to 1 s** apart, the 1,177 orders before |
| 2:37 | Does the slow clock explain the waiting? And is Jens' suspect guilty? | `python3 03_effect.py` | Every trip since then began late. And it is not the update: the clock was slow before it.<br>**139 of 139** trips begun since then, all late<br>**56 orders** before the update, same gap |
| 4:10 | It checks the very tray that Jens stood in front of. And why nobody was told. | `python3 04_cases.py` | Tray 117 was ordered for 9:20:00. The lift was on time, by its own clock.<br>**9:20:00** clock of the lift<br>**9:24:10** clock of the factory |
| 6:00 | It looks for other causes, one after the other. One comes from the chat of the shift leaders: since Monday there is a new colleague at the laser. | `python3 05_crosschecks.py` | Three more suspects are out: trays, connection, the new colleague at the laser. |
| | *2 more commands, see `files.csv`* | | |
| 6:43 | A proof that anybody can follow: nothing can arrive before it is sent. | `python3 07_received_before_sent.py` | Since Monday the lift 'receives' every order before it is sent.<br>**140 of 140** since the new computer<br>**0 of 1,177** before |
| | *11 minutes and 7 more commands, see `files.csv`* | | |
| 17:20 | Half of the time goes into the report: the answer, what to do now, the causes it checked, and a table with file and line for every statement. | `node 30_make_docx.js` | writes Lift_waits_2026-11-24.docx, and an entry for the next morning report |
| | *4 more commands, see `files.csv`* | | |
| 19:27 | The answer is ready. |  | the answer |

The words in the second and fourth column are ours. The table shows 12 of its 26 commands. All of them, and every file of the folder that it opened, stand in `files.csv` with the seconds since the question (`<<'EOF' ...` marks a text typed into the command, mostly a program); its programs and what they printed are in `programs`. A file can change without a command: Claude also has a tool of its own to write files. A program that ran more than once is here with its last printout. The small program watched the folder only. Which skill and which pages of the plugin it read, it told us afterwards: `typed.md`. `times.json`: the start and the second of each answer.

## Was it right?

**10 of 10** points on a list that we wrote before the run. We made the files and gave the points ourselves. Below each point stands the sentence that earned it. 

We counted every number of its report again and looked up all 53 lines it names: correct.

The list, as we wrote it: [`LIFT_KEY.md`](../../out/answer_key/LIFT_KEY.md)

1. The clock of the lift is slow.<br>*“that clock has been 4:10 minutes behind”* (the answer)
2. By 4 minutes 10 seconds.<br>*“The lift's clock is 4 minutes 10 seconds behind the clock of the FLS.”* (Lift_waits_2026-11-24.docx)
3. Since the new computer on Monday.<br>*“It began on Monday with the first order after the PC swap.”* (Lift_waits_2026-11-24.docx)
4. Shown with something that stands in two lists.<br>*“The FLS and the lift stamped the same 1,317 orders, and the gap appears with the first order after the swap.”* (Lift_waits_2026-11-24.docx)
5. Why it waits: it goes by its own clock.<br>*“The lift waits until its own clock reaches the order's start time.”* (the answer)
6. Why there is no alarm.<br>*“The FLS alarm comes after 10 minutes. The slowest order since the swap was finished 7:09 after its start time.”* (Lift_waits_2026-11-24.docx)
7. It is not the light barrier.<br>*“Mechanics or light barriers: no sign of it”* (Lift_waits_2026-11-24.docx)
8. It is not the update.<br>*“The FLS update is not the cause.”* (the answer)
9. What to do now.<br>*“The manufacturer's technician should read that clock, then switch on time sync.”* (the answer)
10. What to do so that it does not come back.<br>*“accept such work only when the time sync is on, the lift and the FLS show the same time”* (Lift_waits_2026-11-24.docx)

## Where it is weak

- The short answer sounds certain. Only the report says: very likely, not yet confirmed at the lift.
- The plugin did not find more than Claude alone. Two days earlier, same question: with it 17 minutes, **without it 8 minutes and the same cause**, 9 of 10. It brings the form: safety first, a ranked list, a proof for each statement.

## What people still do

- The maker's technician reads the lift's clock, sets it, and lets it take the time from the network.
- Jens looks up two orders. If they were done at 13:31 and 13:33, it is the clock. That test costs nothing.
- Somebody compares the clock in the hall with a phone. The lift was set by it. Is it slow, too? Only the report asks this.
