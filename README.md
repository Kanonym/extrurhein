# ExtruRhein: watch Claude work on a factory's files

**[Open the page](https://kanonym.github.io/extrurhein/)** · [Folders that grow: the holes](https://kanonym.github.io/extrurhein/viewer/factory/stages.html) and [the lift](https://kanonym.github.io/extrurhein/viewer/factory/stages_lift.html) · [The lift, as a story](https://kanonym.github.io/extrurhein/viewer/factory/lift.html) · [The whole factory](https://kanonym.github.io/extrurhein/viewer/factory/factory.html) · [Try it yourself](https://kanonym.github.io/extrurhein/viewer/factory/index.html#try)

[![One recorded run as a short film. Left the folder with 22 files, in the middle a terminal in which Claude opens them and runs programs, right what it finds, and at the end the answer with the line behind it](images/watch.gif)](https://kanonym.github.io/extrurhein/viewer/factory/index.html#lift)

Five people in one factory have six questions. For each question there is a folder with files. You see **what lies in the folder, which files Claude opens, what its programs print, and which line in which file stands behind each sentence of the answer**.

The factory is invented: company, people, orders, files. The runs are real and recorded, word for word.

Claude is an AI that you write to. Claude for Manufacturing is a plugin for it, made by Anthropic as an example: 17 skills, that is pages with rules for one kind of work each, such as a breakdown, a defect report or a supplier's offer. Claude reads the page that fits and then works on the files.

## Six questions

| Question | What lies in the folder | Skill | Answer after | Points of ten | |
|---|---|---|---|---|---|
| Jens, IT: **Why does the lift wait?** Green lamp, no alarm | [22 files](out/lift): the lift's own list, orders, three stations, repairs, his notes | `breakdown-diagnosis` | 19 min | 10 | [watch](https://kanonym.github.io/extrurhein/viewer/factory/index.html#lift) · [zip](start/The_lift.zip) · [recording](runs/2026-12-30_lift) |
| S. Berger, Quality: **Why are the holes in the wrong place?** | [146 files](out/cases/holes): 128 measuring reports, the machine's list, services, steel, five talks | `ncr-writeup`, then `root-cause-capa` | 39 min, two answers | 9 | [watch](https://kanonym.github.io/extrurhein/viewer/factory/index.html#holes) · [zip](start/CNC3_holes.zip) · [recording](runs/2026-12-30_holes) |
| The factory manager: **How did Monday go in sheet metal?** | [10 files](out/cases/morning): plan, bookings, stops, repairs, costs, chat of the shifts | `daily-production-report` | 27 min | 10 | [watch](https://kanonym.github.io/extrurhein/viewer/factory/index.html#morning) · [zip](start/Sheet_metal_Monday.zip) · [recording](runs/2026-12-30_morning) |
| A. Lorenz, Purchasing: **Which of the three filters can I order?** | [10 files](out/cases/offers): our own sheet for the filter, three offers, SAP, approved suppliers | `supplier-quote-request` | 22 min | 10 | [watch](https://kanonym.github.io/extrurhein/viewer/factory/index.html#offers) · [zip](start/Filter_offers.zip) · [recording](runs/2026-12-30_offers) |
| S. Adler, Sales: **What does this customer really want?** | [11 files](out/cases/inquiry): three mails, a parts list, a drawing, what our machines can do, steel in stock, an old service report | `customer-inquiry-intake` | 25 min | 10 | [watch](https://kanonym.github.io/extrurhein/viewer/factory/index.html#inquiry) · [zip](start/Inquiry_Brabant.zip) · [recording](runs/2026-12-30_inquiry) |
| Jens, IT: **How do four lists get into one folder by themselves?** | [10 files](out/cases/four_lists): his notes, two answers by mail, four sample lists, the manual of the lift | `custom-connector` | 20 min | 10 | [watch](https://kanonym.github.io/extrurhein/viewer/factory/index.html#folder) · [zip](start/One_folder.zip) · [recording](runs/2026-12-30_four_lists) |

The points: a list of ten for each question, written before the run ([`out/answer_key`](out/answer_key)). One run each on 30 December 2026, Claude Opus 5.6. No finished run was left out; two recordings broke off before there was an answer, because of the way we had asked, and were started again. We made the files and gave the points ourselves. This shows how it works, it is not a benchmark. **Each recording has a page that tells minute by minute what happened, which sentence earned which point, where it is weak, and what people still do.**

**What does the plugin add?** Not the finding. Two days earlier we had asked the question about the lift twice: without the plugin the same cause after 8 minutes, 9 of 10 points; with it after 17 minutes, 10 points. Plain Claude also found the cause of the holes, in 4 to 7 minutes, without the two reports. The plugin brings the form: safety first, causes in order with proof for and against, a report as the trade knows it.

**These were not quite ordinary chats.** Before the question each run was told a page of rules: where to work, what to save, to answer in English ([`runs/RULES.md`](runs/RULES.md)). Nothing in it is about the case. Notes in its surroundings name ExtruRhein, and each run says in its last line that it did not use them.

## Do more files give a better answer? Two tests

On 1 January 2027 we asked the same questions with folders that grow, every time a new Claude. **Not the number of files decided, but whether the right one was among them.** Press a picture: every department, every answer and every report can be opened.

### Example 1: the holes. IT's files alone were enough for the right place

[![Input and output of three stages. With 23 files of IT Claude finds that the spindle cooling has been weak since the service on 29 October. With 31 files the same cause, no surer than before. With 194 files of all departments the reason: the wrong filter](images/three_folders.svg)](https://kanonym.github.io/extrurhein/viewer/factory/stages.html)

- **The files of IT were enough** for the right place, the right day and the right first step. The reason, a wrong filter, stood in what people had written: a mail, a service list, the store, the manual.
- **The lists of the factory manager did not make the cause clearer.** They added the plan, the efficiency and the date of a late line.
- **More files did not mean fewer mistakes.** With 31 files one date is wrong, with 194 one deadline comes too late, and twice the two answers of one folder disagree about the part that is on the machine.
- **The machine had said it 96 times.** It reported low flow from a week before the first bad part. Nobody had to react.

Skills `root-cause-capa` and `daily-production-report`. Folders: [`out/stages`](out/stages), or as zip [1](start/ExtruRhein_Test_stage_1.zip), [2](start/ExtruRhein_Test_stage_2.zip), [3](start/ExtruRhein_Test_stage_3.zip). Answers, reports, marks and weak points: [`runs/2027-01-01_stages`](runs/2027-01-01_stages). One run for each question and folder.

### Example 2: the lift. One more paper made the fault findable, one more list proved it

[![Input and output of three stages. With the chat and the list of repairs Claude names the new computer, but not what is wrong with it. With all that the factory can open: most likely its clock, 4 minutes 10 seconds. With the lift's own list: practically certain](images/three_folders_lift.svg)](https://kanonym.github.io/extrurhein/viewer/factory/stages_lift.html)

- **With two files Claude cannot know it, and says so.** It names the new computer, calls it a lead and asks for the vendor's report.
- **The right paper made the fault findable:** the vendor's report ("date and time set by the clock in the hall") or IT's list of computers, which says where each one takes its time from. Both lay in the factory all the time.
- **Only the second list proved it.** The office sent an order at 9:05:30, the lift got it at 9:01:21, four minutes before.
- **The list out of all files** joins 14,128 lines from five computers, line by line, and asks before it takes two spellings as the same.
- **We were wrong twice.** We had written down that the lift's own list alone, and later five files of notes, cannot show the cause. Claude named the clock both times. These runs are kept too, 14 in all.

Skills `breakdown-diagnosis` (Claude chose it itself, it is the one for a machine that stands) and `data-consolidate`. Folders: [`out/stages_lift`](out/stages_lift), or as zip [1](start/ExtruRhein_Lift_stage_1.zip), [2](start/ExtruRhein_Lift_stage_2.zip), [3](start/ExtruRhein_Lift_stage_3.zip). Answers, reports, marks and weak points: [`runs/2027-01-01_lift_stages`](runs/2027-01-01_lift_stages).

## Try it in five steps

1. **Claude**, with a paid plan, because such an answer takes 20 to 40 minutes. How much of your limit it uses, we did not measure. The app for Mac or Windows is the easiest.
2. **The plugin:** in Claude open [Plugins](https://claude.ai/plugins), look for *Claude for Manufacturing*, press *Add*. In a terminal: `claude plugin install claude-for-manufacturing@claude-plugins-official`. Anthropic offers it for its company plans, Team and Enterprise. If you cannot find it, try without: in our test the same cause, with less form.
3. **A folder:** download a zip from the table and unzip it. In a new chat press **+**, then **Add folder**. In a terminal: start `claude` inside the folder.
4. **The question:** copy it from [the page](https://kanonym.github.io/extrurhein/viewer/factory/index.html#try). It begins with the day of the story ("Today is Thursday, 26 November 2026, 09:00."), because Claude counts from today. If you take it from `typed.md` of the recording, put the day in front yourself. You do not need our page of rules.
5. **Compare** with the recorded answer and with the ten points in [`out/answer_key`](out/answer_key). Yours will use other words and take another number of minutes. For a fair test ask twice, with the plugin and without.

**The part you do not see.** Every folder is already filled. In a real plant that is the slow part: for the lift it takes Jens four hours to get four lists, and half of that time he waits for the one that only the maker of the lift can copy. It was so before AI, and it still is. [The story of the lift](https://kanonym.github.io/extrurhein/viewer/factory/lift.html) shows it.

## Ways in

| You want to | Do this | Time |
|---|---|---|
| see how it works | [open the page](https://kanonym.github.io/extrurhein/), choose a question, press "Watch it work" | 1 to 2 minutes for each question |
| read a recording | [`runs`](runs): minute by minute, with every file it opened, its programs, its documents, its answers | as long as you like |
| **begin in your own plant** | **[ONE_FAULT.md](ONE_FAULT.md)**: one type of fault in one small folder, three messages to Claude, and an empty folder for you. [Both ways side by side](https://kanonym.github.io/extrurhein/viewer/factory/two_ways.html) | an hour, mostly waiting |
| look around in the factory | [18 stations, 15 departments](https://kanonym.github.io/extrurhein/viewer/factory/factory.html) with all their files, and who may open them | as long as you like |
| run the big case | put `start/ExtruRhein.zip` into Claude, switch on the plugin and type seven messages: [RUN_IT.md](RUN_IT.md), no programming | one to two hours, mostly waiting |
| test another AI | give it a folder from `out` and the question; compare with `out/answer_key` and with what Claude answered | an evening |

To keep a copy: the green button "Code", then "Download ZIP". The page works from your own disk too, open `index.html`.

The fault of the lift is modelled on one that somebody lived through in a real plant; no file, number or name comes from there.

## What is in it

| Folder | Content | For the investigator? |
|---|---|---|
| `out/lift`, `out/cases/*` | The six folders above. German files, the talks and some notes in English. | Yes |
| `out/stages` | The same two questions with three folders: IT only (23 files), plus the factory manager (31), plus all departments (194) | Yes |
| `out/stages_lift` | The same for the lift: chat and list of repairs (2 files), plus all the factory can open (13), plus the lift's own list (21), and five other cuts of the same files | Yes |
| `out/company` | The whole company on Friday 20 Nov 2026, 14:00: 15 departments, 19 SharePoint sites, 21 mailboxes, order sheets, plans, purchase orders, file server, SAP and MES exports, and lists of who may open what (`SharePoint/IT`). 1,458 files, German. Start with its `README.md`. | Yes |
| `out/plant_raw` | The files about the holes as they would lie around: MES and SAP exports, machine log, measuring protocols (PDF), maintenance list, shift chat, e-mails, an old 8D, the weekly quality slides. German. | Yes |
| `out/plant_aligned` | The same fault after someone has joined the sources by hand: one table per topic, one clock. English. | Yes, instead of the raw files |
| `out/answer_key` | Causes, traps, planted data defects and the lists of ten points. `ANSWER_KEY.md`: the holes. `LIFT_KEY.md`: the lift. `CASES_KEY.md`: the four others. `STAGES_KEY.md` and `STAGES_LIFT_KEY*.md`: the folders that grow. `company_key.md`: the smaller faults planted in the office files | **No** |
| `start` | What a visitor downloads: the six folders, the two times three that grow, the small folder about one fault, the same folder empty, and the whole company with open and with closed doors | Yes, except the report |
| `runs` | The recorded runs: what was typed, every answer in full, every file it opened with the second, its programs, its documents | No |
| `viewer/factory` | The website. `index.html`: the six questions. `stages.html` and `stages_lift.html`: the folders that grow. `lift.html`: the story of the lift. `factory.html` + `data/`: the whole factory with a file browser. `two_ways.html`: the usual way and one fault first. **They show the answers.** | No |
| `viewer/factory/ANSWERS.md` | What plain Claude answered on 25 and 27 Dec 2026, in full: each question with the files of one department, then with the doors open | No |
| `sim`, `tools`, `build.py` | The programs that write the factory: the same files every time. `tools/record`: the small programs that wrote down what each run opened and ran | No |
| `images` | The pictures of this page | No |

## More questions to ask

The six questions above stand word for word in `runs/2026-12-30_*/typed.md`. For `out/plant_raw`:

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
python3 viewer/factory/make_stages.py    # the folders that grow, both examples; needs LibreOffice and Chrome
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
| 1 Jan 2027 | The lift with folders that grow, 2, 13 and 21 files, six runs, and eight more with other cuts of the same files | cause: 1, 6 and 10 of 10 points right; one list out of all files: 2, 7 and 9. With two files no cause, with four the right suspicion, with both lists the proof: [`runs/2027-01-01_lift_stages`](runs/2027-01-01_lift_stages) |
| 27 Dec 2026 | The defect report once more, another fresh Claude with the prepared folder | the same 13 bad and 20 doubtful parts, 20 minutes; found the wrong booking the first run had missed |

The runs show that the case can be solved, and where the AI has to give up. They are not a benchmark: one run each for most questions, simulated data, faults written by us, and AI and plugin come from the same maker as the program that wrote the files.

## Related work

Closest to the three folders: ORCA-bench (July 2026, [arXiv 2607.28545](https://arxiv.org/pdf/2607.28545)) gives AI agents 884 real incidents of IT systems, once with the systems' data and the code, once with the data alone. Claude Opus 4.7 finds the right cause in 29 % of them against 19 %, and makes up facts in 13 % against 31 %. Real cases are much harder than ours.

Looked for on 24 Dec 2026 as a base for the office side, not used: C4visual (MIT; a map of a manufacturer's systems by department, with a gearbox maker as example, no documents), OrgForge (files and chats of a software company), Worldloom (Apache-2.0; retail, bank, insurance). None of them has a German machine builder with order sheets, SharePoint sites and mailboxes, so this part is written from scratch.

Miravo by Litmus (AGPL-3.0) simulates live machine signals over OPC UA, Modbus, S7 and MQTT. The IT/OT Insider's demo plants (MIT) include a root-cause case with records and an answer key for a hydropower dam. No code or data from either is used here; the idea of a separate answer key and grading comes from the latter.

Also close (looked up 24 Dec 2026): cube4tec's "Velbrock", a commercial browser simulation of a fictional special-machine builder from inquiry to shipment, behind a password, no plant files offered. SimuLean (arXiv 2611.10602), an open 3D factory simulator driven by AI agents, with 18 modelling tasks. AssetOpsBench (arXiv 2506.03828) and PHMForge (arXiv 2604.01532), benchmarks for AI agents in maintenance with known answers. None of them has an engineer-to-order plant with scattered records and a known cause, as far as one round of search shows.

## Licence

- Code (`build.py`, `sim`, `tools`, `viewer`): [MIT](LICENSE).
- Data, texts and pictures (everything else): [CC BY 4.0](LICENSE-DATA.md). Use and change them, also commercially, if you name the source: ExtruRhein by Kanonym, https://github.com/Kanonym/extrurhein
- The typeface Inter in `viewer/factory/font`: SIL Open Font License 1.1.

Product names belong to their owners. This project is not by Anthropic, SAP or Microsoft and has no connection to them.
