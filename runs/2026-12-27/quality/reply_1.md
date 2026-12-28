The set-up is drafted, and nothing is saved yet. `PLANT_FACTS.md` answered most of it. I still need three answers from you, and then your yes to the draft below.

## Three questions

**1. May I use the shift bookings and the BAZ3 data?** Two mails in the folder say "not yet" for AI tools. Both went to plant management.
- HR, 19 November: an AI tool may not read the FLS bookings until the works council agrees, because they hold personnel numbers. The council next meets on 9 December.
- IT, 18 November: IT has to check the tool before it gets the BAZ3 log, and cannot do that before 7 December.

I had already read both files for the clock check when I found these mails. I kept no personnel numbers. The draft puts both on hold until you tell me they are cleared.

**2. Is `CO_Rueckmeldungen.csv` SAP's list of finished operations?** I read it as job, station, good and repaired quantity per day, from 5 October to 20 November, without hours. I ask about this file first because daily output would come from it. Another 13 files are marked "inferred" in the table "Export files". If you have read that table and it is right, tell me so. If not, they stay marked, and I ask about each one when a report first needs it.

**3. Does a shift count as eight full hours of production time, or as eight hours less breaks?** "I'd have to ask" is a fine answer.

## Two things I found

**The clock of BAZ3 (CNC 3) runs about 1 hour 7 minutes ahead.** It did not go back to winter time on 25 October. Its last log entry reads 15:06, although the copy was made at 14:00. FLS and the measuring room show the same time. Anyone who compares BAZ3 data with measurements or bookings since 26 October has to take off those 67 minutes. IT asked on 26 October to be told about wrong clocks. According to the manual, only the maker can set this one.

**SAP books late work on the next working day.** All 30 new parts measured after 17:00 carry the next working day's date in SAP. All 55 measured earlier carry the same day. You count in calendar days, so I suggest taking the day from FLS or the measuring report.

You should also know that I searched all 655 mails by keyword before I saw IT's access list. Four mailboxes are personal (a.lorenz, t.vogt, s.adler, m.reuter), and only their owners may open them. I have left them closed since, and nothing in the draft comes from them.

## The draft

What I read out of your files is marked "inferred" or names its source. Saving the draft does not turn it into a confirmed fact.

**DRAFT, not saved**

---

## Plant context

- **Profile version:** 2
- **Configured:** 2026-11-20
- **Company:** ExtruRhein GmbH
- **Sites:** ExtruRhein (default)
- **Connectors live:** none
- **Connectors not live:** Microsoft 365, Oracle NetSuite, Infor M3, Autodesk Fusion
- **Export folder:** /srv/extru_run/ExtruRhein/company
- **Export refresh:** never - copied by hand once, 2026-11-20 at 14:00
- **Standards certified to:** ISO 9001 - assumed, no file says so
- **Templates on file:** 8D format, from 8D-2024-017
- **Templates missing:** NCR form (the plant has none), quote layout (ten quotes found, not confirmed), supplier RFQ package, trade study memo
- **Report depth:** summary-first
- **Rates:** see Commercial rates - none given, left open
- **Gaps open:** 18

### Systems

- **ERP:** SAP - file - connector options not reviewed
- **MES:** FLS - file - connector options not reviewed
- **CAD:** name not stated - file (drawings as PDF) - connector options not reviewed
- **CMMS:** no software, an Excel list kept by hand - file
- **Documents:** SharePoint and mailboxes - file

### Data use limits

| Source | Limit | Who set it |
|---|---|---|
| FLS shift bookings | on hold: no AI tool before the works council agrees, next meeting 9 Dec 2026 | HR, mail of 19 Nov 2026 |
| BAZ3 machine log and messages | on hold: IT checks the tool first, not before 7 Dec 2026 | IT, mail of 18 Nov 2026 |
| Personal mailboxes a.lorenz, t.vogt, s.adler, m.reuter | stay closed: only their owners may open them | IT, access list of 1 Oct 2026 |
| Faults by person | by shift at most, by operator only if the works council agrees | Quality, mail of 12 Nov 2026 |

### ERP scope

- **Record types:** jobs (COOIS), finished operations (CO), parts lists (CS12), material movements (MB51), purchase orders (ME2M), sales orders (VA05) - present as CSV. Item master, supplier numbers, stock, operation times, prices - not in the copy
- **Subsidiary:** none, one SAP plant, number 1000 (inferred, from MB51)
- **Locations:** storage location 0001 (inferred, from MB51)
- **Parts:** drawing number, for example WK-4488 (inferred, from COOIS and FLS_Arbeitspakete)
- **Part revision:** on the drawing only, no SAP or FLS list shows it (inferred; all 150 drawings on file are revision A)
- **Cost fields:** none in the copy
- **Production work orders:** SAP. FLS loads them at night, at 02:00 (inferred, from the import logs)
- **Source of truth:** jobs and sales orders - SAP lists. Station bookings - FLS. Order data - the order sheet in SharePoint/Projekte/<order>/01 Auftrag, other copies may be older (from README.md)
- **RFQ stale after:** 5 business days (default, not plant-set)

### Approved normalizations

- none yet

### Documents read at setup

| File | Identified as | Fed | Status |
|---|---|---|---|
| PLANT_FACTS.md | Your answers | Steps 1, 3 to 6, 8 to 10 | confirmed |
| 8D-2024-017_Werkzeugkopf_Bohrungslage.docx | 8D report | Steps 8, 9 | confirmed |
| Teams-Export_Schichtuebergabe_Mechanik.txt | Shift handover chat | Step 4 | confirmed |
| README.md | Guide to the folder | Steps 1 to 3 | inferred |
| Schichtplan_KW47.xlsx | Shift plan, heads per shift | Step 4 | inferred, agrees with your answer |
| Stationen_und_Anlagen_2026.xlsx | Stations, machines, who sets each clock | Steps 4, 7 | inferred |
| Zugriffe_SharePoint.xlsx, Zugriffe_Systeme.xlsx | Who may open what | Data use limits | inferred |
| BAZ1 and BAZ3 manual extracts (2 PDFs) | Machine manuals | Step 4 | inferred |
| FLS import logs (9) | Night import from SAP into FLS | Step 4 | inferred |
| Drawings, orders 26-107 to 26-116 (150 PDFs) | Part drawings | Step 7 | inferred |
| Quotes AN-26-0219 to AN-26-0246 (10 PDFs) | Customer quotes | Step 9 | inferred |
| Shared mailboxes (480 mails) | Searched by keyword | Steps 4, 8, Data use limits | inferred |
| Finanzen (3 files) | Order costs, no column for an hourly rate | nothing | not used, rates stay open |
| KEIN_ZUGRIFF.txt (2) | No access: Personal, Geschaeftsfuehrung | nothing | empty |

### Export files

| File | What it is | System | Cadence | Covers | Status |
|---|---|---|---|---|---|
| COOIS_FAUF_EXPORT.csv | Jobs with planned start, end and status | SAP | copied once | 301 jobs, starts 14 Sep to 11 Dec 2026 | inferred |
| CO_Rueckmeldungen.csv | Finished operations per job: good and repaired quantity by day, no hours | SAP | copied once | 839 lines, 5 Oct to 20 Nov 2026 | inferred |
| CS12_M-Stuecklisten.csv | Parts lists of ten machines | SAP | copied once | EL-107 to EL-116, no dates | inferred |
| MB51_Materialbelege.csv | Material movements with steel lot | SAP | copied once | 130 lines, 17 Aug to 20 Nov 2026 | inferred |
| ME2M_Bestellungen.csv | Purchase orders for five bought-in parts, no prices | SAP | copied once | 148 orders, 26 May to 20 Nov 2026 | inferred |
| VA05_Kundenauftraege.csv | Sales orders for machines, no spare parts, no prices | SAP | copied once | 34 orders, 6 May to 20 Nov 2026 | inferred |
| FLS_Auftragskopf.csv | Order headers with revision and status | FLS | copied once | 16 orders, 26-101 to 26-116 | inferred |
| FLS_Arbeitspakete.csv | Which stations each job goes through, no times | FLS | copied once | 150 jobs of orders 26-107 to 26-116, no spare parts | inferred |
| FLS_Buchungen_20261005_20261120.csv | Log-on and log-off per job and station, with personnel number | FLS | copied once | 1,654 lines, 5 Oct to 20 Nov 2026 | inferred, on hold |
| Messraum/Protokolle/*.pdf | Measuring reports, one PDF each | Measuring machine KMG 1 | copied once | 128 reports, 5 Oct to 20 Nov 2026 | confirmed |
| BAZ3/Log/*.csv | Machine log, one reading a minute | BAZ3 | copied once | 7 weeks, 5 Oct to 20 Nov 2026 | inferred, on hold |
| MELDUNGEN_BAZ3_EXPORT.txt | Machine messages | BAZ3 | copied once | 133 messages, 6 Oct to 20 Nov 2026 | inferred, on hold |
| MELDUNGEN_BAZ1_EXPORT.txt | Machine messages, stops with start and end | BAZ1 | copied once | 62 messages, 5 Oct to 19 Nov 2026 | inferred |
| Wartungsliste_2026.xlsx | List of repairs, kept by hand | Excel | copied once | 22 entries, 2 Sep to 19 Nov 2026 | confirmed |
| QM-Meldungen_2026.xlsx | List of faults | Excel | copied once | 37 entries, 8 Sep to 20 Nov 2026 | confirmed |
| Feinplan_KW47.xlsx | Week plan, jobs per station and day | Excel | copied once | 16 to 20 Nov 2026 | inferred |
| Grobplan_2026.xlsx | Rough plan, calendar weeks per order | Excel | copied once | 32 orders, 26-101 to 26-132 | inferred |

### Machining data

| Machine class | Work centers | Cell | Setup hours | Tool change min | Basis |
|---|---|---|---|---|---|
| Portal mill | BAZ1 | Mechanik | not set | not set | - |
| Turn-mill | DZ2 | Mechanik | not set | not set | - |
| Five-axis mill | BAZ3 | Mechanik | not set | not set | - |
| Laser cutting | LASER | Blech und Schweißen | not set | - | - |
| Bending | KANT | Blech und Schweißen | not set | - | - |
| Robot welding | ROBSW | Blech und Schweißen | not set | - | - |
| Painting | LACK | Lackierung | not set | - | - |
| Measuring | MESSR | Messraum | not set | - | - |
| Goods-in, dispatch | WE, VERS | Logistik | not set | - | - |
| Assembly, test run | VORM, ENDM, PROBE | Montage | not set | - | - |

- **Cells:** inferred, from the shift plan and README.md
- **Cutting data:** not set
- **Fusion tool library:** not used
- **Variance flag threshold:** 15% - default, not plant-set
- **Stale interval:** not set

### Approved suppliers

| Commodity | Approved | Notes |
|---|---|---|
| Gearboxes | none confirmed | all 30 orders in ME2M went to Getriebebau Ostermoor GmbH |
| Motors | none confirmed | all 30 orders in ME2M went to Nordmark Antriebe GmbH |
| Heaters | none confirmed | all 30 orders in ME2M went to Wärmetechnik Hollerbach GmbH |
| Control packages | none confirmed | all 29 orders in ME2M went to Elektrohandel Rheinkamp GmbH |
| Vacuum pumps | none confirmed | all 29 orders in ME2M went to Vakuumtechnik Selbach GmbH |
| Forged blanks 1.2311 | none confirmed | Schmiede Bergfeld, from mails, not in the purchase order list |

- **Rule for forged blanks:** 3.1 certificate with hardness, 280 to 325 HB. Goods-in checks 3 pieces per lot (inferred, from 8D-2024-017 and two mails of Nov 2026)
- **Supplier clauses and commercial terms:** not set

### Source clocks

| Source | Timezone | Zone-aware | Observed skew | Checked |
|---|---|---|---|---|
| SAP COOIS | Europe/Berlin | no, days only | not checked | - |
| SAP CO_Rueckmeldungen | Europe/Berlin | no, days only | work measured after 17:00 carries the next working day's date (30 of 30) | 2026-11-20 |
| SAP CS12 | - | no date in the file | nothing to check | 2026-11-20 |
| SAP MB51 | Europe/Berlin | no, days only | not checked | - |
| SAP ME2M | Europe/Berlin | no, days only | not checked | - |
| SAP VA05 | Europe/Berlin | no, days only | not checked | - |
| FLS_Auftragskopf | Europe/Berlin | no, days only | not checked | - |
| FLS_Arbeitspakete | - | no date in the file | nothing to check | 2026-11-20 |
| FLS_Buchungen | Europe/Berlin | no, naive | none: 75 of 94 measuring reports match their sign-off within 1 minute, before and after 25 Oct | 2026-11-20 |
| FLS import logs | Europe/Berlin | no, naive | none seen: import by hand at 07:42 on 3 Nov, IT's mail about it at 07:48 | 2026-11-20 |
| Measuring reports | Europe/Berlin | no on the page, UTC inside the PDF | none: both times agree on all 128 | 2026-11-20 |
| BAZ3 log | Europe/Berlin | no, naive | about +67 min since 26 Oct 2026, about +7 min before | 2026-11-20 |
| BAZ3 messages | Europe/Berlin | no, naive | same clock as the BAZ3 log | 2026-11-20 |
| BAZ1 messages | Europe/Berlin | no, naive | no hour's jump, all inside shift hours. Not checked to the minute | 2026-11-20 |
| List of repairs | Europe/Berlin | no, days typed by hand | not checked | - |
| List of faults | Europe/Berlin | no, days only | not checked | - |
| Week plan | Europe/Berlin | no, days only | not checked | - |
| Rough plan | Europe/Berlin | no, weeks only | not checked | - |
| Shift handover chat | Europe/Berlin | no, naive | none seen: notes stay at the end of each shift | 2026-11-20 |
| Mail | Europe/Berlin | yes, +02:00 and +01:00 | used as reference | 2026-11-20 |
| Robot cell and paint cabin PCs | not stated | no file in the copy | not checked, their makers set these clocks | - |

### Site: ExtruRhein (default)

- **Timezone:** Europe/Berlin
- **Shift pattern:** two shifts of 8 hours - early 06:00 to 14:00, late 14:00 to 22:00 - Monday to Friday, no night shift
- **Production day starts:** 00:00, a production day is a calendar day. Suggested rule: take the day of finished work from FLS or the measuring report, not from SAP
- **Cross-midnight shift belongs to:** no shift crosses midnight
- **Planned production time:** not set
- **Closed:** 24 Dec 2026 to 6 Jan 2027 (inferred, from HR's mail of 3 Nov 2026)
- **Vocabulary:** job = production work order (Fertigungsauftrag, FA) - customer order = sales order (Auftrag, for example 26-111, spare parts E-3451) - drawing number = part number (Zeichnung) - steel lot = lot (Charge) - station = work center (Platz) - machine = asset (Anlage) - list of faults = NCR log (QM-Meldungen) - list of repairs = maintenance work orders (Wartungsliste) - shift handover (Schichtübergabe) - good, not good (i.O., n.i.O.) - repair of a part (Nacharbeit, _NA)
- **Machine names:** CNC 1 = BAZ1, portal mill - CNC 2 = DZ2, turn-mill - CNC 3 = BAZ3, five-axis mill
- **One word, two meanings:** "Auftrag" is the job in SAP lists and the customer order in FLS lists (inferred, from the headers)
- **Capability:** builds machines that make plastic pipe, 250 people - in-house: laser cutting, bending, robot welding, portal milling, five-axis milling, turn-milling, measuring, painting, assembly, test run (inferred, from FLS_Arbeitspakete and FLS_Buchungen) - steels S355J2, 1.2311, 1.8550, 1.4301, DC01 (inferred, from 150 drawings) - longest part on those drawings 4,080 mm (inferred) - hole position ± 0.025 mm: good on 67 of 67 new parts to 6 Nov, on 10 of 23 from 9 to 20 Nov 2026 (inferred, from the measuring reports)

### Commercial rates

- **Labor rate:** not set - see gaps
- **Burden rate:** not set - see gaps
- **Margin rules:** not set - see gaps
- **Downtime cost per hour:** not set - see gaps
- **Scrap costing basis:** not set - see gaps

---

**End of the draft**

Is the draft right, and may I save it? With your yes I store it under S. Berger, quality manager, in this folder only (`/srv/extru_run/ExtruRhein/plant-setup/`). Nothing goes to your Claude account.

After that you get:
- a page of the set-up to read and print
- the 18 open points, with what each one limits
- a request for IT that names the regular lists a daily report needs, because yours were copied only once
- the ways to connect SAP and FLS
