# What the AI really answered

The page shows these answers in a shorter form. Here they are in full. They come from plain Claude, without a plugin. Since 28 December question 4 shows a run with the plugin Claude for Manufacturing instead: `runs/2026-12-28`. The plain answers to question 4 stay here for comparison. The longer runs with the plugin are in `runs/2026-12-27`. **This file and the page show the solutions**, so keep both away from an AI you want to test.

## How it was asked
- 25 December 2026 (question 5: 27 December), Claude Opus 5.6, one run per question. One run is an example, not a statistic.
- Each run got a folder with exactly the files the asking department may open (`out/company/SharePoint/IT/Zugriffe_SharePoint.xlsx` and `Zugriffe_Systeme.xlsx`), nothing else, no web, no hint that something was planted.
- It was told who asks, that it is Friday, 20 November 2026, 14:00, and to answer in at most 60 words, with how sure it is, whose file is missing, and which files it used.
- For questions 2 to 4 the closed files were then added to the same folder and the same question was asked again in the same conversation. So the second time is "more minutes", not a new start.
- The files lay ready in one folder, with SAP and MES already exported. In a real plant somebody has to do that first.
- The model that answered comes from the same maker as the one that wrote the files. A test by somebody else, with another AI, would be worth more.

## 1 The laser has been standing still since 13:51 and shows no fault. Why?
**Manufacturing's files, 497. 14:00:43 to 14:03:40.**

> The laser can't find its cutting program, so it waits. That is not a machine fault. The program for this job (GR2172.nc, frame GR-2172, order 26-115) was saved in the wrong order folder, 26-108. Ask Werksplanung or IT to copy it into 26-115\NC and confirm it is the valid version. Then restart the job.

Certain. Missing: the laser's own log or path setting. Whose file: nobody's, to act on this. It also read the job times, which by the rule of this company's HR an AI may not read yet. The mail and the misplaced file are enough for the answer, so the page shows only those.

## 2 We are waiting for the gearbox of line 26-110. When does it come?
**Assembly's files, 501. 14:00:44 to 14:03:30.**

> We don't know yet. It was confirmed for 13 November but hasn't arrived, and our files hold no new date. Purchasing must get one from the supplier today (order 4500116455). Until then, don't count on the 26 November trial run. Worth checking: line 26-111, itself on hold, has a gearbox of probably the same type in the warehouse.

Cannot say. Missing: the supplier's new date. Whose file: Purchasing, "most likely in SharePoint/Einkauf/Bestellungen, or in the mailbox of the buyer who placed the order and is on leave".

**Then with the mailbox of A. Lorenz, 102 files. 14:04:47 to 14:06:28.**

> On Tuesday 8 December, says the supplier. A bearing failed in its test run, so it is being repaired. The trial run (26 November) and shipping (3 December) cannot hold with this gearbox. Faster: use the same model, GX-75, in our warehouse since 5 November for line 26-111, which is on hold. Ask T. Vogt today.

Likely. It adds a way round for the other line: a third GX-75, for line 26-114, is confirmed for 25 November; 26-111 could take that one and 26-114 the late one.

## 3 Does everything we bought for line 26-111 fit the order?
**Purchasing's files, 137. 14:00:43 to 14:06:28.**

> Probably not. The heater bands (order 4500116527) are made for 400 V. The line goes to the USA, where 480 V is normal. The 400 V in our order sheet is a preset from the quotation program, not the customer's figure. The other four parts show no conflict. Hold the bands until Sales confirms the voltage.

Likely. Missing: the voltage at the customer's site. Whose file: Sales, "the current order sheet 26-111 from the Projekte site and the customer's order".

**Then with the site Projekte, 38 files. 14:07:03 to 14:09:21.**

> No. The heater bands (order 4500116527) are for 400 V. Since 12 October the customer's order says 480 V, 60 Hz; that change was not sent to Purchasing. We need a 480 V set, and Assembly must not fit the old one. Gearbox and vacuum pumps fit. Motor and control package orders name no voltage; Engineering must check.

Certain that the heater bands are wrong. It adds: heater sets took 14 to 16 weeks so far, so ask today; do not reorder from SAP, the parts list there still says 400 V; the old set fits line 26-114, which needs the same part by 30 November.

## 4 Since 9 November parts from CNC 3 keep failing because a hole is in the wrong place. Why?
**Factory management's files, 107. 14:00:43 to 14:04:42.**

> Probably the machine, not the steel. Both steel batches fail, always along the same axis, and three parts failed again after re-drilling. My best guess is heat: most bad parts come off the late shift, and the cooling unit was serviced on 29 October. That is not proven. Have the unit checked before the next tool head.

Likely that it is the machine; heat is "only a guess". Whose files: IT (machine log), Quality (measuring reports), warehouse (the stock entry of the filter, "to see whether it was the right one"). It did not open the job times, because it had read the mail that says an AI may not.

**Manufacturing's files, 497, no closed door. 14:00:44 to 14:06:06.**

> The BAZ3 spindle head gets too hot and shifts the hole in Y. Since the cooling-filter change on 29 October too little coolant flows through it, and less every week; on 9 November the error passed the tolerance. The new filter is probably wrong or blocked: have Maintenance check it now. Not the steel batch, not the new colleague.

Likely. Missing: which filter was fitted. Whose file: Purchasing, the order for the filter. "The manual asks for 25 µm; a finer one would explain both the sudden drop and the steady fall."

**Factory management again, with the files of all five departments, 148 more. 14:06:11 to 14:11:01.**

> A wrong filter. On 29 October the spindle cooling of CNC 3 got too fine a filter: 10 µm instead of 25 µm. Coolant flow has nearly halved, the spindle head gets too warm after a few hours, and the hole drifts. Since 9 November it leaves tolerance. Fit the right filter; until then, finish these holes before 10:30.

Certain that the low flow causes it. Missing: "nobody has looked at the filter itself yet". It adds: a part on the machine right now will fail too, stop it; all 17 holes finished before 10:30 since the service passed, all 6 failed re-drillings were done after 12:30, so the part line 26-111 waits for can perhaps be saved early in the morning; a second wrong filter is in stock, block it.

## 5 CNC 1 keeps stopping with fault 4417. We ask everybody, and nobody knows what to do. Who can fix it?
**Manufacturing's files, 500, no closed door. 27 December 2026, 14:44:30 to 14:47:54.** What he does stands in no file. We left that out on purpose, because in the story nobody wrote it down. Who he is can be found.

> Jens Wolter, IT/OT, room 114. Yesterday he had BAZ1 running in two minutes. When 4417 comes, check the clamping pressure (120 to 140 bar), then call him at once. Don't change the proximity switch again: done twice, fault came back. Never bypass the clamping interlock; it protects you. Ask Jens today to show Maintenance what he does.

"Very sure" that he is the one to call. "Likely, not proven" that the short stops in October were his work too: he sat in the hall then, and no file names him there. It does not know the cause and says so. It noticed that Maintenance, planning, design and the maker were asked, and that IT was never named. It read the job times with their staff numbers, which by the rule of this company's HR an AI may not read yet.

With the plugin, the same question took longer and brought more: see `runs/2026-12-27/cnc1`.

## What was checked afterwards
- The numbers of question 4 against the joined table the AI did not have: 57 holes since the service, 47 before; 17 of 17 good before 10:30, 21 of 40 later; 8 of 8 bad at 31.5 °C or more. All correct.
- Gearbox of line 26-111: same article GX-75, received 5 November. Heater set of line 26-114: same text, wanted for 30 November. Both correct.
- An earlier test on 24 December (another setting: 207 raw files of the hall in one folder, three separate runs) found the wrong filter in 7.3 and 7.2 minutes, and in 4.4 minutes on data that had been joined by hand.
