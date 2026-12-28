# ExtruRhein plant simulation (v0.5)

**[Open the factory in your browser](https://kanonym.github.io/extrurhein/)** · [Two ways to start with AI](https://kanonym.github.io/extrurhein/viewer/factory/two_ways.html) · [Try it in your own Claude](ONE_FAULT.md)

[![The start of the factory page: a drawn factory seen from above, and the sentence "13 parts are wrong. Nobody has found out why."](images/factory.png)](https://kanonym.github.io/extrurhein/)

A fictional German builder of plastic extrusion lines with 250 people, simulated from the customer's order to shipping: the hall, **the files of 15 departments**, who may open them, and five things that go wrong. Made to show, and to test, how far an AI tool gets with what a manufacturer of this size can really hand over.

Everything is invented: company, orders, suppliers, people. Nothing comes from a real plant. The AI's answers are real and recorded. To keep a copy: the green button "Code", then "Download ZIP"; the page works from your own disk too, open `index.html`.

## Five ways in

| You want to | Do this | Time |
|---|---|---|
| look | [open the page](https://kanonym.github.io/extrurhein/) and press "Show me": eight steps, from the bad part to what you can do on Monday | 3 minutes |
| **start small** | **[ONE_FAULT.md](ONE_FAULT.md)**: one type of fault in one small folder, three messages to Claude, and an empty folder for your own plant. [Both ways side by side](https://kanonym.github.io/extrurhein/viewer/factory/two_ways.html) | an hour, mostly waiting |
| try | on the page, "Who knows what", "Where the files are": find out as Purchasing when the gearbox for 26-110 comes | 15 minutes |
| run the whole case | put `start/ExtruRhein.zip` into Claude, switch on the plugin Claude for Manufacturing and type seven messages: [RUN_IT.md](RUN_IT.md), no programming | one to two hours, mostly waiting |
| test another AI | give it the folder `out/company` and one of the questions below; compare with `out/answer_key` and with what Claude answered (`viewer/factory/ANSWERS.md`) | an evening |

## What is in it

| Folder | Content | For the investigator? |
|---|---|---|
| `out/plant_raw` | The files as they would lie around: MES and SAP exports, machine log, measuring protocols (PDF), maintenance list, shift chat, e-mails, an old 8D, the weekly quality slides. German. | Yes |
| `out/company` | The whole company on Friday 20 Nov 2026, 14:00: 15 departments, 19 SharePoint sites, 21 mailboxes, order sheets, plans, purchase orders, file server, SAP and MES exports, and lists of who may open what (`SharePoint/IT`). 1,458 files, German. Holds the plant files too; the SAP job list is completed there (all released jobs, end dates from the rough plan). Start with its `README.md`. | Yes |
| `out/plant_aligned` | The same fault after someone has joined the sources by hand: one table per topic, one clock. English. | Yes, instead of the raw files |
| `out/answer_key` | Cause, traps, planted data defects, a 10-point score, and the stops of CNC 1 that one man in IT knows how to end. `company_key.md`: the smaller faults planted in the office files | **No** |
| `start` | What a visitor downloads: the small folder about one fault, the same folder empty, and the whole company with open and with closed doors | Yes |
| `runs` | The recorded runs with Claude for Manufacturing: what was typed, every answer in full, every file it opened with the second, the documents | No |
| `out/company.json` | Departments, ways of the files and facts, read by the page. Names two of the planted faults. | No |
| `viewer/factory/index.html` + `data/` | The page: a guided start, 18 stations, five example faults, 15 departments with a file browser for all files, five questions with the closed doors in front of the proof, and the recorded run to play back. `two_ways.html`: the usual way and one fault first, step by step. **Both show the answers.** | No |
| `viewer/factory/ANSWERS.md` | What Claude answered on 25 Dec 2026, in full: each question with the files of one department, then with the doors open | No |

## The question to ask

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
python3 viewer/factory/make_factory.py   # the page and its folder data/; needs pdftotext (poppler)
python3 viewer/factory/make_ways.py      # the page "Two ways to start"
python3 viewer/factory/check.py          # optional, needs playwright: traffic, clicks, every file, window sizes
```

The same seed gives the same files, byte for byte, in any time zone. `Plant(fault=False)` in `sim/plant.py` runs the same weeks without the fault. The seed was picked from about a dozen so that the fault builds up visibly and stops a line within the period.

## What is simplified

- **The office is a model, not a survey.** Headcounts, prices, access rights, the 51 ways a file takes and how it takes them (by e-mail, by hand, at night, by itself) are assumptions. Counting them says something about this model, nothing about real companies.
- **Who may open what is made up too**, and so are the seven answers to the requests for access (18 and 19 Nov). That three of the seven doors are a matter of trust says something about how this story was written, nothing about real companies.
- The order sheet has 31 fields. It is a guess at what such a sheet holds, not copied from a real one.
- A mailbox holds only mails about these orders and a little daily business. Real ones hold thousands. Attachments are only there where the file exists.
- Five purchased parts per line; a real line has hundreds. Drawings are simple outlines with a title block, instructions have eight steps.
- Blasting and hardening by a partner are on the page but not in the files yet.
- Twelve station types, nine part types on seven routes, one operator per machine and shift. A real line has thousands of parts.
- Machining is cut short: no deep-hole drilling, grinding, honing, polishing or heat treatment, and no outside work such as nitriding, stress relief or coating.
- Two shifts Monday to Friday at every station, no breaks, no overtime, no unmanned running: a part stays clamped overnight and the head cools down. No breakdowns other than the fault at CNC 3 and the stops of CNC 1.
- Parts rest four shift hours before they are measured. Nights are not counted.
- Rework sets a sleeve, at most twice, without a design release. A blocked part stays blocked; no new forging is started.
- The spindle model has one heat node and assumed constants. It makes the evidence consistent; it does not predict a real machine.
- SAP status codes and movement types follow common German usage. No SAP user has checked them yet.

## Checked while building

`build.py` stops if the story does not hold in the files: no sheet knows a date, drawing or purchase number before it existed; no mail is sent on a weekend or points to a site the reader cannot open; released orders have a complete folder; nothing is due while the plant is closed; the planted faults are there once and nowhere else. `make_factory.py` stops if the page says something the files do not: every clue, every quoted mail, every date and every closed door is looked up.

## Tested so far

| When | What | Result |
|---|---|---|
| 24 Dec 2026 | The big fault at CNC 3, three separate runs of plain Claude on the plant files | cause found each time, 4 to 7 minutes |
| 25 and 27 Dec 2026 | Five questions, plain Claude, first with one department's files, then with the closed doors open | [`viewer/factory/ANSWERS.md`](viewer/factory/ANSWERS.md) |
| 27 Dec 2026 | The whole way with Claude for Manufacturing: set-up, defect report, cause, 8D report, the stops of CNC 1 | 9 of 10 points, an hour and a half: [`runs/2026-12-27`](runs/2026-12-27) |
| 27 Dec 2026 | Two ways to start, with the plugin: the broad question with the quality manager's own files, the same with all files, and one type of fault in a small folder | own files: no cause, but a way to go on; all files: the wrong filter, but it also opened 175 private mails; small folder: the wrong filter, and a page at the end. Side by side in [`ONE_FAULT.md`](ONE_FAULT.md) |
| 27 Dec 2026 | The defect report once more, another fresh Claude with the prepared folder | the same 13 bad and 20 doubtful parts, 20 minutes; found the wrong booking the first run had missed |

The runs show that the case can be solved, and where the AI has to give up. They are not a benchmark: one run each for most questions, simulated data, faults written by us, and AI and plugin come from the same maker as the program that wrote the files.

## Related work

Looked for on 24 Dec 2026 as a base for the office side, not used: C4visual (MIT; a map of a manufacturer's systems by department, with a gearbox maker as example, no documents), OrgForge (files and chats of a software company), Worldloom (Apache-2.0; retail, bank, insurance). None of them has a German machine builder with order sheets, SharePoint sites and mailboxes, so this part is written from scratch.

Miravo by Litmus (AGPL-3.0) simulates live machine signals over OPC UA, Modbus, S7 and MQTT. The IT/OT Insider's demo plants (MIT) include a root-cause case with records and an answer key for a hydropower dam. No code or data from either is used here; the idea of a separate answer key and grading comes from the latter.

Also close (looked up 24 Dec 2026): cube4tec's "Velbrock", a commercial browser simulation of a fictional special-machine builder from inquiry to shipment, behind a password, no plant files offered. SimuLean (arXiv 2611.10602), an open 3D factory simulator driven by AI agents, with 18 modelling tasks. AssetOpsBench (arXiv 2506.03828) and PHMForge (arXiv 2604.01532), benchmarks for AI agents in maintenance with known answers. None of them has an engineer-to-order plant with scattered records and a known cause, as far as one round of search shows.

## Licence

- Code (`build.py`, `sim`, `tools`, `viewer`): [MIT](LICENSE).
- Data, texts and pictures (everything else): [CC BY 4.0](LICENSE-DATA.md). Use and change them, also commercially, if you name the source: ExtruRhein by Kanonym, https://github.com/Kanonym/extrurhein
- The typeface Inter in `viewer/factory/font`: SIL Open Font License 1.1.

Product names belong to their owners. This project has no connection to Anthropic, SAP or Microsoft.
