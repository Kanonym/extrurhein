"""Content of the two Brabant documents: sources, sheet text, mail text.

Every statement sits in SOURCES once, with its file, the place in the file and
the words that stand there. The sheet refers to a statement by its key, the
builder turns keys into row numbers. Numbers that no file holds come from
02_limits_and_dates.py (figures()), they are not typed here.
"""
import importlib.util
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
CASE = pathlib.Path("/srv/cases/inquiry/Inquiry_Brabant")

_spec = importlib.util.spec_from_file_location("limits_and_dates", HERE / "02_limits_and_dates.py")
ld = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ld)
F = ld.figures()

MONTHS = ["", "January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def dm(d, wd=False):
    return (DAYS[d.weekday()] + " " if wd else "") + f"{d.day} {MONTHS[d.month]}"


def hrs(x, n=0):
    return f"{x:.{n}f} h"


# ---------------------------------------------------------------- the files
LIST = "Spare_parts_list.xlsx"
M1, M2, M3 = "20261123_1_Inquiry.eml", "20261124_2_Correction.eml", "20261125_3_Question.eml"
DRW = "SN-1907_RevB.pdf"
COND = "Purchasing_conditions_2026_page_2.pdf"
SERV = "20261112_Servicebericht_M-19044.pdf"
LIM = "Maschinen_und_Grenzen_2026.xlsx"
PLAN = "Belegung_DZ2_KW48_bis_KW5.xlsx"
STOCK = "Bestand_Rundstahl.csv"
ORD = "Fertigungsauftraege_Schnecke_75.csv"
FOLDER = {LIST: "Customer", M1: "Customer", M2: "Customer", M3: "Customer", DRW: "Customer", COND: "Customer",
          SERV: "Service", LIM: "Planning", PLAN: "Planning", STOCK: "SAP", ORD: "SAP"}
GERMAN = {DRW, SERV, LIM, PLAN, STOCK, ORD}
N_FILES = len(FOLDER)

# ---------------------------------------------------------------- the statements
# (key, statement, [(file, place, [exact words, ...]), ...])
GROUPS = []


def group(title, rows):
    GROUPS.append((title, rows))


group("The inquiry", [
    ("mails", "Three mails of 23, 24 and 25 November 2026 from J. Verhoeven, Brabant Leidingen B.V., are one inquiry.", [
        (M1, "sender, date, subject, name", ["purchasing@brabant-leidingen.example", "Mon, 23 Nov 2026 09:12:00 +0100",
                                             "Spare parts for line M-19044 and one more", "J. Verhoeven", "Brabant Leidingen B.V."]),
        (M2, "date, subject", ["Tue, 24 Nov 2026 16:40:00 +0100", "RE: Spare parts for line M-19044 and one more"]),
        (M3, "date, subject", ["Wed, 25 Nov 2026 11:03:00 +0100", "RE: RE: Spare parts for line M-19044 and one more"])]),
    ("price", "They want our price by Friday 4 December 2026. Then their manager decides on the budget.", [
        (M3, "text", ["my manager asks for your price until Friday 4 December, then he decides on the budget."])]),
    ("delivery", "Delivery at their plant by 29 January 2027. In week 5 the line stands still and they change the parts.", [
        (M1, "text", ["Delivery at our plant not later than 29 January 2027, we stand still in week 5 and change the parts then."])]),
])

group("Pos 1, screw 75 mm", [
    ("p1_part", "Extruder screw 75 mm, drawing SN-1907, line M-19044.", [
        (LIST, "B2, C2, F2", ["Extruder screw 75 mm", "SN-1907", "for line M-19044"])]),
    ("p1_two", "First it was 2 pieces, with prices for 2 and for 4.", [
        (LIST, "D2", ["2"]),
        (M1, "text", ["Please quote Pos 1 for 2 and for 4 pieces."])]),
    ("p1_three", "Now it is 3 pieces instead of 2.", [
        (M2, "text", ["we need 3 screws in Pos 1, not 2."])]),
    ("p1_xmas", "They would like one screw before Christmas. They are losing output already.", [
        (M2, "text", ["Could you send one of them before Christmas?", "we lose output already."])]),
    ("steel_list", "Their list says steel 1.8550, nitrided.", [
        (LIST, "E2", ["1.8550, nitrided"])]),
    ("steel_drw", "The drawing says steel 1.8519, gas nitrided, 0.5 +0.2 mm deep, at least 900 HV.", [
        (DRW, "text under the view", ["Werkstoff 1.8519, gasnitriert, Tiefe 0,5 +0,2 mm, mindestens 900 HV"])]),
    ("drw_rev", "The drawing is our own: SN-1907, revision B of 14 March 2019, machine M-19044.", [
        (DRW, "title block", ["Zeichnung SN-1907", "Revision B / 14.03.2019", "Maschine M-19044", "Firma ExtruRhein GmbH"])]),
    ("drw_len", "Length 2910 mm, of it 2700 mm with flights (36 D).", [
        (DRW, "dimension lines above and below the view", ["2910", "2700 (36 D)"])]),
    ("drw_dia", "Outer diameter 75 mm, −0.10 / −0.14 mm.", [
        (DRW, "text under the view", ["Schnecke Ø 75, -0,10 / -0,14"])]),
    ("drw_run", "Runout 0.04 over the whole length. Flights ground, Ra 0.4.", [
        (DRW, "text under the view", ["Rundlauf 0,04 über die ganze Länge", "Oberfläche der Stege geschliffen, Ra 0,4"])]),
    ("drw_tol", "Sizes without their own tolerance follow ISO 2768 mK.", [
        (DRW, "title block", ["Allgemeintoleranz ISO 2768 mK"])]),
    ("wear", "The old screw is worn, 74.1 mm instead of 74.9 mm. The line makes 11 % less than at acceptance.", [
        (SERV, "Befund", ["Durchsatz 11 % unter Abnahmewert.", "Durchmesser an den letzten acht Gängen 74,1 mm, neu 74,9 mm."])]),
    ("sand", "Our service puts the wear down to regranulate with sand.", [
        (SERV, "Befund", ["Verschleiß durch Regranulat mit Sandanteil."])]),
    ("advice", "Our service advises one new screw in the machine and one in store, and with more regranulate to check an armoured screw.", [
        (SERV, "Empfehlung", ["Eine neue Schnecke einbauen, eine auf Lager. Bei weiterem Regranulat gepanzerte Schnecke prüfen, Konstruktion fragen."])]),
])

group("Pos 2, barrel 75 mm", [
    ("p2_part", "1 barrel 75 mm, ZY-1907, steel 1.8550 nitrided, for line M-19044.", [
        (LIST, "B3, C3, D3, E3, F3", ["Barrel 75 mm", "ZY-1907", "1", "1.8550, nitrided", "for line M-19044"])]),
    ("p2_ok", "On 12 November 2026 our service measured the barrel at 75.02 to 75.04 mm: in order, no change needed.", [
        (SERV, "head, Befund", ["Datum 12.11.2026", "Zylinder gemessen: 75,02 bis 75,04 mm, in Ordnung, kein Tausch nötig."])]),
])

group("Pos 3, screw 90 mm", [
    ("p3_part", "1 extruder screw 90 mm, 3450 mm long, steel as Pos 1, for their second line of another make.", [
        (LIST, "B4, D4, E4, F4", ["Extruder screw 90 mm, length 3450 mm", "1", "as Pos 1", "for our second line, other make"])]),
    ("p3_len", "The sketch is to come next week. The length stays 3450 mm.", [
        (M3, "text", ["The sketch for Pos 3 I send next week, the length is 3450 mm in any case."])]),
])

group("What we can do", [
    ("dz2", "DZ2 turns screws and barrels up to 3000 mm long and 280 mm in diameter.", [
        (LIM, "A2 to E2", ["DZ2", "Drehen, Wirbeln", "3000", "280", "Schnecken und Zylinder"])]),
    ("hard", "The outside hardening shop gas nitrides and grinds up to 3200 mm long and 400 mm in diameter.", [
        (LIM, "A3 to D3", ["Härterei (extern)", "Gasnitrieren und Schleifen", "3200", "400"])]),
    ("hard_days", "It needs 15 working days. Closed 21 December to 6 January.", [
        (LIM, "E3", ["15 Arbeitstage, geschlossen 21.12. bis 06.01."])]),
    ("meas", "The measuring room checks runout up to 3000 mm long and 300 mm in diameter, uncertainty 0.01 mm.", [
        (LIM, "A5 to E5", ["Messraum", "Rundlauf", "3000", "300", "Messunsicherheit 0,01 mm"])]),
    ("st8550", "Steel 1.8550, 80 x 3000 mm: 4 bars in stock.", [
        (STOCK, "row RST-8550-80", ["RST-8550-80;Rundstahl 1.8550;80 x 3000;4,000;ST;15"])]),
    ("st8519", "Steel 1.8519, 80 x 3000 mm: none, 20 working days to get.", [
        (STOCK, "row RST-8519-80", ["RST-8519-80;Rundstahl 1.8519;80 x 3000;0,000;ST;20"])]),
    ("plan", "Free hours on DZ2: week 48 has 4, week 49 has 6, week 50 has 20, week 51 has 28, week 1 has 24, week 2 has 32.", [
        (PLAN, "column A and column C (Frei h), rows 2 to 5, 8, 9",
         ["=KW 48: 4", "=KW 49: 6", "=KW 50: 20", "=KW 51: 28", "=KW 1: 24", "=KW 2: 32"])]),
    ("closed", "We close from 24 December. DZ2 runs again from 7 January.", [
        (PLAN, "D6, D7, D8", ["Betriebsruhe ab 24.12.", "Betriebsruhe", "ab 07.01."])]),
    ("asof", "The DZ2 plan was saved on 25 November 2026, the machine list on 19 October 2026.", [
        (PLAN, "file properties", ["=2026-11-25"]),
        (LIM, "file properties", ["=2026-10-19"])]),
    ("orders", "Three 75 mm screws in 1.8550 were finished between 22 October and 9 November 2026. They took 14.5, 13.8 and 15.1 h on DZ2. They have other drawing numbers.", [
        (ORD, "all rows", ["000000205208;SN-2169;1.8550;1,000;14,5;1,0;22.10.2026",
                                 "000000205279;SN-2173;1.8550;1,000;13,8;1,0;04.11.2026",
                                 "000000205306;SN-2176;1.8550;1,000;15,1;1,0;09.11.2026"])]),
])

group("Their purchasing conditions", [
    ("c_apply", "They want their purchasing conditions of 2026 to apply.", [
        (M1, "text", ["Our purchasing conditions of 2026 apply."])]),
    ("c_notatt", "The conditions did not come with the mails. The first mail carries only the list and the drawing.", [
        (M1, "attachments", ["Spare_parts_list.xlsx", "SN-1907_RevB.pdf"])]),
    ("c_page", "We have only page 2 of 4.", [
        (COND, "first line", ["General Purchasing Conditions 2026, page 2 of 4"])]),
    ("c_late", "Delivery dates are binding. Each calendar day late costs 1 % of the order value, at most 15 %.", [
        (COND, "7.1, 7.2", ["7.1 Delivery dates are binding. 7.2 For each calendar day of delay the supplier pays 1 % of the order value, at most 15 %."])]),
    ("c_pay", "They pay within 90 days.", [
        (COND, "8.1", ["8.1 Payment within 90 days after receipt of goods and invoice."])]),
    ("c_change", "We must announce every change of material or process in writing before delivery.", [
        (COND, "9.1", ["9.1 The supplier announces every change of material or process in writing before delivery."])]),
])

# worked out: (key, statement, from which rows, how)
h3, h4 = hrs(F["h3"], 1), hrs(F["h4"], 1)
WORKED = [
    ("w_week", f"{dm(F['due'], True)} 2027 lies in week {F['due_week']}. Week 5 begins on {dm(F['week5'][0], True)}.",
     ["delivery"], "Calendar, weeks by ISO 8601."),
    ("w_long", f"3450 mm is {F['over']['DZ2']} mm too long for DZ2 and the measuring room, and {F['over']['Härterei (extern)']} mm too long for the hardening shop.",
     ["p3_len", "dz2", "hard", "meas"], "3450 − 3000 = 450. 3450 − 3200 = 250."),
    ("w_bar", "One bar of 3000 mm gives one screw.", ["st8550", "drw_len"], "3000 − 2910 = 90 mm left over."),
    ("w_hours", f"One screw takes about {hrs(F['avg'], 1)} on DZ2, three {hrs(F['h3'])}, four {hrs(F['h4'])}.",
     ["orders"], f"(14.5 + 13.8 + 15.1) / 3 = {F['avg']:.2f}. Times 3 = {F['h3']:.1f}. Times 4 = {F['h4']:.1f}."),
    ("w_free", f"Weeks 50 and 51, {F['order'].day} to {dm(F['last_open'])}, have {F['free5051']} h free on DZ2.",
     ["plan"], f"{F['free'][50]} + {F['free'][51]} = {F['free5051']}. Less {F['h3']:.1f} for three screws leaves {F['left3']:.1f} h."),
    ("w_8550", f"In 1.8550, three screws are back from hardening on {dm(F['back3'], True)}. That leaves {F['days_left']} working days.",
     ["hard_days", "w_free", "w_hours"], f"Turned by {dm(F['last_open'])}. {F['hard_days']} working days from {dm(F['reopen'], True)}."),
    ("w_8519", f"In 1.8519, three screws are back on {dm(F['alt_back'], True)} at the earliest, {F['alt_late']} days after 29 January. The first one alone is back on {dm(F['alt_first'])}.",
     ["st8519", "closed", "plan", "w_hours", "hard_days"],
     f"Steel ordered today: {F['steel_days']} working days, here on {dm(F['steel_today'])}. Turning from {dm(F['reopen'])}: {F['free'][1]} + {F['free'][2]} = {F['free12']} h free in weeks 1 and 2. {F['hard_days']} working days from {dm(F['alt_in'])}; for the first screw from {dm(F['fourth_in'])}."),
    ("w_xmas", f"For Christmas, a screw must be at the hardening shop on {dm(F['xmas_in'], True)}. DZ2 has {F['free'][48]} h free until then.",
     ["hard_days", "plan", "orders"],
     f"{F['hard_days']} working days back from {dm(F['last_open'])}, the last working day before the shop closes. The quickest of the three screws took {F['low']} h."),
    ("w_fourth", f"A fourth screw is back from hardening on {dm(F['fourth'])} at the earliest, so not at their plant that day.",
     ["w_hours", "w_free", "plan", "hard_days"],
     f"{F['h4']:.1f} − {F['free5051']} = {F['rest4']:.1f} h left over for week 1. {F['hard_days']} working days from {dm(F['fourth_in'])}."),
    ("w_first", f"One screw sent ahead could be back on {dm(F['first_early'], True)}, if the hardening shop takes it on {dm(F['first_early_in'])}.",
     ["plan", "w_hours", "hard_days"],
     f"Week 50 has {F['free'][50]} h free, one screw takes about {hrs(F['avg'], 1)}. {F['before_close']} working days before the shop closes, {F['hard_days'] - F['before_close']} after."),
]

# looked for and not found: (key, statement, where looked, what stands there)
ABSENT = [
    ("n_zy", "Drawing ZY-1907 of the barrel is not in the folder.", f"All {N_FILES} files, read in full and searched",
     "“ZY-1907” stands only in the list, cell C3."),
    ("n_misc", "No inquiry number, delivery address, freight, packing or certificates. No costs, earlier quotes or own terms of sale.",
     f"All {N_FILES} files, read in full and searched", "Nothing of the kind stands there."),
    ("n_drw", "The drawing does not give the diameter of the drive end, nor pitch and depth of the flights.",
     DRW + ", whole page", "The only sizes are 2910, 2700 (36 D) and Ø 75."),
    ("n_sap", "The SAP stock list shows no reservations and has no date.", STOCK + ", column heads",
     "“Material;Kurztext;Abmessung mm;Bestand;ME;Wiederbeschaffung Arbeitstage”"),
    ("n_tol", "Which diameter tolerance, nitriding depth and hardness we reach is not in the folder.", LIM + ", all rows",
     "Only lengths, diameters, hardening time and measuring uncertainty stand there."),
]

ORDER = [k for _, rows in GROUPS for (k, *_r) in rows] + [k for k, *_r in WORKED] + [k for k, *_r in ABSENT]
NUM = {k: i for i, k in enumerate(ORDER, 1)}
assert len(NUM) == len(ORDER), "a key is used twice"

# ---------------------------------------------------------------- the sheet
TITLE = "Intake sheet: spare parts for Brabant Leidingen"
SUB = ("For S. Adler, Sales. Thursday 26 November 2026, 09:00. Draft: nothing is sent, nothing is decided. "
       "The small numbers point to the table at the end: file and wording for each statement.")

FACTS = [
    ("Customer", "Brabant Leidingen B.V., J. Verhoeven, purchasing@brabant-leidingen.example [[mails]]"),
    ("Inquiry", "Three mails, 23 to 25 November 2026, one inquiry [[mails]]. They give no inquiry number [[n_misc]]."),
    ("Price", "By Friday 4 December 2026. Then their manager decides on the budget [[price]]."),
    ("Delivery", f"At their plant by Friday 29 January 2027 [[delivery]]. Standstill in week 5, from {dm(F['week5'][0], True)} [[w_week]]."),
]

ANSWER = [
    ("1", "**3 extruder screws 75 mm** for line M-19044 [[p1_part,p1_three]], one of them before Christmas if possible [[p1_xmas]]",
     f"{{g:Yes}}, by 29 January, but only in steel 1.8550 and with the order here by {dm(F['order'], True)}. It is tight, with {F['days_left']} working days to spare [[w_8550]]. "
     "{r:No} screw before Christmas [[w_xmas]]."),
    ("2", "**1 barrel 75 mm** for line M-19044 [[p2_part]]",
     "{a:Not known.} The drawing is missing [[n_zy]], so the size cannot be checked. "
     "And on 12 November our service found their barrel in order, no change needed [[p2_ok]]."),
    ("3", "**1 extruder screw 90 mm, 3450 mm long**, for their second line, another make [[p3_part]]",
     "{r:No.} We turn and measure up to 3000 mm and harden up to 3200 mm [[dz2,meas,hard,w_long]]. They say the length is fixed [[p3_len]]."),
]

PROPOSAL = ("**Provisional proposal, for you to decide:** quote Pos 1, hold Pos 2, decline Pos 3. It rests on sizes, steel and dates only, "
            "because the folder holds no costs and no earlier quotes [[n_misc]]. The mail draft follows it. "
            "If you would rather look for an outside maker for Pos 3, take that paragraph out of the draft.")
ASK_LEAD = "**Still to ask them,** word for word in the mail draft. Each answer can change the proposal:"
ASK = [
    "Pos 1, steel: 1.8550 or 1.8519 [[steel_list,steel_drw]]? With 1.8519, 29 January is off.",
    "Pos 1, number: a price for 4 as well [[p1_two]]? Is one enough on 29 January? A fourth would come later.",
    "Pos 2: do they need the barrel at all [[p2_ok]]? If not, the position falls away.",
    "Regranulate with sand [[sand]]: will they go on with it? Then an armoured screw should be checked first [[advice]].",
    "Their purchasing conditions, all 4 pages [[c_page]]. Then you can decide on late delivery and payment.",
]

DATE_INTRO = (f"The steel decides the date. Three screws need about {hrs(F['h3'])} on DZ2, going by three finished orders [[orders,w_hours]]. "
              "That figure serves this date check only, not the price.")
DATE_HEAD = ["", "Steel 1.8550, as on their list", "Steel 1.8519, as on the drawing"]
DATE = [
    ("Drawing SN-1907", "Not as drawn, Engineering must agree [[steel_drw]]", "As drawn [[steel_drw]]"),
    ("Steel", "4 bars in stock, one per screw [[st8550,w_bar]]",
     f"None in stock, 20 working days to get [[st8519]]. Here on {dm(F['steel_today'])} if ordered today [[w_8519]]"),
    ("Turning on DZ2", f"Weeks 50 and 51, {F['order'].day} to {dm(F['last_open'])}: {F['free5051']} h free [[w_free]]",
     f"From {dm(F['reopen'])}, after our shutdown [[closed]]: {F['free12']} h free in weeks 1 and 2 [[w_8519]]"),
    ("Hardening, outside", f"{F['reopen'].day} to {dm(F['back3'])} [[w_8550]]",
     f"{dm(F['alt_in'])} to {dm(F['alt_back'])} [[w_8519]]"),
    ("At their plant by 29 January?", f"{{g:Yes, just.}} {F['days_left']} working days are left for measuring and transport",
     f"{{r:No.}} Back from hardening {F['alt_late']} days late, too late for week 5 as well"),
]
DATE_NOTES = [
    "**Hardening sets the pace.** It takes 15 working days, and the shop is closed from 21 December to 6 January [[hard_days]].",
    f"**Before Christmas** a screw would have to be at the hardening shop on {dm(F['xmas_in'], True)}. Until then DZ2 has {F['free'][48]} h free, and one screw takes about {hrs(F['avg'], 1)} [[w_xmas,w_hours]].",
    f"**A fourth screw** is back from hardening on {dm(F['fourth'])} at the earliest, too late for their plant that day [[w_fourth]].",
    f"**One screw first** would take the pressure off: at the hardening shop on {dm(F['first_early_in'])}, it could be back on {dm(F['first_early'])} [[w_first]]. The shop would have to agree.",
    f"**Send the price before Friday 4 December if you can.** Their manager decides after that [[price]], and we need the order on {dm(F['order'], True)}.",
]

TWO_HEAD = ["Point", "It says", "It also says", "Why it matters", "Who settles it"]
TWO = [
    ("Pos 1, steel", "1.8550, nitrided (list) [[steel_list]]", "1.8519, gas nitrided (drawing) [[steel_drw]]",
     "Decides whether 29 January can be kept", "Brabant, question 1, then our Engineering"),
    ("Pos 1, number", "2 pieces (list), prices for 2 and 4 (first mail) [[p1_two]]", "3 instead of 2 (second mail) [[p1_three]]",
     "Changes the price, and a fourth screw comes later", "Brabant, question 2. This sheet counts with 3"),
    ("Pos 1, date", "By 29 January (first mail) [[delivery]]", "One before Christmas (second mail) [[p1_xmas]]",
     "Before Christmas is not possible", "The draft says so. Question 2 asks if one is enough on 29 January"),
    ("Pos 2, need", "1 barrel wanted (list) [[p2_part]]", "No change needed (our service) [[p2_ok]]",
     "They may pay for a part they do not need", "Brabant, question 3"),
]
NEVER_HEAD = ["Point", "Why it matters", "Who settles it"]
NEVER = [
    ("Will they go on running regranulate with sand? It wore the old screw [[sand,wear]]",
     "Then our service advises to check an armoured screw [[advice]]: another part, another price", "Brabant, question 4"),
    ("Pages 1, 3 and 4 of their purchasing conditions [[c_page]]", "They may hold more duties for us", "Brabant, question 5"),
    ("Freight, packing, certificates, delivery address [[n_misc]]", "They are part of the price",
     "Perhaps the missing pages, otherwise ask with the quote"),
    ("Drawing ZY-1907 of the barrel [[n_zy]]. We do turn barrels on DZ2 [[dz2]]", "No size check and no price without it", "Our Engineering, if they want the barrel"),
    ("Drive end and flights of SN-1907: diameter, pitch, depth [[n_drw]]", "The screw cannot be made from this PDF alone", "Our Engineering"),
    ("Is revision B of 2019 still the current one? [[drw_rev]]", "The quote must name the revision", "Our Engineering"),
    ("Sketch for Pos 3 [[p3_len]]", "Not needed any more, the length alone rules the part out", "Nobody"),
]

SPEC_INTRO = "SN-1907, revision B of 14 March 2019, is our own drawing [[drw_rev]]."
SPEC_HEAD = ["The drawing asks for", "How it stands there", "Can we?"]
SPEC = [
    ("Length 2910 mm, of it 2700 mm with flights (36 D) [[drw_len]]", "Dimension lines. Tolerance from the general note, ISO 2768 mK [[drw_tol]]",
     "Yes. Limits are 3000 mm for turning and measuring, 3200 mm for hardening [[dz2,meas,hard]]"),
    ("Outer diameter 75 mm, −0.10 / −0.14 mm [[drw_dia]]", "Printed with its tolerance",
     f"Size yes, the smallest limit is {F['min_dia']} mm [[dz2]]. Tolerance: not in the folder [[n_tol]]"),
    ("Steel 1.8519, gas nitrided 0.5 +0.2 mm deep, at least 900 HV [[steel_drw]]", "Printed",
     "Gas nitriding yes [[hard]]. Depth and hardness in 1.8550: ask Engineering [[n_tol]]"),
    ("Runout 0.04 over the whole length [[drw_run]]", "Printed, without unit", "Can be measured, uncertainty 0.01 mm [[meas]]"),
    ("Flights ground, Ra 0.4 [[drw_run]]", "Printed", "Grinding yes, at the hardening shop [[hard]]"),
]
SPEC_NOTE = "Three 75 mm screws in 1.8550 were finished between 22 October and 9 November 2026 [[orders]]. That speaks for Pos 1."

COND_INTRO = ("They want these conditions to apply [[c_apply]], but did not attach them [[c_notatt]]. We have page 2 of 4 [[c_page]]. "
              "Our own terms of sale are not in the folder [[n_misc]], so there was nothing to compare with. What page 2 means for this job:")
COND_NOTES = [
    f"**Late delivery.** Dates are binding. Each calendar day late costs 1 % of the order value, at most 15 % [[c_late]]. With {F['days_left']} working days to spare this is a real risk.",
    "**Payment** within 90 days [[c_pay]].",
    "**Change of material.** It must be announced in writing before delivery [[c_change]]. That applies to 1.8550, because the drawing says 1.8519.",
]
COND_END = "The draft says that the conditions are not agreed yet. Which of them we accept is your decision."

HOUSE = [
    "**Engineering, best before you send the mail:** may SN-1907 be made in 1.8550, and does it reach 900 HV? If not, 29 January is lost.",
    "**Store:** are the 4 bars of 1.8550 free? The SAP list shows no reservations and has no date [[n_sap]].",
    "**Planning:** hold DZ2 in weeks 50 and 51 for this job. The plan used here is of 25 November [[asof]].",
    f"**Hardening shop:** a fixed place from {dm(F['reopen'])}.",
]

FORM_HEAD = ["Field", "Pos 1", "Pos 2", "Pos 3"]
FORM = [
    ("part_number", "SN-1907", "ZY-1907", "none"),
    ("revision", "B", "not stated", "none"),
    ("quantities", "3 (price for 4: open)", "1", "1"),
    ("material", "open: 1.8550 or 1.8519", "1.8550, nitrided", "“as Pos 1”"),
    ("required_delivery", "2027-01-29", "2027-01-29", "2027-01-29"),
    ("geometry_inputs", "SN-1907_RevB.pdf", "none", "text in list and mail 3"),
    ("geometry_path", "C2, from a drawing", "none, number only", "A, from text only"),
    ("reading_basis", "printed_callout; lengths general_note", "from_text", "from_text"),
    ("line_recommendation", "bid, provisional", "not scored, no drawing", "no_bid"),
    ("line_bid_decision", "draft", "draft", "draft"),
]
RECORD_REL = "plant-setup/open-work/inquiries/brabant-leidingen-20261123.intake.txt"
FORM_NOTE = ("For the whole inquiry: recommendation partial, provisional; bid_decision_state draft; waiting for you to send the questions. "
             f"The full record is in {RECORD_REL}. It lasts only as long as this folder.")

SRC_INTRO = "The wording is as in the file. The list and the drawing in the folder are identical to the two files attached to the first mail."
SRC_HEAD = ["No.", "Statement", "File and place", "Words or numbers there"]

# ---------------------------------------------------------------- the mail
MAIL_TO = "purchasing@brabant-leidingen.example"
MAIL_SUBJECT = "RE: RE: Spare parts for line M-19044 and one more"
MAIL_OPEN = [
    "Dear J. Verhoeven,",
    "thank you for your three mails. We have noted: 3 extruder screws 75 mm (Pos 1), 1 barrel 75 mm (Pos 2) and 1 extruder screw 90 mm (Pos 3), "
    "our price by Friday 4 December, delivery at your plant by Friday 29 January 2027.",
    "What we can say today:",
    "**Pos 1, screw 75 mm:** we can make it. I know you are losing output, but a screw before Christmas is not possible. "
    "After turning, hardening takes 15 working days, and the hardening shop is closed from 21 December to 6 January. "
    f"29 January is possible, but tight: only in steel 1.8550, and only if your order is here by {dm(F['order'], True)}. We will confirm the date in our quote.",
    "**Pos 3, screw 90 mm:** I am sorry, we cannot make this one. At 3450 mm it is longer than we can turn, harden and measure. You do not need to send the sketch.",
    "For the quote I need five things from you, please by Tuesday 1 December:",
]
MAIL_QUESTIONS = [
    "**Steel for Pos 1.** Your list says 1.8550, drawing SN-1907 Rev B says 1.8519. Which one do you want? "
    "We would first have to order 1.8519, and then 29 January is not possible.",
    "**Number for Pos 1.** Do you want a price for 4 screws as well as for 3? And must all of them be there on 29 January, "
    "or is one enough for your standstill and the others can follow?",
    "**Barrel, Pos 2.** Our service measured your barrel on 12 November: 75.02 to 75.04 mm, in order, no need to change it. Do you want a new one all the same?",
    "**Regranulate.** Our service found that regranulate with sand in it has worn the screw. Will you go on using it? "
    "If so, we should look at an armoured (hard-faced) screw before you order three of the same kind.",
    "**Your purchasing conditions 2026.** They were not attached, and we only have page 2 of 4. Please send us all pages. We will come back to them with our quote; until then they are not agreed.",
]
MAIL_CLOSE = ["Kind regards", "S. Adler", "Sales", "ExtruRhein GmbH"]


def plain(s):
    """Markup off, for the record and the checks."""
    import re
    s = re.sub(r"\s*\[\[[a-z0-9_,]+\]\]", "", s)
    s = re.sub(r"\{[gra]:([^}]+)\}", r"\1", s)
    return s.replace("**", "")
