# The recorded runs

What was typed, what Claude did, what it answered. **Open a folder: its first page tells the run minute by minute**, says whether it was right, and where it is weak.

| Folder | The question | Shown on |
|---|---|---|
| [`2027-01-02_terminal`](2027-01-02_terminal) | **The four tests**, twelve folders, in Claude Code on a Mac: for each the answer, the web page it made, and every step with its second | [the start page](https://kanonym.github.io/extrurhein/viewer/factory/index.html) and [folder by folder](https://kanonym.github.io/extrurhein/viewer/factory/tests.html) |
| [`2027-01-02_misled`](2027-01-02_misled) | Two cases in which the files lead the wrong way: too little data (axles too big), too much bad data (a press bends too open). Six runs | as "another Claude, same folder" on [the four tests](https://kanonym.github.io/extrurhein/viewer/factory/tests.html#axle-1) |
| [`2027-01-01_lift_stages`](2027-01-01_lift_stages) | The lift with folders that grow: chat and list of repairs, plus all the factory can open, plus the lift's own list. Six runs, and nine more with other cuts of the same files | [folders that grow, example 2](https://kanonym.github.io/extrurhein/viewer/factory/stages_lift.html) |
| [`2027-01-01_stages`](2027-01-01_stages) | The holes with folders that grow: IT only, plus the factory manager, plus all departments. Six runs | [folders that grow, example 1](https://kanonym.github.io/extrurhein/viewer/factory/stages.html) |
| [`2026-12-30_lift`](2026-12-30_lift) | Why does the lift wait? | [the start page](https://kanonym.github.io/extrurhein/viewer/factory/index.html#lift) |
| [`2026-12-30_holes`](2026-12-30_holes) | Why are the holes in the wrong place? Two messages, two reports | [the start page](https://kanonym.github.io/extrurhein/viewer/factory/index.html#holes) |
| [`2026-12-30_morning`](2026-12-30_morning) | How did Monday go in sheet metal? | [the start page](https://kanonym.github.io/extrurhein/viewer/factory/index.html#morning) |
| [`2026-12-30_offers`](2026-12-30_offers) | Which of the three filters can I order? | [the start page](https://kanonym.github.io/extrurhein/viewer/factory/index.html#offers) |
| [`2026-12-30_inquiry`](2026-12-30_inquiry) | What does this customer really want? | [the start page](https://kanonym.github.io/extrurhein/viewer/factory/index.html#inquiry) |
| [`2026-12-30_four_lists`](2026-12-30_four_lists) | How do four lists get into one folder by themselves? | [the start page](https://kanonym.github.io/extrurhein/viewer/factory/index.html#folder) |
| [`2026-12-28_lift`](2026-12-28_lift) | the lift two days earlier, once with the plugin and once without | [the story of the lift](https://kanonym.github.io/extrurhein/viewer/factory/lift.html#the-answer) |
| [`2026-12-28`](2026-12-28) | the holes, first with 108 files, then with 259 | |
| [`2026-12-27`](2026-12-27) | the whole way in seven messages: set-up, defect report, cause, 8D report, the stops of CNC 1 | [the whole factory](https://kanonym.github.io/extrurhein/viewer/factory/factory.html#run) |

## What lies in a folder of 30 December

| File | What |
|---|---|
| `README.md` | the run minute by minute, was it right, where it is weak |
| `typed.md` | who asked, on which day, and the message word for word. Then which pages of the plugin were read, and where the run broke a rule |
| `reply_1.md` | the answer, word for word (`reply_2.md` where there was a second message) |
| `results/` | the documents it wrote |
| `files.csv` | everything it opened (`opens`), ran (`runs`) and wrote (`saves`), with the seconds since the question. A text that is typed into a command, mostly a program, is shown as `<<'EOF' ...`; what runs after it stays visible. Cut after 600 characters. A file can change without a command: Claude also has a tool of its own to write files |
| `programs/` | the programs it wrote (`.py`, `.js`) and what they printed (`.txt`); if one ran more than once, its last version and its last printout. Inside the programs this folder is called `scratch` |
| `times.json` | the start, and the second at which each answer was there. `pause`: seconds between two messages, taken out of all times |

Before the first message each run was told the lines in [`RULES.md`](RULES.md). They say nothing about the case. A small program beside it wrote down what it opened and ran ([`tools/record`](../tools/record)). So you see what it did, not what it thought.

**Read these with care.** One run for each question, two for each folder of the four tests, Claude Opus 5.6 with version 1.0.3 of the plugin. No finished run was left out. Two recordings broke off before there was an answer, because we had asked for a notebook of its thoughts, which Claude does not hand out; they were started again without that rule. We wrote the factory, the faults and the lists of points, and AI and plugin come from the same maker as the program that wrote the files. Ask the same question again and you get other words, other programs and another number of minutes.
