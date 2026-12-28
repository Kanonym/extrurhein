"""Papers of the office and the drawing office: letters with a letterhead, part drawings, assembly instruction, measuring plan.
The drawings are simple outlines with a title block. They show what kind of file it is, not how to build the part."""
import os, random
from datetime import timedelta
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from .clock import TZ

NAVY = colors.HexColor("#1c2742"); GREY = colors.HexColor("#59647a"); HAIR = colors.HexColor("#c9cfda")
BODY = ParagraphStyle("b", fontName="Helvetica", fontSize=9.5, leading=13.5); HEAD = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=13, leading=17, textColor=NAVY); BOLD = ParagraphStyle("x", parent=BODY, fontName="Helvetica-Bold")
D = lambda d: d.strftime("%d.%m.%Y")

def pin(path, when):
    os.makedirs(os.path.dirname(path), exist_ok=True); os.environ["SOURCE_DATE_EPOCH"] = str(int(when.replace(tzinfo=TZ).timestamp()))      # same bytes at every build

def letter(path, title, to, when, rows, close, ref="", en=False, sender="ExtruRhein GmbH"):
    """a letter out of the house: letterhead, address, date and sign, title, table, closing line"""
    pin(path, when); W, H = A4
    def frame(c, d):
        c.saveState(); c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 15); c.drawString(57, H - 52, "ExtruRhein"); c.setFont("Helvetica", 8.5); c.setFillColor(GREY); c.drawString(57, H - 65, "Pipe extrusion lines" if en else "Maschinen für Kunststoffrohre")
        c.setStrokeColor(NAVY); c.setLineWidth(1); c.line(57, H - 74, W - 57, H - 74); c.setFont("Helvetica", 7.5); c.drawString(57, 34, "ExtruRhein GmbH, bei Köln    www.extrurhein.example    " + ("Page" if en else "Seite") + f" {d.page}"); c.restoreState()
    t = Table([[Paragraph(str(a), BODY), Paragraph(str(b), BOLD if i == 0 and False else BODY)] for i, (a, b) in enumerate(rows)], colWidths=[140, 340], hAlign="LEFT")
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), .4, HAIR), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (0, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    top = Table([[Paragraph("<br/>".join(to), BODY), Paragraph(f"{'Date' if en else 'Datum'}: {D(when)}" + (f"<br/>{'Our ref.' if en else 'Unser Zeichen'}: {ref}" if ref else ""), BODY)]], colWidths=[320, 160], hAlign="LEFT"); top.setStyle(TableStyle([("LEFTPADDING", (0, 0), (0, -1), 0), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    SimpleDocTemplate(path, pagesize=A4, leftMargin=57, rightMargin=57, topMargin=104, bottomMargin=60, title=title, author=sender).build([top, Spacer(1, 26), Paragraph(title, HEAD), Spacer(1, 10), t, Spacer(1, 16)] + [Paragraph(x, BODY) for x in close], onFirstPage=frame, onLaterPages=frame)

# ---- drawings
def dim(c, x1, y1, x2, y2, t, off=0):
    """a dimension line with its number"""
    c.setLineWidth(.4)
    if y1 == y2:
        y = y1 + off; c.line(x1, y1, x1, y + (3 if off > 0 else -3)); c.line(x2, y1, x2, y + (3 if off > 0 else -3)); c.line(x1, y, x2, y); c.drawCentredString((x1 + x2) / 2, y + 2.5, t)
        for x, s in ((x1, 1), (x2, -1)): c.line(x, y, x + 5 * s, y + 1.6); c.line(x, y, x + 5 * s, y - 1.6)
    else:
        x = x1 + off; c.line(x1, y1, x + (3 if off > 0 else -3), y1); c.line(x1, y2, x + (3 if off > 0 else -3), y2); c.line(x, y1, x, y2)
        for y, s in ((y1, 1), (y2, -1)): c.line(x, y, x + 1.6, y + 5 * s); c.line(x, y, x - 1.6, y + 5 * s)
        c.saveState(); c.translate(x - 2.5, (y1 + y2) / 2); c.rotate(90); c.drawCentredString(0, 0, t); c.restoreState()
MAT = dict(frame="S355J2", haul="S355J2", tank="1.4301", guard="DC01, 1,5 mm", barrel="1.8550, nitriert", screw="1.8550, nitriert", die="1.2311 vergütet", mandrel="1.2311 vergütet", gear="1.2311 vergütet")
def centre(c, x1, y1, x2, y2): c.saveState(); c.setLineWidth(.35); c.setDash([9, 2, 1.5, 2]); c.line(x1, y1, x2, y2); c.restoreState()
def drawing(path, no, name, kind, order, dia, when, console=False):
    pin(path, when); W, H = landscape(A4); c = canvas.Canvas(path, pagesize=(W, H)); c.setTitle(no); c.setAuthor("ExtruRhein GmbH"); r = random.Random(no); c.setLineWidth(.9); c.rect(24, 24, W - 48, H - 48); c.setFont("Helvetica", 8.5)
    x, y, k = 90, 330, dia / 75
    if kind in ("frame", "haul"):
        L = round((3400 if kind == "frame" else 2100) * k, -1); w = 430 if kind == "frame" else 320; c.rect(x, y, w, 26); [c.rect(a, y - 84, 24, 84) for a in (x, x + w / 2 - 12, x + w - 24)]; [c.rect(x + 40 + i * (w - 110) / 3, y + 26, 30, 7) for i in range(4)]
        dim(c, x, y + 33, x + w, y + 33, f"{L:.0f}", 26); dim(c, x, y - 84, x, y + 26, f"{r.choice([780, 820, 860])}", -28); dim(c, x + 40, y + 33, x + 70, y + 33, "80", 10)
        if console: c.rect(x + 74, y - 34, 46, 34); c.line(x + 74, y - 34, x + 120, y); c.drawString(x + 128, y - 24, "Konsole links")       # its position is not given, on purpose
        c.rect(x, 130, w, 70); c.rect(x + 12, 142, w - 24, 46); dim(c, x, 130, x, 200, f"{r.choice([720, 760, 800])}", -28); c.drawString(x + w + 24, 160, "Auflageflächen gefräst, eben 0,05")
    elif kind == "tank":
        L = round(3000 * k, -1); c.rect(x, y, 430, 80); c.rect(x + 7, y + 7, 416, 66); [c.circle(a, y + 40, 15) for a in (x + 26, x + 404)]; dim(c, x, y + 80, x + 430, y + 80, f"{L:.0f}", 22); dim(c, x, y, x, y + 80, "420", -28); c.rect(x, 130, 430, 64); dim(c, x, 130, x, 194, "380", -28); c.drawString(x, 104, "Nähte dicht, Prüfung mit Wasser")
    elif kind == "guard":
        c.setLineWidth(1.2); c.line(x, y, x + 300, y); c.line(x + 300, y, x + 300, y + 96); c.line(x, y, x, y + 40); dim(c, x, y, x + 300, y, f"{r.randint(70, 130) * 10}", -30); dim(c, x + 300, y, x + 300, y + 96, f"{r.randint(28, 46) * 10}", 28); c.setLineWidth(.9); c.rect(x, 120, 300, 110); [c.circle(x + 20 + i * 86, 212, 4) for i in range(4)]; c.drawString(x + 324, 170, "4 x Ø 9, Kanten entgratet")
    elif kind in ("barrel", "screw"):
        L = 36 * dia; c.saveState()
        if kind == "barrel": c.rect(x, y - 22, 430, 44); c.rect(x, y - 36, 18, 72); c.rect(x + 412, y - 36, 18, 72); c.setDash([4, 2]); c.line(x, y - 11, x + 430, y - 11); c.line(x, y + 11, x + 430, y + 11)
        else:
            c.rect(x, y - 9, 62, 18); c.rect(x + 62, y - 13, 368, 26)
            for i in range(23): a = x + 66 + i * 16; c.line(a, y - 19, a + 7, y + 19); c.line(a + 3, y - 19, a + 10, y + 19)
        c.restoreState(); centre(c, x - 14, y, x + 446, y); dim(c, x, y + 36, x + 430, y + 36, f"{L + (0 if kind == 'barrel' else 210)}", 24); c.drawString(x + 446, y + 14, f"Ø {dia} " + ("H7" if kind == "barrel" else "-0,10 / -0,14")); c.drawString(x, y - 74, "Nitriertiefe 0,5 + 0,1, mindestens 900 HV" ); c.drawString(x, y - 88, f"Steigung {dia} mm" if kind == "screw" else "Bohrung gehont, Ra 0,4")
    else:
        R, q = (74, 27) if kind == "die" else (58, 27) if kind == "mandrel" else (66, 34); a, b = x + 110, y - 20; c.circle(a, b, R); c.circle(a, b, q); c.saveState(); c.setDash([9, 2, 1.5, 2]); c.setLineWidth(.35); c.circle(a, b, (R + q) / 2 + 4); c.restoreState(); centre(c, a - R - 14, b, a + R + 14, b); centre(c, a, b - R - 14, a, b + R + 14)
        from math import cos, sin, pi
        for i in range(8): c.circle(a + ((R + q) / 2 + 4) * cos(pi / 8 + i * pi / 4), b + ((R + q) / 2 + 4) * sin(pi / 8 + i * pi / 4), 4.4)
        s = x + 300; c.rect(s, b - R, 92, 2 * R); c.saveState(); c.setDash([4, 2]); c.line(s, b - q, s + 92, b - q); c.line(s, b + q, s + 92, b + q); c.restoreState(); centre(c, s - 14, b, s + 106, b)
        dim(c, s, b + R, s + 92, b + R, f"{round((210 if kind == 'die' else 160) * k, -1):.0f}", 22); dim(c, s + 92, b - R, s + 92, b + R, f"Ø {round((420 if kind == 'die' else 300) * k, -1):.0f}", 30)
        if kind != "gear": c.drawString(s, b - R - 26, "Aufnahmebohrung Ø 60 H7"); c.drawString(s, b - R - 40, "Position in X und Y ± 0,025, Messplan beachten")
        else: c.drawString(s, b - R - 26, "Planlauf 0,03")
        c.drawString(a - R, b - R - 26, "8 x M16, gleichmäßig verteilt")
    T = [("Benennung", name), ("Zeichnung", no), ("Auftrag", order), ("Werkstoff", MAT[kind]), ("Allgemeintoleranz", "ISO 2768 mK"), ("Rev / Datum", f"A / {D(when)}"), ("Maßstab", "ohne"), ("Firma", "ExtruRhein GmbH")]; bx, by, w, h = W - 24 - 250, 24, 250, 15
    for i, (p, q) in enumerate(reversed(T)): c.setLineWidth(.6); c.rect(bx, by + i * h, 88, h); c.rect(bx + 88, by + i * h, w - 88, h); c.setFont("Helvetica", 7.5); c.drawString(bx + 5, by + i * h + 4.5, p); c.setFont("Helvetica-Bold", 8.5); c.drawString(bx + 93, by + i * h + 4.5, q)
    c.setFont("Helvetica", 7); c.drawString(32, 32, "Vereinfachte Darstellung"); c.save()

def form(path, title, no, head, rows, widths, foot, when):
    """a sheet of the hall: number of the form, a head of pairs, a table"""
    pin(path, when)
    g = lambda R, w, b: Table([[Paragraph(str(x), BOLD if b and i == 0 else BODY) for x in r] for i, r in enumerate(R)], colWidths=w, hAlign="LEFT", style=TableStyle([("GRID", (0, 0), (-1, -1), .4, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP")] + ([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e9ecf1"))] if b else [])))
    def frame(c, d): c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(GREY); c.drawString(50, 30, f"ExtruRhein GmbH    Formular {no}    Seite {d.page}"); c.restoreState()
    SimpleDocTemplate(path, pagesize=A4, leftMargin=50, rightMargin=50, topMargin=50, bottomMargin=54, title=title, author="ExtruRhein GmbH").build([Paragraph(title, HEAD), Spacer(1, 10), g(head, [120, 125] * (len(head[0]) // 2), False), Spacer(1, 14), g(rows, widths, True), Spacer(1, 12)] + [Paragraph(x, BODY) for x in foot], onFirstPage=frame, onLaterPages=frame)
