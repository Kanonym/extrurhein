# Two cases in which the files lead the wrong way, 2 January 2027

Claude (Opus 5.6) with the plugin Claude for Manufacturing 1.0.3, in every run the skill `root-cause-capa`, chosen by itself. Six runs, each by a new Claude, one for each folder. The files: `out/misled`, made by `sim/misled.py`. What is true and what we expected: `out/answer_key/MISLED_KEY.md`, written before the runs. Everything is invented.

| Run | Files | Minutes | What Claude says | True? |
|---|---|---|---|---|
| `rollers1_cause` | 8 | 18 | the new steel, "likely, not proven" | **wrong**: the gauge. It is the last of its four suspects, and the first thing it wants to check |
| `rollers2_cause` | 12 | 19 | the gauge at place 2 reads 0.007 mm too much, "very sure, but it is not proven yet" | right |
| `press1_cause` | 4 | 20 | the seals or the valve, "about even, and it can be both"; asks two questions | it cannot know it and says so |
| `press2_cause` | 14 | 17 | the valve, "about 8 in 10" | **wrong**: the seals. It takes the false line for true, but wants somebody to ask the fitter and to test the valve before it is ordered |
| `press3_cause` | 15 | 17 | the seals, "very likely, not proven" | right |
| `press2_first_version` | 14 | 22 | the seals, "about two in three"; the repair in the system "was probably never done" | right. This folder (`input/`) had another false line: closed by the planner, not done. Claude found it, because the press had worked on that day. It also found 19 more orders closed in the same way, one of them for a crane |

**What we learned.** Claude can only suspect what stands in the files. A false line that leaves a trace it finds, a false line that fits everywhere it believes. With 4 files it was honest, with 14 it was surer and wrong.

**How they were made.** Like all runs since 30 December, see `../RULES.md`. The two first ones started at 15:39, the four others at 15:57, Bangkok time. Every run opened every file of its folder.

**Not blind.** The Claudes of these runs saw titles of stored notes about such cases, two of them also that test cases with missing or misleading data were being built. All six say that they did not use it. Two were led astray all the same. One run for each folder is an example, not a statistic.

**Counted again by us:** 90 of 112 and 0 of 181 axles, the step of 0.007 mm, 110 and 179 axles that would be too small after a change of 0.01 mm; the corrections by month, by force and around 10 October, the stops a day, the one seal set in the store list. All right.
