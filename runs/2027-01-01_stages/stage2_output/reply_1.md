May still be down or under repair, so lock out before anyone works on them: BAZ1 (a stop on 2026-11-19 records "Werkstückspannung nicht bestätigt").
A seized machine may be missing from this report: no maintenance export was read.
Follow your plant's lockout procedure before anyone works on a machine. This is not a safety assessment, and a machine this report does not name is not cleared.
(BAZ1 is CNC 1, running again since Thursday 09:41.)

**CNC 3 is the problem. CNC 1 and CNC 2 are on plan.** CNC 3 was busy for 71.7 of 72 hours with no stop in the list. But only 3 of 10 parts were right first time, because the bores are in the wrong position.

| Monday to Friday 14:00 (72 of 80 hours) | CNC 1 | CNC 2 | CNC 3 |
|---|---|---|---|
| New parts, of the full week's plan | 6 of 7 | 5 of 5 | 10 of 14 |
| Weeks 41 to 46, average at this hour | 5.5 | 4.2 | 11.8 |
| Right first time (target 97%) | 6 of 6 | 5 of 5 | **3 of 10** |
| Weeks 41 to 46, right first time | 33 of 38 | 26 of 27 | 74 of 80 |
| Fault stops in the list | 1 (85 min) | none | none |
| Weeks 41 to 46, fault stops | 3 (290 min) | none | none |

Until 6 November every CNC 3 part was right first time. Last week it was 7 of 13.

**Stops.** CNC 1 stopped on Thursday because the workpiece clamping was not confirmed. It was the fourth time since 5 November, about 1.5 hours each. Before, this alarm mostly cleared in 2 minutes.

**Cost.** In hours only, because no file holds a price. Nine reworks took 19.6 hours on CNC 3, the time of about four new parts, and four are missing from its plan. Three tool heads are blocked, with 32 machine hours in them. The CNC 1 stop cost 1.4 hours.

**What I cannot work out, and who would know**
- Euros: Controlling. What a late line costs: Sales.
- How far off the bores are: Quality.
- What was changed on CNC 3's cooling unit on 29 October, and why the CNC 1 alarm now lasts so long: Maintenance.
- Whether CNC 2 really cut metal all week: its shift leader. The files only show that a job was signed on.

**What you have to decide today**
1. **Stop CNC 3 now, with WK-4639 still on it, and check the spindle cooling tonight?** I recommend it. Since the service on 29 October the coolant flow has fallen from 20.8 to 11.2 l/min. Since 9 November all 14 machining runs that ended with the spindle below 30 °C were good, but only 5 of the 24 hotter ones. That is a strong lead, not a proven cause. Two results this afternoon will test it. Nothing that could run tonight is due before 8 December, but line 26-113 needs three CNC 3 parts by Tuesday.
2. **Scrap the three blocked tool heads?** Not yet. All their reworks ended with a hot spindle. Ask Quality if a rework on a cool spindle is still possible, WK-4486 first.
3. **Who tells the customer of line 26-111?** It waits only for WK-4486. If assembly starts on Monday and takes the usual 20 to 22 working days, it ends on 21 to 23 December, not 10 December.
4. **When does Maintenance repair the clamping on CNC 1?** It had no job for 32 of 72 hours, so there is time. Until then nobody may bypass the alarm.

**Please confirm:** `FA-204762` in FLS is `000000204762` in SAP, and `WK4486_OP20` on the machine is `WK-4486`. The temperatures and delivery dates rest on such matches.

Report: `/srv/desk/e/Factory_files/results/CNC-report-week-47.html`
Figures, with a cost sheet for your rates: `/srv/desk/e/Factory_files/results/CNC-figures-week-47.xlsx`

---
My session also shows notes about this case from outside your folder (a memory list, project file names, a message about a test). I did not use them.
