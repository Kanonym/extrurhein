#!/usr/bin/env python3
"""Write the four mail drafts into results/ as .eml files. Nothing is sent.

Run:  cd /srv/cases/offers/scratch && python3 03_mails.py | tee 03_mails.txt

X-Unsent: 1 makes Outlook open the file as an unsent mail. No Date header: the
mail program sets it when the person sends. Recipients are taken from the
headers of the case mails, never typed here. The mail list for the comparison
is written to mails.json.
"""
import email
import email.policy
import json
import pathlib
from email.message import EmailMessage

HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path("/srv/cases/offers/Filter_offers")
OUT = ROOT / "results"
SHEET = ROOT / "Request" / "Kaufteilblatt_KT-0417_RevC.pdf"


def load(rel):
    return email.message_from_bytes((ROOT / rel).read_bytes(), policy=email.policy.default)


req = load("Request/20261126_Anfrage_Filterelement.eml")
qm = load("Quality/20261125_Berger_Filter_BAZ3.eml")
has = load("Offers/20261201_Hasselbrink.eml")
asked = {a.domain.split("-")[0]: a.addr_spec for a in req["To"].addresses}
ME = req["From"].addresses[0].addr_spec
assert has["From"].addresses[0].addr_spec == asked["hasselbrink"]      # same address in the offer and the request
QUALITY = qm["From"].addresses[0].addr_spec

SIGN = "A. Lorenz\nEinkauf\nExtruRhein GmbH"
THREAD = "AW: Anfrage 26-318: Filterelement nach KT-0417 Rev. C"

MAILS = [
    dict(file="draft_1_today_Hasselbrink.eml", to=asked["hasselbrink"], subject=THREAD, attach=False, body=f"""\
Guten Tag T. Hasselbrink,

danke für Ihr Angebot vom 1.12. Filterfeinheit, Länge und Dichtung passen zu unserem Kaufteilblatt KT-0417 Rev. C. Einige Angaben fehlen noch. Bitte antworten Sie möglichst heute, spätestens morgen, Donnerstag, 3.12., bis 10 Uhr.

Bitte nennen Sie die Werte Ihres Elements. In Klammern steht, was das Kaufteilblatt verlangt:
1. Kollapsdruck (mindestens 10 bar)
2. Durchmesser außen / innen (62 mm / 26 mm)
3. Druckverlust bei 24 l/min (höchstens 0,3 bar)
4. Eignung für Wasser-Glykol 70/30, 20 bis 40 °C
5. Werkszeugnis 2.2 mit der Lieferung: ja oder nein? Im Preis enthalten?
6. Weicht Ihr Element sonst vom Kaufteilblatt ab? Wenn ja, wo?

Bitte schicken Sie auch das Datenblatt (mit Beta 25 nach ISO 16889) und das Werkszeugnis 2.2 zu Ihrer Lagerware. Unsere Qualität braucht beides, um Sie als neuen Lieferanten freizugeben. Erst danach kann ich bestellen.

Zu Termin und Preis:
7. Wie viele Arbeitstage nach der Bestellung ist die Ware bei uns? Spätester Termin ist Freitag, 11.12.
8. Was kostet Express, und wann ist die Ware dann hier?
9. Ich lese Ihren Preis als 238 Euro für alle vier Stück zusammen, frei Haus. Stimmt das?

Bitte legen Sie vier Stück unverbindlich für uns zurück. Diese Mail ist noch keine Bestellung.

Mit freundlichen Grüßen
{SIGN}
"""),
    dict(file="draft_2_today_Quality.eml", to=QUALITY, attach=False,
         subject="AW: Filter Spindelkühlung BAZ3, dringend: Freigabe für Hasselbrink bis Freitag, 4.12.?", body=f"""\
Hallo S. Berger,

die drei Angebote zur Anfrage 26-318 sind da. Heute kann ich keines bestellen:
- Hasselbrink: 25 µm absolut, 254 mm, am Lager. In der Mail fehlen Kollapsdruck, Durchmesser, Druckverlust, Eignung für Wasser-Glykol und Werkszeugnis 2.2. Hasselbrink steht nicht auf der Liste der freigegebenen Lieferanten.
- Norderau: 25 µm nominal statt absolut. Die Freigabe ist am 30.09.2026 abgelaufen.
- Lohsiepen: alter Stand Rev. B mit 250 mm und 6 bar. Lieferung erst KW 3/2027.

Die beste Chance auf Freitag, 11.12., hat Hasselbrink. Ich brauche drei Dinge von Ihnen:

1. Freigabe Hasselbrink: Datenblatt und Werkszeugnis 2.2 fordere ich heute an und leite sie sofort weiter. Können Sie dann innerhalb eines Tages freigeben, möglichst bis Freitag, 4.12.? Reichen diese beiden Papiere?

2. Revision: SAP führt FLT-4711-25 noch als Rev. B mit L=250. Das Kaufteilblatt der Instandhaltung ist Rev. C vom 11.06.2026 (254 mm, mindestens 10 bar). Wer bestätigt, dass Rev. C gilt, und wer ändert den Stammsatz? Das muss vor der Bestellung geklärt sein.

3. Norderau als Ersatz: Ich frage dort heute nach einem Element mit 25 µm absolut. Bei 6 Arbeitstagen Lieferzeit müsste ich es morgen, Donnerstag, 3.12., bestellen, damit es am 11.12. hier ist. Können Sie die Freigabe bis dahin verlängern, wenn die Angaben stimmen?

Viele Grüße
A. Lorenz
Einkauf
"""),
    dict(file="draft_3_today_Norderau.eml", to=asked["norderau"], subject=THREAD + " (Ihr Angebot N-7731)", attach=False, body=f"""\
Guten Tag,

danke für Ihr Angebot N-7731. Sie bieten 25 µm nominal an. Unser Kaufteilblatt KT-0417 Rev. C verlangt 25 µm absolut nach ISO 16889 (Beta 25 mindestens 200), nominale Angaben reichen nicht. So kann ich das Element nicht bestellen.

Haben Sie ein Element mit 25 µm absolut und denselben Maßen (254 mm, 62/26 mm), mindestens 10 bar Kollapsdruck und EPDM? Wenn ja, brauche ich bis morgen, Donnerstag, 3.12., 10 Uhr:
1. Datenblatt mit Beta 25 nach ISO 16889
2. Druckverlust bei 24 l/min (höchstens 0,3 bar) und Eignung für Wasser-Glykol 70/30, 20 bis 40 °C
3. Preis für 4 Stück, sonst Ihre Mindestmenge
4. Liefertag bei uns, wenn wir morgen bestellen. Spätester Termin ist Freitag, 11.12.

Wenn nein, reicht eine kurze Antwort. Diese Mail ist noch keine Bestellung.

Mit freundlichen Grüßen
{SIGN}
"""),
    dict(file="draft_4_hold_Lohsiepen.eml", to=asked["lohsiepen"], subject=THREAD + " (Ihr Angebot LA-26-2207)", attach=True, body=f"""\
Guten Tag,

danke für Ihr Angebot LA-26-2207. Es gilt für Rev. B mit 250 mm und 6 bar. Angefragt hatten wir Rev. C des Kaufteilblatts KT-0417: 254 mm, Kollapsdruck mindestens 10 bar. Auf dieses Angebot hin kann ich deshalb nicht bestellen.

Bitte ändern Sie die bei Ihnen hinterlegten Stammdaten für FLT-4711-25 auf Rev. C und bieten Sie Rev. B nicht mehr an. Das Kaufteilblatt liegt noch einmal bei. Bitte bestätigen Sie die Änderung kurz.

Mit freundlichen Grüßen
{SIGN}
"""),
]

OUT.mkdir(exist_ok=True)
listing = []
for m in MAILS:
    msg = EmailMessage(policy=email.policy.SMTP)
    msg["X-Unsent"] = "1"
    msg["From"] = ME
    msg["To"] = m["to"]
    msg["Subject"] = m["subject"]
    msg.set_content(m["body"], charset="utf-8", cte="8bit")
    if m["attach"]:
        msg.add_attachment(SHEET.read_bytes(), maintype="application", subtype="pdf", filename=SHEET.name)
    (OUT / m["file"]).write_bytes(msg.as_bytes())
    words = len(m["body"].split())
    listing.append(dict(file=m["file"], to=m["to"], subject=m["subject"], words=words, attachment=SHEET.name if m["attach"] else None))
    print("=" * 100)
    print("%s   (%d words)\nTo: %s\nSubject: %s\nAttachment: %s\n" % (m["file"], words, m["to"], m["subject"], listing[-1]["attachment"]))
    print(m["body"])
(HERE / "mails.json").write_text(json.dumps(listing, ensure_ascii=False, indent=1), encoding="utf-8")
print("Written to %s. Nothing was sent." % OUT)
