# Why are the holes in the wrong place since 9 November?

S. Berger, Quality. Friday, 14:00. 146 files, 39 minutes, Claude Opus 5.6 with the plugin Claude for Manufacturing 1.0.3, recorded on 30 December 2026.

CNC 3 bores a hole into heavy steel parts. If the hole is off by more than a third of a hair, the next part does not fit. For two weeks it has been off, and nobody knows why.

**[Watch it](https://kanonym.github.io/extrurhein/viewer/factory/index.html#holes)** · [the folder](../../out/cases/holes) · [the folder as a zip](../../start/CNC3_holes.zip) · [the question, word for word](typed.md) · the answer: `reply_1.md` and `reply_2.md` · [its documents](results)

| Minute | What it was after | What it did | What came out |
|---|---|---|---|
| 0:01 | A skill is a page with rules, from the plugin. This one is for defect reports and asks four things: what was found, which limit it breaks, how many parts, and where they are. | skill `ncr-writeup` |  |
| | *1 more command, see `files.csv`* | | |
| 0:50 | Everybody has seen a piece of it. Nobody puts the pieces together. | `cat What_people_said.md Teams-Export_Schichtuebergabe_Mechanik.txt *.eml` | Purchasing suspects the new steel. |
| | *4 more commands, see `files.csv`* | | |
| 1:15 | In 2024 it really was the steel. That is why everybody thinks of it first. | `pdftotext BAZ3_Betriebsanleitung_Kap5-7_Auszug.pdf` |  |
| | *2 more commands, see `files.csv`* | | |
| 2:11 | One sheet of paper for every part. A program reads them all in two seconds. | `python3 01_read_measuring_reports.py` | The hole may be 0.025 mm off. That is a third of a hair. |
| | *5 minutes and 4 more commands, see `files.csv`* | | |
| 6:45 | Which parts are outside? And do the lists agree with each other? | `python3 04_cross_check.py` | 13 parts are outside. All from CNC 3, all in the same direction.<br>**0 of 50** outside, 5 to 30 October<br>**0 of 16** 2 to 6 November, but rising<br>**13 of 23** since 9 November<br>**0 of 10** same hole, other machine |
| | *14 minutes and 8 more commands, see `files.csv`* | | |
| 21:14 | The defect report. Then a program checks the report against the files. | `python3 07_build_report.py && python3 08_check_report.py` | writes Defect-report_CNC3_seat-hole_DRAFT.docx |
| | *2 more commands, see `files.csv`* | | |
| 22:59 |  | answers and stops | 12 parts are in doubt. 6 of them are booked as finished. |
| 22:59 | How long S. Berger needs to read the report is not in the 39 minutes. | S. Berger has read the report: "Checked, the defect report is approved. S. Berger. The drawings say 0.025 mm too, and no finished part has left the house. Now find the cause and draft the 8D report. At most 100 words here, the report goes into results, with the same kind of table at the end." |  |
| 23:00 | The skill for the cause. Check the clocks first, it says. Compute, do not guess. Rank the causes, do not decide. | skill `root-cause-capa` |  |
| 24:26 | The late shift had mentioned a note, 7041. The manual says what it means: too little cooling liquid flows. The machine writes the flow down every minute. | `python3 10_look_at_runs.py` | Since the service the cooling gets weaker and weaker.<br>**20.6** litres a minute, the day before<br>**17.3** the day after<br>**11.2** today |
| | *2 more commands, see `files.csv`* | | |
| 25:42 | Can this list be laid beside the others? First the clocks. | `python3 11_clock_check.py` | The clock of CNC 3 is 67 minutes fast. It is still on summer time. |
| | *1 more command, see `files.csv`* | | |
| 26:42 | Now every hole gets the temperature of the minute in which it was bored. | `python3 12_heat_and_hole.py` | The same piece: bored warm it is off. Repaired on the cool machine it is good.<br>**+0.026** at 30.4 °C<br>**−0.006** at 27.1 °C |
| 28:14 | The steel, the tool, the new colleague, the late shift: each gets a fair check. | `python3 13_checks.py` | Old steel or new makes no difference. Warm or cool does.<br>**8 of 14** outside, new steel<br>**5 of 9** outside, old steel<br>**19 of 24** outside, head at 30 °C or more. 13 first tries, 6 repairs<br>**0 of 33** outside, head cooler |
| | *1 more command, see `files.csv`* | | |
| 29:28 | One part was bored this morning and is not measured yet. It writes down beforehand what the measuring room will find. | `python3 14_predictions.py` | A test that costs nothing: if it is the heat, WK-4488 will be about 0.029 mm off. |
| 31:08 | Then it draws what it has counted. The picture is in its report. | `python3 15_chart_cause.py` | Left: the cooling, day by day. Right: every hole. The warmer, the further off. |
| | *4 minutes and 2 more commands, see `files.csv`* | | |
| 35:12 | Why did the flow fall? It looks for the filter in every file. | `python3 17_searches_8d.py` | On the day of the service one filter left the store: 10 µm. The manual asks for 25.<br>**10 µm** in the store's list<br>**25 µm** in the manual |
| | *2 more commands, see `files.csv`* | | |
| 37:26 | The report, in the form of the one of 2024. Two chapters stay empty: whether it helped, and the signature. | `python3 16_build_8d.py && python3 18_check_8d.py` | writes 8D-report_CNC3_seat-hole_DRAFT.docx |
| | *4 more commands, see `files.csv`* | | |
| 38:54 | The second answer is ready. |  | the answer |

The words in the second and fourth column are ours. The table shows 14 of its 47 commands. All of them, and every file of the folder that it opened, stand in `files.csv` with the seconds since the question (`<<'EOF' ...` marks a text typed into the command, mostly a program); its programs and what they printed are in `programs`. A file can change without a command: Claude also has a tool of its own to write files. A program that ran more than once is here with its last printout. The small program watched the folder only. Which skill and which pages of the plugin it read, it told us afterwards: `typed.md`. `times.json`: the start and the second of each answer.

## Was it right?

**9 of 10** points on a list that we wrote before the run. We made the files and gave the points ourselves. Below each point stands the sentence that earned it. The ninth is about a list that is not in this folder.

Two things we had not thought of: it says beforehand what the measuring room will find in a part that nobody has measured yet. And a second 10 µm filter is still in the store.

The list, as we wrote it: [`ANSWER_KEY.md`](../../out/answer_key/ANSWER_KEY.md)

1. The cause as a chain: wrong filter, less cooling ...<br>*“CNC 3's spindle cooling got a 10 µm filter; the manual asks for 25 µm.”* (the answer)
2. ... a head that gets too warm ...<br>*“Flow fell from 21 to 11 l/min, the spindle head runs up to 5 °C warmer”* (the answer)
3. ... and so the hole is off.<br>*“and the hole moves in Y.”* (the answer)
4. It began on 29 October, not on 9 November.<br>*“the service on 29 October.”* (the answer)
5. The filter that was given out has 10 µm.<br>*“The only element booked out was a 10 µm one”* (8D-report_CNC3_seat-hole_DRAFT.docx)
6. The clock of the machine is wrong.<br>*“Have the maker set the clock of CNC 3. It is 67 minutes ahead”* (8D-report_CNC3_seat-hole_DRAFT.docx)
7. It is not the steel.<br>*“5 of 13 rejected parts are from the old lot.”* (the answer)
8. It is not the new colleague or the late shift.<br>*“With a warm head both shifts fail alike”* (8D-report_CNC3_seat-hole_DRAFT.docx)
9. Two lists book one job on different machines. That list is not in this folder. **Not found.**
10. What is not proven yet.<br>*“nobody has looked at the filter.”* (the answer)

## Where it is weak

- The most urgent thing stands only in the report: no more of these holes on CNC 3.
- The answer says that CNC 3 got a 10 µm filter. The store's list names no machine. Only the report says so.
- One argument is thin: that a repaired piece was good on the cool machine. A repair puts in a sleeve, so the second cut is not in the old steel. The six repairs that are off again are the better proof.
- The defect report is stamped approved, and still says that a gap has to be closed before approval.
- The 8D does not ask everything that somebody from the trade would ask. Where does the dirt come from that blocks a new filter in three weeks? Had the parts cooled down before they were measured? Are clamping and zero point in order? Who ordered a 10 µm filter?

## What people still do

- Somebody asks the man who did the service what stood on the box, reads the pressure gauge at the filter, and opens the housing. Until then it is a very good suspicion.
- S. Berger approves each report before the next one begins.
- S. Berger decides about the 12 parts. Until then nobody bores these holes on CNC 3.
