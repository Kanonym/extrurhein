Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.

**One open point first.** Jens Wolter waits for the green light while the machine is locked out, so there may still be power behind that flap. Maintenance has to say who may open it. Until then, only he or maintenance should do it.

It is written down, on one page. The file has it in German for the wall at CNC 1, and in English on page 2. This is the text:

> **CNC 1 (BAZ1), fault 4417**
>
> Clamping not confirmed, feed locked
>
> **Caution.** Only open the flap at the rear left if maintenance has allowed you to. There may still be power behind it, even when the machine is locked out.
>
> **Look first**
>
> - Is the clamping pressure between 120 and 140 bar?
> - Is the light on the clamping switch on?
>
> **If both are yes, the network box has frozen. Do not change the switch.**
>
> **Restart the box, about two minutes**
>
> 1. Lock the machine out, as your plant prescribes.
> 2. Open the flap at the rear left.
> 3. Unplug the small network box. Count to ten. Plug it in again.
> 4. Wait for the green light. Close the flap.
> 5. Check that the part sits tight. Then release the machine and reset the fault.
>
> **Stop and call**
>
> - Pressure outside 120 to 140 bar, or light on the clamping switch off: **do not reset, call maintenance.**
> - No green light, or 4417 comes back at once: **call Jens Wolter, IT/OT, room 114, phone ................**
> - **Never bypass the lock that stops the machine (manual, 9.1).**
>
> **Afterwards**
>
> One line in the shift handover: date, time, how long.

Steps 1 to 4 are his. Step 5 is mine, so please let him read it once.

**For tonight's shift handover:** I cannot post it myself, so here is a line to paste. Send it to maintenance too, because their repair list still points to the switch.

> BAZ1: Störung 4417 von 13:48 bis 14:21. Es war die Netzwerkbox hinten links, nicht der Schalter. Box neu gestartet, läuft. Die Anleitung ist geschrieben. Bis sie freigegeben ist, Jens Wolter (Raum 114) oder die Instandhaltung rufen.

**Draft for the maintenance planner:** No more new switches for 4417. No fixed interval, because a restart every day would cost more time than the stops. One spare box on the shelf, since there is no newer model. The maker's visit in week 50 may not be needed any more.

Saved in `/srv/extru_run_g/ExtruRhein/results/`:

- `BAZ1_4417_Anleitung.docx`: the sheet.
- `BAZ1_4417_2026-11-20.html`: replaces my page from 14:06 and shows where the numbers come from.
- `diagnoses/BAZ1_2026-11-20.yaml`: the record for the next morning report, now complete. Today's stop took 33 minutes, the four before took about 95. The cause is marked as confirmed, the safety flag stays on.

**Two things are missing on the sheet.** Who from maintenance releases it, and what is Jens Wolter's extension? Tell me both and I put them in. Until then the two lines stay empty.
