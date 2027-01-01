"""Builds the report and the downtime record. Times and counts come from figures.json,
which 03_timeline_and_checks.py wrote.

Run:  python3 04_build_report.py | tee 04_build_report.txt
"""
import html, json, pathlib, re
from datetime import datetime, timedelta
import yaml

HERE = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path("/srv/desk/r/Factory_files/results")
D = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
F, BLOCK = D["figures"], D["block"]
T = {k: datetime.fromisoformat(v) for k, v in D["times"].items()}
h = {k: f"{v:%H:%M}" for k, v in T.items()}          # clock times as text
after = lambda key: F[key].split(" = ")[1]            # "17:22 to 19:42 = 2 h 20 min" -> "2 h 20 min"
first = lambda key: str(F[key]).split(" ")[0]

# ------------------------------------------------------------------ timeline picture
T0, T1 = T["locked"].replace(hour=12, minute=0), T["now"].replace(hour=14, minute=0)
X0, X1 = 84, 850


def x(t):
    return round(X0 + (X1 - X0) * (t - T0) / (T1 - T0), 1)


def txt(px, py, s, cls="t", anchor="middle"):
    return f'<text x="{px}" y="{py}" class="{cls}" text-anchor="{anchor}">{html.escape(s)}</text>'


def picture():
    L1, L2, L3, AX = 84, 150, 204, 236
    s = [f'<svg viewBox="0 0 860 268" role="img" aria-label="Timeline: new lift computer {h["locked"]} to {h["runs"]}, '
         f'first complaint {h["first"]}, FLS update {h["update"]}, lift stands {h["morning"]}, {h["again"]} and {h["again2"]} the next morning">']
    xl, xn = x(T["last"]), x(T["now"])
    s.append(f'<rect x="{xl}" y="30" width="{xn - xl:.1f}" height="{AX - 30}" class="nodata"/>')
    s.append(txt((xl + xn) / 2, 44, "no entries", "t dim")); s.append(txt((xl + xn) / 2, 58, f"after {h['last']}", "t dim"))
    mid = T0.replace(hour=0) + timedelta(days=1)
    s.append(f'<line x1="{x(mid)}" y1="18" x2="{x(mid)}" y2="{AX}" class="mid"/>')
    s.append(txt(x(mid) - 8, 16, "Monday, 23 November", "t day", "end")); s.append(txt(x(mid) + 8, 16, "Tuesday, 24 November", "t day", "start"))
    for y, name in ((L1, "Changed"), (L2, "Trouble"), (L3, "Tried")):
        s.append(f'<line x1="{X0}" y1="{y}" x2="{X1}" y2="{y}" class="lane"/>'); s.append(txt(4, y + 4, name, "t b", "start"))
    a, b, c, u = x(T["locked"]), x(T["runs"]), x(T["first"]), x(T["update"])
    # changes
    s.append(f'<rect x="{a}" y="{L1 - 9}" width="{b - a:.1f}" height="18" rx="2" class="chg"/>')
    s.append(txt((a + b) / 2, L1 - 30, "New lift computer", "t b")); s.append(txt((a + b) / 2, L1 - 16, f"{h['locked']} to {h['runs']}"))
    s.append(f'<rect x="{u - 5}" y="{L1 - 9}" width="10" height="18" rx="2" class="chg"/>')
    s.append(txt(u, L1 - 30, "FLS update", "t b")); s.append(txt(u, L1 - 16, h["update"]))
    # measured gaps
    ym = L1 + 34
    for p, q, t in ((b, c, after("swap_to_first")), (c, u, after("first_to_update"))):
        s.append(f'<line x1="{p + 2}" y1="{ym}" x2="{q - 2}" y2="{ym}" class="gap" marker-start="url(#ar)" marker-end="url(#ar)"/>')
        s.append(txt((p + q) / 2, ym - 6, t, "t s"))
    for p, y1, y2 in ((b, L1 + 9, ym + 6), (u, L1 + 9, ym + 6), (c, ym - 2, L2 - 6)):
        s.append(f'<line x1="{p}" y1="{y1}" x2="{p}" y2="{y2}" class="guide"/>')
    # trouble
    for k in ("first", "second", "morning", "again", "again2"):
        s.append(f'<circle cx="{x(T[k])}" cy="{L2}" r="{7 if k == "first" else 5}" class="bad"/>')
    s.append(txt(c + 6, L2 + 20, f"{h['first']} first complaint", "t b", "end"))
    s.append(txt(x(T["second"]) + 1, L2 + 20, f"{h['second']} backlog"))
    s.append(txt(x(T["morning"]) + 6, L2 + 20, f"{h['morning']} stands", "t", "end"))
    s.append(txt(x(T["again"]), L2 - 12, f"{h['again']} again")); s.append(txt(x(T["again2"]) - 10, L2 + 20, f"{h['again2']} again", "t", "start"))
    # tried
    for k in ("off", "clean"):
        s.append(f'<rect x="{x(T[k]) - 5}" y="{L3 - 5}" width="10" height="10" class="try"/>')
    s.append(txt(x(T["off"]) - 11, L3 - 8, f"{h['off']} off and on", "t", "end")); s.append(txt(x(T["clean"]) + 10, L3 + 18, f"{h['clean']} light barrier cleaned", "t"))
    # axis
    s.append(f'<line x1="{X0}" y1="{AX}" x2="{X1}" y2="{AX}" class="axis"/>')
    t = T0
    while t <= T1:
        s.append(f'<line x1="{x(t)}" y1="{AX}" x2="{x(t)}" y2="{AX + 5}" class="axis"/>'); s.append(txt(x(t), AX + 20, f"{t:%H:%M}", "t dim")); t += timedelta(hours=4)
    s.append('<defs><marker id="ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L8 4 L0 8 z" class="arr"/></marker></defs></svg>')
    return "".join(s)


# ------------------------------------------------------------------ small helpers
def table(head, rows, cls=""):
    th = "".join(f"<th>{c}</th>" for c in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="table-scroll"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def pill(kind, s):
    return f'<span class="status status--{kind}">{s}</span>'


def panel(title, body, cls="", tag=""):
    return f'<section class="panel {cls}">{f"<h2>{title}{tag}</h2>" if title else ""}{body}</section>'


def ul(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def suspect(n, name, kind, sure, pro, con, extra, check, fix):
    return f"""<article class="suspect"><h3>{n}. {name} {pill(kind, sure)}</h3>
<h4>Evidence</h4><div class="two"><div><p class="lead">For</p>{ul(pro)}</div><div><p class="lead">Against</p>{ul(con)}</div></div>{extra}
<div class="two"><div><h4>First check</h4><p>{check}</p></div><div><h4>Expected fix and repair path</h4><p>{fix}</p></div></div></article>"""


N = lambda s: f'<span class="num">{s}</span>'

# ------------------------------------------------------------------ text
safety = f"""<p class="lock">Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.</p>
<p><b>Safety flag.</b> Standing still does not mean off. The lift stands with a green lamp and starts again by itself after some minutes
(Teams, 24 Nov, {h['morning']}). It was switched off and on as a repair, and the trouble came back ({h['off']}, {h['again']}).
Nobody reaches in to a tray, the fork or a light barrier until the lift is switched off and locked.</p>"""

sources = table(["Source", "Last entry", "Covers", "Status"], [
    ["Ohlwein's report on the computer swap", N("none"), "23 Nov", pill("critical", "missing") + " The maintenance list says it is enclosed. It is not in the folder."],
    ["Computer list, sheet metal hall", N("2 Nov"), "state of 2 Nov", pill("critical", "shows the old computer")],
    ["Teams handover chat", N(f"24 Nov, {h['last']}"), "16 to 24 Nov", pill("warn", f"{after('data_gap')} old")],
    ["Maintenance list, lift", N("24 Nov"), "14 Jul to 24 Nov", pill("good", "covers the event") + " Gives the day, not the time."],
    ["FLS change list", N(f"23 Nov, {h['update']}"), "6 Oct to 23 Nov", pill("good", "covers the event")],
], "src") + f"""<p class="note">All of these are lists and exports, nothing is live. The folder holds no sensor data, no log of the lift, no photo and no manual.
I cannot check the clock of the chat against the clock of the FLS list. The order of events below holds unless one of them is wrong by more than {after('first_to_update')}.</p>"""

answer = f"""<p class="big">The standstills most likely come from the new control computer that Ohlwein put into the lift on Monday, 23 November,
not from the FLS update of the same evening.</p>
<p>No file shows what is wrong on the new computer. The first thing to check is its clock. If it runs behind the FLS server, the lift may hold each
order until its own clock has reached the time of the order. Then it drives. That would look like what you see: green lamp, no alarm, some minutes of waiting.</p>""" + table(
    ["Statement", "How sure", "Why"], [
        ["It came with the new computer", pill("good", "fairly sure"), f"First complaint {after('swap_to_first')} after the swap, none like it before, and off and on did not help"],
        ["It did not start with the FLS update", pill("good", "fairly sure"), f"Two complaints came before the update, the first one {after('first_to_update')} before it"],
        ["It is the clock", pill("warn", "best lead, not proven"), "The old lift computer took its time from srv-fls, the other four do not. No file shows the clock of the new one"],
    ])

figure = f"""<div class="table-scroll"><figure>{picture()}</figure></div>
<p class="note">Times as written in the Teams chat and in the FLS change list.</p>
<p>The swap is in the maintenance list, the update is in the FLS list, and the trouble is in the chat. No list shows all three.
That may be why nobody could tell you the reason.</p>"""

only_n, only_of = re.match(r"(\d+) of (\d+)", F["n_time_other"]).groups()
assert only_n == "1"
s1 = suspect(1, "The new control computer of the lift", "critical", "likely", [
    f"“Steuerungs-PC getauscht”, Fa. Ohlwein (maintenance list, 23.11.26, row 6). The lift ran again at {h['runs']}. The first complaint came at {h['first']}, with a green lamp (Teams).",
    f"Nothing like it before: {F['sym_before']} in the chat since 16 November, and {F['sym_before_mnt']} in the maintenance list since 14 July.",
    f"Off and on did not help ({h['off']}, again at {h['again']}; row 7). A wrong setting survives a restart.",
    "Motor, chain, limit switches and light barriers were looked at and found in order (row 8).",
], [
    "The trial run after the swap is noted as good (“Probelauf gut”, row 6). What was tested is in the missing report.",
    f"The message of {h['first']} says “träge” (sluggish), not “steht” (stands). The lift had been locked for {after('lock_min')}. A queue of trays could explain part of that evening.",
], '<p class="lead">What could be wrong on it</p>' + table(["Setting", "What speaks for it", "What no file says"], [
        ["<b>Its clock.</b> Best lead, not proven",
         f"On the list of 2 November the lift is the only one of {only_of} computers that takes its time from srv-fls and not from the time server. That was the old computer. "
         f"If nobody made this setting again, the new clock runs on its own. A standard installation by the manufacturer may not have it: the old lift computer is from {F['years'].split(', ')[0]}, "
         f"but the server is from {F['years'].split(', ')[1]}, so somebody made this setting later (or the server took over an older name).",
         "Which time the new computer shows. Whether LiftControl waits for the time of an order."],
        ["<b>Another setting,</b> for example the connection to FLS or a waiting time", "Nothing. This is a guess.", "Which settings came along and which did not."],
    ], "wrong"),
    "Compare the clock on the lift's screen with srv-fls, and with PC-LASER-1 as a third. Take a photo. Only look, change nothing. "
    "No clock on the screen? Then look on srv-fls whether the new computer asks for the time at all (NTP, UDP port 123).",
    "Ohlwein sets the time source again while no order is running (by your list, only they have access). Then real orders from FLS to all four places, and watch until the end of the shift. "
    f"If the clocks agree, Ohlwein compares all settings, old against new. If they cannot solve it today, they put the old computer back, if it still works. "
    f"If it was the clock, IT also checks the times that the lift sent to FLS since {h['runs']} on 23 November.")

s2 = suspect(2, "The FLS update 4.18.2", "warn", "unlikely as the start", [
    f"It changed the “Transportmodul” (FLS change list, 23.11.26, {h['update']}, row 4). The first message that says “steht” came after it (24 Nov, {h['morning']}). If the evening before was only a queue of trays, this is the first real stop.",
    f"The list goes from {F['fls_versions'].replace(' then ', ' straight to ')}. The update may hold more than the one change that is written down.",
], [
    f"Two complaints came before it, at {h['first']} and {h['second']}. The first one was {after('first_to_update')} earlier.",
    "It is noted as “vorher getestet” (tested before).",
    "A tray number that the lift does not understand should stop the tray for good, not for some minutes. This is my reasoning, no file says it.",
], "", f"On srv-fls: how long did the lift take from order to start? Compare three windows: before {h['locked']} on 23 November, {h['runs']} to {h['update']}, and since {h['restart']}.",
    f"None now. Only if all was normal until {h['update']}: IT plans the way back to the version before. That needs a restart of FLS, which also serves the paint shop and goods receipt (FLS change list).")

s3 = suspect(3, "The signal “tray is ready” comes late at the laser", "warn", "unlikely", [
    f"The laser is the only place where a waiting tray was reported (Teams, 24 Nov, {h['morning']}).",
    "The light barrier there was weak on 19 November and was cleaned (maintenance list, row 5).",
    "Since Monday a new colleague is learning the work at the laser (Teams, 20 Nov). If a tray is reported as ready by hand, that step may come late. This is about the step, not the person.",
], [
    f"The light barrier was cleaned again and checked on 24 November ({h['clean']}; row 8). The lift stood again at {h['again2']}.",
    "Both shifts report the trouble, so it is not one person.",
], "", "Note the place at every stop. If the lift also stands with trays at the bending press or the welding place, this suspect is out. In FLS: was the tray reported as ready in time?",
    "Maintenance adjusts or replaces the light barrier. Or the shift leaders make the step “tray is ready” clear at the laser.")

s4 = suspect(4, "Chain, guides or a crooked tray", "good", "very unlikely", [
    "Red lamp with E-117 on 18 November: tray crooked on the fork, stop at compartment 2-11 straightened (maintenance list, row 4).",
], [
    f"That stop had a red lamp and a code, and it was over after {after('red_min')} (Teams). Now the lamp is green and there is no code.",
    "Motor, chain and limit switches were found in order on 24 November (row 8).",
], "", "None today, unless the red lamp comes back.", "None now.")

suspects = f"""<p class="note">Row numbers are the rows in the maintenance list and the FLS change list. I cannot say which of suspects 2 and 3 is less likely.
There is no second lift in the maintenance list to compare with.</p>""" + s1 + s2 + s3 + s4

checks = table(["You see", "It means", "Next"], [
    ["The lift's clock is behind srv-fls by about as long as the lift stands", "The clock is the cause", "Ohlwein sets the time source"],
    ["The clocks differ, but not by about the length of the stops", "The clock is wrong, but perhaps not the cause", "Ohlwein sets the time source, then compares the other settings"],
    ["Both clocks show the same time", "It is not the clock", "Ohlwein compares the other settings"],
    [f"FLS: orders started late already from {h['runs']} to {h['update']}", "The new computer started it, the update did not", "Stay with Ohlwein"],
    [f"FLS: all normal until {h['update']}, late since {h['restart']}", "The update started it, and I was wrong", "IT plans the way back"],
    ["FLS: the order itself goes out late", "The lift is not the reason", "Check the signal “tray is ready” at the laser"],
    ["Stops of very different length, at all places", "Fits a connection problem better than the clock", "Ask Ohlwein for the connection settings and the log"],
])

assert first("n_length") == "0"       # the text says that nobody has written the length down
missing = table(["What is missing", "Why it matters", "Who has it"], [
    ["Ohlwein's report on the computer swap", "What was set, what was tested", "Maintenance. If not, Ohlwein"],
    ["Clock, settings and log of the new computer", "Confirms or rules out the clock", "Ohlwein, by your list only they have access"],
    ["Transport orders with their times", "Separates the suspects", "IT, on srv-fls, if FLS keeps them"],
    ["Place and length of each stop", "Shows the pattern", "Shift leaders. Nobody has written it down so far"],
    [f"Everything after {h['last']} today", "Perhaps Ohlwein has called back", "Shift leaders, maintenance"],
    ["Where the old computer is, and if it still works", "It may have to go back in", "Maintenance, Ohlwein"],
], "miss")

today = table(["When", "Who", "What"], [
    ["Now, at the shift change", "Shift leaders", "Post the Teams text below. From now on, write down every stop: place, tray number, minutes."],
    ["Now", "IT", "Compare the clock on the lift's screen with srv-fls and take a photo. Only look, do not reach in."],
    ["Next", "IT", f"Look up in FLS how long the lift took from order to start. Three windows: before {h['locked']} on 23 November, {h['runs']} to {h['update']}, and since {h['restart']}."],
    ["Next", "Maintenance", "Call Ohlwein again with the questions below, and look for their report. No answer by 15:00: ask for their service manager."],
    ["When they answer", "Ohlwein", "Correct the setting, or put the old computer back."],
    ["After that", "Late shift, maintenance", "Real orders from FLS to all four places. Then watch until the end of the shift."],
    ["Not today", "All", "Do not take the FLS update back. Do not set the lift's clock without Ohlwein. Switching off and on is no repair (to reach in, it must be off and locked)."],
])

teams_de = """Lift: Wenn er bei grüner Lampe steht, ist er nicht aus. Er fährt nach ein paar Minuten von selbst los. Bitte nicht hineingreifen, auch nicht zum Putzen der Lichtschranke, solange er nicht abgeschaltet und gesichert ist.

Bitte ab jetzt jeden Stillstand hier eintragen: Platz, Kassettennummer, wie viele Minuten er steht. So finden wir die Ursache schneller."""

ohl_de = f"""Am Montag, 23.11., haben Sie bei uns den Steuerungs-PC am Lift getauscht. Seit dem Abend steht der Lift immer wieder, obwohl die nächste Kassette bereitliegt. Die Lampe ist grün, es gibt keine Störung, und nach einigen Minuten fährt er von selbst weiter. Wir brauchen heute noch Ihre Hilfe.

Zur Information: Um {h['update']} Uhr haben wir auch FLS aktualisiert (Transportmodul). Die erste Beschwerde kam aber schon um {h['first']} Uhr.

Unsere Fragen:

1. Welche Uhrzeit zeigt der neue PC, und woher holt er sie? Beim alten PC war es unser Server srv-fls.
2. Wartet LiftControl, wenn die Uhrzeit eines Auftrags nach der eigenen Uhr noch nicht erreicht ist?
3. Welche Einstellungen haben Sie vom alten PC übernommen und welche nicht? Zum Beispiel die Verbindung zu FLS und Wartezeiten.
4. Womit haben Sie den Probelauf gemacht: mit echten Aufträgen aus FLS oder von Hand?
5. Was steht im Protokoll von LiftControl am 24.11. kurz vor {h['morning']}, {h['again']} und {h['again2']} Uhr?
6. Wo ist der alte PC, und kann er heute wieder eingebaut werden?
7. Bitte schicken Sie uns den Bericht vom 23.11. noch einmal."""

texts = f"""<h3>For the Teams channel, now</h3><p class="note">Says: a standing lift is not off, do not reach in unless it is switched off and locked, write down every stop.</p>
<div class="copy" lang="de">{html.escape(teams_de)}</div>
<h3>For Ohlwein, by phone or mail</h3><p class="note">Asks for: clock and time source, whether LiftControl waits for the time of an order, which settings came along,
how the trial run was done, the log of the three reported stops, the old computer, the report. Also tells them about the FLS update.</p>
<div class="copy" lang="de">{html.escape(ohl_de)}</div>
<p class="note">Nothing was sent. You post and call yourselves.</p>"""

proposal = f"""<p>{pill('warn', 'draft for the maintenance planner')}</p>
<p><b>A question first:</b> what is in the maintenance plan for the lift today? The folder has the list of work done in 2026, but no plan.</p>
<p>This does not look like wear, so a shorter interval would not help. I propose a new step. It applies each time the lift's computer, its program or the FLS transport module is changed:</p>
<ol><li>Compare the clock of the lift with srv-fls.</li>
<li>Compare all settings, old against new, and keep the list.</li>
<li>Trial run with real orders from FLS to all four places: laser, bending press, welding place, shelf. Write down the time from order to start.</li>
<li>Maintenance and IT tell each other on the same day. The computer list still shows the old lift computer.</li>
<li>Not two changes on one day. On 23 November there were {after('two_changes')} between the start of the swap and the update.</li></ol>"""

assert first("n_between") == "2"      # the text says "Two complaints"
USED = ["Visit report or log file in the folder", "Last entry of all files until now", "Lift locked for the swap (chat)",
        "New computer running to first complaint", "First complaint to FLS update", "Start of the swap to the FLS update",
        "Complaints after the swap and before the update", "Messages 'stands' or 'again' after the update", 
        "Same trouble in the chat before the swap", "Same trouble in the maintenance list before the swap", "Red lamp on 18 November until it ran again",
        "Switched off and on, until it was reported again", "Light barrier cleaned, until the next report", "Messages that say how many minutes the lift stood",
        "Messages that say where the tray was waiting", "Shifts that report the trouble", "Computers that do not use the time server", "Computers that IT cannot open",
        "Set up: lift computer, FLS server", "FLS versions in the change list", "Call back from the manufacturer in the files",
        "Stock phrases among them (same text twice or more)", "Entries with a useful text", "Other machines in the list (sister lift)"]
known = {r[0]: r for r in BLOCK}
figures = f"""<p class="note">Each number was counted or calculated by a program from your files. The programs and their output are in <code>/srv/desk/r/scratch/</code>.</p>""" + table(
    ["Figure", "Value", "From", "Filter"], [[html.escape(c) if i != 1 else N(html.escape(c)) for i, c in enumerate(known[u])] for u in USED], "small")

# ------------------------------------------------------------------ downtime record
REC = {
    "contract_version": 3,
    "site": "Fertigung Blech",
    "asset_id": "LIFT",
    "asset_id_verbatim": "Lift Pufferlager",
    "started_at": T["first"].isoformat(),
    "ended_at": None,
    "duration_minutes": None,
    "reason_code": None,
    "reason_text": "Steht zeitweise, keine Störung. Lampe grün, fährt nach ein paar Minuten von selbst weiter.",
    "production_wo": None,
    "production_wo_verbatim": None,
    "shift": "Spät",
    "production_day": T["first"].date().isoformat(),
    "source_system": "breakdown_diagnosis",
    "source_ref": "diagnosis/2026-11-24/LIFT",
    "diagnosis_ref": "diagnosis/2026-11-24/LIFT",
    "leading_cause": "New control computer of the lift, fitted 23 Nov 2026 by Ohlwein. A setting was probably not carried over, first suspect is the clock",
    "leading_cause_confidence": "medium",
    "cited_work_orders": ["Wartungsliste_2026_Lift row 6 (23.11.26)", "Wartungsliste_2026_Lift row 7 (24.11.26)", "Wartungsliste_2026_Lift row 8 (24.11.26)"],
    "safety_flagged": True,
    "safety_reason": f"Fault handled by restarting instead of fixing, now repeating: off and on {h['off']}, reported again {h['again']} on 24 Nov 2026. "
                     f"The lift also starts by itself after standing with a green lamp (Teams, 24 Nov 2026, {h['morning']})",
    "pm_adjustment_proposed": True,
    "maintenance_wo": None,
    "diagnosis_state": "advisory",
    "technician_step": "pending",
}
rec_name = "downtime-record_LIFT_2026-11-23.yaml"
note = ("# Downtime record for the next production report (draft, not confirmed at the lift).\n"
        "# It stands for the whole problem, which is still open. started_at is the first report; the length of the single stops is not recorded anywhere.\n"
        "# Local German time is assumed. 'site' is the name of the Teams channel: please put in the name your reports use.\n")
dump = yaml.safe_dump(REC, allow_unicode=True, sort_keys=False, width=1000)
dump = re.sub(r"^(started_at|production_day): '([^']+)'$", r"\1: \2", dump, flags=re.M)
(OUT / rec_name).write_text(note + dump, encoding="utf-8")

record = f"""<p>The full record is the file <code>{rec_name}</code> beside this report. It stands for the whole problem, which is still open. The length of the single stops is not recorded anywhere.</p>""" + table(
    ["Field", "Value"], [
        ["asset_id", N("LIFT") + " (Lift Pufferlager)"],
        ["started_at", N(f"23 Nov 2026, {h['first']}") + ", the first report"],
        ["ended_at, duration_minutes", "empty: still open"],
        ["leading_cause", "New control computer of the lift, a setting not carried over, first suspect is the clock"],
        ["leading_cause_confidence", "medium"],
        ["safety_flagged", "true"],
        ["diagnosis_state, technician_step", "advisory, pending: nobody has confirmed it at the lift yet"],
        ["site", "“Fertigung Blech”, from the Teams channel. Please put in the name your reports use"],
    ])

# ------------------------------------------------------------------ page
LIGHT = """--ink:#1A1D21;--paper:#F2F3F5;--paper-raised:#FFFFFF;--line:#D6D9DD;--accent:#1F5C8B;--accent-soft:#E4EDF4;
--good:#2E7248;--good-soft:#E3EFE7;--warn:#A8641A;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7;"""
DARK = """--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;
--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;"""
CSS = f""":root{{{LIGHT}
--font-display:'IBM Plex Sans Condensed','Arial Narrow',Arial,sans-serif;--font-body:'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;
--font-mono:'IBM Plex Mono','SF Mono',Consolas,monospace;
--text-xs:.75rem;--text-sm:.875rem;--text-base:1rem;--text-lg:1.125rem;--text-xl:1.375rem;--text-2xl:1.75rem}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{{DARK}}}}}
:root[data-theme="dark"]{{{DARK}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--paper);color:var(--ink);font:400 var(--text-base)/1.5 var(--font-body)}}
.page{{display:flex;flex-direction:column;gap:1.25rem;max-width:900px;margin:0 auto;padding:2rem 1.5rem}}
h1{{font:600 var(--text-2xl)/1.2 var(--font-display);margin:0 0 .25rem}}
h2{{font:600 var(--text-xl)/1.25 var(--font-display);margin:0 0 .75rem}}
h3{{font:600 var(--text-lg)/1.3 var(--font-body);margin:0 0 .5rem}}
h4{{font:600 var(--text-sm)/1.3 var(--font-body);margin:.9rem 0 .25rem;color:var(--accent)}}
p{{margin:0 0 .6rem;max-width:75ch}} ul,ol{{margin:0 0 .5rem;padding-left:1.25rem;max-width:75ch}} li{{margin:.15rem 0}}
.meta,.note{{font-size:var(--text-sm);opacity:.8}} .meta{{max-width:none}} .two{{display:grid;grid-template-columns:1fr 1fr;gap:0 2rem}} .big{{font-size:var(--text-lg);font-weight:600}} .lead{{font-weight:600;margin:.35rem 0 .1rem}}
.panel{{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:1.5rem}}
.safety{{border-color:var(--critical);border-left-width:5px;background:var(--critical-soft)}} .lock{{font-weight:600}} .safety p:last-child{{margin-bottom:0}}
.proposal{{border-left:4px solid var(--warn)}}
.suspect{{border-top:1px solid var(--line);padding-top:1rem;margin-top:1rem}}
.status{{display:inline-block;padding:.15rem .55rem;border-radius:2px;font:600 var(--text-xs)/1.4 var(--font-body);text-transform:uppercase;letter-spacing:.04em;white-space:nowrap}}
.status--good{{background:var(--good-soft);color:var(--good)}} .status--warn{{background:var(--warn-soft);color:var(--warn)}} .status--critical{{background:var(--critical-soft);color:var(--critical)}}
.table-scroll{{overflow-x:auto}}
table{{border-collapse:collapse;width:100%;font-size:var(--text-sm);margin:.25rem 0 .75rem}} th{{text-align:left;font-weight:600;border-bottom:1px solid var(--ink);padding:.35rem .75rem .35rem 0;vertical-align:bottom}}
td{{border-bottom:1px solid var(--line);padding:.4rem .75rem .4rem 0;vertical-align:top}} .num{{white-space:nowrap}} .src td:nth-child(3){{white-space:nowrap}} .miss th:nth-child(1){{width:36%}} .miss th:nth-child(2){{width:26%}} .wrong th:nth-child(1){{width:24%}} .wrong th:nth-child(3){{width:27%}} .small{{font-size:var(--text-xs)}} .small .num{{white-space:normal}} .small th:nth-child(1){{width:33%}} .small th:nth-child(2){{width:23%}} .small th:nth-child(3){{width:13%}}
.num,code{{font-family:var(--font-mono);font-variant-numeric:tabular-nums;font-size:.94em}}
.copy{{white-space:pre-wrap;background:var(--accent-soft);border-radius:4px;padding:1rem;margin:0 0 1.25rem;font-size:var(--text-sm)}}
figure{{margin:0;min-width:680px}} svg{{display:block;width:100%;height:auto}}
svg .t{{font:400 12px var(--font-body);fill:var(--ink)}} svg .b{{font-weight:600}} svg .s{{font-size:11px;font-weight:600}} svg .day{{font-weight:600;font-size:12px}} svg .dim{{opacity:.7;font-size:11px}}
svg .lane{{stroke:var(--line);stroke-width:2}} svg .axis{{stroke:var(--ink);stroke-width:1;opacity:.6}} svg .mid{{stroke:var(--ink);stroke-width:1;stroke-dasharray:3 4;opacity:.45}}
svg .nodata{{fill:var(--paper);stroke:var(--line);stroke-dasharray:4 4}} svg .chg{{fill:var(--accent)}} svg .bad{{fill:var(--critical)}} svg .try{{fill:var(--ink);opacity:.55}}
svg .gap{{stroke:var(--ink);stroke-width:1}} svg .guide{{stroke:var(--ink);stroke-width:1;opacity:.45}} svg .arr{{fill:var(--ink)}}
.page-footer{{font-size:var(--text-xs);opacity:.75}}
@media (max-width:640px){{.two{{grid-template-columns:1fr}} .panel{{padding:1rem}} .page{{padding:1rem .75rem}}}}
@page{{size:A4;margin:12mm}}
@media print{{:root,:root:not([data-theme="light"]),:root[data-theme="dark"]{{{LIGHT}--paper:#fff}} html{{font-size:12px}} p,ul,ol{{max-width:none}} td,th{{padding-top:.26rem;padding-bottom:.26rem}} .small td,.small th{{padding-top:.16rem;padding-bottom:.16rem}} .suspect,.panel:not(.long){{break-inside:avoid}} .copy{{padding:.7rem .9rem;margin-bottom:.8rem}} .page{{max-width:none;padding:0 2px;gap:.8rem}} .panel{{padding:.9rem 1rem}}
.safety,.copy,tr,svg,.status{{break-inside:avoid;-webkit-print-color-adjust:exact;print-color-adjust:exact}} h2,h3,h4,.lead{{break-after:avoid}} figure{{min-width:0}} .table-scroll{{overflow:visible}}}}"""

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Why the lift stands still, 24 Nov 2026</title><style>{CSS}</style></head><body><main class="page">
<header class="page-header"><h1>Why the lift stands still</h1>
<p class="meta">Sheet metal hall (Fertigung Blech), Lift Pufferlager · Generated 24 Nov 2026, {h['now']} · Data as of 24 Nov 2026, {h['last']}</p>
<p style="margin:0">{pill('warn', 'draft, not yet confirmed at the lift')}</p></header>
{panel('', safety, 'safety')}
{panel('Sources, and how fresh they are', sources, 'freshness')}
{panel('Answer', answer)}
{panel('What the files do not show, and who has it', missing)}
{panel('The first complaint came after the new computer and before the FLS update', figure)}
{panel('What to do today', today)}
{panel('What the checks will tell you', checks)}
{panel('Suspects, most likely first', suspects, 'long')}
{panel('Texts to copy, in German', texts)}
{panel('So that it does not come back', proposal, 'proposal')}
{panel('Where the numbers come from', figures)}
{panel('Record for the next production report', record)}
<footer class="page-footer">Generated by <strong>breakdown-diagnosis</strong>, Manufacturing. This page is a file in your folder. Nothing was published, sent or written into another system.</footer>
</main></body></html>"""
name = "Lift_report_2026-11-24.html"
(OUT / name).write_text(page, encoding="utf-8")
print("written:", OUT / name, len(page), "characters")
print("written:", OUT / rec_name)
back = yaml.safe_load((OUT / rec_name).read_text(encoding="utf-8"))
need = ["contract_version", "site", "asset_id", "asset_id_verbatim", "started_at", "production_day", "source_system", "source_ref", "safety_flagged", "diagnosis_state", "technician_step", "safety_reason"]
print("record: required fields present:", all(back.get(k) not in (None, "") for k in need), "| open problem has no end and no minutes:", back["ended_at"] is None and back["duration_minutes"] is None)
print("figures shown in the report:", len(USED), "of", len(BLOCK))
