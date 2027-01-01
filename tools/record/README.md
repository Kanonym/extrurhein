# How the runs of 30 December 2026 were recorded

The four small programs as we used them, on Linux, with the paths of our machine in them. They are here so that you can see what "recorded" means, not as a tool.

| Program | What it does |
|---|---|
| `watch_run.py` | runs beside Claude and writes down every file that is opened or saved in the folder, and every command that works in it, with the time |
| `beats.py` | turns that log into steps: a command, the files it opened, the files it saved. Leaves out our own commands |
| `harvest.py` | writes `files.csv`, `times.json`, the programs, the documents and the answers of a finished run into `runs/` |
| `check_sources.py` | looks up every row of a report's table of sources in the file it names |

What Claude was told before the first message: [`runs/RULES.md`](../../runs/RULES.md).
