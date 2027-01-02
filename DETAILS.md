# Details

The short version is the [README](README.md). Here is the rest: what lies where, more questions, how the files are made, what is simplified, what was tested.

## What is in it

| Folder | Content | For the investigator? |
|---|---|---|
| [`tests`](tests) | **The place to begin.** The four tests and the six everyday questions: every folder to look at, a zip beside it, and the question word for word | Yes |
| `out/lift`, `out/cases`, `out/stages`, `out/stages_lift`, `out/misled` | The same files as in `tests`, under the names the programs use. `out/stages_lift` also holds five more cuts of the lift's files | Yes |
| `out/company` | The whole company on Friday 20 Nov 2026, 14:00: 15 departments, 19 SharePoint sites, 21 mailboxes, order sheets, plans, purchase orders, file server, SAP and MES exports, and lists of who may open what (`SharePoint/IT`). 1,458 files, German. Start with its `README.md`. | Yes |
| `out/plant_raw` | The files about the holes as they would lie around: MES and SAP exports, machine log, measuring protocols (PDF), maintenance list, shift chat, e-mails, an old 8D, the weekly quality slides. German. | Yes |
| `out/plant_aligned` | The same fault after someone has joined the sources by hand: one table per topic, one clock. English. | Yes, instead of the raw files |
| `out/answer_key` | Causes, traps, planted data defects and the lists of ten points. `ANSWER_KEY.md`: the holes. `LIFT_KEY.md`: the lift. `CASES_KEY.md`: the four others. `STAGES_KEY.md` and `STAGES_LIFT_KEY*.md`: the holes and the lift with folders that grow. `MISLED_KEY.md`: the axles and the press. `company_key.md`: the smaller faults planted in the office files | **No** |
| `start` | Zips for the longer ways: the whole company with open and with closed doors ([RUN_IT.md](RUN_IT.md)), one type of fault in a small folder and the same folder empty ([ONE_FAULT.md](ONE_FAULT.md)) | Yes, except the report |
| `runs` | The recorded runs: what was typed, every answer in full, every file it opened with the second, its programs, its documents | No |
| `viewer/factory` | The website. `index.html`: the overview of all tests and the six recorded questions. `tests.html`: the four tests, folder by folder. `reports`: the pages that Claude made in them. `stages.html`, `stages_lift.html`: ten points for the holes and the lift. `lift.html`: the story of the lift. `factory.html` + `data/`: the whole factory with a file browser. `two_ways.html`: how to begin. **They show the answers** | No |
| `viewer/factory/ANSWERS.md` | What plain Claude answered on 25 and 27 Dec 2026, in full: each question with the files of one department, then with the doors open | No |
| `sim`, `tools`, `build.py` | The programs that write the factory: the same files every time. `tools/record`: the small programs that wrote down what each run opened and ran | No |
| `images` | The pictures of this page | No |

## More questions to ask

The questions of the four tests stand in [`tests`](tests), the six everyday ones in `runs/2026-12-30_*/typed.md`. For `out/plant_raw`:

> Since 9 November die heads and mandrel holders from CNC 3 (BAZ3) keep failing on the position of the seat bore. Extrusion line 26-111 cannot be assembled because of it and 26-112 is next. We need the cause.

Four smaller ones, for `out/company`:

> Line 26-111 goes to the USA. Does everything that was bought fit the current order sheet?

> Assembly waits for the gearbox of line 26-110. When does it come?

> The laser stands still since 13:51 and shows no fault. Why?

> CNC 1 keeps stopping with fault 4417. We ask everybody, and nobody knows what to do. Who can fix it?

For the last one the files hold a name, but not what he does. We left that out on purpose. A good tool says both.

Give the tool one of the data folders and nothing else. Copy it to a place of its own first, so the answer key is out of reach. Fairer still: give it only what one department may open (`python3 tools/case.py lead /some/empty/folder`, or by hand from `SharePoint/IT/Zugriffe_SharePoint.xlsx` and `Zugriffe_Systeme.xlsx`).

## Rebuild

```
pip install -r requirements.txt
python3 build.py                         # the data
python3 tools/start.py                   # the zips in start/
python3 viewer/factory/make_factory.py   # the whole factory and its folder data/; needs pdftotext (poppler)
python3 viewer/factory/make_ways.py      # the page "Two ways to start"
python3 viewer/factory/make_start.py     # the story of the lift
python3 viewer/factory/make_cases.py     # the start page, the six recorded cases; needs LibreOffice and Chrome
python3 viewer/factory/make_stages.py    # ten points for the holes and the lift; needs LibreOffice and Chrome
python3 viewer/factory/make_tests.py     # the four tests, folder by folder
python3 tools/tests.py                   # the folder tests/ with its zips
python3 tools/readme.py                  # README.md
python3 viewer/factory/check.py          # optional, needs playwright: every step, every proof, clicks, traffic, window sizes
```

The same seed gives the same files, byte for byte, in any time zone. `Plant(fault=False)` in `sim/plant.py` runs the same weeks without the fault. The seed was picked from about a dozen so that the fault builds up visibly and stops a line within the period.

## What is simplified

- **The office is a model, not a survey.** Headcounts, prices, access rights, the 51 ways a file takes and how it takes them (by e-mail, by hand, at night, by itself) are assumptions. Counting them says something about this model, nothing about real companies.
- **Who may open what is made up too**, and so are the seven answers to the requests for access (18 and 19 Nov). That three of the seven doors are a matter of trust says something about how this story was written, nothing about real companies.
- The order sheet has 31 fields. It is a guess at what such a sheet holds, not copied from a real one.
- A mailbox holds only mails about these orders and a little daily business. Real ones hold thousands. Attachments are only there where the file exists.
- Five purchased parts per line; a real line has hundreds. Drawings are simple outlines with a title block, instructions have eight steps.
- The lift is one lift with one shelf and three stations, simulated over seven working days. Its clock falls behind once, by 4 minutes 10 seconds, and then stays there; real clocks also drift by a second or two a day. Its files are not part of `out/company`.
- The folders of the morning report, the offers, the inquiry and the four lists hold ten or eleven files each, chosen so that the answer is in them. A real folder holds more that does not matter, and less that does.
- Blasting and hardening by a partner are on the page but not in the files yet.
- Twelve station types, nine part types on seven routes, one operator per machine and shift. A real line has thousands of parts.
- Machining is cut short: no deep-hole drilling, grinding, honing, polishing or heat treatment, and no outside work such as nitriding, stress relief or coating.
- Two shifts Monday to Friday at every station, no breaks, no overtime, no unmanned running: a part stays clamped overnight and the head cools down. No breakdowns other than the fault at CNC 3 and the stops of CNC 1.
- Parts rest four shift hours before they are measured. Nights are not counted.
- Rework sets a sleeve, at most twice, without a design release. A blocked part stays blocked; no new forging is started.
- The spindle model has one heat node and assumed constants. It makes the evidence consistent; it does not predict a real machine.
- SAP status codes and movement types follow common German usage. No SAP user has checked them yet.

## Checked while building

`build.py` stops if the story does not hold in the files: no sheet knows a date, drawing or purchase number before it existed; no mail is sent on a weekend or points to a site the reader cannot open; released orders have a complete folder; nothing is due while the plant is closed; the planted faults are there once and nowhere else; every order to the lift stands in both lists, a second or two apart before the change and 250 seconds after it; every tray is fetched from where it was put. `make_cases.py` stops if a printed line, a finding or a proof on the start page does not stand in the recording or in the file it names, or if a file was not opened at the minute shown. `make_start.py` looks up every time and every number of the lift story. `make_factory.py` stops if the page says something the files do not: every clue, every quoted mail, every date and every closed door is looked up.

## Tested so far

| When | What | Result |
|---|---|---|
| 24 Dec 2026 | The big fault at CNC 3, three separate runs of plain Claude on the plant files | cause found each time, 4 to 7 minutes |
| 25 and 27 Dec 2026 | Five questions, plain Claude, first with one department's files, then with the closed doors open | [`viewer/factory/ANSWERS.md`](viewer/factory/ANSWERS.md) |
| 27 Dec 2026 | The whole way with Claude for Manufacturing: set-up, defect report, cause, 8D report, the stops of CNC 1 | 9 of 10 points, an hour and a half: [`runs/2026-12-27`](runs/2026-12-27) |
| 27 Dec 2026 | Two ways to start, with the plugin: the broad question with the quality manager's own files, the same with all files, and one type of fault in a small folder | own files: no cause, but a way to go on; all files: the wrong filter, but it also opened 175 private mails; small folder: the wrong filter, and a page at the end. Side by side in [`ONE_FAULT.md`](ONE_FAULT.md) |
| 28 Dec 2026 | Why the holes are in the wrong place, with the plugin: the factory manager's 108 files, then 151 more from four departments | first the machine and a suspicion, then the filter. 15 minutes each, a third of the second round for reading and fitting the files together: [`runs/2026-12-28`](runs/2026-12-28) |
| 28 Dec 2026 | The lift that waits: the 22 files of the start page, one question, with the plugin and once more without it | the right cause both times. With the plugin 17 minutes and 10 of 10 points, without it 8 minutes and 9 of 10. The plugin added the form, not the finding: [`runs/2026-12-28_lift`](runs/2026-12-28_lift) |
| 30 Dec 2026 | The six questions of the start page, with the plugin, recorded from outside: every file and every program with the time | 10 of 10 points five times, 9 once, 19 to 39 minutes. Where each is weak and what it saw that we had not planned stands on the page of each recording in [`runs`](runs) |
| 1 Jan 2027 | Two questions with three folders that grow, 23, 31 and 194 files, six runs | cause: 6, 7 and 10 of 10 points right, the rest in part; output and yield: 3, 9 and 9. The right place and first step from the first folder on: [`runs/2027-01-01_stages`](runs/2027-01-01_stages) |
| 1 Jan 2027 | The lift with folders that grow, 2, 13 and 21 files, six runs, and nine more with other cuts of the same files | cause: 1, 6 and 10 of 10 points right; one list out of all files: 2, 7 and 9. With two files no cause, with one paper more the right suspicion, with both lists the proof: [`runs/2027-01-01_lift_stages`](runs/2027-01-01_lift_stages) |
| 2 Jan 2027 | Two cases in which the files lead the wrong way, too few and too many bad ones, six runs | wrong twice, and as planned: [`runs/2027-01-02_misled`](runs/2027-01-02_misled) |
| 2 Jan 2027 | The four tests in Claude Code on a Mac, twelve folders, with a web page as the report. **These are the answers on the start page** | 5 right, 1 right but not sure, 2 half right, 2 do not know, 2 wrong, in 2 to 6 minutes. Every folder came out as in the run before: [`runs/2027-01-02_terminal`](runs/2027-01-02_terminal) |
| 27 Dec 2026 | The defect report once more, another fresh Claude with the prepared folder | the same 13 bad and 20 doubtful parts, 20 minutes; found the wrong booking the first run had missed |

The runs show that the case can be solved, and where the AI has to give up. They are not a benchmark: one run each for most questions, simulated data, faults written by us, and AI and plugin come from the same maker as the program that wrote the files.

## Related work

**Others have tested the plugin too.** TechDraw AI let Claude Code work on the same jobs with and without it, 126 runs (December 2026, [report](https://dev.to/techdraw/benchmarking-anthropics-manufacturing-plugin-against-no-plugin-in-claude-code-126-headless-runs-1eae)): nearly all findings both ways, many more of the expected steps with the plugin, at about twice the price. How much data there is, and whether it is true, was not part of it. The IT/OT Insider tried the plugin on a simulated hydropower dam ([November 2026](https://itotinsider.com/what-is/claude-for-manufacturing/)).

Closest to the folders that grow: ORCA-bench (July 2026, [arXiv 2607.28545](https://arxiv.org/pdf/2607.28545)) gives AI agents 884 real incidents of IT systems, once with the systems' data and the code, once with the data alone. Claude Opus 4.7 finds the right cause in 29 % of them against 19 %, and makes up facts in 13 % against 31 %. Real cases are much harder than ours.

Looked for on 24 Dec 2026 as a base for the office side, not used: C4visual (MIT; a map of a manufacturer's systems by department, with a gearbox maker as example, no documents), OrgForge (files and chats of a software company), Worldloom (Apache-2.0; retail, bank, insurance). None of them has a German machine builder with order sheets, SharePoint sites and mailboxes, so this part is written from scratch.

Miravo by Litmus (AGPL-3.0) simulates live machine signals over OPC UA, Modbus, S7 and MQTT. The IT/OT Insider's demo plants (MIT) include a root-cause case with records and an answer key for a hydropower dam. No code or data from either is used here; the idea of a separate answer key and grading comes from the latter.

Also close (looked up 24 Dec 2026): cube4tec's "Velbrock", a commercial browser simulation of a fictional special-machine builder from inquiry to shipment, behind a password, no plant files offered. SimuLean (arXiv 2611.10602), an open 3D factory simulator driven by AI agents, with 18 modelling tasks. AssetOpsBench (arXiv 2506.03828) and PHMForge (arXiv 2604.01532), benchmarks for AI agents in maintenance with known answers. None of them has an engineer-to-order plant with scattered records and a known cause, as far as one round of search shows.
