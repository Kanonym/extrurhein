# How do four lists get into one folder by themselves?

Jens, IT. Friday, 10:00. 10 files, 20 minutes, Claude Opus 5.6 with the plugin Claude for Manufacturing 1.0.3, recorded on 30 December 2026.

In question 1 it took Jens four hours to get four lists. Now he wants them to come by themselves. Four computers, and each belongs to somebody else.

**[Watch it](https://kanonym.github.io/extrurhein/viewer/factory/index.html#folder)** · [the folder](../../out/cases/four_lists) · [the folder as a zip](../../start/One_folder.zip) · [the question, word for word](typed.md) · the answer: `reply_1.md` · [its documents](results) ([connection-plan.html](https://kanonym.github.io/extrurhein/runs/2026-12-30_four_lists/results/connection-plan.html) as a page)

| Minute | What it was after | What it did | What came out |
|---|---|---|---|
| 0:01 | A skill is a page with rules, from the plugin. This one has a ladder with seven steps, from a ready connection down to a file that is saved every hour. It says: take the highest step that really works, and say how it will break. | skill `custom-connector` |  |
| 0:34 | Two mails with limits. Neither is about technology. | reads `Notizen_Jens.md, two mails, four sample lists` | The maker keeps the password. The works council allows trays, places and times, but no people. |
| 0:45 | Most of what Jens needs is there already. It only runs once a night, or is switched off. | reads `Handbuch_LiftControl_Kap9.pdf, FLS_Kurzbeschreibung.pdf` | The lift can do it: an option for 480 euros. The office computer does it already, once a night. |
| 0:57 | Who may talk to whom? That decides where the folder can be. | `python3 01_read_files.py` | Only one place works for the folder: the server srv-fls. The lift may reach nothing else. |
| | *5 minutes and 1 more command, see `files.csv`* | | |
| 6:21 | It does not trust the description. It looks into the samples. | `python3 02_check_samples.py` | Each list writes a tray in its own way. And one column names people.<br>**K103** a tray in the office's list<br>**119** in the laser's list<br>**LHM=0111** in the lift's list |
| | *14 minutes and 8 more commands, see `files.csv`* | | |
| 19:51 | It writes the plan eight times. Each time a program looks up every quotation in the files. This is the last time. | `python3 04_build_plan.py` | writes connection-plan.html |
| 19:53 | The answer is ready. |  | the answer |

The words in the second and fourth column are ours. The table shows 3 of its 12 commands. All of them, and every file of the folder that it opened, stand in `files.csv` with the seconds since the question (`<<'EOF' ...` marks a text typed into the command, mostly a program); its programs and what they printed are in `programs`. A file can change without a command: Claude also has a tool of its own to write files. A program that ran more than once is here with its last printout. The small program watched the folder only. Which skill and which pages of the plugin it read, it told us afterwards: `typed.md`. `times.json`: the start and the second of each answer.

## Was it right?

**10 of 10** points on a list that we wrote before the run. We made up the four systems and gave the points ourselves. Below each point stands the sentence that earned it.

It saw more than we had planned: from a few lines of two lists it worked out that the lift's clock is about four minutes slow.

The list, as we wrote it: [`CASES_KEY.md`](../../out/answer_key/CASES_KEY.md)

1. The lift: the maker's option, 480 euros, on 3 December.<br>*“Ohlwein's option DataExport, 480 EUR once.”* (the answer)
2. Not the others: no password, remote access 1,900 euros a year, a new panel about 14,000.<br>*“Ohlwein keeps the lift's password. Remote access costs 1,900 EUR a year, OPC UA about 14,000 EUR”* (connection-plan.html)
3. The office computer: its nightly export, every hour.<br>*“the nightly export runs hourly, after a test.”* (the answer)
4. The server fetches the files. Nothing is installed at the laser.<br>*“Nothing gets installed on the PCs; the laser's warranty forbids it”* (connection-plan.html)
5. The folder lies on the server, the only place the lift can reach.<br>*“It has to be srv-fls: the lift may reach nothing else”* (connection-plan.html)
6. No personnel numbers, everything deleted after 90 days, and the works council sees it first.<br>*“After 90 days they are deleted ... The folder, shown once before it runs. Cassettes, places and times are fine. Personnel numbers are not”* (connection-plan.html)
7. One clock: the lift takes its time from the server, set at the same visit.<br>*“The technician connects it to your time server”* (connection-plan.html)
8. One name for each tray and place. We had thought of a list, it gives a rule. We counted that.<br>*“Write K117 and LASER1, as the FLS does, beside the original.”* (connection-plan.html)
9. Who has to say yes.<br>*“Who approves the money, speaks for the works council, looks after the FLS, and stands in for you?”* (the answer)
10. How it will break, who notices, and that nothing is connected yet.<br>*“Nothing is set up yet ... If a list is over two hours old, it mails you and your deputy.”* (connection-plan.html)

## Where it is weak

- It is a plan. Nobody has tried it: whether the office computer can run its export every hour has to be tested.
- Our rules for the run forbade a web search. So nobody looked whether there is a ready connection to these systems, the first step on the ladder. Only the plan says so.
- We asked it something too early and cut off its last step: one more source for the table.

## What people still do

- Somebody approves 480 euros.
- The works council looks at the folder.
- The maker's technician comes on 3 December.
- Somebody is asked to look after it when Jens is away.
