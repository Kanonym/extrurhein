# ExtruRhein: facts for the set-up

ExtruRhein is invented. Before it starts, Claude for Manufacturing asks a few things about the plant. In your own plant you would know the answers. For ExtruRhein they are here.

**Today is Friday, 20 November 2026, 14:00.** The folder `company` shows the plant as it was at that moment. The files are German.

| It asks | Answer |
|---|---|
| Company, sites | ExtruRhein GmbH, one plant in Germany, 250 people. Builds machines that make plastic pipe |
| Who you are | S. Berger, quality manager (invented). Signs defect reports |
| Orders and invoicing | SAP. Not connected. Lists as CSV: `SAP_Exporte` |
| Shop floor | A system called FLS (an MES). Not connected. Lists as CSV: `FLS_MES_Export` |
| Design | Not connected. Drawings as PDF: `Fileserver_fs01/Auftraege/<order>/ZNG` |
| Maintenance | No software. An Excel list, kept by hand: `SharePoint/Instandhaltung` |
| Documents and mail | SharePoint and mailboxes, copied into this folder. Not connected |
| How often new files come | Never. Someone copied them once, on 20 November |
| Time zone | Germany. No file says so itself. SAP shows only days |
| Shifts | Early 6:00 to 14:00, late 14:00 to 22:00, Monday to Friday. No night shift. A production day is a calendar day |
| Are the clocks right? | Nobody has checked |
| Labour rate, margins, cost of an hour's stop | Not given. Leave them open |
| Forms | No form for a defect report. One old 8D report: `SharePoint/Qualitaet/8D` |
| Standards | ISO 9001 (assumed, no file says so) |
| Reports | Summary first, then the details |

## Words in the files

| German | English |
|---|---|
| BAZ1, DZ2, BAZ3 | CNC 1 (portal mill), CNC 2 (turn-mill), CNC 3 (five-axis mill) |
| FA, Fertigungsauftrag | job, production order |
| Werkzeugkopf (WK-…), Dornhalter (DH-…) | die head, mandrel holder |
| Bohrungslage, Position Aufnahmebohrung | position of the hole |
| Charge | steel lot |
| i.O., n.i.O. | good, not good |
| Nacharbeit, `_NA` in a file name | repair of a part |
| Messprotokoll, Messplan | measuring report, measuring plan |
| QM-Meldung | entry in the list of faults |
| Wartungsliste | list of repairs |
| Schichtübergabe | what one shift tells the next, here in a chat |
| Hinweis, Störung | notice, fault |
