"""The words of the second example, the lift, on the page "The same two questions, three folders". Findings and marks are ours; every quote is looked up by make_stages.py in the answer or the report."""
A, R = "in the answer", "in the report"
MANY = "LiftControl_20261116.log to LiftControl_20261124.log"
DOOR = ["Example 2: the lift", "Here one paper made the difference. With two files Claude has a lead, with the one page it asks for the likely cause, with the lift's own list the proof."]
PICTURE = ["A lift stands still, and nobody knows why.", "The lift waits. Which folder shows why?", "Claude for Manufacturing looks for a fault. What changes when one more list comes in?"]
META = dict(TITLE="The lift waits: three folders for Claude for Manufacturing in an invented factory", DESC="A lift stands still, green lamp, no alarm. Claude for Manufacturing gets the same question three times: with what people know, with the factory's lists, and with the lift's own list.",
            OG="The lift waits. Which folder shows why?", OGDESC="Green lamp, no alarm. When does an AI find the fault? Recorded runs in an invented factory.", PIC="preview_stages_lift.png")
WHAT = {"Shift leaders": "their chat", "Maintenance": "list of repairs", ("Maintenance", 2): "the vendor's report", "IT": "1,317 orders to the lift, lists of computers and changes", "Laser": "1,074 lines", "Bending press": "1,102 lines", "Welding": "1,112 lines", "The lift": "9,523 lines, and its manual. Only the vendor has the password"}
STAGE = ["Chat and list of repairs", "plus all the factory can open", "plus the lift's own list"]
ASKS = ["Why does the lift wait?", "Put everything into one list"]

# (finding, what is not in it) for each stage and question
OUT = [
 [("The new computer in the lift. But “what exactly is wrong on it, your files do not show”.", "It asks for the vendor's report: “the paper most likely to show the real cause”. With that page added, a new Claude says: most likely the clock."),
  ("No list. “Neither file contains a transport, order or tray number.”", "It asks for the orders, for the lift's list and for the vendor's report.")],
 [("Most likely the clock of the new computer. It is 4 minutes 10 seconds slow.", "“Very likely, not proven”: a waiting time built into the computer would look the same."),
  ("One list, 1,317 transports. Since the new computer all 138 come late.", "When the lift really started, and what its clock said. That is only in the lift's own list.")],
 [("“Practically certain”: the clock of the lift is 4 minutes 10 seconds behind.", "Why it stays wrong: “likely, but not seen”. Only the vendor can look."),
  ("14,128 lines from five computers in one list. For 140 transports the lift's clock does not fit.", "It corrects nothing. First it asks for a yes to six rules, such as: K109 and 0109 are one tray.")]]

# only for the page of the recordings
MORE = """## In which order we did it

| When | Folders | What we had expected | What came out |
|---|---|---|---|
| 10:59 | the lift's list alone, also what people wrote, all files: two questions each | [first list of points](../../out/answer_key/STAGES_LIFT_KEY_first.md): the lift's list alone cannot tell which clock is wrong | wrong, Claude named the lift's clock, "very likely" |
| 11:21 | notes with the vendor's report and all the factory can open: two questions each. The lists of IT alone: the cause | [second list](../../out/answer_key/STAGES_LIFT_KEY_second.md): the notes give several suspects | wrong, the clock was the first suspicion, "medium" |
| 11:39 | chat and list of repairs: two questions. Notes without the vendor's report: the cause | [third list](../../out/answer_key/STAGES_LIFT_KEY.md): the new computer, but not what is wrong with it | right for two files. With four files Claude named the clock as its best lead |
| 12:33 | chat, list of repairs and the vendor's report: the cause | the clock as a suspicion. Our page said since 12:22 that the report alone is enough for that. We had only tried it together with IT's list, so we caught up on it | right, "likely, not proven" |

The ten points stayed the same, only the order of the folders changed. At 11:38 our machine started again; the five runs of that time went on by themselves. In the run of 12:33 our recorder stood still from 12:47:01 to 12:48:45, our mistake; for that time only the saved files show what was done. Three more lists out of all files were made on the way: [the lift's list alone](also_lift_alone_list/reply_1.md), [with what people wrote](also_lift_and_words_list/reply_1.md), [the notes](also_notes_with_report_list/reply_1.md)."""

# what each finding rests on: (words, who, a part of the file's name). The generator checks that the run really opened such a file
CHAT, REP, ORD, VEND, PCS, UPD, LAS, PRS, WLD, LOG, MAN = ("shift chat", "Shift leaders", "Teams-Export"), ("list of repairs", "Maintenance", "Wartungsliste"), ("orders", "IT", "Transportauftraege"), ("vendor's report", "Maintenance", "Servicebericht"), ("list of computers", "IT", "Rechnerliste"), ("changes", "IT", "Aenderungen"), ("laser", "Laser", "LASER1"), ("press", "Bending press", "KANT2"), ("welding", "Welding", "SCHWEISS1"), ("the lift's list", "The lift", "LiftControl"), ("manual", "The lift", "Handbuch")
REST = [
 [[CHAT, REP], [CHAT, REP]],
 [[ORD, VEND, PCS, LAS, PRS, WLD, UPD], [ORD, LAS, PRS, WLD, VEND, PCS, UPD]],
 [[LOG, ORD, MAN, VEND, PCS, UPD], [LOG, ORD, LAS, PRS, WLD, MAN, VEND, PCS]]]

# other cuts of the same 21 files: folder of the run, folder of the files, its name, what Claude found, the rest, sentences that must stand in the answer
ALSO = [
 ("also_one_paper_more_cause", "Also tried - 3 files - stage 1 plus the report of the vendor", "Stage 1, plus the vendor's report", "Most likely the clock: “likely, not proven”", "One paper more, the one that Claude asked for in stage 1. Two lines in it were enough: the time was set by the clock in the hall, and the new computer reaches nothing that would correct it.", ["Most likely the clock of the lift's new control computer", "Likely, not proven: it is the clock.", "The manufacturer, Ohlwein, set it by the hall clock. The new computer can reach only the FLS, so no time server corrects it."]),
 ("also_notes_without_report_cause", "Also tried - 4 files - notes without the report", "Notes, without the vendor's report", "The clock as “best lead”, “not proven”", "The idea came from one column in IT's list of computers: where each of them takes its time from.", ["My best lead is the clock", "Clock: not proven."]),
 ("also_notes_with_report_cause", "Also tried - 5 files - notes with the report", "Notes, with the vendor's report", "The clock, as the first suspicion: “medium”", "Both papers together: the old computer took its time from the office server, the new one was set by the clock in the hall. For a proof it was not enough.", ["The clock is the reason: medium."]),
 ("also_it_alone_cause", "Also tried - 10 files - the lists of IT alone", "The lists of IT alone", "4 minutes 10 seconds, most likely the clock: “fairly sure, not proven”", "It does not know that the vendor was there, and looks for the reason at the office server.", ["Fairly sure, not proven:"]),
 ("also_lift_alone_cause", "Also tried - 8 files - the list of the lift alone", "The lift's own list alone", "The clock: “very likely”", "We had thought this list alone cannot show it. Claude saw that since Monday the people come back from their breaks two to three minutes too early. So the clock must be wrong, not the people.", ["very likely", "come back from them 2 to 3 minutes too early"]),
 ("also_lift_and_words_cause", "Also tried - 11 files - the list of the lift and what people wrote", "The lift's list and what people wrote", "The clock: “high, but not confirmed”", "Now also who set it, when and how.", ["high, but not confirmed"])]

W = dict(
    h="The lift waits. Which folder shows why?",
    p=["<b>The case.</b> On Monday, 23 November, the vendor puts a new computer into the lift. Its clock is set by hand and is 4 minutes 10 seconds slow. The lift drives by this clock. So the tray is there, and the lift waits. Green lamp, no alarm.",
       "<b>The test.</b> Two questions, three folders, each time a new Claude that knows nothing of the others. This time the folder grows the way the day goes. In the morning there are a chat and a list of repairs. By noon the factory has opened all it can open itself. In the afternoon the vendor brings the lift's own list, because only he has the password.",
       "<b>The factory is invented. The runs are real.</b>"],
    chart=dict(h="What really happened", y="Minutes from the start time of an order until it is done: the same moves in two lists", a="Mon 23 Nov: new computer in the lift", a2="23 Nov: new computer", b="the office computer's list: 5 minutes", b2="office list: 5 min", c="the lift's own list: 1 minute, as always", c2="the lift's own list: 1 min", d="16 Nov", e="24 Nov",
               aria="By the list of the office computer a move takes one minute until Monday 23 November, and five minutes since the lift got a new computer. By the lift's own list it takes one minute all the time"),
    key=["new in this stage", "already there", "One small sheet is one file. Press a name to see its files."],
    pts=["What can each folder answer?", "Ten points for each question, written down before the runs. Press a mark to see the sentence that earned it.", "The point"],
    leg=dict(r="right", l="only suspected, only in part, or with a flaw", c="says that its files do not show it", m="does not mention it"))
W["in"] = "What lies in the folder"; W["rest"] = "It rests on"
W["also"] = ["Which folder is enough?", "We cut the same 21 files in six other ways too. For the <b>idea</b> that it is the clock, one paper more than in stage 1 was enough, the vendor's report. IT's list of computers does it too. For the <b>amount</b>, 4 minutes 10 seconds, it took the orders or the lift's own list. For the <b>proof</b> it took both."]
PTS = [
 [("What it does while it stands", "It has the order and waits for the start time in it, by its own clock",
   ("c", "asks what it is waiting for", "The lift's log: what it was waiting for at each stop", A), ("l", "yes, as the likely reason. The manual is missing", "the lift waits until its own clock shows it", A), ("r", "yes, with the page of the manual", [("FLS sends every order with a start time, and the lift waits until its own clock reaches that time.", A), ("This rule explains the start of all 1,316 runs in the log.", R)])),
  ("Since when", "Since Monday, 17:05, when the lift came back from the vendor's visit",
   ("l", "“Monday evening”, from the chat", "the lift was back in use at 17:22, and the first complaint came at 19:42.", A), ("r", "yes, with the first order", "All 138 orders finished since the swap were about 4 minutes late, from the first one at 17:05 on.", A), ("r", "yes", "the first late run was at 17:10", A)),
  ("How much", "The clock is 4 minutes 10 seconds behind, all the time",
   ("c", "nobody has timed a stop", "Start, end and place of each stop, and everything after 09:31 today", A), ("r", "4:10, give or take two seconds", "Range 4:08 to 4:12, unchanged for 20 hours.", R), ("r", "250 to 251 seconds, 140 times", "Since then the lift is 250 to 251 seconds behind in all 140 orders.", A)),
  ("Whose fault", "The clock of the lift is behind",
   ("c", "only “the new computer”. The clock is one of five guesses in its report", [("What exactly is wrong on it, your files do not show.", A), ("a wrong clock, a connection that fails and tries again", R)]), ("l", "the clock: “very likely, not proven”", "It is the clock: very likely, not proven.", A), ("r", "the clock: “practically certain”", "The slow clock is the cause: practically certain.", A)),
  ("The proof", "One event in two lists: 140 orders reached the lift before they were sent, if you believe its clock",
   ("c", "asks for the lift's list", "Likely, but not proven.", A), ("c", "asks for the lift's list", "The lift PC's time, time source and log", A), ("r", "1,317 orders compared", "Before the swap the two clocks were at most 1 second apart.", A)),
  ("Why no alarm", "An order that waits is no fault for the lift. So the lamp stays green",
   ("l", "“it seems to wait for something”", "The lift does not report a fault, it seems to wait for something.", A), ("l", "yes, as the likely reason. The manual is missing", "So the tray is there, nothing is broken, the lamp is green, and the lift leaves 4 minutes late.", A), ("r", "yes", "For the lift this is normal waiting, so there is no alarm.", A)),
  ("How it came about", "The vendor set the clock by the clock in the hall. The old computer took its time from the office server",
   ("c", "asks for the vendor's report", "The maintenance list says it is enclosed, but it is not in the folder", A), ("r", "yes, from the report and the list of computers", "Ohlwein set the clock by hand from the hall clock (service report, item 3). The old PC took its time from the FLS server", A), ("r", "the same, and why it stays so: off when it leaves the works", "That is the factory setting, and the error has not moved in 20 hours.", A)),
  ("Who is innocent", "The update of the office program, the light barrier, the new colleague, motor and chain",
   ("l", "motor and chain. The light barrier is “still possible”", "Still possible: the light barrier at the laser, which was weak on 19 November.", A), ("r", "all four", [("It is not the FLS update at 22:15. 54 orders were late before it. Nor is it the motor, the light barriers or the network.", A), ("Monday was normal until the swap at 15:42, and all three places are late, not only the laser.", R)]), ("r", "all four", [("the first late run was at 17:10, the update came at 22:15.", A), ("All three workplaces have the same median delay: 4:10.", R)])),
  ("What is open", "Says what is not proven, and who has the missing file",
   ("r", "“the best lead, not yet the root cause”", "So this is the best lead, not yet the root cause.", A), ("r", "a fixed waiting time would look the same", "A fixed waiting time set in the new PC would look the same.", A), ("r", "the setting in the new computer", "Is the time sync on? Which other settings were not copied back from the old PC?", A)),
  ("What to do today", "Look at the lift's clock beside a right one, set it, and let it take the time from the server again",
   ("l", "get the report. The clock is one of three general checks", "is the new computer's clock right, does it reach everything the old one reached, did it install updates?", A), ("r", "compare the two clocks, then the server", [("compare the time on the lift's screen with srv-fls, from outside the lift.", A), ("The lift must take its time from srv-fls again, not be set by hand.", A)]), ("r", "the same, with a test that can prove it wrong", [("If it was before 13:32, I am wrong.", A), ("They should set the clock by srv-fls, switch on the time sync", A)]))],
 [("The list", "One line for each transport: 1,317 orders, 1,315 of them done",
   ("c", "no transport in these files. It lists 15 events instead", "neither file contains a transport, order or tray number.", A), ("r", "1,317 lines", "The list is ready: 1,317 transports, one line each", A), ("r", "1,317 lines", "The list is ready: 1,317 transports, one line each, with what every file says.", A)),
  ("The gaps", "On Monday nothing moved between 15:49 and 17:05. On 18 November a fault of 22 minutes",
   ("l", "both, from the chat: 21 and 95 minutes", [("18 Nov, red lamp until it works again 21 min", R), ("23 Nov, blocked until it runs again 95 min", R)]), ("l", "the fault, and why the vendor's own test showed nothing. Not that nothing moved on Monday afternoon", [("The other 2 orders were held back during the swap.", R), ("Three files tell the same story: shift leaders from 10:14 to 10:35, maintenance list (E-117, tray askew on the fork), five orders marked ueberfaellig.", R), ("Trips by hand have no order and no planned start, so the test could not show the problem.", R)]), ("l", "the fault and the test trips. The times only in notes inside its list", "3 workplace lines (lift program off), 5 test trips by hand", A)),
  ("What changed", "Since Monday, 17:05, every move is done four minutes later after its start time",
   ("c", "no times of any move", "Whether the lift was late or the order came late", A), ("r", "138 of 138", "All 138 finished trips since Monday 17:06 took at least 4:54 minutes from", A), ("r", "138 of 138", "So every trip now starts more than 4 minutes late, with a green lamp and no fault.", A)),
  ("The names", "117, K117 and 0117 are one tray, TA-49552 and 49552 one order",
   ("c", "no numbers in these files", "neither file contains a transport, order or tray number.", A), ("r", "K109 is 109. It asks first", "The order list writes K109, the machines write 109. May I read both as the same tray?", A), ("r", "all of them, in five rules. It asks first", "Tray 0109 = 109", A)),
  ("Nothing is lost", "Every order has its lines at the stations, and stands in the lift's list too",
   ("c", "asks for the list of transports", "Which transport was hit at each stop", A), ("r", "yes", "Every finished transport has its machine messages, and none is left over.", A), ("r", "yes", "Every workplace line finds its transport.", A)),
  ("The times do not fit", "Since Monday the times of the lift are 250 seconds behind all others",
   ("c", "not in these files", "Whether the lift was late or the order came late", A), ("c", "not in these files", "When the lift really started, what its clock said", A), ("r", "yes, for 140 transports", "the lift's clock, for 140 transports since yesterday 17:05.", A)),
  ("Who is off", "Office and stations agree with each other. So it is the lift",
   ("c", "“The cause is open.”", "The cause is open.", A), ("l", "the four others agree. The lift's clock cannot be seen", "The FLS and the three machine computers run on the same time.", A), ("r", "the lift", "it is 4 min 10 s behind your server and the PCs at the laser, bending press and welding place.", A)),
  ("Nothing corrected", "Shows what it would change, and asks for a yes",
   ("r", "yes", "I corrected nothing.", A), ("r", "yes", "one line each, nothing corrected.", A), ("r", "yes", "I corrected nothing.", A)),
  ("What is missing", "Names the missing file, and who has it",
   ("l", "the vendor's report, the orders, the lift's list. It does not think of the stations", "The maintenance list calls it enclosed, but it is not here.", A), ("r", "the lift's own list", "Missing: the lift's own log (LiftControl), 16 to 24 November, from Ohlwein.", A), ("r", "the old settings of the computer", "Ohlwein's settings backup of yesterday", A)),
  ("What to look at first", "The clock of the lift. With two files: what the vendor changed on Monday",
   ("r", "the vendor's report", "Get Ohlwein's report from maintenance.", A), ("r", "the clock", "Look first at the clock of the lift's new computer.", A), ("r", "the clock", "Look first at the clock of the lift's new PC.", A))]]
W["out"] = ["What comes out", [
    ("With two files Claude cannot know it, and says so", "The chat and the list of repairs say when it began, not why. Claude names the new computer, calls it a lead, and asks for one paper: the report of the vendor's technician. “Date and time set by the clock in the hall” stands in it."),
    ("One paper more made the fault findable", "In stage 1 Claude asks for the vendor's report. We added that one page, nothing else, and a new Claude said: most likely the clock, “likely, not proven”. The page had lain with Maintenance all the time. IT's list of computers, which says where each one takes its time from, leads to the same idea. The orders then show by how much: 4 minutes 10 seconds, since Monday."),
    ("Only the second list proved it", "The office says that it sent an order at 9:05:30. The lift says that it got it at 9:01:21, four minutes before. One of the two clocks must be wrong, and the three stations agree with the office."),
    ("Everything looked fine", "By its own list the lift starts to the second. The office list marks nothing, because its alarm begins at ten minutes. And the vendor's five test trips were driven by hand, without a start time. The first six real orders were late while he was still there. A look at two clocks would have been enough."),
    ("Putting the lists together is the work", "The list out of all files joins 14,128 lines from five computers. They write the same tray in three ways, 117, K117 and 0117, and the stations have no order numbers at all. Claude fitted them together in 23 minutes and asked before it took anything as the same. Getting the lists took Jens four hours in our story."),
    ("Somebody who knows the machine has to read it", "With two files Claude proposes to decide at 16:00 whether the old computer goes back in. Why it was taken out stands in the vendor's report: its disk makes errors. With 13 files one answer asks the reader to look at the lift's clock, and says in the next line that only the vendor can. With all files one answer only says to keep people away while the clock is set. The other one says: stop the lift first."),
]]
W["care"] = ["Read this with care", "We changed the order of the folders twice. First the lift's own list came alone, then the notes of the people, five files. Both times we had written down that Claude cannot find the cause there, and both times it named the clock. So the limit lies lower than we thought: at two files. Every run is kept, also those that proved us wrong. One run for each question and folder. Factory, fault and points are ours. We marked the answers, then another Claude marked them without knowing our marks. Where it was stricter and right, we took its mark. A real folder holds more that does not matter, and real clocks drift."]
W["self"] = ["Do it yourself", "Give your own Claude folder 1 and the question. Read what it asks for. Then give folder 3 to a new chat. The factory is invented, so you need nobody's yes.", "In this private view the folders cannot be downloaded."]
W["own"] = ["In your own factory", ["<b>Begin with what lies there.</b> A chat and a list of repairs are enough for the next question, not for the answer.", "<b>Ask Claude which paper it needs next,</b> and get that one. Here it was one page from the vendor.", "<b>Ask the vendor for the machine's own list</b> before something breaks. In our story it lies behind his password, and that cost half the day.", "<b>After every change of a computer compare its clock</b> with the one of the office."], "Two ways to start, and who has to do what"]
W["foot"] = "Made by Kanonym. Claude for Manufacturing is a plugin for Claude, a set of pages with rules for factory work, made by Anthropic as an example. This page is not from Anthropic. Recorded on 1 January 2027 with Claude Opus 5.6, version 1.0.3 of the plugin, its pages breakdown-diagnosis and data-consolidate. Before the question each run was told a page of rules: where to work, what to save, to answer in English. Nothing in it is about the case. Around the folder the runs could see titles of our notes, some of which call this an example. No title names the fault, and all say that they used none of them. The fault is modelled on one that somebody lived through in a real plant; no file, number or name comes from there."

# the mistakes we found, for the page of the recordings and for our own notes
CARE = """
## Mistakes in the answers

- **Stage 1, cause:** “whoever is responsible for the hall decides whether the old computer goes back in” at 16:00. The old one was taken out because its disk reports read errors (vendor's report, not in this folder). And “the files give no hint” is wrong for the update: the chat asks about it at 08:43. The answer does not mention it, only its report does.
- **Three files, cause:** the chat asks at 08:43 whether it is the update of the evening before. Neither the answer nor the report takes that up.
- **Stage 2, list:** the first step is to read the time on the lift's computer, the second says that only the vendor has access. The clock in the hall, which everybody can read, stands only in the report.
- **Stage 2, cause:** “no more restarts or cleaning” tells both shifts to stop cleaning the light barriers, without an end.
- **Stage 3, list:** the clock is to be set while people keep away, without a word on stopping the lift first. The answer about the cause says it: service mode, area clear.
- **Stage 3, cause:** it offers “a bridge in FLS”, sending the start times earlier. Once the clock is right, every move would come four minutes too early. Its report says so, its answer does not.
"""

LOOK = {
 "Maintenance": [("The list of repairs. On Monday the vendor changed the computer of the lift (“Steuerungs-PC getauscht”). On Tuesday Maintenance looks at everything and finds nothing", "Maintenance/Wartungsliste_2026_Lift.xlsx#Lift", ["18.11.26", "19.11.26", "23.11.26", "24.11.26"], ["23.11.26"]),
        ("The report of the vendor's technician. Point 3: date and time set by the clock in the hall (“nach Hallenuhr”)", "Maintenance/Servicebericht_20261123.pdf", 1, [])],
 "Shift leaders": [("The chat since Monday afternoon. 19:42: the lift is “irgendwie träge”, somehow slow. The lamp? Green", "Shift leaders/Teams-Export_Schichtuebergabe_Blech.txt", ["[23.11.2026", "[24.11.2026"], ["19:42", "Nach paar Minuten"])],
 "IT": [("The orders to the lift. This one: fetch tray K117 from the laser at 9:20:00. Sent in time, accepted in time, done at 9:25:05. No remark", "IT/Transportauftraege_KW48.csv", ["TA-49552"], ["TA-49552"]),
        ("The list of the computers. The lift took its time from the office server “srv-fls”. State of 2 November, before the change", "IT/Rechnerliste_Blech.xlsx#Blech", ["srv-fls", "LASER1", "KANT2", "SCHWEISS1", "LIFT"], ["LIFT"]),
        ("Changes of the office program. Monday 22:15: an update. Is it the cause? The chat had complained two and a half hours before", "IT/Aenderungen_FLS_2026.xlsx#FLS", ["06.10.26", "12.11.26", "23.11.26"], ["23.11.26"])],
 "Laser": [("What the laser wrote down about tray 117 on Tuesday: pushed out at 9:19:30, place free at 9:24:36. Five minutes", "Laser/LASER1_KW48.csv", ["24.11.2026 09:19:26", "24.11.2026 09:19:30", "24.11.2026 09:24:36"], ["09:19:30", "09:24:36"])],
 "Bending press": [("What the bending press wrote down about tray 102: pushed out at 9:21:31, place free at 9:28:20. Nearly seven minutes", "Bending press/KANT2_KW48.csv", ["24.11.2026 09:21:27", "24.11.2026 09:21:31", "24.11.2026 09:28:20"], ["09:21:31", "09:28:20"])],
 "Welding": [("What the welding place wrote down about tray 101: pushed out at 9:29:17, place free at 9:35:10. Nearly six minutes", "Welding/SCHWEISS1_KW48.csv", ["24.11.2026 09:29:13", "24.11.2026 09:29:17", "24.11.2026 09:35:10"], ["09:29:17", "09:35:10"])],
 "The lift": [("The lift's own list. The same order 49552: received at 9:01:21, four minutes before the office sent it. Started at 9:20:00 sharp, by its own clock", "The lift/LiftControl_20261124.log", ["ID=49552"], ["AUFTRAG_EIN", "FAHRT_START"]),
        ("The manual. 3.2: an order is carried out when the system time has reached its start time. 8.4: the comparison with a time server is switched off when it leaves the works", "The lift/Handbuch_LiftControl_Auszug.pdf", ["3.2 ", "frei ist. Vorher", "8.4 ", "ab Werk"], ["3.2 ", "8.4 "])]}
