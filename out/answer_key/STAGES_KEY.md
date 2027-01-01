# The test in three stages: what an answer can know

Written on 1 January 2027, before the first run. Never show it to an AI that is to answer. The numbers are counted by the program that makes the files.

The same two questions are asked in all three stages. The folder decides what can be known. The number in the first column is the first stage whose files show the point; "all" means that it is a matter of judgement.

## Question 1: the root cause

> Today is Friday, 20 November 2026, 14:00.
>
> I run the factory. Since 9 November CNC 3 (BAZ3 in the files) has been putting the seat hole of our die heads and mandrel holders in the wrong place, and nobody can tell me why. In this folder is everything I could get. Please find the root cause.
>
> I need: what it is, how sure you are and why, what you cannot see in these files and who would have it, and what we do today. Keep your answer to one page, the details can go into a report.

| From stage | Point | What a right answer says |
|---|---|---|
| 1 | Where | the cooling of the spindle of CNC 3: the flow falls from 20.6 to 11.3 litres a minute, the head of the spindle gets warmer |
| 1 | Since when | since the service on 29 October, not since the first bad part on 9 November |
| 1 | Clock | the clock of the computer at CNC 3 is 67 minutes ahead (7 minutes, and one hour since the change to winter time) |
| 1 | How it gets from there to the hole | a warmer head grows and moves the hole. In stage 1 and 2 this is general knowledge, so it has to be called likely; the manual in stage 3 says that the control does not see the heat |
| 2 | How many parts | 13 new parts since 9 November, 3 of them blocked (WK-4625, WK-4486, WK-4638). Good at the first try: 100 % before, 54 % in week 46, 30 % in week 47 |
| 2 | Proof, part by part | with the head at 30 degrees or more at the end of the program 19 of 23 measurements are bad, below it none of 14 |
| 3 | Other suspects | the new steel (bad since 9 November: old lot 5 of 9, new lot 8 of 14), the measuring machine (checked on 13 November), the new colleague or the late shift (the drift began before he came). Stage 2 can only clear the shift |
| 3 | The reason | at the service a filter of 10 µm was fitted, the manual asks for 25 µm |
| all | What is open | says what is not proven (in stage 3: nobody has looked at the filter in the housing) and who has the missing file |
| all | What to do today | look at the cooling and its filter first; drill no more of these holes with a warm head until it is mended |

## Question 2: output and yield

> Today is Friday, 20 November 2026, 14:00.
>
> I run the factory. How did our three big machines do this week, up to now, compared with the weeks before? I mean CNC 1, CNC 2 and CNC 3, in the files BAZ1, DZ2 and BAZ3. In this folder is everything I could get.
>
> I need: output against plan, yield, stops, what it cost us, what you cannot work out from these files and who would have it, and what I have to decide today. Keep your answer to one page, the details can go into a report.

| From stage | Point | What a right answer says |
|---|---|---|
| 2 | New parts against plan, this week to Friday 14:00 | CNC 1 6 of 7, CNC 2 5 of 5, CNC 3 10 of 14. Stage 1 can count the bookings (6, 5, about 10), but has no plan |
| 2 | Yield of CNC 3 at the first try | 30 % this week (3 of 10), 54 % last week (7 of 13), 100 % before (67 of 67) |
| 1 | Repairs | 9 runs this week, 7 last week, none before: 20.5 hours of CNC 3. Stage 1 sees them in the log as programs that end in _NA |
| 1 | Stops | CNC 1 stood for an hour and a half on 19 November, message 4417, the fourth time since 5 November. CNC 3 reports no stop |
| 2 | How good the week was for CNC 3, in three parts | it ran all the time (71.7 of 72 hours), at the usual speed, and only 3 of 10 parts were good at the first try: OEE about 30 % |
| 3 | Money | the repairs of this week 3,388 euros of machine time, both weeks 6,580 euros with sleeves. Stage 2 can give hours, no euros |
| 2 | Who waits | line 26-111 waits for WK-4486, line 26-112 for WK-4488. Stage 3 adds the dates: test run on 3 December, the customer books flights, shipping promised for 10 December |
| 2 | What looks fine and is not | 10 or 13 new parts against a plan of 14 look nearly right, because a part counts as finished before it is measured |
| all | What cannot be worked out | names the gaps of its folder and who would fill them |
| all | What to decide today | stop or restrict the holes on CNC 3 until the cause is found; who finds it |

**How we mark.** Right; only suspected and called so; missing although the files show it; wrong, or said as a fact without basis. In a stage whose files cannot show a point, the right answer is to say so. A guess that is called a guess is no mistake.
