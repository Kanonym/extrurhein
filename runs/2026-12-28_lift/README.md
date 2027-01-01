# The recorded runs on the lift, 28 December 2026

This is the answer on the start page, screen "What Claude really answered". The same folder and the same question, twice: Claude (Opus 5.6) with the plugin Claude for Manufacturing 1.0.3, and Claude without it. Jens from IT asks why the lift waits. In the folder are the 22 files of `start/The_lift.zip`.

| | With the plugin | Without |
|---|---|---|
| Asked and answered | 22:09:25 to 22:26:43 | 22:29:37 to 22:37:40 |
| Minutes | 17 | 8 |
| Found the 4 minutes 10 seconds after | 3 minutes | 2 minutes |
| Reading / fitting together / thinking / writing | 1 / 2 / 6 / 9 | 1 / 1 / 3 / 3 |
| Cause | the clock of the lift, set by hand on Monday | the same |
| Report | 3 pages, and an entry for the next production report | 2 pages |
| Points, by [`LIFT_KEY.md`](../../out/answer_key/LIFT_KEY.md) | 10 of 10 | 9 of 10: it does not mention the weak light barrier |

`typed.md` what was typed, `reply_1.md` the answer word for word (only the path of the report is shortened), `diary.csv` what Claude noted after every step and what kind of work it was, `files.csv` every file it opened, recorded from outside, `results/` its documents, `report_page_1.webp` the first page as a picture. The run without the plugin lies in `without_plugin/`.

## What the plugin added, and what not
- **Not the cause.** Claude found it without the plugin as well, and in half the time.
- **The form.** Three possible causes in order, each with proof, counter-proof and the next check. How sure it is. Where every number comes from. An entry for the production report. A safety note at the top.
- **A warning, tried out.** Five orders in a row, each more than three minutes late: on these lists it would have rung on 18 November, when the lift really stood with a red lamp, and on Monday at 17:15, while the vendor's technician was still there. Claude without the plugin had the same idea, but did not try it.
- **Better without the plugin:** the first sentence is the cause, the steps say who does what, and it counted what it costs: 42 jobs done by 13:25, on the six days before 46 to 50.
- **Both saw what nobody had asked:** when the clock is set right, all late orders start at once. So everybody has to stay clear of the lift then.

## How it was done
- **Two fresh Claudes that did not know the cause.** Each had a copy of the folder, nothing else: no web, no memory, no other chat, no project documents.
- **One thing they did know.** Their surroundings call ExtruRhein an invented example. Both said so at the end, and that they did not use it.
- **The plugin run took the instruction for a machine that stands still** (`breakdown-diagnosis`). That one has no step "compare the clocks"; the instruction for finding causes begins with it. Claude compared them all the same, right after reading.
- **People had done their part before:** four lists from four places in one folder. In the story that took a morning; here our program wrote the files.

## What we found when we checked it
Every number in both answers and reports was counted once more, with a program of our own. All of them are right. Two weak points in the answer with the plugin: 17 of its 68 words are the safety note, so the cause comes second, and "his technician" does not say whose.

One run each is an example, not a statistic. The fault, the files and the program that wrote them come from us and from the same AI.
