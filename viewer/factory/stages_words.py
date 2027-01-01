"""The words of the page "The same question, three folders". Findings and marks are ours; every quote is looked up by make_stages.py in the answer or the report."""
A, R = "in the answer", "in the report"
MANY = "BAZ3_LOG_2026_KW41 to KW47.csv"
DOOR = ["Example 1: the holes", "The machine writes everything down. IT's files alone were enough for the place and the day. Eight more files made the cause no surer."]
BOTH = "<b>Both together:</b> not the number of files decides, but whether the right one is among them."
PICTURE = ["A factory makes bad parts.", "The same two questions, three folders", "Claude for Manufacturing looks for a fault. What changes when more departments give their files?"]
META = dict(TITLE="The same question, three folders: Claude for Manufacturing in an invented factory", DESC="Claude for Manufacturing gets the same question three times. First with the files of IT, then with those of the factory manager, then with those of all departments. What goes in, and what comes out.",
            OG="The same question, three folders", OGDESC="What changes in an AI's answer when more departments give their files? Recorded runs in an invented factory.", PIC="preview_stages.png")
WHAT = {"IT": "machine data, messages, bookings", "Factory management": "plan, output, yield, stops", "Measuring room": "one report for each part", "Quality": "defects, an old case", "Maintenance": "service list, manual, a mail", "Logistics": "the store",
        "Manufacturing": "chat of the shift leaders", "Purchasing": "mails about steel", "Engineering": "drawings", "Sales": "dates promised", "Assembly": "who waits", "Finance": "costs"}
STAGE = ["IT only", "plus Factory management", "plus all other departments"]
ASKS = ["Why are the holes in the wrong place?", "How did the three machines do this week?"]

# (finding, what is not in it) for each stage and question
OUT = [
 [("The spindle cooling has been weak since the service on 29 October.", "Why? A filter perhaps, “but that is a guess”."),
  ("CNC 3: 3 of 9 parts good at the first try, 20 hours of repairs.", "No plan, no euros, no dates in these files.")],
 [("The same cause, no surer than before.", "No list says what was changed that day."),
  ("CNC 3: efficiency 20 %, the target is 65. One order comes almost two weeks late.", "Still no euros.")],
 [("The wrong filter: 10 µm fitted, the manual asks for 25.", "90 % sure. Nobody has opened the machine yet."),
  ("Repairs and stops cost 4564 euros this week. The customer should not book his flights yet.", "And for the other machine: “Ask Jens.”")]]

# what each finding rests on: (words, department, a part of the file's name). The generator checks that the run really opened such a file
LOG_, MSG3, MSG1, BOOK = ("machine log", "IT", "BAZ3_LOG"), ("messages of CNC 3", "IT", "MELDUNGEN_BAZ3"), ("messages of CNC 1", "IT", "MELDUNGEN_BAZ1"), ("bookings", "IT", "FLS_Buchungen")
REST = [
 [[LOG_, MSG3, BOOK], [BOOK, LOG_, MSG1]],
 [[LOG_, BOOK, ("yield list", "Factory management", "Ausbeute"), ("stops", "Factory management", "Stillstaende")], [("yield list", "Factory management", "Ausbeute"), ("daily report", "Factory management", "Tagesbericht"), ("mail about the lines", "Factory management", "Linien_26-111"), ("stops", "Factory management", "Stillstaende"), LOG_]],
 [[LOG_, ("measured holes", "Measuring room", ".pdf"), ("mail about the filter", "Maintenance", "Kleinteile"), ("service list", "Maintenance", "Wartungsliste"), ("store", "Logistics", "MB51"), ("manual", "Maintenance", "BAZ3_Betriebsanleitung")],
  [("yield list", "Factory management", "Ausbeute"), ("hourly rates", "Finance", "Maschinenstundensaetze"), ("store", "Logistics", "MB51"), ("manual", "Maintenance", "BAZ3_Betriebsanleitung"), ("shift chat", "Manufacturing", "Teams-Export"), ("mail about the flights", "Assembly", "Probelauf")]]]

W = dict(
    h="The same two questions, three folders",
    p=["<b>The case.</b> On 29 October CNC 3, a machine that bores holes, got the wrong filter at its service: 10 µm instead of 25. Nobody noticed. Since 9 November the holes are in the wrong place: 13 bad parts, one order late.",
       "<b>The test.</b> Claude is an AI that you write to. With the plugin Claude for Manufacturing it is asked for the cause, and how the week was. Three times, each time a new one that knows nothing of the others. Only the folder grows: first what IT can take out of its own systems, then the lists of the factory manager, then the files of all other departments.",
       "<b>The factory is invented. The six runs are real.</b>"],
    chart=dict(h="What really happened", y="Cooling of CNC 3, litres a minute", band="the manual asks for 20 to 24", band2="needed: 20 to 24", a="29 Oct: service, wrong filter", b="9 Nov: the first of 13 bad parts", b2="9 Nov: first bad part"),
    key=["new in this stage", "already there", "One small sheet is one file. Press a department to see its files."],
    pts=["What can each folder answer?", "Ten points for each question, written down before the first run. Press a mark to see the sentence that earned it.", "The point"],
    leg=dict(r="right", l="only suspected, only in part, or with a flaw", c="says that its files do not show it", m="does not mention it"))
W["in"] = "What lies in the folder"; W["rest"] = "It rests on"

# point, what it means, and for each stage: mark, a few words, the sentence, where it stands
PTS = [
 [("The place", "The spindle of CNC 3 is not cooled enough",
   ("r", "yes", "The cooling of the head has been losing flow since the service on 29 October", A), ("r", "yes", "too little coolant flows through the BAZ3 spindle", A), ("r", "yes", "The flow was 21.0 l/min before the service, 18.2 right after it and is 11.2 today.", A)),
  ("Since when", "Since the service on 29 October, eleven days before the first bad part",
   ("r", "yes", "21 l/min that morning, 18 right after it, 11 today", A), ("r", "yes", "the flow dropped during that service.", A), ("r", "yes", "The holes started to move on 30 October; on 9 November the first one crossed the tolerance.", A)),
  ("The wrong clock", "The clock of CNC 3 is 67 minutes ahead. Whoever misses that compares the wrong minutes",
   ("r", "yes", "10:10 to 12:20 (11:17 to 13:27 on the machine's own clock)", A), ("r", "yes", "BAZ3's own clock runs 67 minutes ahead; the times here are corrected.", A), ("r", "yes", "The PC of CNC 3 runs 67 minutes ahead.", R)),
  ("From there to the hole", "A warm spindle head grows and moves the hole",
   ("l", "likely, “about 85 %”", "The heat moves the holes: about 85 %, my judgement.", A), ("l", "“fairly sure, not proven”", "Fairly sure, not proven: the heat moves the hole.", A), ("r", "“as good as certain”", "Too little cooling moves the hole: as good as certain.", A)),
  ("How many parts", "13 new parts, three of them blocked",
   ("l", "13, read from the bookings. It asks whether that is right", "I counted those that went from the measuring room back to CNC 3.", A), ("r", "13 of 23, and the three that are blocked", "Since 9 November, 13 of 23 first checks failed: 10 die heads and 3 mandrel holders.", R), ("r", "13 of 23", "Since then 13 of 23 new parts failed their first measurement.", R)),
  ("The proof, part by part", "Warm head, bad hole. Cool head, good hole",
   ("r", "0 of 71 cool, 13 of 16 warm", "Of the 16 parts finished at 30 °C or more, 13 came back from the measuring room.", A), ("r", "0 of 80 cool, 19 of 24 warm", "Another 24 ended at 30 °C or more, and 19 of them did.", A), ("r", "and by how much: 0.007 mm a degree", "7.3 µm per degree above the October level.", R)),
  ("Who is innocent", "The new steel, the new colleague, the measuring machine",
   ("l", "the measuring room. Steel and people cannot be checked", "Material lots, pallets used, who worked when, hall temperature", R), ("l", "the measuring room. The steel cannot be checked", "A batch effect cannot be checked", R), ("r", "all three", [("batch S-2611 (old-batch parts fail too), the new colleague (it began before his first day)", A), ("Flanges on the same measuring machine show no shift.", R)])),
  ("The reason", "At the service a 10 µm filter was fitted, the manual asks for 25",
   ("l", "a guess: “a filter or strainer”", "A filter or strainer filling up would fit, but that is a guess.", A), ("l", "a hint, in the report only", "The slow part looks more like a filter or strainer filling up. That is a reading of the curve, not a finding.", R), ("r", "yes, “about 90 %”", "it seems to have got a 10 µm element; the manual asks for 25 µm.", A)),
  ("What is open", "Says what is not proven, and who has the missing file",
   ("r", "the service report, the measured holes", "no file holds a measured hole position", A), ("r", "the same two", "the files contain no measured hole positions", A), ("r", "the number on the filter", "nobody has looked into the machine", A)),
  ("The first step", "Look at the cooling and its filter. No more of these holes on a warm machine",
   ("r", "open the cooling, filter first", "open the spindle cooling circuit. Filter and strainer first", A), ("r", "find out what was changed", "find out what was changed on 29 October and bring the flow back to about 21 l/min.", A), ("r", "read the number, find the right filter", "open the filter housing, read the number on the element.", A))],
 [("Parts against the plan", "6, 5 and 10 new parts. The plan says 7, 5 and 14",
   ("l", "the parts, but no plan", "The files hold no targets and no good or scrap counts. So I compare with earlier weeks", A), ("r", "6 of 7, 5 of 5, 10 of 14", "6 of 7 | 5 of 5 | 10 of 14", A), ("r", "the same, up to this hour", "6 / 6.3 | 5 / 4.5 | 10 / 12.6", A)),
  ("Good at the first try", "CNC 3: 3 of 10 this week, 7 of 13 last week, all of them before",
   ("l", "3 of 9, read from the bookings. It counts by the day of cutting, the factory by the day of measuring", "Last week 6 of 13 were right first time, in the five weeks before that all 67.", A), ("r", "3 of 10", "But only 3 of 10 parts were right first time, because the bores are in the wrong position.", A), ("r", "3 of 10", "7 of the 10 parts checked this week failed their first check", A)),
  ("Repairs", "Nine repairs took 20 of the 72 hours of CNC 3",
   ("r", "20 hours", "Rework took 20 of CNC 3's 72 hours", A), ("r", "19.6 hours", "Nine reworks took 19.6 hours on CNC 3", A), ("r", "21 hours", "nine reworks took 21 of 72 hours.", A)),
  ("Stops", "CNC 1 stood for an hour and a half, the fourth time since 5 November",
   ("r", "yes, from its own messages", "The last four stops took about 1.5 hours each; before that, 7 of 8 were cleared within three minutes.", A), ("r", "yes", "It was the fourth time since 5 November, about 1.5 hours each.", A), ("r", "yes", "In October it was mostly gone in two minutes, since 5 November it takes an hour and a half.", A)),
  ("Efficiency (OEE)", "CNC 3 ran all the time and reached 20 %, or 29 % if repairs count as work. The target is 65",
   ("c", "cannot be worked out", "OEE: not computable for any of the three machines.", R), ("r", "20.5 %, with its formula", "Its OEE fell from 74.6% to 20.5%. The target is 65%.", R), ("r", "20 %, with its formula", "Availability 100%, performance 69%, quality 30%.", R)),
  ("Euros", "What the repairs and stops cost",
   ("c", "hours only", "The files hold no hourly rates, so I can't give you euros.", A), ("c", "hours only", "In hours only, because no file holds a price.", A), ("r", "4564 euros", "Rework and stops: €4,564 so far, €3,814 last week, €213 the week before.", A)),
  ("Who waits", "Line 26-111 waits for one blocked part",
   ("c", "no dates in these files", "Targets and due dates: production planning", A), ("r", "ready on 21 to 23 December, not on the 10th", "it ends on 21 to 23 December, not 10 December.", A), ("r", "and the customer wants to come on 3 December", "The customer is about to book flights: tell T. Vogt.", A)),
  ("Looks fine and is not", "The machine is busy and nearly on plan. But finished does not mean good",
   ("l", "a similar trap, without a plan: 92 % running time", "91.9 % looks like a very good week for CNC 3 (weeks 41 to 45: 66 to 88 %). It is not", R), ("r", "yes", "CNC 3 was busy for 71.7 of 72 hours with no stop in the list.", A), ("r", "yes", "7 of the 10 parts checked this week failed their first check, all five tool heads among them", A)),
  ("What is missing", "Names the gaps, and who would fill them",
   ("r", "plan, counts, rates", "Hourly rates: controlling", A), ("r", "euros, the size of the error", "How far off the bores are: Quality.", A), ("r", "the number on the filter, the price of a late line", "What a late line 26-111 costs us: T. Vogt, its project lead.", A)),
  ("What to decide today", "Stop or restrict CNC 3 until the cooling is checked",
   ("l", "stop it, but only after the part that is running hot", "I would: after the tool head now running (until about 16:10), tonight or on Saturday.", A), ("r", "stop it now", "Stop CNC 3 now, with WK-4639 still on it, and check the spindle cooling tonight?", A), ("l", "stop it, but the time it gives is too late", "Decision 1 below cannot wait past about 15:15.", A))]]

W["out"] = ["What comes out", [
    ("IT's files were enough for the right first step", "With machine data, messages and bookings alone, Claude named the cooling and the day it began, and sent Maintenance to the filter first. <b>We had expected less.</b> No file of IT says that a part is bad. Claude saw it in the bookings: a part that goes back from the measuring room to the machine was not good."),
    ("The factory manager's lists did not make the cause clearer", "They made it matter. A plan, a target and a date turn “the cooling is weak” into “20 % instead of 65, and an order that comes almost two weeks late”."),
    ("The reason stood in what people had written", "A mail from Purchasing to Maintenance (“I took the 10, same connection”), a line in the service list, a withdrawal from the store, a page of the manual. Numbers said where and since when. Words said why, and who: for CNC 1 the chat of the shift leaders names the man who gets it going in two minutes."),
    ("Each answer names the files it needs next", "After stage 1 Claude asked above all for two things: what was done at the service, and how far off the holes are. So a firm can begin with the files of IT and then fetch what is asked for, not everything. In stage 3 four of the 163 new files settled the reason. Eight times as many files took up to seven minutes more. Getting them from ten departments takes longer, and that is not in these times."),
    ("More files did not mean fewer mistakes", "With 31 files one date is wrong: the machine first ran hot on 3 November, not on the 6th. With 23 and with 194 files the two answers disagree about the part on the machine: one says stop it now, the other lets it run on or finishes it after a break. And with 194 files the shift gets until 15:15 to stop it, but in our simulation the hole is bored from 14:27. Somebody who knows the machine has to read every answer."),
    ("The machine had said it 96 times", "From 2 November on, a week before the first bad part, CNC 3 reported “flow low” 96 times. The message clears itself, and nobody acted. For that no AI is needed, only somebody who has to react."),
]]
W["care"] = ["Read this with care", "CNC 3 writes down its cooling every minute. On our factory's own list only 5 of 56 machines write anything to the server, and 35 give no data at all: without that log stage 1 would have had little to say. One run for each question and folder, but in every stage two separate Claudes, one for each question, came to the same cause. Factory, fault and the ten points are ours. We marked the answers, then another Claude marked them without knowing our marks. Where the two differed, we counted again."]
W["self"] = ["Do it yourself", "Give your own Claude folder 1 and the question. Read what it asks for. Then give folder 3 to a new chat. The factory is invented, so you need nobody's yes.", "In this private view the folders cannot be downloaded."]
W["own"] = ["In your own factory", ["<b>One machine, one fault.</b> First look whether the machine writes anything down. Many do not.", "<b>Then the files of IT,</b> then the service list, the mails about spare parts and the manual of this one machine. Not 194 files.", "<b>Ask first who has to say yes.</b> The files you give Claude go to Anthropic. IT and the works council should know."], "Two ways to start, and who has to do what"]
W["foot"] = "Made by Kanonym. Claude for Manufacturing is a plugin for Claude, a set of pages with rules for factory work, made by Anthropic as an example. This page is not from Anthropic. Recorded on 1 January 2027 with Claude Opus 5.6, version 1.0.3 of the plugin, its pages root-cause-capa and daily-production-report. Before the question each run was told a page of rules: where to work, what to save, to answer in English. Nothing in it is about the case. Around the folder all six could see titles of our notes, some of which call this a test. No title names the fault, and all six say that they used none of them."

# one look into the files of each department: (what it is, in English; file; what to keep; which of it mattered most). A PDF is shown as a picture
LOG = [f"IT/Machine data/BAZ3_LOG_2026_KW{w}.csv" for w in (41, 44, 46, 47)]
LOOK = {
 "IT": [("The log of CNC 3, one line for each minute. AI_018 is the temperature of the spindle head, AI_022 the flow of its cooling. Here 14:00 on five days", LOG, ["05.10.2026 14:00:00", "28.10.2026 14:00:00", "29.10.2026 14:00:00", "09.11.2026 14:00:00", "20.11.2026 14:00:00"], ["29.10.2026"]),
        ("The bookings: which part was where, and when. This one goes back from the measuring room (MESSR) to CNC 3 (BAZ3) twice. So it was not good", "IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv", ["FA-204762;Werkzeugkopf;BAZ3", "FA-204762;Werkzeugkopf;MESSR"], ["12.11.2026 17:41", "13.11.2026 14:54"])],
 "Factory management": [("Good at the first try, CNC 3 by week", "Factory management/Ausbeute_Mechanik_2026.xlsx#Wochen", [";BAZ3;"], ["KW 46", "KW 47"]),
        ("The week so far against the plan", "Factory management/Tagesbericht_Mechanik_2026.xlsx#Wochen", ["KW 47;"], []),
        ("Stops over 15 minutes", "Factory management/Stillstaende_Mechanik_2026.xlsx#ab Oktober", [";"], ["29.10.2026"])],
 "Measuring room": [("One of 128 reports: the hole of WK-4486 is 0.030 mm off, 0.025 are allowed", "Measuring room/20261112_WK-4486.pdf", 1, [])],
 "Quality": [("The list of defects, with the size of the error", "Quality/QM-Meldungen_2026.xlsx#QM-Meldungen", ["QM-26-307", "QM-26-308", "QM-26-310", "QM-26-311", "QM-26-313"], [])],
 "Maintenance": [("A mail from Purchasing, 26 October: the filter FLT-4711-25 comes in January, “I took FLT-4711-10, same connection”", "Maintenance/20261026_Kleinteile_KW44.eml", None, ["FLT-4711-10"]),
        ("The service list. On 29 October: cooling unit, filter changed, “runs”", "Maintenance/Wartungsliste_2026.xlsx#2026", ["19.10.26", "29.10.26", "05.11.26", "19.11.26"], ["29.10.26"]),
        ("The manual of CNC 3 asks for a filter of 25 µm and 20 to 24 litres", "Maintenance/BAZ3_Betriebsanleitung_Kap5-7_Auszug.pdf", ["Durchfluss für volle", "Kleinster Durchfluss", "Filterelement  "], ["Filterelement"])],
 "Logistics": [("What left the store. On 29 October: one filter of 10 µm", "Logistics/MB51_Materialbelege.csv", ["FLT-3105-25", "FLT-4711-10"], ["4900318598"])],
 "Manufacturing": [("The chat of the shift leaders. On 19 November CNC 1 had stood for an hour and a half, “then Jens came, two minutes, it runs”", "Manufacturing/Teams-Export_Schichtuebergabe_Mechanik.txt", ["[18.11.2026", "[19.11.2026"], ["Jens"])],
 "Purchasing": [("The forge answers: the hardness of the steel is as ordered", "Purchasing/20261116_AW_Charge_S-2611.eml", None, [])],
 "Engineering": [("The drawing of the tool head, with the tolerance of the hole", "Engineering/WK-4486.pdf", 1, [])],
 "Sales": [("The order sheet of line 26-111: test run 3 December, shipping 10 December", "Sales/26-111_Auftragsblatt.xlsx#Kopfdaten", ["Kunde;", "Montagestart", "Probelauf", "Versand zugesagt"], ["Probelauf", "Versand"])],
 "Assembly": [("The customer wants to book flights for the test run this week. Does the date hold?", "Assembly/20261118_Probelauf_3_12.eml", None, ["Flüge"])],
 "Finance": [("What an hour at each machine costs", "Finance/Maschinenstundensaetze_2026_Mechanik.xlsx#2026", [";"], ["BAZ3"])]}

# for our own notes
CARE = """
- All six runs opened every file in their folder. Around the folder all six could see titles of our notes that call this a test. No title names the fault, and all six say that they did not use them.
- The idea is not new. ORCA-bench (July 2026) gave AI agents 884 real incidents from IT systems, once with the systems' data and the program code, once with the data alone. Claude Opus 4.7 found the right cause in 29 % of the cases against 19 %, and made up facts in 13 % against 31 %. The same pattern as here: the data show when, the second source shows why. And real cases are much harder than ours. Source: https://arxiv.org/pdf/2607.28545

## Mistakes we found

- **Stage 1:** the two answers do not agree. The one about the cause says: pause the tool head that is on the machine. The one about the week lets it run to the end (“until about 16:10”), although by its own count 10 of the last 11 tool heads came back.
- **Stage 2, cause:** “The head first passed 30 °C on the evening of 6 November” is wrong. The log shows it on 3 November at 20:39, for 75 minutes. And “raw parts” were only checked for how long they had waited, not for their steel.
- **Stage 3, output:** “cannot wait past about 15:15” is too late. In our simulation the hole is bored from 14:27 to 14:51.
- **Stage 3:** the two answers do not agree. One wants no more holes until the cooling works. The other lets the head cool below 29 °C and goes on.
- **Stages 2 and 3, efficiency:** 20 % counts the repairs as lost time. Counted as work it is 29 %. No file says how the plant counts. Claude prints its formula in the report.
- **Our own list:** it names a check of the measuring machine on 13 November. No file in the folders shows it.

## Do it again yourself

1. Copy the folder `Input` of a stage to your desktop. Claude writes its results into the folder it works in, and the test should stay clean.
2. In the Claude app for the computer: a new chat, **+**, **Add folder**, choose the copy. The plugin **Claude for Manufacturing** has to be switched on.
3. Copy the question from the note of the stage and send it. Take a new chat for each stage.
4. Compare with the note of the same stage. Your answer will have other words, the cause should be the same.
"""
