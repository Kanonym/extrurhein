# How did Monday go in sheet metal?

The factory manager. Tuesday, 6:15. 10 files, 27 minutes, Claude Opus 5.6 with the plugin Claude for Manufacturing 1.0.3, recorded on 30 December 2026.

The sheet metal shop: one laser, one press, one welder, 105 jobs on a day. Every morning at 6:45 the factory manager goes round and wants to know what held them up.

**[Watch it](https://kanonym.github.io/extrurhein/viewer/factory/index.html#morning)** · [the folder](../../out/cases/morning) · [the folder as a zip](../../start/Sheet_metal_Monday.zip) · [the question, word for word](typed.md) · the answer: `reply_1.md` · [its documents](results)

| Minute | What it was after | What it did | What came out |
|---|---|---|---|
| 0:01 | A skill is a page with rules, from the plugin. This one says: first, how old is the data? Rank the stops twice, by minutes and by number. Never fill a gap with a guess. | skill `daily-production-report` |  |
| | *1 more command, see `files.csv`* | | |
| 0:16 | What the computers saved last night. In the last column should be the reason. | `cat FLS/Stillstaende_KW4*.csv Schichtchat/*.txt` |  |
| 0:24 | Same laser, same order, same drawing. Both lists write them differently. | reads `Tagesplan, Termine, Wartungsliste, Maschinenstundensaetze (Excel)` | Plan and computer use other names for the same things. It asks the factory manager to confirm the pairs.<br>**Laser 1** in the plan<br>**LASER1** in the computer<br>**GR 2138** in the plan<br>**GR-2138** in the computer |
| | *5 minutes and 4 more commands, see `files.csv`* | | |
| 5:16 | It ranks the stops twice. By minutes, two things weigh the same. By number, one stands out. | `python3 01_day.py` | 24 short stops, and nobody typed a reason.<br>**241 min** 24 short stops<br>**229 min** lift closed, 3 stops |
| 5:45 | What do the 24 stops have in common? They all begin after the lift got its new computer. | `python3 02_lift.py` | Since the lift's new computer every change of trays takes almost twice as long.<br>**5.6 min** before, on average<br>**10 min** after |
| 6:13 | Was Monday worse than other days? And which lines cannot be trusted? | `python3 03_last_week.py` | 11 rejected covers at the press, all before 10 o'clock. |
| 8:48 | Twelve jobs are open. Two orders cannot wait. | `python3 04_urgent_orders.py` | Two orders are needed today. If they go first, both are welded by about 8:40. |
| | *18 minutes and 15 more commands, see `files.csv`* | | |
| 26:47 | It runs all its programs once more. One writes the report: two pages, what to decide on the first, a table with file and line for every statement on the second. The last one checks that table. | `./run_all.sh` | writes Morning_report_sheet_metal_2026-11-23.pdf |
| | *1 more command, see `files.csv`* | | |
| 27:09 | The answer is ready, three minutes before the round. |  | the answer |

The words in the second and fourth column are ours. The table shows 6 of its 27 commands. All of them, and every file of the folder that it opened, stand in `files.csv` with the seconds since the question (`<<'EOF' ...` marks a text typed into the command, mostly a program); its programs and what they printed are in `programs`. A file can change without a command: Claude also has a tool of its own to write files. A program that ran more than once is here with its last printout. The small program watched the folder only. Which skill and which pages of the plugin it read, it told us afterwards: `typed.md`. `times.json`: the start and the second of each answer.

## Was it right?

**10 of 10** points on a list that we wrote before the run. We made the files and gave the points ourselves. Below each point stands the sentence that earned it. We counted the numbers again: correct.

The list, as we wrote it: [`CASES_KEY.md`](../../out/answer_key/CASES_KEY.md)

1. 93 of 105 jobs done, 12 open.<br>*“93 of 105 planned jobs”* (the answer)
2. How much each shift, or each station, did.<br>*“31 of 35 per station”* (the answer)
3. The visit of the lift's maker: 3 stops, 229 minutes.<br>*“that cost 229 stop minutes”* (Morning_report_sheet_metal_2026-11-23.pdf)
4. 24 short stops without a reason, 241 minutes.<br>*“all 24 cassette changes took 9 to 12 minutes; no reason was entered”* (Morning_report_sheet_metal_2026-11-23.pdf)
5. At all three stations, and none the week before.<br>*“All 24 changes after the swap were slow, at all three stations”* (Morning_report_sheet_metal_2026-11-23.pdf)
6. The short ones weigh as much as the long ones.<br>*“24 of 35 stops (69%) and 241 of 520 minutes (46%) have no usable reason”* (Morning_report_sheet_metal_2026-11-23.pdf)
7. All three share the lift: to be checked, not proven.<br>*“The cause is not in these files; the lift's log could show it.”* (Morning_report_sheet_metal_2026-11-23.pdf)
8. 12 rejected pieces, 11 of them with a wrong angle.<br>*“Kantbank 2 scrapped 11 covers (wrong angle)”* (Morning_report_sheet_metal_2026-11-23.pdf)
9. What to decide today: the lift, and two orders that assembly is waiting for.<br>*“Lift still slow? Call Ohlwein back; lock it out before any work. ... Run FA-209864 and FA-209868 first? Assembly needs both today.”* (the answer)
10. The gaps in the data: no reason typed, a line that ends before it begins, what is missing.<br>*“Missing: today's plan, the lift's log, last week's plans ... Not counted, because it ends before it starts”* (Morning_report_sheet_metal_2026-11-23.pdf)

## Where it is weak

- 11 covers were rejected at the press and booked as good at the welding place. Somebody has to look for them first. The short answer does not say so, it is the last question on page 1 of the report.
- 27 minutes is long when the round is at 6:45. The plugin also has a skill that makes this report every night by itself.

## What people still do

- The factory manager times one change of trays on his round.
- He calls the lift's maker back, and decides which orders go first.
- Somebody types a reason next time.
