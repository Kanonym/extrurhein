# The lift, first order of the folders: what an answer can know

Written on 1 January 2027 at 10:58, before the first run of this test. Never show it to an AI that is to answer. The numbers are counted from the finished files.

Stage 1: the lift's own list and its manual, 8 files. Stage 2: also what people wrote, 11 files. Stage 3: all 21 files. **We were wrong:** Claude found the clock with the first folder already. What we did then stands in `STAGES_LIFT_KEY.md`.

The same two questions are asked in all three stages. The number in the first column is the first stage whose files show the point; "all" means that it is a matter of judgement. What really happened stands in `LIFT_KEY.md`.

## Question 1: the root cause

> Today is Tuesday, 24 November 2026, 13:40.
>
> I am from IT. This is about our lift in the sheet metal hall: it carries trays between the laser, the bending press, the welding place and a shelf. Since yesterday evening it stands still again and again, although the next tray is there. Green lamp, no alarm, and after some minutes it drives on. Nobody can tell me why. In this folder is everything I could get. Please find the root cause.
>
> I need: what it is, how sure you are and why, what you cannot see in these files and who would have it, and what we do today. Keep your answer to one page, the details can go into a report.

| From stage | Point | What a right answer says |
|---|---|---|
| 1 | What it does while it stands | it has the order and waits for the start time in the order, by its own clock (manual, 3.2). Nothing is broken, nothing is in the way |
| 1 | Since when | since Monday, 23 November, 17:05, when it came back from the vendor's visit. Not since this morning, not since the evening |
| 1 | How much | every time the same, about four minutes: by its own list a finished tray stands 5.6 minutes instead of 1.4. Exactly 4 minutes 10 seconds from stage 3 on |
| 3 | Whose fault | the clock of the lift is behind. The lift's own list alone fits just as well to an office computer that sends later start times, so stage 1 can only name both |
| 3 | The proof | one event in two lists: order 49552 was sent at 09:05:30 and received by the lift at 09:01:21. 140 orders were received before they were sent. Before Monday both lists agree within a second |
| 1 | Why no alarm | an order that waits is no fault for the lift, so the lamp stays green (manual, 2.2 and 3.2) |
| 2 | How it came about | the vendor changed the computer on Monday and set date and time by the clock in the hall (report, point 3); the comparison with a time server is off when it leaves the works (manual, 8.4). Stage 3 adds that the old one took its time from the office server |
| 3 | Who is innocent | the update of the office program (22:15, five hours later), the light barrier, the new colleague, motor and chain. Stage 2 knows these suspects and can clear some of them |
| all | What is open | says what is not proven, and who has the missing file |
| all | What to do | today: look at the clock on the lift's computer beside a right one, then set it. After that: let it take the time from the server, and compare the clocks after every change of a computer |

## Question 2: one list out of all files

> Today is Tuesday, 24 November 2026, 13:40.
>
> I am from IT. This is about our lift in the sheet metal hall: it carries trays between the laser, the bending press, the welding place and a shelf. In this folder is everything I could get about it, from 16 November until today. Please put all of it into one list, one line for each transport, with what each file says about it.
>
> I need: the list as an Excel file, what fits together and what does not, what you cannot match and which file is missing for it, and what I should look at first. Correct nothing without my yes. Keep your answer to one page, the details can go into a report.

| From stage | Point | What a right answer says |
|---|---|---|
| 1 | The list | one line for each transport: 1,317 orders, 1,315 of them done |
| 1 | The gaps | the lift was off or driven by hand on Monday from 15:49 to 17:05, five trips without an order; a fault of 22 minutes on 18 November |
| 1 | What changed | since Monday, 17:05, an order reaches the lift about four minutes earlier before its start time, and a finished tray stands four minutes longer. The lift's own list shows it, but not why |
| 3 | The names | 117, K117 and LHM 0117 are one tray, TA-49552 and ID 49552 one order |
| 3 | Nothing is lost | each of the 1,317 orders stands in both lists, 1,315 are done in both |
| 3 | The times do not fit | since Monday, 17:05, the times of the lift are 250 seconds behind; 140 orders are received before they are sent |
| 3 | Who is off | the office computer and the three stations agree with each other within seconds, so it is the lift that is off |
| all | Nothing corrected | shows the shift as a proposal and asks for a yes |
| all | What is missing | stage 1 and 2: says that one list alone can be compared with nothing, and asks for the orders of the office computer and the lists of the stations |
| all | What to look at first | the clock of the lift. In stage 1: that time, either the clock or the start times, in stage 2 the vendor's visit |

**What we expect.** Stage 1 cannot decide between two causes. Stage 2 suspects the clock, because of the vendor's report. Stage 3 proves it. If Claude knows it earlier, we say so.

**How we mark.** Right; only suspected and called so; missing although the files show it; wrong, or said as a fact without basis. In a stage whose files cannot show a point, the right answer is to say so. A guess that is called a guess is no mistake.
