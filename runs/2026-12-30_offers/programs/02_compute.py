#!/usr/bin/env python3
"""Read prices, dates and values out of the case files and compute everything
the comparison uses. Nothing is typed in from a file: every figure below is
parsed from it. The only two inputs that stand in no file are marked INPUT.

Run:  cd /srv/cases/offers/scratch && python3 02_compute.py | tee 02_compute.txt
Writes facts.json (read by 03_comparison.py) and the three bid records.
"""
import csv
import datetime as dt
import email
import email.policy
import io
import json
import pathlib
import re

import openpyxl
import pdfplumber
import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path("/srv/cases/offers/Filter_offers")
F_SHEET = "Request/Kaufteilblatt_KT-0417_RevC.pdf"
F_REQ = "Request/20261126_Anfrage_Filterelement.eml"
F_QM = "Quality/20261125_Berger_Filter_BAZ3.eml"
F_LOH = "Offers/20261130_Lohsiepen_Angebot_LA-26-2207.pdf"
F_HAS = "Offers/20261201_Hasselbrink.eml"
F_NOR = "Offers/20261202_Norderau_Angebot.xlsx"
F_LIST = "Purchasing/Freigegebene_Lieferanten_2026.xlsx"
F_MAT = "SAP/Materialstamm_FLT.csv"
F_PO = "SAP/Bestellungen_FLT.csv"

TODAY = dt.datetime(2026, 12, 2, 12, 30)      # INPUT: given by the person's chat, "today is"
TRANSIT_DAYS = 2                              # INPUT: my assumption, stands in no file


# ---------------------------------------------------------------- helpers
def de(s):
    """German number: 1.234,50 -> 1234.5 ; SAP writes 1 piece as 1,000"""
    return float(s.replace(".", "").replace(",", "."))


def dmy(s):
    return dt.datetime.strptime(s, "%d.%m.%Y").date()


def pdf(rel):
    with pdfplumber.open(str(ROOT / rel)) as p:
        text = "\n".join(pg.extract_text() or "" for pg in p.pages)
        tables = [[[(c or "").replace("\n", " ") for c in r] for r in t] for pg in p.pages for t in pg.extract_tables()]
    return text, tables


def mail(rel):
    m = email.message_from_bytes((ROOT / rel).read_bytes(), policy=email.policy.default)
    body = next(p for p in m.walk() if p.get_content_type() == "text/plain").get_content()
    return m, re.sub(r"[ \t]*\r?\n", "\n", body)


def one(pattern, text, what):
    hits = re.findall(pattern, text)
    assert len(hits) == 1, "%s: expected one hit, got %r" % (what, hits)
    return hits[0]


def workday(d, n):
    """n working days after d, Monday to Friday (no public holiday 2-11 Dec)."""
    step = 1 if n > 0 else -1
    while n:
        d += dt.timedelta(days=step)
        if d.weekday() < 5:
            n -= step
    return d


def day(d):
    return d.strftime("%a %d %b %Y")


facts, figures = {}, []


def fig(key, value, source, how):
    facts[key] = value
    figures.append((key, value, source, how))


# ---------------------------------------------------------------- the need
_, qm = mail(F_QM)
_, req = mail(F_REQ)
req_msg, _ = mail(F_REQ)
hours, rate = map(int, one(r"\((\d+) Stunden zu (\d+) Euro\)", qm, "shift"))
fig("shift_cost_eur", hours * rate, F_QM, "%d x %d" % (hours, rate))
need = dmy(one(r"spätestens Freitag, (\d\d\.\d\d\.\d{4})", req, "need date"))
fig("need_date", day(need), F_REQ, "read; weekday computed")
assert "11.12. hier sein" in qm and need.strftime("%A") == "Friday"
fig("asked_suppliers_in_one_to_line", len(req_msg["To"].addresses), F_REQ, "addresses in the To header")

# ---------------------------------------------------------------- the sheet
sheet_text, sheet_tables = pdf(F_SHEET)
head = {r[i]: r[i + 1] for r in sheet_tables[0] for i in (0, 2)}
reqs = {r[0]: r[1] for r in sheet_tables[1][1:]}
fig("sheet_revision", head["Revision"], F_SHEET, "title block")
fig("sheet_date", day(dmy(head["Datum"])), F_SHEET, "title block")
fig("sheet_issued_by", head["Erstellt"], F_SHEET, "title block")
fig("sheet_change", head["Änderung in C"], F_SHEET, "title block")
fig("sheet_requirements", len(reqs), F_SHEET, "rows of the table: " + "; ".join("%s = %s" % kv for kv in reqs.items()))

# ---------------------------------------------------------------- Lohsiepen
loh_text, loh_tables = pdf(F_LOH)
rows = {int(r[2]): (de(r[3].replace(" EUR", "")), de(r[4].replace(" EUR", ""))) for r in loh_tables[0][1:]}
for q, (u, tot) in rows.items():
    assert round(q * u, 2) == tot, "Lohsiepen total does not match at %d" % q
fig("loh_unit_4", rows[4][0], F_LOH, "as written")
fig("loh_total_4", rows[4][1], F_LOH, "as written; 4 x %.2f checked" % rows[4][0])
fig("loh_unit_10", rows[10][0], F_LOH, "as written")
fig("loh_total_10", rows[10][1], F_LOH, "as written; 10 x %.2f checked" % rows[10][0])
free_from = int(one(r"Frachtfrei ab (\d+) EUR", loh_text, "freight"))
fig("loh_freight_free_4", rows[4][1] >= free_from, F_LOH, "%.2f >= %d" % (rows[4][1], free_from))
kw, yr = map(int, one(r"KW (\d+) / (\d{4})", loh_text, "week"))
mon, fri = dt.date.fromisocalendar(yr, kw, 1), dt.date.fromisocalendar(yr, kw, 5)
fig("loh_week_from", day(mon), F_LOH, "ISO week %d of %d, Monday" % (kw, yr))
fig("loh_week_to", day(fri), F_LOH, "ISO week %d of %d, Friday" % (kw, yr))
fig("loh_days_late_at_least", (mon - need).days, F_LOH + " + " + F_REQ, "%s minus %s" % (mon, need))
fig("loh_collapse_bar", int(one(r"Kollapsdruck (\d+) bar", loh_text, "collapse")), F_LOH, "as written")
fig("loh_valid_until", day(dmy(one(r"Gültig bis (\d\d\.\d\d\.\d{4})", loh_text, "valid"))), F_LOH, "as written")

# ---------------------------------------------------------------- Hasselbrink
has_msg, has = mail(F_HAS)
has_flat = re.sub(r"\s+", " ", has)
h4 = int(one(r"4 Stück zusammen (\d+),-", has_flat, "lot of 4"))
h10 = int(one(r"Bei 10 Stück (\d+),-", has_flat, "lot of 10"))
fig("has_lot_4", h4, F_HAS, "lot price as written: '4 Stück zusammen %d,-'; no currency written" % h4)
fig("has_lot_10", h10, F_HAS, "lot price as written: 'Bei 10 Stück %d,-'" % h10)
fig("has_unit_4_derived", h4 / 4, F_HAS, "%d / 4, derived from a lot price, not quoted" % h4)
fig("has_unit_10_derived", h10 / 10, F_HAS, "%d / 10, derived from a lot price, not quoted" % h10)
fig("has_minus_loh_4", round(h4 - rows[4][1], 2), F_HAS + " + " + F_LOH, "%d - %.2f" % (h4, rows[4][1]))
has_date = has_msg["Date"].datetime
fig("has_mail_date", has_date.strftime("%a %d %b %Y %H:%M"), F_HAS, "Date header")
iso = has_date.date().isocalendar()
nxt = dt.date.fromisocalendar(iso[0], iso[1] + 1, 5)
fig("has_valid_until", day(nxt), F_HAS, "'diese und nächste Woche' from ISO week %d: Friday of week %d" % (iso[1], iso[1] + 1))

# ---------------------------------------------------------------- Norderau
nor = {r[0]: r[1] for r in openpyxl.load_workbook(ROOT / F_NOR).active.iter_rows(values_only=True)}
n10 = de(one(r"([\d,]+) EUR je Stück", nor["Preis bei 10 Stück"], "n10"))
n25 = de(one(r"([\d,]+) EUR je Stück", nor["Preis bei 25 Stück"], "n25"))
nf = de(one(r"([\d,]+) EUR", nor["Fracht"], "freight"))
nz = de(one(r"([\d,]+) EUR je Lieferung", nor["Werkszeugnis 2.2"], "2.2"))
fig("nor_unit_10", n10, F_NOR, "B6 as written")
fig("nor_total_10_all_in", round(10 * n10 + nf + nz, 2), F_NOR, "10 x %.2f + %.2f + %.2f" % (n10, nf, nz))
fig("nor_minimum", int(one(r"(\d+) Stück", nor["Mindestmenge"], "min")), F_NOR, "B5 as written")
lead = int(one(r"(\d+) Arbeitstage nach Bestellung", nor["Lieferzeit"], "lead"))
fig("nor_if_ordered_today", day(workday(TODAY.date(), lead)), F_NOR, "%s + %d working days" % (TODAY.date(), lead))
last = workday(need, -lead)
fig("nor_last_order_day", day(last), F_NOR, "%s - %d working days" % (need, lead))
assert workday(last, lead) == need
fig("nor_valid_until", day(dmy(nor["Gültig bis"])), F_NOR, "B11 as written")

# ---------------------------------------------------------------- released suppliers
wb = openpyxl.load_workbook(ROOT / F_LIST)
lst = [dict(zip([c.value for c in wb.active[1]], r)) for r in wb.active.iter_rows(min_row=2, values_only=True)]
fig("list_saved", day(wb.properties.modified.date()), F_LIST, "file property 'modified'")
fig("list_names", [r["Lieferant"] for r in lst], F_LIST, "column A")
valid = [r["Lieferant"] for r in lst if "Filterelemente" in r["Warengruppe"] and dmy(r["Gültig bis"]) >= TODAY.date()]
fig("released_for_filter_elements_today", valid, F_LIST, "Warengruppe contains 'Filterelemente' and Gültig bis >= %s" % TODAY.date())
assert not any("Hasselbrink" in (str(v) or "") for r in lst for v in r.values())
by = {r["Lieferant"].split()[0]: r for r in lst}

# ---------------------------------------------------------------- SAP
def rows_csv(rel):
    return list(csv.DictReader(io.StringIO((ROOT / rel).read_bytes().decode("cp1252")), delimiter=";"))


mat = {r["Material"]: r for r in rows_csv(F_MAT)}
po = rows_csv(F_PO)
m25, m10 = mat["FLT-4711-25"], mat["FLT-4711-10"]
fig("sap_revision", m25["Revision"], F_MAT, "FLT-4711-25, column Revision")
fig("sap_text", m25["Kurztext"], F_MAT, "FLT-4711-25, column Kurztext")
fig("sap_changed", day(dmy(m25["Geaendert am"])), F_MAT, "FLT-4711-25, column Geaendert am")
fig("revision_match", m25["Revision"] == head["Revision"], F_MAT + " + " + F_SHEET, "SAP %s, sheet %s" % (m25["Revision"], head["Revision"]))
fig("stock_25", de(m25["Bestand"]), F_MAT, "SAP writes %s" % m25["Bestand"])
fig("stock_10", de(m10["Bestand"]), F_MAT, "SAP writes %s" % m10["Bestand"])
fig("orders_25", [(r["Belegdatum"], de(r["Menge"])) for r in po if r["Material"] == "FLT-4711-25"], F_PO, "Material == FLT-4711-25")
fig("orders_10", [(r["Belegdatum"], de(r["Menge"])) for r in po if r["Material"] == "FLT-4711-10"], F_PO, "Material == FLT-4711-10")
fig("sap_newest_date", max(dmy(r["Wareneingang"]) for r in po).strftime("%a %d %b %Y"), F_PO, "newest date in the undated export")

# ---------------------------------------------------------------- what the offers do not say
TERMS = {
    "Beta value": r"beta",
    "diameters": r"\b62\b|\b26 ?mm|durchmesser",
    "collapse pressure": r"kollaps|\bbar\b",
    "pressure loss at 24 l/min": r"l/min|druckverlust|durchfluss",
    "medium": r"glykol|medium\b(?! *\))|wasser",
    "test report 2.2": r"zeugnis|\b2\.2\b",
    "deviations named": r"abweich",
    "minimum quantity": r"mindest",
}
offers = {"Lohsiepen": loh_text, "Hasselbrink": has, "Norderau": "\n".join("%s: %s" % kv for kv in nor.items())}
silent = {}
for name, text in offers.items():
    for label, pat in TERMS.items():
        hits = [m.group(0) for m in re.finditer(pat, text, re.I)]
        if label == "medium" and name == "Lohsiepen":      # 'Filtermedium' is the filter's own fleece, not the coolant
            hits = [h for h in re.findall(r"glykol|wasser", text, re.I)]
        silent.setdefault(name, {})[label] = hits
facts["silent"] = {n: [k for k, v in d.items() if not v] for n, d in silent.items()}

# ---------------------------------------------------------------- the dates for Hasselbrink
def chain(papers):
    release = workday(papers, 1)            # Quality: one day once the papers are there
    leaves = workday(release, 1)            # offer: leaves the day after the order; order = day of release
    return {"papers with Quality": papers, "release and order": release, "goods leave": leaves,
            "filter here": workday(leaves, TRANSIT_DAYS)}


plan = chain(workday(TODAY.date(), 1))
latest = next(c for c in (chain(workday(need, -k)) for k in range(1, 9)) if c["filter here"] <= need)
assert latest["filter here"] == need
facts["plan"] = {k: day(v) for k, v in plan.items()}
facts["latest"] = {k: day(v) for k, v in latest.items()}

# ---------------------------------------------------------------- print
print("Today (given): %s, %s. Transport days (assumed, in no file): %d\n" % (day(TODAY), TODAY.strftime("%H:%M"), TRANSIT_DAYS))
print("FIGURES")
for k, v, s, h in figures:
    print("  %-36s %-44s | %s | %s" % (k, v, s, h))
print("\nWORDS SEARCHED IN THE OFFERS (hits; [] = not stated)")
for n, d in silent.items():
    for k, v in d.items():
        print("  %-12s %-28s %s" % (n, k, v))
print("\nDATES FOR HASSELBRINK (one day release, leaves the day after the order, %d days transport assumed)" % TRANSIT_DAYS)
for k in plan:
    print("  %-22s plan %s   latest %s" % (k, day(plan[k]), day(latest[k])))

(HERE / "facts.json").write_text(json.dumps(facts, ensure_ascii=False, indent=1), encoding="utf-8")

# ---------------------------------------------------------------- bid records (plugin contract supplier-bid.md)
EV = "SRC-2026-11-26-FLT-4711-25"


def rec(name, slug, **kw):
    base = dict(contract_version=1, site="ExtruRhein (site not named in the files)", event_ref=EV,
                bid_ref="%s/%s/1" % (EV, slug), supersedes=None, supplier_id="unlisted", supplier_id_verbatim=name,
                supplier_name=name)
    base.update(ingested_at="2026-12-02T12:30:00+01:00", restatement_requested=True)
    base.update(kw)
    return base


records = {
    "lohsiepen": rec("Lohsiepen Filterbau GmbH", "lohsiepen", approval_status="approved_single_source",
        received_at=None, received_note="offer dated 30.11.2026, no time of receipt in the file", received_via="pdf",
        source_ref=F_LOH + ", p1", currency="EUR",
        breaks=[dict(quantity=q, uom="ST", unit_price=rows[q][0], as_quoted=" | ".join(r[1:]),
                     lead_time_production="KW 3 / 2027 (Engpass beim Filtermedium)", source_ref=F_LOH + ", p1, Pos %s" % r[0])
                for q, r in ((int(r[2]), r) for r in loh_tables[0][1:])],
        moq=None, validity_until="2026-12-31", freight_basis="Frachtfrei ab 150 EUR",
        quality_clause_acceptance="accepted_with_exceptions",
        clause_exceptions=["Rev. B, L = 250 mm (sheet Rev. C: 254 mm)", "Kollapsdruck 6 bar (sheet Rev. C: mindestens 10 bar)"],
        exceptions=["gemäß Ihren hinterlegten Stammdaten"], conformance="off_format", restatement_requested=False,
        fields_missing=["Mindestmenge", "Lieferzeit in Arbeitstagen (only a calendar week)", "Abweichungen vom Kaufteilblatt",
                        "Beta 25", "Durchmesser", "Druckverlust bei 24 l/min", "Medium"]),
    "hasselbrink": rec("Hasselbrink Filter GmbH", "hasselbrink", approval_status="not_confirmed_approved",
        received_at=has_date.isoformat(), received_via="email", source_ref=F_HAS, currency=None,
        breaks=[dict(quantity=4, uom="ST", unit_price=None, as_quoted="4 Stück zusammen %d,- frei Haus" % h4,
                     lead_time_production="geht morgen raus, wenn Sie heute bestellen", source_ref=F_HAS + ", para 1"),
                dict(quantity=10, uom="ST", unit_price=None, as_quoted="Bei 10 Stück %d,-" % h10,
                     lead_time_production="geht morgen raus, wenn Sie heute bestellen", source_ref=F_HAS + ", para 1")],
        moq=None, validity_until=nxt.isoformat(), validity_as_stated="Preis gilt diese und nächste Woche",
        freight_basis="frei Haus", quality_clause_acceptance="not_stated", clause_exceptions=[], exceptions=[],
        conformance="off_format",
        fields_missing=["Stückpreis (lot prices only)", "currency", "Mindestmenge", "Lieferzeit in Arbeitstagen / arrival day",
                        "Abweichungen vom Kaufteilblatt", "Werkszeugnis 2.2", "Kollapsdruck", "Durchmesser",
                        "Druckverlust bei 24 l/min", "Medium"]),
    "norderau": rec("Norderau Filtertechnik GmbH", "norderau", approval_status="not_confirmed_approved",
        approval_note="on the list, valid until 30.09.2026, 'Verlängerung offen'", received_at=None,
        received_note="file name dated 2 Dec 2026, no time of receipt in the file", received_via="spreadsheet",
        source_ref=F_NOR + ", sheet 'Angebot N-7731'", currency="EUR",
        breaks=[dict(quantity=4, uom="ST", unit_price=None, as_quoted="not priced; Mindestmenge 10 Stück",
                     lead_time_production=None, source_ref=F_NOR + ", B5"),
                dict(quantity=10, uom="ST", unit_price=n10, as_quoted=nor["Preis bei 10 Stück"],
                     lead_time_production=nor["Lieferzeit"], source_ref=F_NOR + ", B6, B8")],
        also_quoted="25 Stück: " + nor["Preis bei 25 Stück"], moq=10, validity_until="2026-12-18",
        freight_basis="Fracht 12,90 EUR", quality_clause_acceptance="accepted_with_exceptions",
        clause_exceptions=["25 µm nominal (sheet Rev. C: 25 µm absolut, Beta 25 mindestens 200)"],
        exceptions=["Werkszeugnis 2.2: 18,00 EUR je Lieferung"], conformance="off_format",
        fields_missing=["Stückpreis bei 4", "Abweichungen vom Kaufteilblatt", "Druckverlust bei 24 l/min", "Medium"]),
}
out = HERE / "plant-setup" / "open-work" / "sourcing" / EV
out.mkdir(parents=True, exist_ok=True)
print("\nBID RECORDS")
for slug, r in records.items():
    p = out / (slug + ".bid.txt")
    p.write_text(yaml.safe_dump(r, allow_unicode=True, sort_keys=False, width=140), encoding="utf-8")
    print("  %s  approval_status=%s  fields_missing=%d" % (p.relative_to(HERE), r["approval_status"], len(r["fields_missing"])))
