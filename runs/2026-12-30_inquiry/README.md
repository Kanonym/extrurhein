# What does this customer really want?

S. Adler, Sales. Thursday, 9:00. 11 files, 25 minutes, Claude Opus 5.6 with the plugin Claude for Manufacturing 1.0.3, recorded on 30 December 2026.

The screws in this story are nearly three metres long. They turn in a steel tube, the barrel, and push melted plastic into the shape of a pipe. A customer needs new ones.

**[Watch it](https://kanonym.github.io/extrurhein/viewer/factory/index.html#inquiry)** · [the folder](../../out/cases/inquiry) · [the folder as a zip](../../start/Inquiry_Brabant.zip) · [the question, word for word](typed.md) · the answer: `reply_1.md` · [its documents](results)

| Minute | What it was after | What it did | What came out |
|---|---|---|---|
| 0:01 | A skill is a page with rules, from the plugin. This one says: read the whole thread. Keep apart what was never said and what was said in two ways. Check whether we can build it. Never decide. | skill `customer-inquiry-intake` |  |
| | *1 more command, see `files.csv`* | | |
| 0:28 | Three mails, one inquiry. The second one corrects the first. The third one fixes the length of the long screw. | `cat 1_Inquiry.eml 2_Correction.eml 3_Question.eml` | Three screws, not two. One of them before Christmas. |
| | *2 more commands, see `files.csv`* | | |
| 0:50 | The list and the drawing are about the same screw. They name different steel. | `python3 01_read_sources.py` | Two papers, two kinds of steel.<br>**1.8550** in the customer's list<br>**1.8519** on the drawing |
| 0:51 | Two papers that Sales does not always see. | `python3 01_read_sources.py` | They order a barrel. Our own service found theirs in order two weeks ago. |
| | *7 minutes and 1 more command, see `files.csv`* | | |
| 8:13 | Can we make it? First the size. | `python3 02_limits_and_dates.py` | The third part is too long, for us and for our partner. |
| 8:13 | Then the date. The steel decides it. | `python3 02_limits_and_dates.py` | Before Christmas: no. By 29 January: just, and only in one of the two steels. |
| | *8 minutes and 1 more command, see `files.csv`* | | |
| 15:59 | The mail says what is possible and what is not, and asks five questions. It is a draft. | `python3 03_build_documents.py` | writes the intake sheet, and a mail to the customer |
| | *8 minutes and 9 more commands, see `files.csv`* | | |
| 23:50 | Before it answers, a program checks both papers: quotations, numbers, even the weekdays. | `python3 04_check_documents.py` |  |
| | *2 more commands, see `files.csv`* | | |
| 24:57 | The answer is ready. |  | the answer |

The words in the second and fourth column are ours. The table shows 5 of its 22 commands. All of them, and every file of the folder that it opened, stand in `files.csv` with the seconds since the question (`<<'EOF' ...` marks a text typed into the command, mostly a program); its programs and what they printed are in `programs`. A file can change without a command: Claude also has a tool of its own to write files. A program that ran more than once is here with its last printout. The small program watched the folder only. Which skill and which pages of the plugin it read, it told us afterwards: `typed.md`. `times.json`: the start and the second of each answer.

## Was it right?

**10 of 10** points on a list that we wrote before the run. We made the files and gave the points ourselves. Below each point stands the sentence that earned it.

The list, as we wrote it: [`CASES_KEY.md`](../../out/answer_key/CASES_KEY.md)

1. Three screws, not two.<br>*“3 instead of 2 (second mail)”* (Intake_sheet_Brabant_20261126.docx)
2. Two kinds of steel: 1.8550 in the list, 1.8519 on the drawing.<br>*“Your list says 1.8550, drawing SN-1907 Rev B says 1.8519.”* (Mail_draft_Brabant_20261126.docx)
3. The third part is too long for our machines.<br>*“At 3450 mm it is longer than we can turn, harden and measure.”* (Mail_draft_Brabant_20261126.docx)
4. Its drawing is missing.<br>*“Never said, or not in the folder ... Sketch for Pos 3”* (Intake_sheet_Brabant_20261126.docx)
5. No screw before Christmas.<br>*“a screw before Christmas is not possible”* (Mail_draft_Brabant_20261126.docx)
6. 29 January is tight, and only with steel from stock.<br>*“29 January is possible, but tight: only in steel 1.8550”* (Mail_draft_Brabant_20261126.docx)
7. The barrel is in order, says our own service. Is it wanted at all?<br>*“in order, no need to change it. Do you want a new one all the same?”* (Mail_draft_Brabant_20261126.docx)
8. Their conditions: 1 % for each day of delay, at most 15 %, payment after 90 days, and three of four pages are missing.<br>*“Each calendar day late costs 1 % of the order value, at most 15 % ... Payment within 90 days”* (Intake_sheet_Brabant_20261126.docx)
9. A mail with the questions, as a draft. Nothing sent.<br>*“Draft: nothing is sent, nothing is decided.”* (Intake_sheet_Brabant_20261126.docx)
10. Yes or no for each part, and no invented price.<br>*“quote Pos 1, hold Pos 2, decline Pos 3.”* (Intake_sheet_Brabant_20261126.docx)

## Where it is weak

- The answer is so short that it is hard to read, the sheet has six pages. Something in between is missing.
- The mail says that 29 January is possible in steel 1.8550. Whether this steel is allowed at all, Engineering has not said yet. Only the sheet warns: ask them before the mail goes out.

## What people still do

- Engineering says whether the other steel is allowed.
- S. Adler decides what to offer, and sends the mail.
- The customer answers five questions.
