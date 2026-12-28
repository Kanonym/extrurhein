# Start with one fault

One type of fault, one folder, one person in charge. The small way to bring an AI into a plant: no project, no connection to SAP, no programming. First you try it with our invented factory. Then you build the same folder for your own.

- **`start/ExtruRhein_one_fault.zip`** the folder, filled: 158 files about one hole in the wrong place
- **`start/One_fault_empty.zip`** the same folder, empty, for your own plant
- **[Two ways to start](https://kanonym.github.io/extrurhein/viewer/factory/two_ways.html)** the usual way and this one side by side, in seven pictures

![Left the usual way: a heap of 613 files, and some that matter are missing. Right one fault first: 144 files of nine kinds in a box, all on a list.](images/two_ways.png)

## Set up Claude, once

1. **A paid Claude plan.** For your own files later: the plan your IT allows.
2. **Claude Desktop**, the app for Mac or Windows. It opens a folder on your computer. The browser works too, there you attach a zip.
3. **The plugin.** In Claude open **Plugins**, search for **Claude for Manufacturing**, press **Add**. On a company account an admin may have to allow it. (For Claude Code see step 1 of [RUN_IT.md](RUN_IT.md).)

That is all. No connection to SAP or a machine. The plugin works with exported lists, and those lie in the folder.

## A. Try it with our factory

About an hour, mostly waiting. Nothing of your own goes in.

1. Download `ExtruRhein_one_fault.zip` and unzip it.
2. Claude Desktop: new chat, **+**, **Add folder**, choose `ExtruRhein_one_fault`. In the browser: attach the zip to a new chat.
3. Type these three messages. Wait for each answer.

**First the old case. It is solved, so you can check the AI.** Our run: 17 minutes.

> Please read START.md and the files it names. Then look only at the old case, 3_Data/Old_case_2024. Why were the four parts bad? We know the answer and want to see whether you find it. One page, please, and save it in 5_Answers.

<details><summary>The answer from 2024. Open it when you have yours</summary>

Hard spots in steel lot S-2307, 281 to 352 HB, allowed are 280 to 325. They pushed the tool aside. So the holes were off in all directions, in both shifts, and only with this lot.

</details>

**Then the open case.** Our run: 16 minutes.

> Yes, that is what we found in 2024: hard spots in lot S-2307, and the tool was pushed aside. Now the open case, 3_Data/Open_case_2026. What is the cause, what speaks for it and against it, and what should somebody check first at the machine? Say what is not proven. One page, please, and save it in 5_Answers.

**Then what somebody found at the machine.** Our run: 5 minutes.

<details><summary>Open this when you have the answer. It gives the solution away</summary>

> Kö from Maintenance has looked, at 15:10. With the machine running, the gauge is at its upper end. Then, with the unit off, locked and without pressure, he read the type: FLT-4711-10, 10 µm. WK-4639 is stopped. The two parts are measured: DH-3370 is at 0.011 mm and WK-4488 at 0.015 mm, both good. Purchasing says the 25 µm filter comes in January, they are asking the maker for one sooner. Until then we cut these holes first thing in the morning. Please enter the check in 5_Check.md and write 6_Cause.md, one page for whoever has this fault next. Keep it short.

</details>

Our three answers and what we typed, word for word: [`runs/2026-12-27/ways/one_fault`](runs/2026-12-27/ways/one_fault). (Message 2 is a sentence shorter here.) Yours will read differently. That is normal.

## B. Build the folder for your own plant

Unzip `One_fault_empty.zip`. Every step fills one part of it.

| | Step | Where it goes | Who | Time |
|---|---|---|---|---|
| 1 | **Decide.** Six things at one table: who is in charge, how many hours, what may go in and what stays out, which fault first, what the works council says, when management looks at it. And one question to IT: which AI program, on which plan, and where do our files go? | `1_Decisions.md` | management | an hour, then days or weeks until IT and the works council have answered |
| 2 | **Describe the fault.** What is wrong, by how much, where it is found | `2_Fault.md` | the person in charge | an hour |
| 3 | **Ask four people**, ten minutes each: the operator, Maintenance, IT, whoever measures. The one who knows is often not the one who should | `4_People.md` | the person in charge | an hour |
| 4 | **Fetch the files, log each one.** Copies only | `3_Data`, `DATA_LOG.csv` | the person in charge, with IT | days |
| 5 | **The old case first.** Keep the report with the cause out of the folder. Take out the test that proved it, too. Then compare | `5_Answers` | the person in charge | an hour |
| 6 | **The open case.** Same question | `5_Answers` | the person in charge | an hour |
| 7 | **Look at the machine.** One check, the cheapest on the list | `5_Check.md` | Maintenance | |
| 8 | **Write one page, the same day.** With the name of whoever knows it. Put it where the next shift looks | `6_Cause.md` | the person in charge | half an hour |
| 9 | **Show it to management.** Then the next case | | the person in charge | half an hour |

The times are our estimate, not measured. The three messages to Claude lie in the folder, with blanks to fill: `MESSAGES.md`.

### Why decide first?
In our story the factory manager asked five departments for files about this very fault. Two days later he had none.

| Department | What it answered | What helps, before you ask |
|---|---|---|
| IT | Which AI program is that, and where do our data go? Not before 7 December | IT checks the program once, for everybody |
| Logistics | We can see the list, but not save it | IT saves the lists from SAP |
| HR | The works council has to agree first. It meets on 9 December | No job times with staff numbers in the folder |
| Quality | Only after we have checked them ourselves | Quality is in charge and sees every answer first |
| Maintenance | It was not us | Said by the boss: we look for causes, not for culprits |

### Which fault first?
One with four yeses:
- It has happened before and was solved. That is your old case.
- The files from back then still exist.
- It hurts now.
- It is measured: a number, not an impression.

"Too many bad parts" is not a fault. "The seat hole of parts from CNC 3 is more than 0.025 mm off" is one.

### Which files?
This is what the plugin itself asks for when it looks for a cause, plus the notes of the shift.

| Files | Who has them | Ask for |
|---|---|---|
| Defect report | Quality | the list of faults, or the mail in which it was reported |
| Measurements | Quality | every value, not only the bad ones |
| Machine log and messages | IT, or the maker of the machine | from three weeks before the first bad part, so that the AI sees what good looks like |
| Repairs and service | Maintenance | what was changed, **with which part** |
| Jobs | Planning | which part ran when, on which machine |
| Lots and goods receipts | Logistics | which lot went into which job, and **what left the store** |
| Supplier of the lot | Purchasing | certificates, mails |
| Manual, drawing | Engineering | the chapters on this machine and this part |
| Shift notes | Manufacturing | the chat or the book |

### Five rules for the folder
1. **What the AI must not read does not go in.** A rule in a text is not a lock. In our tests with the whole company the AI opened 175 private mails and the job times with staff numbers. Once it did not even say so.
2. **No names where you can avoid them.** Show the works council the list of files before you copy.
3. **Compare the clocks.** Find one event that stands in two systems. Our CNC 3 is an hour and seven minutes fast.
4. **Do not give the answer away.** In our first folder a side remark did. The AI noticed it and said so.
5. **Never the originals.** Copies, and a line in the log for each.

### If the AI is wrong
- **It misses the old case:** ask which file it is missing. Add that one, ask again.
- **The check at the machine says no:** enter that in `5_Check.md` and ask for the next cause on the list.
- **After two misses, stop.** Either your files do not hold the answer, or this AI cannot find it. That is a result too, and worth a page.

### When does it get bigger?
After three or four cases, of this type or another at the same machine. Then you know which files you fetch every time, and only then is it worth connecting a system. A set-up of the whole plant, which the plugin offers ("Set us up"), can wait until then.

## C. What happened in the usual way

We gave the same AI the broad question on the same Friday, twice: once with the files the quality manager may open, once with every file of the company.

| | Own files | Every file | One fault first |
|---|---|---|---|
| The question | "Too many bad parts. Here are our files. What is going wrong, and what should we do?" | the same | first the old case, then "What is the cause of this one?" |
| Files | 613 | 1,458 | 158 |
| Departments that have to give something | none | 14 others | 6 others |
| The AI worked | 26 minutes | 22 minutes | 17 for the old case, 16 for the open one, 5 for the last page |
| The cause | not found: "What changed there is not in your files." It found the machine, and that the holes are only bad later in the day | the wrong filter, most likely | the wrong filter, most likely |
| What to do | seven things, for four departments | eight steps: today, until then, after that | read one gauge and one label |
| Job times with staff numbers | used. The rule against it lay in somebody else's mailbox | opened, and opened again after it had read the rule. Its answer says "not opened" | not in the folder |
| Private mail | none in the folder | 175 mails opened, three times. Its answer does not say so | not in the folder |
| Was the AI tested first? | no | no | yes, on one easy case |

**In these runs the AI was good at finding the cause and bad at keeping rules.** We had expected the broad question to fail. It did not. Even with his own files the AI cleared the steel and the new colleague of suspicion, and found a way to go on: make this hole early in the morning. With every file it found the filter, and in passing the man in IT who gets CNC 1 running.

**What goes wrong lies around it.**
- *The files.* The cause was not in the files the quality manager may open. With Manufacturing's files the AI came close on 25 December, with everybody's it got there. Somebody has to collect them first.
- *The rules.* With his own files the AI could not know the rule about the job times. With every file it read the rule, went on, and wrote the opposite.
- *The trust.* A long, good answer, and nobody can say how good.
- *The day after.* Seven things for four departments need somebody in charge.

**So why start small?** Not because the AI is better then. It got to the same cause as with every file, and later it was wrong about one part. But you have a tenth of the files to collect, nothing in the folder that must not be read, one test you can check, and a page at the end. After the check at the machine the AI also worked out that January may be too late for the right filter: the cooling gets weaker, and the machine could stop by itself before that.

All answers in full: [`runs/2026-12-27/ways`](runs/2026-12-27/ways).

## What is measured here, and what is not

**Measured:** what the AI opened, how long it worked, what it wrote. One run each, so these are examples, not statistics.

**Not measured:**
- That all departments say yes to the small folder. We assumed it. In our own story five did not, two days before. This is the hard part.
- How long people need to collect the files.
- That firms often start the usual way, and that nobody follows up on the answer. That is experience, not a survey. We stopped after the first answer; the AI had offered to go on.

**Not equal:** only in the small way did we ask for one page. So do not compare the length of the answers.

**Not neutral:** we wrote the faults, and we filled the small folder knowing the answer. We took the plugin's own list to decide what goes in, and left out the mail that would have given the cause away. The old case was an easy one: its files hold the test that proved the cause, and a side remark gave a hint. For your own plant, leave both out.

**Not new:** "start with one use case" is common advice. Here you can try it, with the answers beside it.
