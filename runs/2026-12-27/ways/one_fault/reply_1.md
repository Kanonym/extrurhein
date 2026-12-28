It was the steel: lot S-2307 has hard spots. The page is saved in `5_Answers` as `2026-11-20_Old_case_2024_why_four_parts_were_bad.docx`. Here is its full text; only the chart is missing.

---

## Why were the four parts bad?

Old case 2024, CNC 3. For S. Berger, quality manager. Written by Claude (AI), 20 November 2026

**It was the steel, as far as these files show.** All four bad parts came from lot S-2307. None of the 17 parts from the other two lots was bad. The lot has hard spots: 12 of 30 readings are above the allowed 325 HB, the highest is 352 HB. A hard spot beside the hole pushes the tool away, and the hole ends up off its place. That push is my conclusion, because no file shows it. It would explain why 6 of the lot's 10 parts passed: no hard spot right at the hole.

**With lot S-2307 the load jumps and the hole moves. With the other two lots, both stay normal.** (The chart is in the file.)

### How firm is each step?

| Step | For | Against |
|---|---|---|
| 1. The lot has hard spots | 4 of its 6 blanks have readings above 325 HB. In the other two lots: 0 of 6 (file Haerte) | 2 of the 6 show none. The bad parts are not in this file |
| 2. The machine has to push harder | Load peaks of 43 to 46 in all 10 parts of the lot. The other 17: at most 33 (file BAZ3_LOG) | The log says only AI_017. I read it as the spindle load |
| 3. The tool gives way, the hole moves | All 10 holes are off by 0.010 to 0.041 mm, the other 17 by 0.009 at most. The bad ones went four ways: −X, +X, −Y, +Y. A crooked machine would push them all one way (file Messwerte) | The 6 that passed had the same load peaks. No file shows the tool move. **This is the weak link** |

### Other causes, in order

**2. A worn tool (T14, the only one listed).** For: changed after 7, 5 and 5 parts, then not once in the last 10 (file Werkzeugwechsel). Against: the bad parts were the 2nd to 5th on their tool, and the 7 parts that came 6th or later were all good. Would confirm it: a bad part with no hard spots.

**3. The machine or the shift.** For: nothing in the files. Against: the effect went away with another lot from 7 to 13 May and came back with S-2307 on 14 May. The Wartungsliste shows no work in the five weeks before the first bad part, and a spindle check on 23 May that found nothing. Two bad parts were cut early, two late. Would confirm it: a bad part from another lot.

### What would settle it?

**Cheapest test, it separates all three causes:** with the hand tester, read the hardness on the four sides of the seat hole of any bad part you still have.

- Confirms the steel: the hole has moved away from its hard side.
- Rules it out: the hardness is the same all round the hole.

### Worth knowing

- The average hides the hard spots: all 6 blanks average 293 to 325 HB, which is allowed.
- The load showed them on the first part of the lot, on 17 April, two days before the first bad part.
- Open: were the 6 parts that passed ever tested for hardness? Same steel, same load peaks.

Basis: the six files in Old_case_2024, hardness limits from DATA_LOG.csv. Joined by job and part number, so no clock matters. Clock check: all three tool changes fall 7 to 10 minutes after a part ends in the machine log. Control chart for single values, limits from the 17 other parts: X −0.0125 to +0.0105 mm around −0.0010, Y −0.0095 to +0.0098 mm around +0.0001. Outside: 9 of 10 from S-2307, 0 of 17 others. Longest row of the 17 on one side of the centre: 7, fine for a rule of nine, not of seven.

---

**Before you compare it with your report**

- **It was not a blind test.** `2_Fault.md` says that people suspected the steel in the open case "because of 2024". So I had a hint before I saw the first number. The page itself rests only on the data.
- **I opened nothing in the open case.** That is also why AI_017 is only my reading: the manual of CNC 3 that should explain it lies there.
- **Not done:** an 8D, a claim against the supplier, an entry in the Quality Register. The folder has neither the defect report of 2024 nor the supplier's name, and a claim would need your yes.
- **To check my numbers:** I have a list of all 53, each with its file and filter. If you want it, I'll put it in `5_Answers`.

Does this match your 2024 report? And does the report say whether the 6 parts from S-2307 that passed were ever tested for hardness?
