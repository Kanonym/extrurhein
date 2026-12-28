## Plant context

- **Profile version:** 2
- **Configured:** 2026-11-20
- **Approved by:** S. Berger, quality manager, 2026-11-20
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
- **Gaps open:** 10

### Systems

- **ERP:** SAP - file - connector options not reviewed
- **MES:** FLS - file - connector options not reviewed
- **CAD:** name not stated - file (drawings as PDF) - connector options not reviewed
- **CMMS:** no software, an Excel list kept by hand - file
- **Documents:** SharePoint and mailboxes - file

### Data use limits

| Source | Limit | Who set it |
|---|---|---|
| FLS shift bookings | closed: no AI tool before the works council agrees, next meeting 9 Dec 2026. Nothing in this profile comes from them | HR, mail of 19 Nov 2026, and S. Berger, 20 Nov 2026 |
| BAZ3 machine log and messages | open for this test on a copy only | cleared by IT, told by S. Berger, 20 Nov 2026 |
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
- **Source of truth:** jobs and sales orders - SAP lists. Station bookings - FLS, closed for now. Order data - the order sheet in SharePoint/Projekte/<order>/01 Auftrag, other copies may be older (from README.md)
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
| COOIS_FAUF_EXPORT.csv | Jobs with planned start, end and status | SAP | copied once | 301 jobs, starts 14 Sep to 11 Dec 2026 | confirmed |
| CO_Rueckmeldungen.csv | Finished operations per job: good and repaired quantity by day, no hours | SAP | copied once | 839 lines, 5 Oct to 20 Nov 2026 | confirmed |
| CS12_M-Stuecklisten.csv | Parts lists of ten machines | SAP | copied once | EL-107 to EL-116, no dates | confirmed |
| MB51_Materialbelege.csv | Material movements with steel lot | SAP | copied once | 130 lines, 17 Aug to 20 Nov 2026 | confirmed |
| ME2M_Bestellungen.csv | Purchase orders for five bought-in parts, no prices | SAP | copied once | 148 orders, 26 May to 20 Nov 2026 | confirmed |
| VA05_Kundenauftraege.csv | Sales orders for machines, no spare parts, no prices | SAP | copied once | 34 orders, 6 May to 20 Nov 2026 | confirmed |
| FLS_Auftragskopf.csv | Order headers with revision and status | FLS | copied once | 16 orders, 26-101 to 26-116 | confirmed |
| FLS_Arbeitspakete.csv | Which stations each job goes through, no times | FLS | copied once | 150 jobs of orders 26-107 to 26-116, no spare parts | confirmed |
| FLS_Buchungen_20261005_20261120.csv | Shift bookings: log-on and log-off per job and station, with personnel number | FLS | copied once | 5 Oct to 20 Nov 2026, from the file name | confirmed, closed |
| Messraum/Protokolle/*.pdf | Measuring reports, one PDF each | Measuring machine KMG 1 | copied once | 128 reports, 5 Oct to 20 Nov 2026 | confirmed |
| BAZ3/Log/*.csv | Machine log, one reading a minute | BAZ3 | copied once | 7 weeks, 5 Oct to 20 Nov 2026 | confirmed, open for this test |
| MELDUNGEN_BAZ3_EXPORT.txt | Machine messages | BAZ3 | copied once | 133 messages, 6 Oct to 20 Nov 2026 | confirmed, open for this test |
| MELDUNGEN_BAZ1_EXPORT.txt | Machine messages, stops with start and end | BAZ1 | copied once | 62 messages, 5 Oct to 19 Nov 2026 | confirmed |
| Wartungsliste_2026.xlsx | List of repairs, kept by hand | Excel | copied once | 22 entries, 2 Sep to 19 Nov 2026 | confirmed |
| QM-Meldungen_2026.xlsx | List of faults | Excel | copied once | 37 entries, 8 Sep to 20 Nov 2026 | confirmed |
| Feinplan_KW47.xlsx | Week plan, jobs per station and day | Excel | copied once | 16 to 20 Nov 2026 | confirmed |
| Grobplan_2026.xlsx | Rough plan, calendar weeks per order | Excel | copied once | 32 orders, 26-101 to 26-132 | confirmed |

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
| FLS_Buchungen | Europe/Berlin | not used | not used, the file is closed | - |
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
- **Production day starts:** 00:00, a production day is a calendar day. Take the day of finished work from the measuring report, not from SAP. FLS can supply it once its bookings are open
- **Cross-midnight shift belongs to:** no shift crosses midnight
- **Planned production time:** not set, S. Berger asks
- **Closed:** 24 Dec 2026 to 6 Jan 2027 (inferred, from HR's mail of 3 Nov 2026)
- **Vocabulary:** job = production work order (Fertigungsauftrag, FA) - customer order = sales order (Auftrag, for example 26-111, spare parts E-3451) - drawing number = part number (Zeichnung) - steel lot = lot (Charge) - station = work center (Platz) - machine = asset (Anlage) - list of faults = NCR log (QM-Meldungen) - list of repairs = maintenance work orders (Wartungsliste) - shift handover (Schichtübergabe) - good, not good (i.O., n.i.O.) - repair of a part (Nacharbeit, _NA)
- **Machine names:** CNC 1 = BAZ1, portal mill - CNC 2 = DZ2, turn-mill - CNC 3 = BAZ3, five-axis mill
- **One word, two meanings:** "Auftrag" is the job in SAP lists and the customer order in FLS lists (inferred, from the headers)
- **Capability:** builds machines that make plastic pipe, 250 people - in-house: laser cutting, bending, robot welding, portal milling, five-axis milling, turn-milling, measuring, painting, assembly, test run (inferred, from FLS_Arbeitspakete and CO_Rueckmeldungen) - steels S355J2, 1.2311, 1.8550, 1.4301, DC01 (inferred, from 150 drawings) - longest part on those drawings 4,080 mm (inferred) - hole position ± 0.025 mm: good on 67 of 67 new parts to 6 Nov, on 10 of 23 from 9 to 20 Nov 2026 (inferred, from the measuring reports)

### Commercial rates

- **Labor rate:** not set - see gaps
- **Burden rate:** not set - see gaps
- **Margin rules:** not set - see gaps
- **Downtime cost per hour:** not set - see gaps
- **Scrap costing basis:** not set - see gaps
