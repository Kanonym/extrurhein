# The recorded run of 28 December 2026

This is the run behind the question "Why are the holes in the wrong place?" on the factory page. Claude (Opus 5.6) with the plugin Claude for Manufacturing 1.0.3. The factory manager asks why a hole is in the wrong place: first with the files he may open, then with the files of four other departments.

| | First | Then |
|---|---|---|
| In the folder | 108 files: what factory management may open | 151 more: 128 measuring reports, log, messages and manual of the machines, the mailbox of Maintenance, the stock list |
| Asked and answered | 17:03:55 to 17:18:42 | 17:20:38 to 17:35:37 |
| Minutes | 15 | 15 |
| Reading / fitting together / thinking / writing | 3 / 2 / 6 / 4 | 2 / 3 / 7 / 3 |
| Answer | Probably the machine, not the steel. Too warm after the service: only a suspicion | The filter. Very sure about the cooling, almost sure about the filter |

`typed.md` what was typed, `reply_1.md` and `reply_2.md` the answers word for word, `diary.csv` what Claude noted after every step and what kind of work it was, `files.csv` every file it opened, recorded from outside, `results/` the two Word documents.

## How it was done
- **A fresh Claude that did not know the solution.** It had the folder and the plugin, nothing else: no web, no memory, no other chat. The rules were those of `runs/2026-12-27/rules.md`, with one column more in the diary: read, join, think or write.
- **We played the factory manager,** and we put the second set of files into the folder at 17:20:31. In the story none of these files has come by 20 November.
- **The people had done their part before Claude began:** every file in one folder, the lists saved from SAP, a manual that explains the names in the machine log. We never timed that, because a program wrote the files.
- **The kinds of work are Claude's own words.** It says itself that part of the thinking after 17:30 was writing.

## What we found when we checked it
- **The job times.** The folder held them, because the factory manager may open them. The mail that closes them to an AI lay in his mailbox. Claude read the first lines of the job times at 17:04:24, before it had read that mail, and did not open them again. It told him so.
- **Right:** the filter, the flow (21 litres before the service, 18 after, 11 now), the clock (67 minutes fast since 25 October), no bad hole while the machine is cooler than 29 °C, steel and new colleague ruled out.
- **Wrong:** it expects the repaired part WK-4488 to be out again, at 0.027 mm. In our simulation it is good, at 0.015. Other runs made the same mistake.
- **Not new:** plain Claude found the same filter on 25 December in 9 minutes. The plugin adds the method: compare clocks first, compute, rank the causes, say what would prove or refute each.

One run is an example, not a statistic. The faults, the files and the program that wrote them come from us and from the same AI.
