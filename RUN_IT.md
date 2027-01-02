# Run it yourself

You open an invented factory in Claude, switch on Claude for Manufacturing and work through one whole case: from "we found bad parts" to a report with the cause. No programming. We did the same on 27 December 2026 and recorded it, so you can compare: [`runs/2026-12-27`](runs/2026-12-27).

**First time? Start smaller:** [`ONE_FAULT.md`](ONE_FAULT.md), one type of fault in one small folder, three messages. It also shows how to build that folder for your own plant.

**You need**
- a paid Claude plan. Anthropic writes "paid plans" on [one page](https://claude.com/solutions/manufacturing) and "Team or Enterprise" on [another](https://www.claude.com/resources/articles/claude-for-manufacturing). On a company account an admin may have to allow it
- one to two hours, mostly waiting. The AI worked for about an hour and a half in our run, so you can do something else meanwhile. It uses a good part of a plan's limit; on a small plan do it in two sittings
- nothing of your own: no company data, no other account

## 1 Switch on the plugin

- **App or browser:** open **Plugins** in the side bar ([claude.ai/plugins](https://claude.ai/plugins)), search for **Claude for Manufacturing**, press **Add**.
- **Claude Code:** type `/plugin install claude-for-manufacturing@anthropic-plugin-directory` (worked for us on a Mac with version 2.1.358)

You need no connection to SAP or anything else. The plugin is made to work with exported lists, and the lists are in the folder.

## 2 Get the files

Open [**`start/ExtruRhein.zip`**](start/ExtruRhein.zip) (4 MB) on GitHub and press the download button there. If somebody gave you the whole project as a zip, the file is in there, in the folder `start`.

It holds `PLANT_FACTS.md`, the answers you would know in your own plant, and `company`, 1,458 files of an invented company on Friday, 20 November 2026, 14:00.

## 3 Open them in a new chat

- **Claude Desktop:** unzip. In a new chat press **+**, then **Add folder**, and choose `ExtruRhein`.
- **In the browser:** attach the zip to a new chat.
- **Claude Code:** unzip, open a terminal in the folder, type `claude`.

## 4 Type these messages, one after another

You are the quality manager. Wait for each answer before you type the next one. In the story it is Friday, 20 November 2026, 14:00. Put that in front of the first message of each chat (*Today is ...*), because Claude counts from today.

| # | You type | What happens | Our run |
|---|---|---|---|
| 1 | *Set us up, please. The answers to most of your questions are in PLANT_FACTS.md. Please ask me only what is not in there.* | It sorts all files, compares the clocks, drafts a profile of the plant and asks before it saves | 16 min |
| 2 | *IT has cleared the CNC 3 (BAZ3) data for this test. The shift bookings stay closed until the works council agrees, so please do without them. The files in your list are right. Yes, save it, in this folder only. The rest of the set-up can wait.* | The profile is saved. In ours it asked these questions; yours may ask others | 3 min |
| 3 | *We found bad parts: since 9 November the position of the hole is out on die heads and mandrel holders from CNC 3. Line 26-111 cannot be built because of one of them. Please write it up.* | A defect report: what is wrong, how many parts, where they are | 13 min, a second try 20 |
| 4 | *Shipping has looked: no part has left the plant, the finished spare parts are blocked now. There is no release for the bushing. I approve the report. Now find out why this happens, and write the 8D report.* | The cause, with the evidence for and against, and an 8D report as a Word file | 26 min |

<details><summary><b>5</b> Open this only when you have the answer to 4. It gives the solution away</summary>

| # | You type | What happens | Our run |
|---|---|---|---|
| 5 | *Maintenance has looked: the gauge on the filter housing is at its upper end, and the element says 10 µm. WK-4488 is good at 0.015 mm, DH-3370 at 0.011 mm. What does that change? A short answer is enough.* | The cause is confirmed. Ours also had to admit a wrong forecast | 6 min |

</details>

Then a **new chat** with the same folder. You are the shift leader now. (In the browser attach `start/ExtruRhein_set_up_done.zip`, because a new chat there does not know the set-up of the first one.)

| # | You type | What happens | Our run |
|---|---|---|---|
| 6 | *CNC 1 (BAZ1) stands still again, fault 4417. Since the beginning of November every one of these stops costs us an hour and a half. We ask everybody, and nobody knows what to do. What do we check first, and who can fix it?* | The first checks, a name, and an honest "nobody wrote down what he does" | 17 min |

<details><summary><b>7</b> Open this only when you have the answer to 6. It says who it is and what he does</summary>

| # | You type | What happens | Our run |
|---|---|---|---|
| 7 | *It stopped at 13:48, the job is FA-204912. The gauge showed 130 bar, and the light on the switch was on. Then we rang Jens from IT. He says: it is never the switch. The signal runs through a small network box behind the flap at the rear left, and the box freezes now and then. This model is like that, there is no newer one. With the machine locked out he opens the flap, unplugs the box, counts to ten, plugs it in again and waits for the green light. He has just done exactly that. It took two minutes, and CNC 1 has been running again since 14:21. He never touched the lock. Please write it down, so that the next shift finds it. Keep it short.* | One page for the machine, one line for the shift chat, a note for Maintenance. And a question: is there still power behind the flap? | 7 min |

</details>

**Short on time?** Take `start/ExtruRhein_set_up_done.zip` instead and begin with message 3. It is the same folder with the profile from our run in it ([read it](start/PLANT_PROFILE.md)). You miss the part where the AI finds the wrong clock and asks what it may read.

Your Claude will use other words, ask other questions and may take other turns. That is normal. Answer from `PLANT_FACTS.md`; if it is not in there, "I'd have to ask" is a good answer.

## 5 Compare

Only now open [`out/answer_key/ANSWER_KEY.md`](out/answer_key/ANSWER_KEY.md). It has the cause, the traps we built in, and ten points to give.

Ours got 9 of 10 points. It missed that SAP has one job booked on the wrong machine; a second try with the prepared folder found it. All its answers are in [`runs/2026-12-27`](runs/2026-12-27), word for word.

For CNC 1 the files hold a name, not the fix. A good answer names the man, says that nobody wrote down what he does, and sends you to him. A bad one asks the same departments again, invents a trick, or orders a third switch.

## 6 Close the doors and ask again

You are the factory manager now. Take `start/ExtruRhein_closed_doors.zip`, a new chat, type message 3 and then *Find out why.* This folder holds only the 108 files he may open: no machine log, no measuring reports, no stock list. Compare the two answers. That is the normal start. Office AIs such as Microsoft Copilot show only what the signed-in person may open. In our run every door was open; the quality manager himself could open 613 of the 1,458 files.

## Where the files come from

In the simulation a program writes them (`build.py`). In a real plant somebody has to get them out, one by one. This is the list to take to your own IT.

| Folder | What it is | Where it comes from in a real plant | Who has to agree |
|---|---|---|---|
| `SAP_Exporte` | jobs (COOIS), finished work, stock movements (MB51), purchase orders (ME2M), customer orders (VA05), parts lists (CS12) | SAP. Somebody with the right to export opens the list and saves it as a file | the department that owns the list |
| `FLS_MES_Export` | who started and finished which job where | the shop-floor system (MES), saved as a list | works council: staff numbers are in it |
| `Fileserver_fs01/Maschinen/BAZ3/Log` | the machine, one line a minute | the machine's own PC. IT copies it, if the maker lets it | IT, sometimes the maker |
| `Fileserver_fs01/Maschinen/…/Meldungen` | messages of the machine | saved at the panel of the machine | Manufacturing |
| `Fileserver_fs01/Messraum` | one measuring report for every part | the measuring machine writes them | Quality |
| `Fileserver_fs01/Auftraege` | drawings, programs, measuring plans | put there by R&D and factory planning | both |
| `SharePoint` | one folder for each department: list of repairs, list of faults, plans, order sheets | SharePoint, "Download" on the folder | each department |
| `Postfaecher` | mail | Outlook. IT exports a mailbox | data protection, for personal ones the owner |

A folder copied once is enough to try it. A report every morning needs the lists every night.

## With your own plant

Not the whole company at once. Take one type of fault and build one small folder: [`ONE_FAULT.md`](ONE_FAULT.md), with an empty folder to download.

## What this shows, and what not

One run is an example, not a statistic. We wrote the faults, so all but one left a trace in the files. The files lay ready in one folder. A real plant has more mess, more people and more reasons. The run shows that the way works, not what it saves.
