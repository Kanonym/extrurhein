"""S. Berger approved the defect report on 20 November 2026 and answered questions 1 and 2.
This program writes the approval and the two answers into a copy of the checked draft and changes nothing else in it,
then brings the structured record up to date (ncr_record.yaml, draft state written by 09_record.py). Folder only, nothing published.
Run: python3 19_approval_and_record.py | tee 19_approval_and_record.txt     (after 07 and 09)"""
import copy, re, yaml, docx, datetime as dt
from docx.oxml.ns import qn
S = "/srv/cases/holes/scratch/"; IN = S + "Defect-report_CNC3_seat-hole_DRAFT_as_checked.docx"; OUT = "/srv/cases/holes/CNC3_holes/results/Defect-report_CNC3_seat-hole_approved.docx"
WHO, WHEN = "S. Berger, Quality", "20 November 2026"
d = docx.Document(IN); before = [p.text for p in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells]
def runs(p, *parts):
    """new words in the first runs, the look stays"""
    rr = p.runs
    for r, t in zip(rr, parts): r.text = t
    for r in rr[len(parts):]: r._r.getparent().remove(r._r)
h = d.sections[0].header.paragraphs[0]; assert h.text == "DRAFT, not approved"; runs(h, "Approved", " by S. Berger, " + WHEN)
f = d.sections[0].footer.paragraphs[0]; assert "Draft of 20 November 2026" in f.runs[0].text; f.runs[0].text = f.runs[0].text.replace("Draft of 20 November 2026", "Approved " + WHEN)
p = d.paragraphs[1]; assert p.text.startswith("Draft of 20 November 2026, 14:00, for S. Berger, Quality, to check."); p.runs[0].text = p.runs[0].text.replace("Draft of 20 November 2026, 14:00, for S. Berger, Quality, to check.", "Written 20 November 2026, 14:00. Checked and approved by %s, %s." % (WHO, WHEN))
t = d.tables[0]; last = t.rows[-1]; assert last.cells[0].text == "Checked and approved"
new = copy.deepcopy(last._tr); last._tr.addnext(new)
def fill(row, a, b):
    runs(row.cells[0].paragraphs[0], a); q = row.cells[1].paragraphs[0]
    for r in q.runs[1:]: r._r.getparent().remove(r._r)
    q.runs[0].text = b
fill(last, "Checked and approved", "Name: %s\tDate: %s" % (WHO, WHEN))
fill(t.rows[-1], "Answers with the approval", "Question 1: the drawings say 0.025 mm too. Question 2: no finished part has left the house.")
d.core_properties.title = "Defect report: seat hole out of position on parts from CNC 3 (approved)"
d.save(OUT)
a = docx.Document(OUT); after = [p.text for p in a.paragraphs] + [c.text for t in a.tables for r in t.rows for c in r.cells]
gone = [x for x in before if x not in after]; add = [x for x in after if x not in before]
print("written:", OUT); print("words that changed:"); [print("   old:", x) for x in dict.fromkeys(gone)]; [print("   new:", x) for x in dict.fromkeys(add)]

docs = list(yaml.safe_load_all(open(S + "ncr_record.yaml", encoding="utf-8"))); ncr, reg = docs[0]["ncr"], docs[1]["register_row"]
ncr.update(approval_state="approved", approved_by="S. Berger", approved_at="2026-11-20 (time not given)", open_before_approval=None, escape_possible=False, verify_shipment_action=None, notification_note="not needed: S. Berger, 20 November 2026: no finished part has left the house")
ncr["requirement_cited"].update(document="drawings, compared by S. Berger on 20 November 2026 (0.025 mm; revision not named); same limit on all 128 measuring reports", source="internal drawing")
for c in ncr["containment"]:
    if c["location"] in ("installed_at_customer", "at_customer", "in_transit"): c.update(checked=True, action="none", urgency="routine", source_ref="S. Berger, 20 November 2026: no finished part has left the house")
reg.update(status="open", approval_state="approved", requirement_cited="± 0,025 mm in Y, measuring reports and drawings", containment_summary="5 of 5 places addressed; no finished part has left the house", eight_d_step="D1 to D5 and D7 drafted; D6 and D8 placeholders",
           leading_cause="Candidate: filter element 10 µm instead of 25 µm in the spindle cooling of CNC 3 since the service on 29 October; element not looked at yet", supplier_caused=False, last_written_by="root-cause-capa", last_written_at="2026-11-20 (time not given)")
with open(S + "ncr_record.yaml", "w", encoding="utf-8") as fh:
    fh.write("# Approved by S. Berger. Reports: results/Defect-report_CNC3_seat-hole_approved.docx and results/8D-report_CNC3_seat-hole_DRAFT.docx\n"); yaml.safe_dump_all([dict(ncr=ncr), dict(register_row=reg)], fh, allow_unicode=True, sort_keys=False, width=140)
print("record: approval", ncr["approval_state"], "by", ncr["approved_by"], "| register row:", reg["status"], "|", reg["eight_d_step"], "| supplier caused:", reg["supplier_caused"], "| stored:", reg["stored"])
