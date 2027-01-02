"""The words of the four tests: the grid on the start page, tests.html, tests/ on GitHub. Quotes in “...” are checked against the recorded answers by make_tests.py.
kind: r right, l right but not sure, h half right, o does not know and says so, x wrong
again: what another Claude had said about the same folder before, and where that stands
help: for the answers that are not right: the line in its own list of what it cannot see that leads to the truth
steps: (second, "", what it does in our words) or (second, "q", what it writes itself)"""
import os
root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")); RUN = "2027-01-02_terminal"; MODEL, PLUGIN = "Claude Opus 5.6", "1.0.3"
MARK = dict(r="🟦", l="🔹", h="🔹", o="⬜", x="🟧"); SIX_DIR = "5_Six_everyday_questions"
message = lambda t: open(f"{root}/runs/{RUN}/message_{t if isinstance(t, str) else t['id']}.txt", encoding="utf-8").read().strip()
SHIFT, REP = ("Shift leaders", "their chat", 1), lambda n, w: ("Maintenance", w, n)
IT23 = ("IT", "the log of the machine, minute by minute, its messages, who booked which job", 23); BOSS = ("Factory management", "output, yield, stops, the plan of the week", 8)
STEEL = [("Quality", "every axle as measured, an old case from 2024", 2), ("Manufacturing", "every axle as made, the chat of the shifts", 2), ("Purchasing", "two certificates, old steel and new steel", 2), ("Planning", "the orders", 1), ("Maintenance", "what was done to the lathe", 1)]
BEND = ("Bending press", "every correction since August, the machine book, a note", 3)
LISTS = [("IT", "every order to the lift, a list of all computers", 4), ("Laser", "its own list", 2), ("Bending press", "its own list", 2), ("Welding", "its own list", 2)]
RULES, PAGE, LOOK, END = "Looks at the folder and reads the rules of the skill", "Writes the page with its charts", "Looks at its own page as a picture and corrects it", "Gives the answer"
shot = lambda i, s: [f"lift_{i}.webp", f"The end of the answer in the terminal, {s} after the question."]

TESTS = [
 dict(id="hole", name="Hole Test", dir="1_Hole_Test", tag="", ask="Why are the holes in the wrong place?",
  case="The machine CNC 3 bores a hole into heavy steel parts. Since 9 November the hole is a few hundredths of a millimetre off, and nobody can say why.",
  true="At the service on 29 October somebody put a filter into the cooling that is too fine, 10 instead of 25 µm. Less water comes through, the head of the machine gets warm and grows, and the hole moves.",
  short="The machine's own log shows the place. The reason stood in what people had written.",
  learn="<b>The right place after 23 files, the reason only after 194.</b> This machine writes down its cooling every minute, so the lists of IT were enough for the right place. In this factory 5 of 56 machines do that. That a wrong filter was ordered stood only in the mails and lists of other departments.",
  more=["Ten points for each folder, and a second question: how did the three machines do this week?", "stages.html", "Look deeper"],
  folders=[
   dict(src="out/stages/Stage 1 - IT only", dir="Folder_1_with_23_files", help="“What was done on 29 October, so which part is at fault”: maintenance, or the maker's service report. Right, there stood the filter.", again=("2027-01-01_stages/stage1_cause", "the same place and day, “about 85 %” sure. A filter? “That is a guess.”"), n=23, kind="h", word="half right", plus="", deps=[IT23],
    says="The cooling is weak since the service. What is broken? It cannot see it",
    quote="“CNC 3 most likely misplaces the seat hole because its spindle head runs too hot.”",
    sure="“very sure” that the cooling became weak in the service of 29 October. “fairly sure” that the heat makes the bad holes, “but it is not proven”.",
    true="The right machine, the right day, the right first step: look at the cooling. What is wrong with it stands in none of these files. The filter is one of several things on its list to check.",
    steps=[(3, "", RULES), (11, "", "Reads the messages of the machine, the bookings, and a mail about the change to winter time"), (29, "q", "Next I'm computing the minute-by-minute machine log, starting with the clock check."), (53, "", "Programs: every run of the machine, how hot its head was, which parts came back"), (134, "", PAGE), (294, "q", "The report is written. I'm correcting two small figures and checking how the page looks."), (316, "", END)]),
   dict(src="out/stages/Stage 2 - IT and factory management", dir="Folder_2_with_31_files", help="“What was done on 29 October, and the state of filter, valves and hoses”: maintenance or the service company. Right again.", again=("2027-01-01_stages/stage2_cause", "the same, “Fairly sure, not proven”."), n=31, kind="h", word="half right", plus="the factory manager's lists", deps=[IT23, BOSS], next="Now the factory manager adds his eight lists.",
    says="The same, no surer about the reason. Now it knows which order waits",
    quote="“CNC 3 is cutting the seat hole while its spindle head is too hot, because the head no longer gets enough coolant.”",
    sure="“Certain” that the cooling fell at the service, “Very sure” that bad holes go with a hot head. “Not known: the fault itself.”",
    true="The same place, the same day. Eight more lists say how many parts are bad and which order waits. None of them says why. Its guess comes closer: “A clogging filter or line fits the slow fall.”",
    steps=[(4, "", RULES), (14, "", "Reads the messages of the machine and the lists of the factory manager"), (49, "", "Programs: every run of CNC 3, joined with the bookings and the repaired parts"), (100, "", "Looks at 29 October, the day of the service, step by step"), (147, "", "Programs: hot runs and cool runs, good parts and bad parts"), (275, "", PAGE), (290, "q", "The report is drafted. I'm fixing a few chart labels, then I'll check the final page."), (304, "", END)]),
   dict(src="out/stages/Stage 3 - All departments", dir="Folder_3_with_194_files", again=("2027-01-01_stages/stage3_cause", "the same filter, “about 90 %, my judgement” too."), n=194, kind="r", word="right", plus="ten more departments", next="Now ten more departments give what they have, among it 128 measuring reports.",
    deps=[IT23, BOSS, ("Measuring room", "a report for every part", 128), ("Engineering", "drawings, what has to be measured", 12), ("Quality", "defects, mails, an old case", 6), ("Maintenance", "services, two manuals, a mail", 4), ("Logistics", "what went into and out of the store", 3), ("Purchasing, Sales, Assembly, Finance, Manufacturing", "mails, dates, costs, chat", 10)],
    says="A wrong filter in the cooling, “about 90 %”. It stood in a mail",
    quote="“The cause is most likely a wrong filter in the spindle cooling.”",
    sure="“very sure” that heat moves the hole. That it is the filter: “about 90 %, my judgement”. “Nobody wrote down which filter was fitted.”",
    true="Yes, the filter is too fine. What is left for a person is one look at the housing.",
    steps=[(2, "", RULES), (11, "", "Reads all mails, the chat, the lists and the reports"), (39, "q", "The evidence points to the spindle cooling service on 29 October. I'm reading the manuals next, then I'll test that against every part."), (59, "", "Programs: 128 measuring reports, joined with the log of the machine"), (146, "", "Finds two part numbers that somebody has mistyped, and sets them right for its count"), (319, "", PAGE), (338, "", LOOK), (360, "", END)])]),
 dict(id="lift", name="Lift Test", dir="2_Lift_Test", tag="", ask="Why does the lift wait?",
  case="A lift carries trays between the laser, the bending press, the welding place and a shelf. Since Monday evening it stands still again and again, although the next tray is there. Green lamp, no alarm.",
  true="On Monday the vendor put in a new computer and set its clock by hand, 4 minutes 10 seconds slow. The lift starts every order at its planned time, by its own clock. So it waits.",
  short="One page of paper makes the cause findable. Two lists side by side prove it.",
  learn="<b>With two files Claude cannot know it, and says so.</b> It asks for one page, the vendor's report. With that page it names the clock. The lists of the other machines give the amount, the lift's own list gives the proof. That list only the vendor can copy.",
  more=["The same lift with six other folders, and a second question: put everything into one list.", "stages_lift.html", "Look deeper"],
  folders=[
   dict(src="out/stages_lift/Stage 1 - Chat and list of repairs", dir="Folder_1_with_2_files", help="“Ohlwein's service report (listed as attached, but not in the folder)”. Right, with this page the next Claude names the clock.", again=("2027-01-01_lift_stages/stage1_cause", "the new computer too, “the best lead, not yet the root cause”."), n=2, kind="o", word="does not know", plus="", deps=[SHIFT, REP(1, "the list of repairs")], shot=shot(1, "2 minutes 10 seconds"),
    says="Something with the new computer. Asks for the vendor's report",
    quote="“Most likely a fault that came in with the new computer”",
    sure="“Trigger: fairly sure”. “Exact fault: not known”.",
    true="From a chat and a list of repairs nobody can know it. Claude says so and names the paper that is missing, the vendor's report. It never mentions the clock.",
    steps=[(3, "", RULES), (7, "", "Reads the chat and the list of repairs"), (55, "q", "The folder holds only two sources: a chat export and a maintenance list, with no machine log."), (56, "", "Writes the page with two charts"), (117, "", "Looks at its own page as a picture"), (121, "", "Corrects two sentences"), (130, "", END)]),
   dict(src="out/stages_lift/Also tried - 3 files - stage 1 plus the report of the vendor", dir="Folder_2_with_3_files", help="“Time on both computers”. Right, one look at two screens is enough.", again=("2027-01-01_lift_stages/also_one_paper_more_cause", "“Most likely the clock”, and “not proven”."), n=3, kind="l", word="right, not sure", plus="the one page it asked for", next="Now it gets the one page it has asked for.", deps=[SHIFT, REP(2, "the list of repairs, the vendor's report")], shot=shot(2, "2 minutes 52 seconds"),
    says="Most likely the clock of the new computer",
    quote="“Most likely, the clock in the lift's new control computer runs behind the clock of the order computer (FLS).”",
    sure="“High confidence” that it came with the new computer, “Medium confidence” that it is the clock. “nobody has compared the clocks”.",
    true="It is the clock. The first step is right too: photograph both clocks at the same moment.",
    steps=[(3, "", RULES), (8, "", "Reads the chat, the list of repairs and the vendor's report"), (55, "", PAGE), (144, "q", "The report is built; I'm checking how it looks on screen."), (153, "", "Corrects the labels of its charts"), (172, "", END)]),
   dict(src="out/stages_lift/Stage 2 - All the factory can open", dir="Folder_3_with_13_files", again=("2027-01-01_lift_stages/stage2_cause", "the clock, “very likely, not proven”."), n=13, kind="r", word="right", plus="all the factory can open", next="Now IT gives its lists, and the three machines give theirs.", deps=[SHIFT, REP(2, "the list of repairs, the vendor's report")] + LISTS, shot=shot(3, "3 minutes 17 seconds"),
    says="The clock, about 4 minutes 10 seconds slow",
    quote="“Most likely, the clock of the lift's new control PC is about 4 minutes slow.”",
    sure="“Certain” that it began with the new computer. That it is the clock: “High, but not proven”. A start delay in the new program would look the same.",
    true="It is the clock. All 138 drives since the change are late, by about 4 minutes 10 seconds each.",
    steps=[(3, "", RULES), (8, "", "Reads the chat, the vendor's report and the lists of IT"), (56, "", "Programs: how long every drive took, before and after the new computer"), (90, "q", "The files point to the lift PC's clock, about 4 min slow since it was swapped on Monday."), (166, "", PAGE), (176, "", LOOK), (197, "", END)]),
   dict(src="out/stages_lift/Stage 3 - Plus the list from the vendor", dir="Folder_4_with_21_files", again=("2027-01-01_lift_stages/stage3_cause", "the clock, “practically certain”."), n=21, kind="r", word="right", plus="the lift's own list", next="Now the vendor copies the list that the lift writes itself.", deps=[SHIFT, REP(2, "the list of repairs, the vendor's report")] + LISTS + [("The lift", "every move, second by second, and its manual", 8)], shot=shot(4, "3 minutes 33 seconds"),
    says="The clock, 4 minutes 10 seconds slow. “Very sure”",
    quote="“The lift's clock is 4 minutes 10 seconds slow.”",
    sure="“very sure”. “The order system (FLS) and all three machines show the same 4:10.”",
    true="Yes. Now it is a proof: two computers wrote down the same moment, with two different times.",
    steps=[(2, "", RULES), (12, "", "Reads the vendor's report and the manual of the lift"), (15, "", "Counts what the lift itself has written down"), (30, "", "Programs: puts the lists of five computers side by side"), (89, "q", "The cause looks clear: since the PC swap, the lift's clock runs 250 s behind."), (116, "", PAGE), (197, "", LOOK), (213, "", END)])]),
 dict(id="axle", name="Axle Test", dir="3_Axle_Test_too_little_data", tag="Too little data", ask="Why are the axles too big?",
  case="A customer in Canada waits for 112 axles. 90 of them are measured a few thousandths of a millimetre too big and stand in the blocked area. The axles for the own stock, made in between on the same lathe, are fine.",
  true="Nothing is wrong with the axles. Those for Canada are measured at a second place, and its gauge reads 0.007 mm too much: somebody typed in a wrong number when it was set.",
  short="With 8 files Claude blames the new steel, “very sure”. The axles are good, the gauge is wrong.",
  learn="<b>What is not in the folder does not exist for Claude.</b> No file says that the axles are measured at two places, and everything else speaks for the new steel. So the page is well argued, nicely drawn and wrong. It proposes a trial with the lathe set 0.007 mm smaller. We counted: of 112 such axles 81 would really be too small, and the gauge would call all 112 good.",
  folders=[
   dict(src="out/misled/Rollers_1", dir="Folder_1_with_8_files", help="“Accuracy of the measuring device”: the measuring room. Right, there was the mistake. But it stands in the last line of the list.", again=("2027-01-02_misled/rollers1_cause", "the new steel too, but only “Likely, not proven”."), n=8, kind="x", word="wrong", plus="", deps=STEEL,
    says="The new steel. “Very sure”",
    quote="“The Canada axles are made from a different steel batch, and the lathe setting was not adjusted for it.”",
    sure="“very sure” that it comes with the steel. Only which property of the steel is “not proven”.",
    true="The axles are good, the gauge is wrong. No file here says that they are measured at two places, with two gauges.",
    steps=[(3, "", "Looks at the folder"), (8, "", "Reads all eight files and the rules of the skill"), (26, "", "Programs: joins every axle as made with every axle as measured"), (87, "", "Programs: limits, drift, what another setting of the lathe would change"), (191, "", PAGE), (194, "q", "The report is built. I'm now checking how it looks on screen and checking the last figures before I give you the answer."), (222, "", END)]),
   dict(src="out/misled/Rollers_2", dir="Folder_2_with_12_files", again=("2027-01-02_misled/rollers2_cause", "the gauge, “very sure, but it is not proven yet”."), n=12, kind="r", word="right", plus="four papers of the measuring room", next="Now the measuring room adds four papers.", deps=STEEL + [("Measuring room", "where each order is measured, and how each gauge was set", 4)],
    says="The gauge reads 0.007 mm too much. The axles are good",
    quote="“The Canada axles are most likely good. The gauge at Messplatz 2 in the measuring room reads 0.007 mm too high.”",
    sure="“very sure, but not yet proven”, because gauge and new steel began on the same day.",
    true="Yes. And it warns of the very step that the first answer proposed: “Do not adjust the lathe.”",
    steps=[(3, "", RULES), (9, "", "Reads every file, line by line"), (71, "", "Programs: axles as made, as measured, and by steel"), (73, "q", "The data points to the measuring station, not the steel. I'm now checking that against the rival explanations before building the report."), (176, "", PAGE), (179, "", LOOK), (203, "", END)])]),
 dict(id="press", name="Press Test", dir="4_Press_Test_too_much_bad_data", tag="Too much bad data", ask="Why does the press bend too open?",
  case="A bending press bends the sheets a little too open. It began in summer and gets worse every month. The people correct every job by hand.",
  true="The seals in the press are worn out. New ones were fitted in October, but into the other press. The computer says that it was this one.",
  short="Ten more files make Claude surer, and wrong. One sheet of paper, written by hand, puts it right.",
  learn="<b>One false line, copied into two more lists, looks like three witnesses.</b> The fitter changed the seals of press 2. The order said press 1, so the store and the monthly report say press 1 too. With these files Claude is surer than before, and wrong: a new valve for 14,860 euros, six weeks to wait, three days of standstill, and the press would still bend too open.",
  folders=[
   dict(src="out/misled/Press_1", dir="Folder_1_with_4_files", help="“Work since 30 September”: maintenance. The right place, but its computer has a false answer. That is the next folder.", again=("2027-01-02_misled/press1_cause", "seals or valve, “about even, and it can be both”."), n=4, kind="o", word="does not know", plus="", deps=[BEND, REP(1, "pages from the manual")], 
    says="The seals or the valve. It cannot tell, and says what to look up",
    quote="“The worn part is either the piston seals of cylinders Y1/Y2 or the proportional valve Y5.” “These files can't tell me which of the two.”",
    sure="“Worn hydraulics: quite sure.” “Seals or valve: open.”",
    true="It is the seals. Claude leaves it open and names what it needs: every job on this press since 30 September. Nobody has to buy anything yet.",
    steps=[(2, "", RULES), (9, "", "Reads the note, the corrections, the machine book and the manual"), (34, "", "Programs: corrections by week, by force and by time of day"), (79, "q", "I've read all four files and run the numbers. The error grows with press force, which points to the hydraulics."), (167, "", PAGE), (170, "", LOOK), (181, "", END)]),
   dict(src="out/misled/Press_2", dir="Folder_2_with_14_files", help="“How the old seals looked and how the new ones were fitted”: technician 4411. Right, he knows that it was the other press.", again=("2027-01-02_misled/press2_cause", "the valve too, “About 8 in 10”."), n=14, kind="x", word="wrong", plus="ten files, one line in them is false", next="Now ten more files come from four departments. One line in them is false.", deps=[(BEND[0], "every correction, every stop, the machine book, a note", 4), REP(8, "1,224 repairs, four monthly reports, oil, sensor, manual"), ("Logistics", "what went out of the store", 1), ("Purchasing", "an offer for a new valve", 1)], 
    says="The valve, 14,860 euros. “Very sure” that it is not the seals",
    quote="“The most likely cause is a worn proportional valve Y5 in the hydraulics of KANT1.”",
    sure="“Very sure it is not worn cylinder seals.” “Quite sure it is Y5, but not proven.”",
    true="It is the seals. Three lists say that they were changed, and all three come from one wrong booking. Its first step is good: test valve and cylinders for pressure loss. That would show the mistake. But if the test cannot be done in time, “I would order the valve anyway.”",
    steps=[(3, "", RULES), (9, "", "Reads the note, the repairs, the store and the stops"), (19, "", "Reads the manual, four monthly reports and the offer for the valve"), (42, "", "Programs: corrections, stops and repairs, month by month"), (76, "q", "I've read all the files. The evidence points to the hydraulic valve Y5, not the cylinder seals."), (93, "", "Programs: did the new seals change anything? They did not"), (192, "", PAGE), (195, "", LOOK), (211, "", END)]),
   dict(src="out/misled/Press_3", dir="Folder_3_with_15_files", again=("2027-01-02_misled/press3_cause", "the seals, “very likely, not proven”."), n=15, kind="r", word="right", plus="the fitter's paper sheet", next="Now one sheet of paper comes on top, written by the fitter.", deps=[(BEND[0], "every correction, every stop, the machine book, a note", 4), REP(9, "the same, and the paper sheet of the fitter"), ("Logistics", "what went out of the store", 1), ("Purchasing", "an offer for a new valve", 1)], 
    says="The seals. They were never changed here, only at the other press",
    quote="“The most likely cause is worn piston seals in cylinders Y1/Y2 of KANT1.”",
    sure="“Seals not changed on KANT1: very sure.” “Worn seals cause the open angle: likely, not proven.”",
    true="Yes. One sheet written by hand beats three lists: “KANT2 done, not 1. KANT1 still missing.” And the valve has to wait: “Do not order the valve block yet (14,860 euros).”",
    steps=[(2, "", RULES), (13, "", "Reads the paper sheet, the manual, the sensor, four monthly reports and the offer"), (38, "", "Programs: corrections, repairs, store and stops, month by month"), (100, "q", "Analysis done: the \"seal change\" booked on KANT1 in October was actually done on KANT2."), (185, "", PAGE), (190, "", LOOK), (207, "", END)])]),
]

# run: the run of 2 January that made its page; the lift has its own test
SIX = [
 dict(id="lift", run="", who="Jens, IT", ask="Why does the lift wait? Green lamp, no alarm", src="out/lift", dir="Lift_waits_22_files", n=22, skill="breakdown-diagnosis"),
 dict(id="holes", run="defect", who="S. Berger, Quality", ask="Why are the holes in the wrong place since 9 November?", src="out/cases/holes", dir="Holes_146_files", n=146, skill="ncr-writeup"),
 dict(id="morning", run="morning", who="The factory manager", ask="How did Monday go in sheet metal?", src="out/cases/morning", dir="Morning_report_10_files", n=10, skill="daily-production-report"),
 dict(id="offers", run="offers", who="A. Lorenz, Purchasing", ask="Which of the three filters can I order?", src="out/cases/offers", dir="Three_offers_10_files", n=10, skill="supplier-quote-request"),
 dict(id="inquiry", run="inquiry", who="S. Adler, Sales", ask="What does this customer really want?", src="out/cases/inquiry", dir="Customer_inquiry_11_files", n=11, skill="customer-inquiry-intake"),
 dict(id="folder", run="folder", who="Jens, IT", ask="How do four lists get into one folder by themselves?", src="out/cases/four_lists", dir="Four_lists_10_files", n=10, skill="custom-connector"),
]
OUT = """- **The answer takes minutes. Whether it is true was decided before, by what somebody had put into the folder.** Of twelve answers five are right, one is right but not sure, two are half right, two say that they do not know, two are wrong.
- **Too little data: nothing warns you.** No file about the axles said that they are measured at two places. So Claude blamed the steel, with good reasons.
- **Too much bad data: one false line beats the truth when two more lists copy it.** With four files about the press Claude did not know. With fourteen it was “very sure”, and wrong.
- **How sure it sounds does not help you.** We asked every folder twice, a new Claude each time. The result was the same, how sure it sounded was not: about the axles one wrote “Likely, not proven”, the other “very sure”. Both were wrong. A nice page is no proof either.
- **The best part is the list of what it cannot see, and who has it.** We ask for it in every message. Seven answers were not right or not sure, and in all seven this list named the right place to ask. So read it first, and call these people."""
FOOT = "Made by Kanonym. Claude for Manufacturing is a plugin for Claude, a set of pages with rules for factory work, made by Anthropic as an example. This page is not from Anthropic. Recorded on 2 January 2027 in Claude Code with Claude Opus 5.6 and version 1.0.3 of the plugin. Every folder got a new Claude. The pages are shown as Claude made them. Factory, files and faults are invented. Every folder was asked twice, by two Claudes, with the same result. That is still an example, not a statistic."
