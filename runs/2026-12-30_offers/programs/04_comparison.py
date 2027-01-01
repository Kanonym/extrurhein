#!/usr/bin/env python3
"""Build results/bid-comparison.html from facts.json (02) and mails.json (03).

Run:  cd /srv/cases/offers/scratch && python3 04_comparison.py | tee 04_comparison.txt

Every statement on the page carries a number. The number is the row of the last
table, which gives the file and the words that stand there. The program stops
when a statement points to a row that does not exist, or a row is not used.
"""
import html
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path("/srv/cases/offers/Filter_offers/results/bid-comparison.html")
F = json.loads((HERE / "facts.json").read_text(encoding="utf-8"))
MAILS = json.loads((HERE / "mails.json").read_text(encoding="utf-8"))

SHEET = "Request/Kaufteilblatt_KT-0417_RevC.pdf"
REQ = "Request/20261126_Anfrage_Filterelement.eml"
QM = "Quality/20261125_Berger_Filter_BAZ3.eml"
LOH = "Offers/20261130_Lohsiepen_Angebot_LA-26-2207.pdf"
HAS = "Offers/20261201_Hasselbrink.eml"
NOR = "Offers/20261202_Norderau_Angebot.xlsx"
LST = "Purchasing/Freigegebene_Lieferanten_2026.xlsx"
MAT = "SAP/Materialstamm_FLT.csv"
PO = "SAP/Bestellungen_FLT.csv"

e = lambda s: html.escape(str(s), quote=False)
eur = lambda x: "{:,.2f} EUR".format(x)
short = lambda d: re.sub(r"^(\w{3}) 0?(\d+) (\w{3}) \d{4}$", r"\1 \2 \3", d)          # Thu 03 Dec 2026 -> Thu 3 Dec
P, L = F["plan"], F["latest"]
steps = ["papers with Quality", "release and order", "goods leave", "filter here"]
cost = "{:,} EUR".format(F["shift_cost_eur"])

# ------------------------------------------------------------------ evidence
# key: (statement, [(file, place, [quotes])], calculation or None)
EV = [
 ("What is needed", [
  ("machine", "The filter is for CNC 3. The files call this machine BAZ3 (assumed to be the same) and the part FLT-4711-25.",
   [(QM, "subject", ["Filter Spindelkühlung BAZ3, dringend"]), (SHEET, "title block", ["Filterelement Spindelkühlung BAZ3", "FLT-4711-25"])], None),
  ("date", "The filter must be here by Friday, 11 December 2026.",
   [(QM, "paragraph 2", ["Es muss bis Freitag, 11.12. hier sein."]), (REQ, "body", ["spätestens Freitag, 11.12.2026, frei Haus"])], None),
  ("qty", "Four pieces are needed: one to fit, three for stock.",
   [(QM, "paragraph 1", ["vier Stück: eins zum Einbauen, drei auf Lager"])], None),
  ("cost", "Each day without the filter costs one shift, %s." % cost,
   [(QM, "paragraph 2", ["jeder Tag kostet uns eine Schicht (8 Stunden zu 165 Euro)"])], "8 × 165 = 1,320"),
  ("newsup", "Quality must approve a new supplier first. That takes one day once test report and data sheet are there.",
   [(QM, "paragraph 3", ["Neue Lieferanten nur nach Freigabe durch uns, das geht an einem Tag, wenn Zeugnis und Datenblatt da sind."])], None),
  ("asked", "Request 26-318 asked for a filter to Rev. C, for prices for 4 and 10 pieces and for deviations from the sheet.",
   [(REQ, "subject, body", ["Anfrage 26-318: Filterelement nach KT-0417 Rev. C", "4 Stück, bitte zusätzlich Preis für 10 Stück", "Abweichungen vom Kaufteilblatt"])], None),
  ("toline", "The request showed all three supplier addresses in one To line.",
   [(REQ, "header To", ["angebote@lohsiepen-filterbau.example", "anfragen@norderau-filtertechnik.example", "info@hasselbrink-filter.example"])], None),
 ]),
 ("Purchase sheet KT-0417", [
  ("rev", "The sheet is Rev. C of 11 June 2026, issued by Maintenance.",
   [(SHEET, "title block", ["Revision C Datum 11.06.2026", "Erstellt Instandhaltung"])], None),
  ("change", "Rev. C changed the length from 250 to 254 mm and the collapse pressure from 6 to 10 bar.",
   [(SHEET, "title block", ["Länge 254 statt 250 mm (neues Filtergehäuse seit Umbau 06/2026), Kollapsdruck 10 statt 6 bar"])], None),
  ("s_fine", "Required: 25 µm absolute, Beta 25 at least 200.",
   [(SHEET, "table", ["Filterfeinheit 25 µm absolut, ISO 16889 (Beta 25 mindestens 200)"])], None),
  ("s_nominal", "A nominal figure is not enough, and finer elements are not allowed.",
   [(SHEET, "last line", ["Nominale Angaben zur Filterfeinheit reichen nicht. Feinere Elemente sind nicht zulässig: der Durchfluss sinkt."])], None),
  ("s_dims", "Required: length 254 mm ± 0.5, diameters 62 / 26 mm.",
   [(SHEET, "table", ["Länge 254 mm ± 0,5", "Durchmesser außen / innen 62 mm / 26 mm"])], None),
  ("s_press", "Required: collapse pressure at least 10 bar; pressure loss at most 0.3 bar at 24 l/min.",
   [(SHEET, "table", ["Kollapsdruck mindestens 10 bar", "Durchfluss 24 l/min bei höchstens 0,3 bar Druckverlust"])], None),
  ("s_rest", "Required: water-glycol 70/30 at 20 to 40 °C, EPDM seals, test report 2.2 with each delivery.",
   [(SHEET, "table", ["Medium Wasser-Glykol 70/30, 20 bis 40 °C", "Dichtungen EPDM", "Nachweis Werkszeugnis 2.2 mit jeder Lieferung"])], None),
 ]),
 ("Lohsiepen, offer LA-26-2207", [
  ("l_part", "Offers the old Rev. B from stored data: 250 mm, 25 µm absolute, EPDM.",
   [(LOH, "page 1", ["gemäß Ihren hinterlegten Stammdaten", "FLT-4711-25, Rev. B, L = 250 mm, 25 µm absolut, EPDM"])], None),
  ("l_press", "Collapse pressure 6 bar. Test report 2.2 is included in the price.",
   [(LOH, "page 1", ["Kollapsdruck 6 bar. Werkszeugnis 2.2: im Preis enthalten."])], None),
  ("l_silent", "Does not state Beta, diameters, pressure loss or medium.",
   [(LOH, "whole offer", [])], "Nothing stands there. Searched for: Beta, 62, 26 mm, Durchmesser, l/min, Druckverlust, Glykol, Wasser"),
  ("l_date", "Delivers in week 3 of 2027, 18 to 22 January.",
   [(LOH, "page 1", ["Lieferzeit: KW 3 / 2027 (Engpass beim Filtermedium)."])], "calendar week 3 of 2027 = Monday 18 to Friday 22 January"),
  ("l_price", "4 pieces cost 187.20 EUR (46.80 each), 10 pieces 439.00 EUR (43.90 each). No freight from 150 EUR.",
   [(LOH, "page 1, Pos 1 and 2", ["46,80 EUR", "187,20 EUR", "43,90 EUR", "439,00 EUR", "Frachtfrei ab 150 EUR."])], None),
  ("l_valid", "Valid until 31 December 2026.", [(LOH, "page 1", ["Gültig bis 31.12.2026."])], None),
 ]),
 ("Hasselbrink, mail of 1 December", [
  ("h_stock", "Has the filters in stock.", [(HAS, "paragraph 1", ["haben wir liegen."])], None),
  ("h_part", "25 µm absolute, Beta 25 = 200, 254 mm, EPDM. The standard ISO 16889 is not named; mail 1 asks for it.",
   [(HAS, "paragraph 2", ["25 my absolut, Beta 25 = 200, Länge 254 wie auf Ihrem Blatt, EPDM."])], None),
  ("h_silent", "Does not state collapse pressure, diameters, pressure loss, medium or test report 2.2.",
   [(HAS, "whole mail", [])], "Nothing stands there. Searched for: Kollaps, bar, 62, 26 mm, Durchmesser, l/min, Druckverlust, Glykol, Wasser, Zeugnis, 2.2"),
  ("h_ship", "Goods leave the day after the order. No arrival day is given.",
   [(HAS, "paragraph 1", ["geht morgen raus, wenn Sie heute bestellen"])], None),
  ("h_price", "4 pieces cost 238 EUR together, free delivery; 10 pieces 520 EUR. No currency is written; read as euros.",
   [(HAS, "paragraph 1", ["4 Stück zusammen 238,- frei Haus", "Bei 10 Stück 520,-."])], "238 ÷ 4 = 59.50 and 520 ÷ 10 = 52.00; it names no price per piece"),
  ("h_valid", "Price valid until Friday, 11 December.",
   [(HAS, "paragraph 3; header Date", ["Preis gilt diese und nächste Woche.", "Tue, 01 Dec 2026 09:47:00 +0100"])], "written in week 49; Friday of week 50 = 11 December"),
  ("h_list", "Is not on the list of approved suppliers.",
   [(LST, "column A, all three names", ["Lohsiepen Filterbau GmbH", "Norderau Filtertechnik GmbH", "Hydraulik Tannweiler GmbH"])], None),
 ]),
 ("Norderau, offer N-7731", [
  ("n_part", "25 µm nominal, 254 mm, 62/26 mm, EPDM, collapse pressure 10 bar.",
   [(NOR, "cells B3, B4", ["Filterelement 25 µm nominal, L = 254, 62/26, EPDM", "10 bar"])], None),
  ("n_silent", "Does not state pressure loss or medium.",
   [(NOR, "whole sheet", [])], "Nothing stands there. Searched for: l/min, Druckverlust, Durchfluss, Glykol, Wasser, Medium"),
  ("n_price", "Sells at least 10 pieces. 10 pieces cost 445.90 EUR with freight and test report 2.2.",
   [(NOR, "cells B5, B6, B9, B10", ["10 Stück", "41,50 EUR je Stück", "12,90 EUR", "18,00 EUR je Lieferung"])], "10 × 41.50 + 12.90 + 18.00 = 445.90"),
  ("n_date", "Delivers 6 working days after the order: Thursday, 10 December if ordered today. The last order day for 11 December is Thursday, 3 December.",
   [(NOR, "cell B8", ["6 Arbeitstage nach Bestellung"])], "counted Monday to Friday from 2 December, and back from 11 December"),
  ("n_valid", "Valid until 18 December 2026.", [(NOR, "cell B11", ["18.12.2026"])], None),
  ("n_list", "Its approval expired on 30 September 2026. The extension was open when the list was last saved, on 2 November 2026.",
   [(LST, "row 3", ["Norderau Filtertechnik GmbH", "30.09.2026", "Verlängerung offen"])], "File property “modified”: 2 November 2026"),
 ]),
 ("Approved suppliers and SAP", [
  ("l_list", "Lohsiepen is approved until 30 June 2027. It is the only supplier approved for filter elements today.",
   [(LST, "row 2", ["Lohsiepen Filterbau GmbH", "Filterelemente", "30.06.2027"])], "rows with “Filterelemente” still valid on 2 December 2026: 1"),
  ("sap", "SAP lists FLT-4711-25 as Revision B with L=250, last changed on 14 October 2025.",
   [(MAT, "line 3", ["FLT-4711-25;Filterelement 25 µm L=250;B;KT-0417", "14.10.2025"])], None),
  ("sapdate", "The SAP lists carry no export date. Their newest entry is from 28 October 2026.",
   [(PO, "line 4", ["28.10.2026"])], None),
  ("orders", "SAP shows one 25 µm element ordered in 2024 and one in 2025 (“1,000” means one piece).",
   [(PO, "lines 2 and 3", ["09.10.2024;Lohsiepen Filterbau GmbH;FLT-4711-25;1,000;ST", "14.10.2025;Lohsiepen Filterbau GmbH;FLT-4711-25;1,000;ST"])], None),
  ("ten", "One 10 µm element is still in stock.",
   [(MAT, "line 2", ["FLT-4711-10;Filterelement 10 µm L=250;A;;1,000"])], None),
  ("wrong", "A 10 µm element has been in the machine since 29 October and causes the skewed bores.",
   [(QM, "paragraph 1", ["steckt seit dem 29.10. ein 10er Element statt 25. Daher kommen die schiefen Bohrungen."])], None),
 ]),
 ("Across the files", [
  ("offers", "All three offers are in: Lohsiepen of 30 November, Hasselbrink of 1 December, Norderau of 2 December.",
   [(LOH, "page 1", ["Angebot LA-26-2207 vom 30.11.2026"]), (HAS, "header Date", ["Tue, 01 Dec 2026"]), (NOR, "sheet name; date: file name", ["Angebot N-7731"])], None),
  ("diff", "Four pieces from Hasselbrink cost 50.80 EUR more than from Lohsiepen.",
   [(HAS, "", ["4 Stück zusammen 238,-"]), (LOH, "", ["187,20 EUR"])], "238.00 − 187.20 = 50.80"),
  ("nodev", "No offer names a deviation from the sheet.",
   [(LOH, "", []), (HAS, "", []), (NOR, "", [])], "Nothing stands there. Searched all three offers for: Abweich"),
  ("dates", "Plan: papers %s, approval and order %s, goods leave %s, here %s. Latest: %s, %s, %s, %s." % tuple([short(P[s]) for s in steps] + [short(L[s]) for s in steps]),
   [(QM, "", ["das geht an einem Tag"]), (HAS, "", ["geht morgen raus, wenn Sie heute bestellen"])],
   "1 day for the approval, goods leave the next working day, 2 working days for transport (assumed, stands in no file)"),
 ]),
]
NUM, n = {}, 0
for _, rows in EV:
    for r in rows:
        n += 1
        assert r[0] not in NUM
        NUM[r[0]] = n
USED = set()


def ref(*keys):
    USED.update(keys)
    nums = sorted(NUM[k] for k in keys)
    return '<sup class="ref">' + ",\u2009".join('<a href="#e%d">%d</a>' % (i, i) for i in nums) + "</sup>"


def pill(kind, text):
    return '<span class="status status--%s">%s</span>' % (kind, e(text))


MARK = {"ok": ("✓", "fits"), "no": ("✗", "does not fit"), "gap": ("?", "not stated or open")}


def cell(kind, text, *keys):
    r = ref(*keys) if keys else ""
    if not kind:
        return "<td>%s%s</td>" % (text, r)
    sym, title = MARK[kind]
    return '<td class="%s"><span class="m" title="%s">%s</span> %s%s</td>' % (kind, title, sym, text, r)


def row(label, need, *cells):
    return "<tr><th scope=\"row\">%s</th><td class=\"need\">%s</td>%s</tr>" % (label, need, "".join(cells))


def group(text):
    return '<tr class="group"><th colspan="5" scope="colgroup">%s</th></tr>' % text


# ------------------------------------------------------------------ the matrix
NS = "not stated"
matrix = [
 row("Can it be ordered today?", "", cell("no", "<b>No.</b> Old revision, too late"),
     cell("gap", "<b>Not yet.</b> Five points and the approval are open"), cell("no", "<b>No.</b> Wrong fineness, approval expired")),
 group("The filter"),
 row("Filter fineness", "25 µm absolute, Beta 25 at least 200" + ref("s_fine"), cell("gap", "25 µm absolute, Beta not stated", "l_part", "l_silent"),
     cell("ok", "25 µm absolute, Beta 25 = 200", "h_part"), cell("no", "25 µm <b>nominal</b>", "n_part", "s_nominal")),
 row("Length", "254 mm ± 0.5" + ref("s_dims"), cell("no", "250 mm", "l_part"), cell("ok", "254 mm", "h_part"), cell("ok", "254 mm", "n_part")),
 row("Diameters outside / inside", "62 / 26 mm" + ref("s_dims"), cell("gap", NS, "l_silent"), cell("gap", NS, "h_silent"), cell("ok", "62 / 26 mm", "n_part")),
 row("Collapse pressure", "at least 10 bar" + ref("s_press"), cell("no", "6 bar", "l_press"), cell("gap", NS, "h_silent"), cell("ok", "10 bar", "n_part")),
 row("Pressure loss at 24 l/min", "at most 0.3 bar" + ref("s_press"), cell("gap", NS, "l_silent"), cell("gap", NS, "h_silent"), cell("gap", NS, "n_silent")),
 row("Medium", "water-glycol 70/30, 20 to 40 °C" + ref("s_rest"), cell("gap", NS, "l_silent"), cell("gap", NS, "h_silent"), cell("gap", NS, "n_silent")),
 row("Seals", "EPDM" + ref("s_rest"), cell("ok", "EPDM", "l_part"), cell("ok", "EPDM", "h_part"), cell("ok", "EPDM", "n_part")),
 row("Test report 2.2 (Werkszeugnis)", "with each delivery" + ref("s_rest"), cell("ok", "included", "l_press"), cell("gap", NS, "h_silent"),
     cell("ok", "18.00 EUR per delivery", "n_price")),
 group("Delivery and approval"),
 row("Delivery", "by Fri 11 Dec" + ref("date"), cell("no", "week 3 of 2027, 18 to 22 Jan", "l_date"),
     cell("gap", "in stock, leaves a day after the order; arrival not stated", "h_stock", "h_ship"),
     cell("gap", "6 working days: order by Thu 3 Dec", "n_date")),
 row("Approved by Quality", "before the order" + ref("newsup"), cell("ok", "until 30 Jun 2027", "l_list"),
     cell("no", "not on the list", "h_list"), cell("no", "expired 30 Sep 2026, extension open", "n_list")),
 group("Price, as offered"),
 row("4 pieces", "asked for" + ref("asked"), cell("", "<b>187.20 EUR</b>, no freight (46.80 each)", "l_price"),
     cell("", "<b>238 EUR</b> for four, delivered (59.50 each, calculated)", "h_price"), cell("", "not offered, at least 10 pieces", "n_price")),
 row("10 pieces", "asked for" + ref("asked"), cell("", "<b>439.00 EUR</b>, no freight (43.90 each)", "l_price"),
     cell("", "<b>520 EUR</b> for ten<br>(52.00 each, calculated)", "h_price"),
     cell("", "<b>445.90 EUR</b> with freight and test report (41.50 each)", "n_price")),
 row("Valid until", "", cell("", "31 Dec 2026", "l_valid"), cell("", "11 Dec 2026", "h_valid"), cell("", "18 Dec 2026", "n_valid")),
]

# ------------------------------------------------------------------ dates
labels = ["Data sheet, test report 2.2 and the missing values are with Quality",
          "Quality approves Hasselbrink, SAP shows Rev. C, order of 4 pieces goes out",
          "Goods leave Hasselbrink", "Filter is here"]
dates = "".join("<tr><th scope=\"row\">%s</th><td class=\"num\">%s</td><td class=\"num\">%s</td></tr>" % (l, short(P[s]), short(L[s]))
                for l, s in zip(labels, steps))

# ------------------------------------------------------------------ mails
today = pill("good", "send today")
info = [("Hasselbrink", "Asks for the five missing points, data sheet, arrival day and express price, and to keep four pieces aside.", today),
        ("Quality, S. Berger", "Asks to approve Hasselbrink within a day, to extend Norderau’s approval by tomorrow, and who settles Rev. C in SAP.", today),
        ("Norderau", "Fallback: asks for a 25 µm absolute element.", today),
        ("Lohsiepen", "Says that the offer is for Rev. B and asks to store Rev. C. The sheet is attached.", pill("warn", "hold until Rev. C is confirmed"))]
assert [m["file"].split("_")[3].split(".")[0].lower() for m in MAILS] == ["hasselbrink", "quality", "norderau", "lohsiepen"]
mails = "".join('<tr><td class="num">%d</td><td><b>%s</b><div class="path">%s</div><div class="path">%s</div></td><td>%s</td><td>%s</td></tr>'
                % (i, e(who), e(m["to"]), e(m["file"]), e(what), st) for i, (m, (who, what, st)) in enumerate(zip(MAILS, info), 1))

# ------------------------------------------------------------------ evidence table
wrap = lambda p: e(p).replace("/", "/<wbr>").replace("_", "_<wbr>")
ev = []
for title, rows in EV:
    ev.append('<tr class="group"><th colspan="4" scope="colgroup">%s</th></tr>' % e(title))
    for key, stmt, sources, calc in rows:
        k = len(sources)
        same = k > 1 and not any(q for _, _, q in sources)              # one search over several files: one cell
        for i, (f, place, quotes) in enumerate(sources):
            words = ("<br>" if any(len(q) > 28 for q in quotes) else ", ").join('<span class="q" lang="de" data-file="%s">“%s”</span>' % (e(f), e(q)) for q in quotes)
            last = i == k - 1 or same
            if calc and last:
                words += ("<br>" if words else "") + '<span class="calc">%s%s</span>' % ("" if calc.startswith(("Nothing", "File property")) else "Calculated: ", e(calc))
            tds = ""
            if i == 0:
                span = ' rowspan="%d"' % k if k > 1 else ""
                tds += '<td class="num"%s id="e%d">%d</td><td%s>%s</td>' % (span, NUM[key], NUM[key], span, e(stmt))
            tds += '<td class="path">%s%s</td>' % (wrap(f), " <i>(%s)</i>" % e(place) if place else "")
            if not same or i == 0:
                tds += "<td%s>%s</td>" % (' rowspan="%d"' % k if same else "", words)
            ev.append("<tr>%s</tr>" % tds)

CSS = """
:root{--ink:#1A1D21;--soft:#565D66;--paper:#F2F3F5;--paper-raised:#FFFFFF;--line:#D6D9DD;--accent:#1F5C8B;--accent-soft:#E4EDF4;
--good:#2E7248;--good-soft:#E3EFE7;--warn:#8A4F10;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7;
--font-display:'IBM Plex Sans Condensed','Arial Narrow',Arial,sans-serif;--font-body:'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;
--font-mono:'IBM Plex Mono','SF Mono',Consolas,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#E8EAEC;--soft:#A3ABB4;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;
--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E}}
:root[data-theme="dark"]{--ink:#E8EAEC;--soft:#A3ABB4;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;
--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:400 .9375rem/1.45 var(--font-body)}
.page{display:flex;flex-direction:column;gap:1.25rem;max-width:980px;margin:0 auto;padding:2rem 1.5rem}
h1{font:600 1.75rem/1.2 var(--font-display);margin:0 0 .25rem}
h2{font:600 1.25rem/1.25 var(--font-display);margin:0 0 .6rem}
p{margin:.5rem 0}.meta{color:var(--soft);font-size:.8125rem;margin:.15rem 0}
.panel{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:1.25rem 1.5rem}
.answer{border-left:4px solid var(--accent)}.stop{border-left:4px solid var(--critical)}
.lead{font-size:1.125rem;font-weight:600;margin:0 0 .5rem}
ul{margin:.4rem 0;padding-left:1.15rem}li{margin:.25rem 0}
.ask{background:var(--accent-soft);border-radius:4px;padding:.65rem .9rem;margin:.8rem 0 0}
.table-scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:.8125rem;line-height:1.4}
th,td{text-align:left;vertical-align:top;padding:.45rem .55rem;border-top:1px solid var(--line)}
thead th{border-top:0;border-bottom:2px solid var(--line);vertical-align:bottom}
th[scope=row]{font-weight:600}
.group th{background:var(--paper);font-weight:600;color:var(--soft)}
.need{color:var(--soft)}
.matrix th[scope=row]{width:16%}.matrix .need{width:19%}.matrix td:not(.need){width:21.6%}
.m{font-weight:700}.ok{background:var(--good-soft)}.ok .m{color:var(--good)}.no{background:var(--critical-soft)}.no .m{color:var(--critical)}.gap{background:var(--warn-soft)}.gap .m{color:var(--warn)}
.matrix tbody td,.matrix tbody th{border-left:2px solid var(--paper-raised)}
.legend{font:400 .8125rem/1.4 var(--font-body);color:var(--soft);margin-left:.6rem;white-space:nowrap}
.sub{font-weight:400;color:var(--soft);font-size:.75rem}
.status{display:inline-block;padding:.08rem .42rem;border-radius:2px;font:600 .75rem/1.4 var(--font-body)}
.status--good{background:var(--good-soft);color:var(--good)}.status--warn{background:var(--warn-soft);color:var(--warn)}.status--critical{background:var(--critical-soft);color:var(--critical)}
.num{font-family:var(--font-mono);font-variant-numeric:tabular-nums;white-space:nowrap}
.ref{font:400 .6875rem/1 var(--font-body);margin-left:.15rem;white-space:nowrap}.ref a{color:var(--accent);text-decoration:none}.ref a:hover{text-decoration:underline}
.path{font-size:.75rem;color:var(--soft);overflow-wrap:break-word}
.calc{color:var(--soft)}
.dates{max-width:680px}
.evidence td:nth-child(1){width:2.2rem}
:target{background:var(--accent-soft)}
@media print{:root,:root:not([data-theme="light"]){--ink:#1A1D21;--soft:#565D66;--paper:#F2F3F5;--paper-raised:#FFF;--line:#C9CDD2;--accent:#1F5C8B;--accent-soft:#E4EDF4;--good:#2E7248;--good-soft:#E3EFE7;--warn:#8A4F10;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7}
@page{size:A4;margin:9mm 11mm}
body{background:#FFF;font-size:9pt;line-height:1.35;-webkit-print-color-adjust:exact;print-color-adjust:exact}.page{max-width:none;padding:0 1px;gap:.55rem}.panel{padding:.55rem .8rem}h1{font-size:16pt}h2{font-size:12pt;margin-bottom:.3rem}.lead{font-size:11pt}
p{margin:.3rem 0}li{margin:.12rem 0}.ask{padding:.4rem .7rem;margin-top:.45rem}table{font-size:8pt;line-height:1.25}th,td{padding:.2rem .4rem}.path,.sub{font-size:7.2pt}.ref{font-size:6pt}.legend{font-size:8pt}.meta{font-size:8pt}.evidence{font-size:7.5pt}.evidence .path{font-size:7pt}.evidence th,.evidence td{padding:.16rem .35rem}tr{break-inside:avoid}h2{break-after:avoid}thead{display:table-header-group}.short{break-inside:avoid}.group{break-after:avoid}}
"""

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Request 26-318: offer comparison, filter for CNC 3</title><style>{CSS}</style></head><body><main class="page">

<header>
<h1>Filter for CNC 3: the three offers compared</h1>
<p class="meta">ExtruRhein, Purchasing, A. Lorenz · Request 26-318{ref("asked")} · Sheet KT-0417 Rev. C{ref("rev")} · Wed 2 December 2026, 12:30</p>
<p class="meta">{pill("warn", "draft")} {pill("warn", "internal, not for suppliers")} CNC 3 is BAZ3 in the files{ref("machine")}. Small numbers lead to the last table.</p>
</header>

<section class="panel answer short">
<h2>Answer</h2>
<p class="lead">None of the three can be ordered today. Hasselbrink has the best chance of getting the right filter here by Friday, 11 December.{ref("date")}</p>
<ul>
<li><b>For Hasselbrink:</b> in stock{ref("h_stock")}, 25 µm absolute and 254 mm long{ref("h_part")}, as the sheet asks{ref("s_fine", "s_dims")}.</li>
<li><b>Still open:</b> its mail leaves out five points of the sheet: collapse pressure, diameters, pressure loss, medium and test report 2.2{ref("h_silent")}. Quality has not approved Hasselbrink{ref("h_list")}; that takes one day once the papers are there{ref("newsup")}.</li>
<li><b>Against it:</b> 50.80 EUR more than Lohsiepen for four pieces{ref("diff")}. But each day without the filter costs {cost}{ref("cost")}.</li>
<li><b>Not the others:</b> Lohsiepen offers the old Rev. B, 250 mm and 6 bar{ref("l_part", "l_press")}, for January{ref("l_date")}. Norderau offers 25 µm nominal{ref("n_part")}, and the sheet says nominal is not enough{ref("s_nominal")}.</li>
<li><b>Before any order:</b> SAP still lists the old Rev. B{ref("sap")}, see “Stop before the order”.</li>
</ul>
<p class="ask"><b>Decision for Purchasing:</b> pursue Hasselbrink, with Norderau as the fallback? Mails 1 to 3 start that today and order nothing.</p>
</section>

<section class="panel">
<h2>The offers against sheet KT-0417 Rev. C <span class="legend"><b>✓</b> fits &nbsp;<b>✗</b> does not fit &nbsp;<b>?</b> not stated or open</span></h2>
<div class="table-scroll"><table class="matrix">
<thead><tr><th></th><th>Needed</th><th>Lohsiepen{ref("offers")}<div class="sub">LA-26-2207, 30 Nov</div></th><th>Hasselbrink{ref("offers")}<div class="sub">mail, 1 Dec</div></th><th>Norderau{ref("offers")}<div class="sub">N-7731, 2 Dec</div></th></tr></thead>
<tbody>{"".join(matrix)}</tbody></table></div>
<p><b>A gap is not a yes.</b> The request asked for deviations from the sheet{ref("asked")}. Nobody named one{ref("nodev")}, yet two offers deviate.</p>
<p><b>Four pieces are enough:</b> one to fit, three for stock{ref("qty")}. SAP shows one 25 µm element ordered in 2024 and one in 2025{ref("orders")}.</p>
</section>

<section class="panel stop short">
<h2>Stop before the order: SAP still holds the old filter</h2>
<p>SAP lists FLT-4711-25 as Revision B with L=250, last changed on 14 October 2025{ref("sap")}. The sheet is Rev. C of 11 June 2026{ref("rev")}: 254 mm instead of 250, 10 bar instead of 6{ref("change")}. The SAP record is older than the sheet, and an order written from it would ask for the old filter. Lohsiepen has already quoted the old one, from the data it has stored{ref("l_part")}.</p>
<p>No order should go out before Maintenance, which issued the sheet{ref("rev")}, confirms Rev. C and SAP is changed. The files do not say who changes it; mail 2 asks. Look in SAP first: the list has no export date{ref("sapdate")} and may be outdated.</p>
<p>Mails 1 and 3 need not wait for this. They only ask about Rev. C, which the suppliers already have{ref("asked")}.</p>
</section>

<section class="panel short">
<h2>Dates for Hasselbrink</h2>
<div class="table-scroll"><table class="dates"><thead><tr><th>Step</th><th>Plan{ref("dates")}</th><th>At the latest{ref("dates")}</th></tr></thead><tbody>{dates}</tbody></table></div>
<p>Assumption: two working days for transport, because the mail names no arrival day{ref("dates")}. Mail 1 asks for it, and for express: each day gained saves a shift{ref("cost")}.</p>
<p><b>Fallback Norderau:</b> with 6 working days it must be ordered tomorrow, Thursday, 3 December, at the latest{ref("n_date")}. Before that, Norderau must confirm a 25 µm absolute element{ref("s_fine")} and Quality must extend the approval{ref("n_list")}.</p>
</section>

<section class="panel short">
<h2>The mails, as drafts</h2>
<div class="table-scroll"><table class="mails"><thead><tr><th></th><th style="width:34%">To, and file in results</th><th>What it does</th><th style="width:18%">When</th></tr></thead><tbody>{mails}</tbody></table></div>
<p>Nothing has been sent. The mails are in German, like the request. There is one mail per supplier: the request showed all three addresses in one To line{ref("toline")}, so each supplier can see who else was asked.</p>
</section>

<section class="panel short">
<h2>Also seen in the files</h2>
<ul>
<li>Only Lohsiepen is approved for filter elements today{ref("l_list")}. While it cannot deliver, there is no second source.</li>
<li>One 10 µm element is still in stock{ref("ten")}. The sheet forbids finer elements{ref("s_nominal")}, and one of them is causing the skewed bores{ref("wrong")}. It should be blocked for CNC 3.</li>
</ul>
</section>

<section class="panel">
<h2>Where each statement comes from</h2>
<p class="meta">The files are in Filter_offers. The programs behind the calculations and the bid records are in the scratch folder next to it.</p>
<div class="table-scroll"><table class="evidence"><thead><tr><th></th><th style="width:31%">Statement</th><th style="width:31%">File</th><th>Words or numbers that stand there</th></tr></thead>
<tbody>{"".join(ev)}</tbody></table></div>
</section>
</main></body></html>
"""
missing = set(NUM) - USED
assert not missing, "evidence rows never used on the page: %s" % sorted(missing)
OUT.write_text(page, encoding="utf-8")
print("Written %s, %d bytes" % (OUT, len(page.encode("utf-8"))))
print("Evidence rows: %d, all used on the page" % len(NUM))
