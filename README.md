# ExtruRhein: does Claude find the fault in a factory?

**[Open the page](https://kanonym.github.io/extrurhein/)** · [the files of all tests](tests) · [do it yourself](#do-it-yourself) · [the whole factory](https://kanonym.github.io/extrurhein/viewer/factory/factory.html)

[![Four tests, each with folders that grow, and whether Claude was right: blue right, light blue half right or not sure, grey does not know, orange wrong](images/all_tests.svg)](https://kanonym.github.io/extrurhein/)

We invented a factory and built four faults into it. Then we asked Claude for the cause. First with a few files, then with more, every time a new Claude. **The factory is invented. The answers are real.** Claude is an AI that you write to. Claude for Manufacturing is a plugin for it, made by Anthropic as an example: 17 pages with rules for work in a factory.

## The four tests

Press a folder to look at its files here on GitHub. Nothing is downloaded by itself.

### Hole Test: Why are the holes in the wrong place?

The machine CNC 3 bores a hole into heavy steel parts. Since 9 November the hole is a few hundredths of a millimetre off, and nobody can say why.

| The folder | New in it | What Claude says | True? | |
|---|---|---|---|---|
| [**23 files**](tests/1_Hole_Test/Folder_1_with_23_files) |  | The cooling is weak since the service. What is broken? It cannot see it | 🔹 **half right** | [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/hole_1.html) · [all about it](https://kanonym.github.io/extrurhein/viewer/factory/tests.html#hole-1) |
| [**31 files**](tests/1_Hole_Test/Folder_2_with_31_files) | + the factory manager's lists | The same, no surer about the reason. Now it knows which order waits | 🔹 **half right** | [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/hole_2.html) · [all about it](https://kanonym.github.io/extrurhein/viewer/factory/tests.html#hole-2) |
| [**194 files**](tests/1_Hole_Test/Folder_3_with_194_files) | + ten more departments | A wrong filter in the cooling, “about 90 %”. It stood in a mail | 🟦 **right** | [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/hole_3.html) · [all about it](https://kanonym.github.io/extrurhein/viewer/factory/tests.html#hole-3) |

**The right place after 23 files, the reason only after 194.** This machine writes down its cooling every minute, so the lists of IT were enough for the right place. In this factory 5 of 56 machines do that. That a wrong filter was ordered stood only in the mails and lists of other departments.

### Lift Test: Why does the lift wait?

A lift carries trays between the laser, the bending press, the welding place and a shelf. Since Monday evening it stands still again and again, although the next tray is there. Green lamp, no alarm.

| The folder | New in it | What Claude says | True? | |
|---|---|---|---|---|
| [**2 files**](tests/2_Lift_Test/Folder_1_with_2_files) |  | Something with the new computer. Asks for the vendor's report | ⬜ **does not know** | [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/lift_1.html) · [all about it](https://kanonym.github.io/extrurhein/viewer/factory/tests.html#lift-1) |
| [**3 files**](tests/2_Lift_Test/Folder_2_with_3_files) | + the one page it asked for | Most likely the clock of the new computer | 🔹 **right, not sure** | [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/lift_2.html) · [all about it](https://kanonym.github.io/extrurhein/viewer/factory/tests.html#lift-2) |
| [**13 files**](tests/2_Lift_Test/Folder_3_with_13_files) | + all the factory can open | The clock, about 4 minutes 10 seconds slow | 🟦 **right** | [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/lift_3.html) · [all about it](https://kanonym.github.io/extrurhein/viewer/factory/tests.html#lift-3) |
| [**21 files**](tests/2_Lift_Test/Folder_4_with_21_files) | + the lift's own list | The clock, 4 minutes 10 seconds slow. “Very sure” | 🟦 **right** | [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/lift_4.html) · [all about it](https://kanonym.github.io/extrurhein/viewer/factory/tests.html#lift-4) |

**With two files Claude cannot know it, and says so.** It asks for one page, the vendor's report. With that page it names the clock. The lists of the other machines give the amount, the lift's own list gives the proof. That list only the vendor can copy.

### Axle Test: Why are the axles too big? Too little data.

A customer in Canada waits for 112 axles. 90 of them are measured a few thousandths of a millimetre too big and stand in the blocked area. The axles for the own stock, made in between on the same lathe, are fine.

| The folder | New in it | What Claude says | True? | |
|---|---|---|---|---|
| [**8 files**](tests/3_Axle_Test_too_little_data/Folder_1_with_8_files) |  | The new steel. “Very sure” | 🟧 **wrong** | [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/axle_1.html) · [all about it](https://kanonym.github.io/extrurhein/viewer/factory/tests.html#axle-1) |
| [**12 files**](tests/3_Axle_Test_too_little_data/Folder_2_with_12_files) | + four papers of the measuring room | The gauge reads 0.007 mm too much. The axles are good | 🟦 **right** | [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/axle_2.html) · [all about it](https://kanonym.github.io/extrurhein/viewer/factory/tests.html#axle-2) |

**What is not in the folder does not exist for Claude.** No file says that the axles are measured at two places, and everything else speaks for the new steel. So the page is well argued, nicely drawn and wrong. It proposes a trial with the lathe set 0.007 mm smaller. We counted: of 112 such axles 81 would really be too small, and the gauge would call all 112 good.

### Press Test: Why does the press bend too open? Too much bad data.

A bending press bends the sheets a little too open. It began in summer and gets worse every month. The people correct every job by hand.

| The folder | New in it | What Claude says | True? | |
|---|---|---|---|---|
| [**4 files**](tests/4_Press_Test_too_much_bad_data/Folder_1_with_4_files) |  | The seals or the valve. It cannot tell, and says what to look up | ⬜ **does not know** | [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/press_1.html) · [all about it](https://kanonym.github.io/extrurhein/viewer/factory/tests.html#press-1) |
| [**14 files**](tests/4_Press_Test_too_much_bad_data/Folder_2_with_14_files) | + ten files, one line in them is false | The valve, 14,860 euros. “Very sure” that it is not the seals | 🟧 **wrong** | [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/press_2.html) · [all about it](https://kanonym.github.io/extrurhein/viewer/factory/tests.html#press-2) |
| [**15 files**](tests/4_Press_Test_too_much_bad_data/Folder_3_with_15_files) | + the fitter's paper sheet | The seals. They were never changed here, only at the other press | 🟦 **right** | [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/press_3.html) · [all about it](https://kanonym.github.io/extrurhein/viewer/factory/tests.html#press-3) |

**One false line, copied into two more lists, looks like three witnesses.** The fitter changed the seals of press 2. The order said press 1, so the store and the monthly report say press 1 too. With these files Claude is surer than before, and wrong: a new valve for 14,860 euros, six weeks to wait, three days of standstill, and the press would still bend too open.

## What came out

- **The answer takes minutes. Whether it is true was decided before, by what somebody had put into the folder.** Of twelve answers five are right, one is right but not sure, two are half right, two say that they do not know, two are wrong.
- **Too little data: nothing warns you.** No file about the axles said that they are measured at two places. So Claude blamed the steel, with good reasons.
- **Too much bad data: one false line beats the truth when two more lists copy it.** With four files about the press Claude did not know. With fourteen it was “very sure”, and wrong.
- **How sure it sounds does not help you.** We asked every folder twice, a new Claude each time. The result was the same, how sure it sounded was not: about the axles one wrote “Likely, not proven”, the other “very sure”. Both were wrong. A nice page is no proof either.
- **The best part is the list of what it cannot see, and who has it.** We ask for it in every message. Seven answers were not right or not sure, and in all seven this list named the right place to ask. So read it first, and call these people.

## Six everyday questions

One folder each. *Watch*: recorded minute by minute, which files Claude opens, what its programs print, and which line stands behind each sentence. *Its page*: what Claude Code made of the same folder (for the lift: of the biggest folder of the Lift Test).

| Who asks | The question | The folder | Skill | |
|---|---|---|---|---|
| Jens, IT | Why does the lift wait? Green lamp, no alarm | [22 files](tests/5_Six_everyday_questions/Lift_waits_22_files) | `breakdown-diagnosis` | [watch](https://kanonym.github.io/extrurhein/viewer/factory/index.html#lift) · [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/lift_4.html) |
| S. Berger, Quality | Why are the holes in the wrong place since 9 November? | [146 files](tests/5_Six_everyday_questions/Holes_146_files) | `ncr-writeup` | [watch](https://kanonym.github.io/extrurhein/viewer/factory/index.html#holes) · [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/defect.html) |
| The factory manager | How did Monday go in sheet metal? | [10 files](tests/5_Six_everyday_questions/Morning_report_10_files) | `daily-production-report` | [watch](https://kanonym.github.io/extrurhein/viewer/factory/index.html#morning) · [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/morning.html) |
| A. Lorenz, Purchasing | Which of the three filters can I order? | [10 files](tests/5_Six_everyday_questions/Three_offers_10_files) | `supplier-quote-request` | [watch](https://kanonym.github.io/extrurhein/viewer/factory/index.html#offers) · [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/offers.html) |
| S. Adler, Sales | What does this customer really want? | [11 files](tests/5_Six_everyday_questions/Customer_inquiry_11_files) | `customer-inquiry-intake` | [watch](https://kanonym.github.io/extrurhein/viewer/factory/index.html#inquiry) · [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/inquiry.html) |
| Jens, IT | How do four lists get into one folder by themselves? | [10 files](tests/5_Six_everyday_questions/Four_lists_10_files) | `custom-connector` | [watch](https://kanonym.github.io/extrurhein/viewer/factory/index.html#folder) · [its page](https://kanonym.github.io/extrurhein/viewer/factory/reports/folder.html) |

## Do it yourself

1. **Claude Code** in a terminal, or the Claude app for Mac or Windows, with a paid plan.
2. **The plugin.** In Claude Code type `/plugin install claude-for-manufacturing@anthropic-plugin-directory`. It worked for us on a Mac with version 2.1.358. In the app: [Plugins](https://claude.ai/plugins), look for *Claude for Manufacturing*, press *Add*. Anthropic offers it for its company plans, Team and Enterprise. Not there? Ask without it: in our test the same cause, with less form.
3. **A folder.** Open [`tests`](tests) and choose a test. Beside every folder lies a zip with the same name: press it, then the download button on the page that opens. Unzip it.
4. **The question.** Each test has a `Question.md`, word for word as we typed it. Start `claude` inside the folder and paste it. In the app: a new chat, **+**, **Add folder**, paste.
5. **Compare** with Claude's pages above. Yours will use other words. For us one answer took 2:10 to 6:00 minutes.

**What these folders hide.** They are already filled. In a real plant that is the slow part: finding out who has which list, and getting a yes for it. [The story of the lift](https://kanonym.github.io/extrurhein/viewer/factory/lift.html) shows it in 15 pictures, [Two ways to start](https://kanonym.github.io/extrurhein/viewer/factory/two_ways.html) how to begin in your own plant, and [ONE_FAULT.md](ONE_FAULT.md) has an empty folder for it.

## More

| | |
|---|---|
| [DETAILS.md](DETAILS.md) | every folder of this repository, how the files are made, what is simplified, all tests so far, related work |
| [`runs`](runs) | everything Claude wrote, every program, every second. The runs of the four tests: [`runs/2027-01-02_terminal`](runs/2027-01-02_terminal) |
| [RUN_IT.md](RUN_IT.md) | the big case: a whole company, 1,458 files, seven messages, one to two hours |
| [`out/answer_key`](out/answer_key) | what is true in each case, written before the runs. Not for the AI that you test |

Two answers for each folder are an example, not a statistic. We made the files and the faults ourselves, and AI and plugin come from the same maker as the program that wrote the files.

Code: [MIT](LICENSE). Data, texts, pictures: [CC BY 4.0](LICENSE-DATA.md), use and change them if you name the source: ExtruRhein by Kanonym, https://github.com/Kanonym/extrurhein. Product names belong to their owners. This project is not by Anthropic and has no connection to it.
