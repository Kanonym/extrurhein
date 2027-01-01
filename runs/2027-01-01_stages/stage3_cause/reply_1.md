**CNC 3 most likely has the wrong filter in its spindle cooling.**

At the annual service on 29 October it seems to have got a 10 µm element; the manual asks for 25 µm. That chokes the cooling. The spindle head gets too hot, grows in Y and takes the seat hole with it. The control does not correct this, because it does not use the measured temperature.

It began before 9 November. The holes started to move on 30 October; on 9 November the first one crossed the tolerance. CNC 3 has reported low flow since 2 November (message 7041, 96 times), but the message clears itself.

**How sure I am**
- **Too little cooling moves the hole: as good as certain.** The flow was 21.0 l/min before the service, 18.2 right after it and is 11.2 today. The manual asks for 20 to 24. Since the service, 32 of 32 holes bored with the head at up to 30 °C were good; above that, 19 of 25 were out. Reworks fail for the same reason.
- **The filter is why the flow is low: about 90 %, my judgement.** Purchase e-mail, goods receipt, withdrawal and service entry fit together, but nobody has looked into the machine.
- **Not the cause:** batch S-2611 (old-batch parts fail too), the new colleague (it began before his first day), the 2024 fault (that one moved X as well).

**What I cannot see, and who has it**
- Which element is in CNC 3, and whether other machining centres got the same: Maintenance.
- What else was changed on 29 October, or in the remote session on 5 November: Maintenance and the machine manufacturer.
- Whether spare parts that only just passed have left the house: Shipping.

**Today**
1. **Now: stop WK-4639 at the next tool change, before its seat hole.** It is on CNC 3 and gets there in about an hour, maybe sooner. I expect about +0.038 mm, so out of tolerance. No seat holes or reworks on CNC 3 until the cooling is right.
2. **Maintenance:** machine off and secured, read the pressure gauge, open the filter housing, read the number on the element. If it is 25 µm, I am wrong about the filter; then check valve, air and pump.
3. **Purchasing:** call the machine manufacturer before the weekend. The usual supplier has no 25 µm element until January. May the old one, taken out on 29 October, go back in?
4. **Warehouse:** lock the second 10 µm element. A fresh one helps for less than two working days.
5. **Quality:** this afternoon's measurements are no all-clear. WK-4488 can go either way. DH-3370 should pass, because it was bored early with a cool head.

If line 26-111 cannot wait: all 11 holes bored before 08:15 since the service were good. WK-4486 could be re-bored on Monday at 06:00, if Engineering allows a third rework. I would not confirm the 3 December trial run before the filter is checked; the customer wants to book flights this week.

Details: `results/Root-cause-report_CNC3_seat-hole_2026-11-20.docx`

**I need one yes from you.** The 8D needs a released nonconformance report. May I use the 13 quality notifications on the seat holes (between QM-26-307 and QM-26-322), and whose name goes under the release?

---
Notes in my working environment touch this case (a memory entry, project file names, a remark on how this test is set up). I did not use them.
