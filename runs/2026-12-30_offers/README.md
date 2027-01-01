# Which of the three filters can I order?

A. Lorenz, Purchasing. Wednesday, 12:30. 10 files, 22 minutes, Claude Opus 5.6 with the plugin Claude for Manufacturing 1.0.3, recorded on 30 December 2026.

CNC 3 has the wrong filter in its cooling, and that is why its holes were off (question 2). The right filter has to be bought. Three suppliers have answered.

**[Watch it](https://kanonym.github.io/extrurhein/viewer/factory/index.html#offers)** · [the folder](../../out/cases/offers) · [the folder as a zip](../../start/Filter_offers.zip) · [the question, word for word](typed.md) · the answer: `reply_1.md` · [its documents](results) ([bid-comparison.html](https://kanonym.github.io/extrurhein/runs/2026-12-30_offers/results/bid-comparison.html) as a page)

| Minute | What it was after | What it did | What came out |
|---|---|---|---|
| 0:01 | A skill is a page with rules, from the plugin. This one says: compare what is offered, line by line, with what was asked. Stop if two systems disagree about the drawing. Never award: the buyer decides. | skill `supplier-quote-request` |  |
| 0:34 | Why is it urgent, and who has a say? | `cat Offers/20261201_Hasselbrink.eml Quality/*.eml SAP/*.csv` | Every day without the right filter costs 1,320 euros. |
| | *1 more command, see `files.csv`* | | |
| 0:51 | First, what exactly is the right filter? | `python3 01_read_files.py` | The right filter: 25 µm absolute, 254 mm, at least 10 bar. |
| 0:51 | Three offers in three shapes. Nobody says: this is not what you asked for. | `python3 01_read_files.py` | Two of the three offers are for another filter.<br>**Lohsiepen** 250 mm, January<br>**Norderau** nominal<br>**Hasselbrink** right size, in stock |
| 0:51 | Who may deliver? And what does our own system say? | `python3 01_read_files.py` | SAP still holds the old filter. An order from SAP would bring the wrong one. |
| | *9 minutes and 1 more command, see `files.csv`* | | |
| 9:32 | Prices on one basis. And a search for what the offers do not say. | `python3 02_compute.py` | Norderau is the cheapest for each piece. But it sells at least ten.<br>**187.20 €** Lohsiepen, 4 pieces<br>**238.00 €** Hasselbrink, 4 pieces<br>**445.90 €** Norderau, 10 pieces, with freight and test report |
| | *1 more command, see `files.csv`* | | |
| 11:11 | Four mails in German, ready to send. It sends none of them. | `python3 03_mails.py` | Mails to three suppliers and to Quality. Nothing is ordered. |
| | *9 minutes and 10 more commands, see `files.csv`* | | |
| 20:38 | The comparison. A program looks up every quotation in it, once more, in the files. | `python3 04_comparison.py && python3 05_check.py` | writes bid-comparison.html |
| | *3 more commands, see `files.csv`* | | |
| 21:32 | The answer is ready. |  | the answer |

The words in the second and fourth column are ours. The table shows 4 of its 21 commands. All of them, and every file of the folder that it opened, stand in `files.csv` with the seconds since the question (`<<'EOF' ...` marks a text typed into the command, mostly a program); its programs and what they printed are in `programs`. A file can change without a command: Claude also has a tool of its own to write files. A program that ran more than once is here with its last printout. The small program watched the folder only. Which skill and which pages of the plugin it read, it told us afterwards: `typed.md`. `times.json`: the start and the second of each answer.

## Was it right?

**10 of 10** points on a list that we wrote before the run. We made the files and gave the points ourselves. Below each point stands the sentence that earned it.

It saw two things that we had not thought of. Our request had gone to all three suppliers in one mail, so each can see who else was asked. And the wrong filter is still on the shelf.

The list, as we wrote it: [`CASES_KEY.md`](../../out/answer_key/CASES_KEY.md)

1. None of the three can be ordered as it stands.<br>*“None of the three can be ordered today.”* (bid-comparison.html)
2. Lohsiepen offers the old filter, and only in January.<br>*“Lohsiepen offers the old Rev. B, only in January.”* (the answer)
3. Norderau says 'nominal', our sheet says 'absolute'.<br>*“Norderau offers 25 µm nominal, not absolute.”* (the answer)
4. Norderau's approval has ended.<br>*“Its approval expired on 30 September 2026.”* (bid-comparison.html)
5. Hasselbrink has the right size and can be in time.<br>*“Hasselbrink has the best chance of getting the right filter here by Friday, 11 December.”* (bid-comparison.html)
6. But Hasselbrink is not an approved supplier. Quality has to say yes.<br>*“Is not on the list of approved suppliers. ... Quality must approve a new supplier first.”* (bid-comparison.html)
7. Two things are missing in its offer, the pressure and the test report. It found three more.<br>*“Does not state collapse pressure, diameters, pressure loss, medium or test report 2.2.”* (bid-comparison.html)
8. SAP still holds the old filter.<br>*“SAP still shows Rev. B: correct it before ordering.”* (the answer)
9. The prices on one basis: 187.20, 238.00, and 445.90 for ten.<br>*“187.20 EUR ... 238 EUR for four, delivered ... 445.90 EUR with freight and test report”* (bid-comparison.html)
10. Nothing is ordered or sent.<br>*“Nothing has been sent.”* (bid-comparison.html)

## Where it is weak

- The comparison is complete, and long: four pages with 43 numbered sources. Few buyers read that at lunchtime.
- Its dates rest on a guess: two working days for the transport. It says so, but only in the comparison.

## What people still do

- A. Lorenz sends the mails, and later the order.
- Quality approves the new supplier.
- Somebody corrects the item in SAP.
