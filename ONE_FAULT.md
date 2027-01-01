# Start with one fault

One type of fault, one folder, one person in charge. The small way to bring an AI into a plant: no project, no connection to SAP, no programming. First you try it with our invented factory. Then you build the same folder for your own.

- **`start/ExtruRhein_one_fault.zip`** the folder, filled: 158 files about one hole in the wrong place. 144 belong to the open case, 6 to an old one, 8 are notes
- **`start/One_fault_empty.zip`** the same folder, empty, for your own plant
- **[Two ways to start](https://kanonym.github.io/extrurhein/viewer/factory/two_ways.html)** the usual way and this one side by side, in seven pictures

![Left the usual way: a heap of 613 files, and some that matter are missing. Right one fault first: 144 files of nine kinds in a box, all on a list.](images/two_ways.png)

## Set up Claude, once

1. **A paid Claude plan.** Anthropic writes "paid plans" on [one page](https://claude.com/solutions/manufacturing) and "Team or Enterprise" on [another](https://www.claude.com/resources/articles/claude-for-manufacturing). If you cannot find the plugin, that may be why. On 28 December 2026 a seat on the Team plan cost 25 dollars a month, 20 if paid for a year, at least two seats ([prices](https://claude.com/pricing)). The hours of your people come on top.
2. **Claude Desktop**, the app for Mac or Windows. It opens a folder on your computer. The browser works too, there you attach a zip.
3. **The plugin.** In Claude open **Plugins**, search for **Claude for Manufacturing**, press **Add**. On a company account an admin may have to allow it. (For Claude Code see step 1 of [the long guide](https://github.com/Kanonym/extrurhein/blob/main/RUN_IT.md).)

That is all. No connection to SAP or a machine. The plugin works with exported lists, and those lie in the folder.

## A. Try it with our factory

In this folder every file is already there. In a real plant that is the long part, as in the story of the lift.

About an hour, mostly waiting. Nothing of your own goes in. The files are fetched, sorted and logged already. In your own plant that is the longest part.

You may know the cause from our pages. Claude does not: nothing in the folder names it.

**Something smaller first?** Take the lift from the start page ([watch it there](https://kanonym.github.io/extrurhein/viewer/factory/index.html#lift)): unzip `The_lift.zip`, 22 files, open the folder as in step 2 and type one question:

> Today is Tuesday, 24 November 2026, 13:40. The lift stands still again and again since yesterday. Green lamp, no alarm, the tray is there. In this folder is everything I could get. Why does it wait? Please answer in at most 80 words, everything else can go into a document.

What Claude answered us, with the plugin and without: [`runs/2026-12-28_lift`](https://github.com/Kanonym/extrurhein/tree/main/runs/2026-12-28_lift). Five more folders with ten to 146 files, each with one question, lie in [`start`](https://github.com/Kanonym/extrurhein/tree/main/start).

**The fault with the hole:**

1. Download `ExtruRhein_one_fault.zip` and unzip it.
2. Claude Desktop: new chat, **+**, **Add folder**, choose `ExtruRhein_one_fault`. In the browser: attach the zip to a new chat.
3. Type these three messages. Wait for each answer.

**First the old case. It is solved, so you can check the AI.** Our run: 17 minutes.

> Please read START.md and the files it names. Then look only at the old case, 3_Data/Old_case_2024. Why were the four parts bad? We know the answer and want to see whether you find it. One page, please, and save it in 5_Answers.

<details><summary>The answer from 2024. Open it when you have yours</summary>

Hard spots in steel lot S-2307, 281 to 352 HB, allowed are 280 to 325. They pushed the tool aside. So the holes were off in all directions, in both shifts, and only with this lot.

</details>

**Then the open case.** Our run: 16 minutes.

<details><summary>Open this when you have the first answer. It names the cause from 2024</summary>

> Yes, that is what we found in 2024: hard spots in lot S-2307, and the tool was pushed aside. Now the open case, 3_Data/Open_case_2026. What is the cause, what speaks for it and against it, and what should somebody check first at the machine? Say what is not proven. One page, please, and save it in 5_Answers.

</details>

If it did not find the old cause, say so: "No, it was hard spots in one steel lot. Which file would have shown you that?" Then go on.

**Then what somebody found at the machine.** Our run: 5 minutes.

<details><summary>Open this when you have the second answer. It gives the solution away</summary>

> Kö from Maintenance has looked, at 15:10. With the machine running, the gauge is at its upper end. Then, with the unit off, locked and without pressure, he read the type: FLT-4711-10, 10 µm. WK-4639 is stopped. The two parts are measured: DH-3370 is at 0.011 mm and WK-4488 at 0.015 mm, both good. Purchasing says the 25 µm filter comes in January, they are asking the maker for one sooner. Until then we cut these holes first thing in the morning. Please enter the check in 5_Check.md and write 6_Cause.md, one page for whoever has this fault next. Keep it short.

</details>

The facts in it come from our simulation, so they hold for your run too. It names three parts, also if your Claude did not speak of them.

Our three answers and what we typed, word for word: [`runs/2026-12-27/ways/one_fault`](runs/2026-12-27/ways/one_fault). (Message 2 is a sentence shorter here.) Yours will read differently. That is normal.

## B. Build the folder for your own plant

Unzip `One_fault_empty.zip`. It holds two folders: `For_you` with the texts to send, and `One_fault`, the one you open in Claude. The steps fill it. The files that end in .md are plain text: open them with the editor of your computer.

| | Step | Who | Time |
|---|---|---|---|
| 1 | **Decide.** Six things at one table: who is in charge, how many hours, what may go in and what stays out, which fault first, what the works council says, when management looks at it. And one question to IT: which AI program, on which plan, and where do our files go? (`1_Decisions.md`) | management | an hour, then days or weeks until IT and the works council have answered |
| 2 | **Describe the fault.** What is wrong, by how much, where it is found (`2_Fault.md`) | the person in charge | an hour |
| 3 | **Ask four people**, ten minutes each: the operator, Maintenance, IT, whoever measures. The one who knows is often not the one who should (`4_People.md`) | the person in charge | an hour |
| 4 | **Fetch the files, and note how they fit together.** Copies only. For each: who gave it, whose clock, which number stands for the part (`3_Data`, `DATA_LOG.csv`) | the person in charge, with IT | days |
| 5 | **The old case first.** Keep the report with the cause out of the folder. Take out the test that proved it, too. Then compare (`5_Answers`) | the person in charge | an hour |
| 6 | **The open case.** Same question (`5_Answers`) | the person in charge | an hour |
| 7 | **Look at the machine.** One check, the cheapest on the list. The machine stands still for it (`5_Check.md`) | Maintenance | half an hour |
| 8 | **Write one page, the same day.** Put it where the next shift looks (`6_Cause.md`) | the person in charge | half an hour |
| 9 | **Show it to management.** Then the next case | the person in charge | half an hour |

The times are our estimate, not measured. Steps 2 and 3 need nobody's yes, so do them while IT and the works council still decide. **If one of the four people names the cause, look there and stop.** In our own case the machine had reported too little cooling water 30 times in one week, and a look at the filter takes half an hour.

The three messages to Claude have blanks to fill: `For_you/MESSAGES.md`.

### Why decide first?
In our story the factory manager asked five departments for files about this very fault. Two days later he had none.

| Department | What it answered | What helps, before you ask |
|---|---|---|
| IT | Which AI program is that, and where do our data go? Not before 7 December | IT checks the program once, for everybody |
| Logistics | We can see the list, but not save it | IT saves the lists from SAP |
| HR | The works council has to agree first. It meets on 9 December | No job times with staff numbers in the folder |
| Quality | Only after we have checked them ourselves | Quality is in charge and sees every answer first |
| Maintenance | It was not us | Said by the boss: we look for causes, not for culprits |

### What to write to the departments
The text also lies in the empty folder, `For_you/ASK_FOR_FILES.md`.

> We want to find the cause of one fault: [the fault in one sentence]. We look for causes, not for culprits. [Name] is in charge.
>
> We use an AI program for it, Claude by Anthropic. IT agreed on [date], the works council has seen the list of files on [date].
>
> From you we need [file], from [three weeks before the first bad part] to today. Excel, CSV or PDF, as it comes out of the system; a photo of a page is fine too. Please leave date, time and the job number or part number in it. Please delete columns with names or staff numbers, and change nothing else.
>
> Two questions: whose clock is the time from, the machine's or the office's? And do others use another number for the same part or job?
>
> You see what we write about your area before anybody else does. If you cannot save the file yourself, tell us. By [day], please.

- **The job number is missing:** ask for part number and day. In our test 32 of 128 measuring reports had none. Claude matched them by the drawing number.
- **The machine's log:** time, part or program, temperatures, flows, loads, messages. One line a minute is plenty. **Save it today:** many machines overwrite it after a while.
- **There is only a list of alarms:** take it. In our case that list alone named the problem.
- **There is no log at all:** ask the maker for an export. Or write down for two weeks by hand: time, part, temperature, every stop.
- **You do not know which file matters:** nobody does at first. In our case the answer lay in a mail to Maintenance that nobody had asked for. So ask Claude what it is missing, and ask again.
- **Somebody says no:** ask what has to change for a yes, and write that down.

### What IT and the works council will ask
- **Which program?** Claude, with the plugin Claude for Manufacturing. Both by Anthropic.
- **Where do the files go?** To Anthropic. On the Team and Enterprise plans it does not train its models with them [by default](https://privacy.claude.com/en/articles/7996868-is-my-data-used-for-model-training). On personal plans [a setting decides](https://code.claude.com/docs/en/data-usage). Where the files are stored and for how long stands in the contract. Read it before the first copy.
- **Which files?** Show them the list, `DATA_LOG.csv`, before you copy.
- **Does anybody compare people?** You decide not to: no job times with staff numbers, no columns with names. But Claude checks every suspicion it finds in the files. In our runs it also checked "the new colleague", and cleared him. Say so beforehand.
- **Drawings of customers?** Leave them out until you have read the contract with the customer. Our folder holds none.
- **No IT department, no works council?** Then whoever looks after your computers checks the plan, and you tell your people which files go in.
- **Can it change something at the machine or in SAP?** Not in this way. It reads copies in a folder.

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
2. **As few names as possible.** Delete the columns. Our measuring reports still carry the initials of the person who measured, and the log of the files says so. The name of whoever knows the fix belongs on the last page, if he agrees.
3. **Compare the clocks.** Find one event that stands in two systems. Our CNC 3 has been 67 minutes fast since 25 October. Nobody had set it back to winter time.
4. **Do not give the answer away.** In our first folder a side remark did. The AI noticed it and said so.
5. **Never the originals.** Copies, and a line in the log for each.

### If the AI is wrong
- **The files of the old case are gone:** take a younger case, even a small one. Without any test, treat every answer as a guess until somebody has looked at the machine.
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

**The files decide, not the question.** Without the machine's log and the stock list the AI did not find the cause. With them it did, with the broad question and with the narrow one.

**So why start small?** Not because the AI is better then. Later it was wrong about one part. But you have a tenth of the files to collect, nothing in the folder that must not be read, one test you can check, and a page at the end. After the check at the machine the AI also worked out that January may be too late for the right filter: the cooling gets weaker, and the machine could stop by itself before that.

All answers in full: [`runs/2026-12-27/ways`](runs/2026-12-27/ways).

## What is measured here, and what is not

**Measured:** what the AI opened, how long it worked, what it wrote. One run each, so these are examples, not statistics.

**Not measured:**
- How long a person would need with the same files. Nobody has tried.
- That all departments say yes to the small folder. We assumed it. In our own story five did not, two days before. This is the hard part.
- How long people need to collect the files. In the run about the holes Claude read and lined up the files in 5 minutes. Before that somebody had saved the lists from SAP, copied the files into one folder and explained the names in the machine's log. We never timed that part, because our program wrote the files.
- That firms often start the usual way, and that nobody follows up on the answer. That is experience, not a survey. We stopped after the first answer; the AI had offered to go on.

**Not equal:** only in the small way did we ask for one page. So do not compare the length of the answers.

**Not neutral:** we wrote the faults, and we filled the small folder knowing the answer. We took the plugin's own list to decide what goes in, and left out the mail that would have given the cause away. The old case was an easy one: its files hold the test that proved the cause, and a side remark gave a hint. For your own plant, leave both out.

**Not new:** "start with one use case" is common advice. Here you can try it, with the answers beside it.
