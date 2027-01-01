"""Writes the report (HTML, house style of the plugin, no network access) into results/.
Every number comes from figures.py."""
import html
from figures import *

f = build()
OUT = BASE + "/results/Lift_standstill_report_2026-11-24.html"
e = html.escape


def n(x):
    return "{:,}".format(x)


def dur(s):
    """seconds -> h:mm h"""
    s = int(round(s))
    return "%d:%02d h" % (s // 3600, round(s % 3600 / 60))


def table(head, rows, cls="", widths=None):
    col = "<colgroup>%s</colgroup>" % "".join('<col style="width:%s">' % w for w in widths) if widths else ""
    return ('<div class="table-scroll"><table class="%s">%s<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
            % (cls, col, "".join("<th>%s</th>" % h for h in head),
               "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows)))


def pill(kind, text):
    return '<span class="status status--%s">%s</span>' % (kind, text)


# ------------------------------------------------------------------ chart
def chart():
    W, H, LM, RM, T, B, GAP = 860, 336, 46, 14, 64, 42, 34
    d1, d2 = ts("23.11.2026 06:00:00"), ts("24.11.2026 06:00:00")
    h1, h2 = 17, 8
    px = (W - LM - RM - GAP) / (h1 + h2)
    ymax = 7.0
    x2 = LM + h1 * px + GAP

    def X(t):
        return LM + secs(t - d1) / 3600 * px if t < d2 else x2 + secs(t - d2) / 3600 * px

    def Y(m):
        return T + (1 - m / ymax) * (H - T - B)
    s = ['<svg viewBox="0 0 %d %d" role="img" aria-label="Start of each run compared with the planned start, 23 and 24 November. Until the PC swap the runs start on time. After it every run starts at least 4 minutes 10 seconds late.">' % (W, H)]
    for m in (0, 2, 4, 6):
        for a, b in ((LM, LM + h1 * px), (x2, x2 + h2 * px)):
            s.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" class="grid%s"/>' % (a, b, Y(m), Y(m), " base" if m == 0 else ""))
        s.append('<text x="%.1f" y="%.1f" class="tick" text-anchor="end">%d min</text>' % (LM - 6, Y(m) + 4, m))
    # swap band
    a, b = X(SWAP_OFF), X(AUTO_ON)
    s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" class="band"/>' % (a, T, b - a, H - T - B))
    s.append('<text x="%.1f" y="%.1f" class="ev" text-anchor="middle">New control PC</text>' % ((a + b) / 2, T - 24))
    s.append('<text x="%.1f" y="%.1f" class="tick" text-anchor="middle">15:50 to 17:04</text>' % ((a + b) / 2, T - 9))
    for t, l1, l2, anc, dx in ((FLS_UPDATE, "FLS update", "22:15", "middle", 0), (real(ts("24.11.2026 07:10:10")), "Lift off and on", "07:14", "middle", 0)):
        s.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" class="evline"/>' % (X(t), X(t), T - 4, H - B))
        s.append('<text x="%.1f" y="%.1f" class="ev" text-anchor="%s">%s</text>' % (X(t) + dx, T - 24, anc, l1))
        s.append('<text x="%.1f" y="%.1f" class="tick" text-anchor="%s">%s</text>' % (X(t) + dx, T - 9, anc, l2))
    # hours
    for base, hrs in ((d1, range(6, 24, 2)), (d2, range(6, 15, 2))):
        for h in hrs:
            t = base + timedelta(hours=h - 6)
            s.append('<text x="%.1f" y="%.1f" class="tick" text-anchor="middle">%02d</text>' % (X(t), H - B + 16, h))
    s.append('<text x="%.1f" y="%.1f" class="day" text-anchor="middle">Monday 23 November</text>' % (LM + h1 * px / 2, H - 6))
    s.append('<text x="%.1f" y="%.1f" class="day" text-anchor="middle">Tuesday 24 November</text>' % (x2 + h2 * px / 2, H - 6))
    # dots
    k = 0
    for d in sorted((d for d in L.values() if "fahrt" in d and d["fahrt"] >= d1), key=lambda d: d["fahrt"]):
        late = f["late"][d["id"]]
        new = d["fahrt"] > SWAP_OFF
        k += 1
        s.append('<circle cx="%.1f" cy="%.1f" r="3.6" class="%s"><title>TA-%s: planned %s, started %s, %s min late</title></circle>'
                 % (X(real(d["fahrt"])), Y(late / 60), "new" if new else "old", d["id"], d["start"].strftime("%H:%M:%S"), real(d["fahrt"]).strftime("%H:%M:%S"), mmss(late)))
    s.append('<text x="%.1f" y="%.1f" class="lab">Old PC: on time, or right after the run before</text>' % (LM + 10, Y(2.45)))
    s.append('<text x="%.1f" y="%.1f" class="lab">New PC: at least 4:10 late</text>' % (X(ts("24.11.2026 08:30:00")), Y(6.3)))
    s.append("</svg>")
    return "".join(s), k


svg, dots = chart()

# ------------------------------------------------------------------ one order on both clocks
i = "49640"
d, o = L[i], F[i]
bel = [r for r in log if r["ev"] == "PLATZ_BELEGT" and r["lhm"] == d["lhm"] and r["t"] <= d["ein"]][-1]["t"]
out = [x["t"] for x in M["KANT2"] if x["msg"] == "Kassette ausgeschoben"][-1]
frei = [x["t"] for x in M["KANT2"] if x["msg"] == "Platz frei"][-1]
hm = lambda t: t.strftime("%H:%M:%S")
assert real(d["fahrt"]) - o["start"] == timedelta(seconds=250)
one = table(["What happens", "FLS and press", "Lift's own clock"], [
    ["The press pushes tray 102 out", '<span class="num">%s</span>' % hm(out), '<span class="num">%s</span>' % hm(bel)],
    ["The lift accepts order 49640. Planned start: 13:17:00", '<span class="num">%s</span>' % hm(o["acc"]), '<span class="num">%s</span>' % hm(d["ein"])],
    ["<strong>Planned start.</strong> Tray ready, lift free. The lift stands.", '<span class="num">%s</span>' % hm(o["start"]), '<span class="num">%s</span>' % hm(o["start"] - OFFSET)],
    ["<strong>Now its own clock shows 13:17:00.</strong> The lift starts.", '<span class="num">%s</span>' % hm(real(d["fahrt"])), '<span class="num">%s</span>' % hm(d["fahrt"])],
    ["The tray is off the press", '<span class="num">%s</span>' % hm(frei), '<span class="num">%s</span>' % hm(frei - OFFSET)]], "two", ["56%", "22%", "22%"])

wp = f["wp"]
NAME = {"LASER1": "Laser", "KANT2": "Bending press", "SCHWEISS1": "Welding place"}

sources = table(["Source", "Last entry", "Status", "Note"], [
    ["Computer list", '<span class="num">2 Nov</span>', pill("warn", "Old"), "Older than the PC swap. Its line for the lift describes the old PC."],
    ["Lift log, 7 files", '<span class="num">24 Nov 13:25:30</span>', pill("critical", "Clock wrong"), "That is %s in FLS time. Its clock is 4:10 behind since 23 Nov." % hm(real(f["last_lift"]))],
    ["Shift chat (Teams)", '<span class="num">24 Nov 09:31</span>', pill("warn", "Ends early"), "Nothing later in the export."],
    ["Manual of the lift", '<span class="num">2021</span>', pill("warn", "Excerpt"), "Only parts of chapters 2, 3, 6 and 8."],
    ["FLS orders; laser, press and welding exports", '<span class="num">24 Nov 13:25</span>', pill("good", "Current"), "From 16 Nov on. FLS ends at 13:24."],
    ["FLS changes, maintenance list, service report", '<span class="num">24 Nov</span>', pill("good", "Current"), "The maintenance list has dates, but no times."]],
    "src", ["27%", "19%", "15%", "39%"])

chain = table(["Step", "What the files say", "How sure"], [
    ["1. Ohlwein replaced the lift's control PC on 23 Nov.", "Service report; maintenance list, row 6; lift log, 15:50:25 and 16:48:10.", "In three files"],
    ["2. The clock of the new PC was set by hand, by the hall clock.", "Service report, step 3.", "In the report"],
    ["3. The time sync with srv-fls was not switched on again.",
     "The old PC took its time from srv-fls (computer list). From 16 Nov until the swap it was never more than %d second off. On a new PC the sync is off (manual 8.4). The report says the settings were saved, but as copied back it names only shelf places, routes and logs. "
     "The difference has not moved in %.0f hours. A working sync would have removed it." % (abs(f["d_old_min"]), f["drift_h"]), "<strong>Likely, not seen</strong>"],
    ["4. The lift's clock is 4:10 behind.",
     "All %s orders, lift log against FLS. Old PC: %d to %d second apart (%s orders). New PC: %d to %d seconds behind (%d orders). The laser, press and welding PCs show the same (%s tray movements)."
     % (n(f["orders_both"]), 0, abs(f["d_old_min"]), n(f["n_old"]), abs(f["d_new_max"]), abs(f["d_new_min"]), f["n_new"], n(f["pl_old_n"] + f["pl_new_n"])), "Measured"],
    ["5. So the lift starts every order late. Green lamp, no alarm.",
     "An order waits until the lift's own clock reaches the start time (manual 3.2). Green means ready, in automatic mode (2.1). This rule explains the start of all %s runs in the log. Nothing is left over for a second fault." % n(f["runs"]), "Measured"],
    ["6. Laser, press and welding place wait for their trays.", "A tray change takes about 9 minutes instead of less than 5.", "Measured"]],
    "chain", ["29%", "54%", "17%"])


def cand(no, title, kind, conf, ev, check, fix):
    return ('<div class="cand"><h3>%d. %s %s</h3><dl><dt>Evidence</dt><dd>%s</dd><dt>First check</dt><dd>%s</dd><dt>Expected fix and repair path</dt><dd>%s</dd></dl></div>'
            % (no, title, '<span class="rank">%s</span>' % conf, ev, check, fix))


cands = (
    cand(1, "The time sync was not switched on after the PC swap.", "", "Leading. Confidence: high",
         "Steps 1 to 3 above: service report, maintenance list rows 6 and 7 (23 and 24 Nov), computer list, manual 8.4. Against it: nobody has looked at the setting yet.",
         "Ohlwein logs in (service) and looks at the time sync. Or you look in the firewall log or on srv-fls: has the new lift PC asked for the time since 23 Nov, 16:52 (NTP, UDP port 123)? If nothing came in, the sync is off or asks another server.",
         "Ohlwein sets the clock by srv-fls, switches the sync on and tests with FLS orders in automatic mode. On site, or by phone together with maintenance.")
    + cand(2, "The sync is on, but it does not work: wrong server, blocked in the network, or not asked yet.", "", "Possible. Confidence: low",
           "A guess, no maintenance record points to it. For it: the report says that only the connection to FLS is open in the network, and a new PC can have a new address. Against it: the report does not mention a time server at all.",
           "The same log: do requests come in, and are they answered?",
           "Ohlwein corrects the server name, or IT opens the time service from the lift PC to srv-fls. Then the same steps as for cause 1.")
    + cand(3, "The lift is right. FLS and the three machine PCs are all 4:10 ahead.", "", "Very unlikely. Confidence: low",
           "For it: the files show only the difference between the clocks, not the true time. Against it: all five clocks agreed until the swap, and only the lift's PC was changed. "
           "Two jobs ran during the swap (laser FA-209842, 20:35 minutes; welding FA-209829, 19:55 minutes). Both have a normal length, so those clocks did not jump.",
           "Hold a phone next to the FLS screen. One minute.",
           "Then the time server is wrong and not the lift, and IT repairs that."))

ruled = table(["Suspect", "What the numbers say"], [
    ["FLS update on 23 Nov, 22:15 (asked in the shift chat)", "The first late run (TA-%s) started at %s. That is %s hours before the update. The delay is almost the same before the update (median %s, %d runs) and after it (median %s, %d runs)."
     % (f["first_id"], hm(f["first_start"]), mmss(f["first_to_update"])[:4], mmss(f["upd_before"]["median"]), f["upd_before"]["n"], mmss(f["upd_after"]["median"]), f["upd_after"]["n"])],
    ["Motor, chain, guides", "The trips are as fast as before: median %s minutes before and after the swap. On %d identical routes the difference is %d seconds." % (mmss(f["trip_old"]["median"]), f["routes_n"], f["routes_diff"])],
    ["Light barriers", "The lift sees every tray within %d second after the machine has pushed it out (%d trays since the swap). Fault E-109 is not in the log." % (f["sig"]["max"], f["sig"]["n"])],
    ["Network between lift and FLS", "Every order is accepted within %d seconds, as before. Fault E-131 is not in the log." % f["acc_new"]["max"]],
    ["One machine, the new colleague at the laser, the new press tool", "All three workplaces have the same median delay: %s." % mmss(f["late_place"]["LASER1"]["median"])],
    ["Shelf places copied wrongly to the new PC", "Since the swap the lift fetched %d of %d trays from the place where it had put them." % (f["shelf_ok"], f["shelf_ok"] + f["shelf_bad"])],
    ["Switching the lift off and on", "It changed nothing. The clock was %d to %d seconds behind before and after it." % (abs(f["restart_before"]["max"]), abs(f["restart_before"]["min"]))]],
    "ruled", ["30%", "70%"])

cost = table(["Workplace", "Tray change, usual", "Tray change now", "Extra waiting since 23 Nov, 17:04", "Trays finished today, 06:00 to 13:25", "Same hours, six days before"], [
    [NAME[m], '<span class="num">%s</span>' % mmss(wp[m]["old"]["median"]), '<span class="num">%s</span>' % mmss(wp[m]["new"]["median"]), '<span class="num">%s</span>' % dur(wp[m]["extra"]),
     '<span class="num">%d</span>' % wp[m]["today"], '<span class="num">%d to %d</span>' % wp[m]["usual"]] for m in ("LASER1", "KANT2", "SCHWEISS1")], "cost")

gaps = table(["Open question", "Who has the answer", "Why it matters"], [
    ["Is the time sync on the new PC on, and with which server?", "Ohlwein (service login)", "It decides between causes 1 and 2."],
    ["What was set on the old PC and not copied back?", "Ohlwein (backup of 23 Nov)", "More than the clock could be missing."],
    ["Does srv-fls give the time to the new lift PC?", "You (srv-fls, firewall)", "Without that the sync cannot work."],
    ["Is the hall clock about 4 minutes slow?", "Anyone with a phone", "It would explain the 4:10. And then nobody should set a machine by it."],
    ["When does FLS write “ueberfaellig”? Can FLS send the lift's start times earlier?", "Whoever looks after FLS", "For an alarm, and for a bridge if Ohlwein cannot come."],
    ["Was the lift locked when people worked on it today?", "Maintenance", "The log shows automatic mode and runs at that time."],
    ["What happened after %s today?" % hm(real(f["last_lift"]))[:5], "FLS (you), lift log (Ohlwein)", "My data ends there. There are also no photos and no sensor values in the folder."]],
    "gaps", ["42%", "24%", "34%"])

p = f["pred"]
today = """<ol>
<li><strong>Now, shift leaders:</strong> post the <a href="#chat">text for the shift chat</a>. Nobody reaches into a standing lift.</li>
<li><strong>Now, you, one minute:</strong> test this report. My files end before order TA-49637 (shelf to laser, planned start %s) was done. If the clock is the cause, FLS shows “Fertig gemeldet” at about %s. In a normal week it would be about %s. If it was finished before 13:32, this report is wrong.</li>
<li><strong>Now, you:</strong> call Ohlwein again and send the <a href="#ohlwein">text for Ohlwein</a>. They were called at 07:10. Until 09:31 the chat shows no call back.</li>
<li><strong>While you wait, you:</strong> look in the firewall log or on srv-fls whether the new lift PC has asked for the time since yesterday 16:52, and whether it got an answer (NTP, UDP port 123).</li>
<li><strong>When the clock is corrected, Ohlwein with maintenance:</strong> service mode first, area clear, then set the clock. Waiting orders are due at once, and back in automatic mode the lift starts immediately. Write the time of the correction into the maintenance list, because the log jumps by 4:10 there.</li>
<li><strong>After that, you:</strong> look at the next ten orders in FLS. “Fertig gemeldet” must again be about %s minute after “Start ab”. Since the swap it is about %s.</li>
</ol>
<p><strong>Please do not</strong> restart the lift again, clean light barriers because of this, take back the FLS update, set the lift by the hall clock, or change the time on srv-fls to fit the lift.</p>
<p><strong>If Ohlwein cannot come today:</strong> the lift still works, every tray change just takes about 4 minutes longer. A bridge could be to send the lift's start times 4:10 earlier from FLS. I cannot see in the files whether FLS can do that. It would be a change in a running system, and it must come out again in the same minute in which the clock is corrected. That is your decision, together with whoever looks after FLS.</p>""" % (
    hm(p["plan"]), hm(p["now"])[:5], hm(p["usual"])[:5], mmss(f["done_old"]["median"]), mmss(f["done_new"]["median"]))
assert real(F["49637"]["start"] + timedelta(seconds=0)).strftime("%H:%M:%S") == "13:32:10"   # earliest start with the clock error

de_ohlwein = """Betreff: Pufferlager PLB-21-0447: Uhr im neuen Steuerungs-PC geht 4:10 min nach, bitte heute

Guten Tag,

seit Ihrem PC-Tausch am 23.11.2026 startet der Lift jeden Auftrag mindestens 4:10 min zu spät. Lampe grün, keine Störung.

Grund laut Protokoll: Die Systemzeit von LiftControl geht seit dem Tausch 4 min 10 s nach. Beispiel vom 24.11.: Unser Auftragsrechner (FLS) hat Auftrag 49640 um %s als angenommen gebucht. Ihr Protokoll schreibt AUFTRAG_EIN um %s. Vor dem Tausch war der Unterschied höchstens 1 Sekunde. Nach Handbuch 3.2 wartet der Lift, bis seine eigene Uhr die Startzeit erreicht.

Bitte heute:
1. Systemzeit nach srv-fls stellen, nicht nach der Hallenuhr.
2. Abgleich mit dem Zeitserver srv-fls einschalten (Handbuch 8.4).
3. Die gesicherten Einstellungen des alten PCs mit dem neuen PC vergleichen. Laut Bericht wurden Fächer, Fahrwege und Protokolle zurückgeladen. Was ist mit den übrigen Einstellungen?
4. Probelauf im Automatikbetrieb mit Aufträgen aus dem FLS. Im Handbetrieb zeigt sich der Fehler nicht.

Achtung: Wird die Uhr vorgestellt, sind wartende Aufträge sofort fällig und der Lift fährt los. Bitte vorher auf Service stellen und den Bereich frei machen.

Wann können Sie kommen? Oder geht es am Telefon zusammen mit unserer Instandhaltung?""" % (hm(o["acc"]), hm(d["ein"]))

de_shift = """WICHTIG zum Lift: Steht er mit grüner Lampe, ist er in Automatik und fährt von selbst los. Bitte nicht hineingreifen. Arbeiten am Lift nur, wenn er nach unserer Vorschrift gesichert ist.

Grund nach jetzigem Stand: Die Uhr im neuen Steuerungs-PC geht gut 4 Minuten nach. Deshalb startet er jeden Auftrag gut 4 Minuten zu spät. An Mechanik und Lichtschranken liegt es nach den Zahlen nicht.

Aus- und Einschalten hilft nicht, Lichtschranken putzen auch nicht. Der Hersteller muss die Uhr stellen. Ich melde mich, wenn das erledigt ist."""

again = ("<p>This is not wear, so no maintenance interval has to change. What was missing is a check after the PC swap. Both parts are drafts: the maintenance planner and IT decide.</p>"
         + table(["Why nobody saw it", "What would catch it next time", "Draft for"], [
    ["The test after the swap was five trips in manual mode, without an order and without a start time.", "After every PC swap or software install: one order from FLS in automatic mode starts at its planned start.", "Maintenance planner"],
    ["The report does not mention the time sync. The files show no check of it by the plant.", "Someone from the plant has seen that the sync with srv-fls is on. Lift and FLS clocks differ by 2 seconds at most.", "Maintenance planner"],
    ["Settings were saved, but the report does not say that all of them were copied back.", "The settings before and after are compared, and the list is signed.", "Maintenance planner, Ohlwein"],
    ["For the lift, waiting is no fault. The order list and the system settings can only be seen after the service login (manual 2.2). FLS writes “ueberfaellig” only much later: the longest delay without that mark was %s, the shortest with it %s." % (mmss(f["nomark_max"]), mmss(f["mark_min"])),
     "FLS warns when an order is not finished 4:00 minutes after “Start ab”. Before the swap %d of %s orders were over that limit, all in the real fault on 18 Nov. Since the swap it is %d of %d. The first warning would have come on 23 Nov at about 17:10." % (f["lim_old"], n(f["lim_old_n"]), f["lim_new"], f["lim_new_n"]), "IT"],
    ["The hall clock is probably about 4 minutes slow.", "Check the hall clock and correct it, or mark it “not for setting machines”. Update the computer list for the new lift PC.", "IT"]],
    "again", ["40%", "43%", "17%"])
         + '<p class="meta" style="margin-top:.6rem">The folder holds a list of finished work, but no maintenance plan. So I do not know which checks you have today.</p>')

W3 = ("LASER1", "KANT2", "SCHWEISS1")
RUNS0841 = [t for t in sorted(real(d["fahrt"]) for d in L.values() if "fahrt" in d) if ts("24.11.2026 08:35:00") <= t <= ts("24.11.2026 08:42:00")]
assert [hm(t)[:5] for t in RUNS0841] == ["08:38", "08:41"]
ACROSS = []
for m in ("LASER1", "SCHWEISS1"):
    jobs = {}
    for x in M[m]:
        if x["msg"].startswith(("Start FA", "Fertig FA")):
            w, fa = x["msg"].split(" ")
            jobs.setdefault(fa, {})[w] = x["t"]
    ok = {k: v for k, v in jobs.items() if len(v) == 2 and v["Start"].date() == v["Fertig"].date()}
    q = describe([secs(v["Fertig"] - v["Start"]) for v in ok.values()])
    for k, v in ok.items():
        if v["Start"] < SWAP_OFF < v["Fertig"]:
            ACROSS.append((NAME[m].lower(), k, mmss(secs(v["Fertig"] - v["Start"])), mmss(q["min"]), mmss(q["max"]), mmss(q["median"])))
assert [(a[1], a[2]) for a in ACROSS] == [("FA-209842", "20:35"), ("FA-209829", "19:55")], ACROSS
figs = table(["Figure", "Value", "Files", "How it was counted"], [
    ["Orders in the lift log, in FLS, in both", "%s, %s, %s" % (n(f["orders_lift"]), n(f["orders_fls"]), n(f["orders_both"])), "lift log, FLS", "same order number (program 01)"],
    ["Clock difference, old PC", "%d to %d s, %s orders" % (f["d_old_min"], f["d_old_max"], n(f["n_old"])), "lift log, FLS", "AUFTRAG_EIN minus “Angenommen”, before 23 Nov 15:50:25 (01)"],
    ["Clock difference, new PC", "%d to %d s, %d orders" % (f["d_new_min"], f["d_new_max"], f["n_new"]), "lift log, FLS", "same, after the swap (01)"],
    ["Clock difference at the machines", "%s tray movements. Old PC: %d to %d s (%s). New PC: %d to %d s (%d)" % (n(f["pl_old_n"] + f["pl_new_n"]), f["pl_old_min"], f["pl_old_max"], n(f["pl_old_n"]), f["pl_new_min"], f["pl_new_max"], f["pl_new_n"]), "lift log, 3 machine exports", "PLATZ_BELEGT and PLATZ_FREI against the same tray at the machine (01)"],
    ["Change of the difference over time", "%.3f s per hour over %.1f hours" % (f["drift"], f["drift_h"]), "lift log, FLS", "straight line through the %d orders on the new PC (06)" % f["n_new"]],
    ["Clock before and after the restart today", "%d to %d s behind before (%d orders), %d to %d s after (%d orders)" % (abs(f["restart_before"]["max"]), abs(f["restart_before"]["min"]), f["restart_before"]["n"], abs(f["restart_after"]["max"]), abs(f["restart_after"]["min"]), f["restart_after"]["n"]), "lift log, FLS", "restart at 07:12:55 on the lift's clock (04)"],
    ["Runs explained by the start rule", "%s of %s. %s to the second. %d started 5 to 18 s later, because the lift was still on its way home (manual 3.4)" % (n(f["runs"] - f["runs_unexpl"]), n(f["runs"]), n(f["runs_exact"]), f["runs_home"]), "lift log, manual 3.2 to 3.4", "rule rebuilt from the manual, start of every run predicted (02, 08)"],
    ["Late start since the swap", "%s to %s, median %s, %d runs" % (mmss(f["late_new"]["min"]), mmss(f["late_new"]["max"]), mmss(f["late_new"]["median"]), f["late_new"]["n"]), "lift log, FLS", "start in FLS time minus “Start ab” (02)"],
    ["Late start before the swap", "median %s, %s runs; longest %s on 18 Nov (fault), otherwise %s" % (mmss(f["late_old"]["median"]), n(f["late_old"]["n"]), mmss(f["late_old"]["max"]), mmss(f["late_old_nofault"])), "lift log, FLS", "same (02)"],
    ["Late start by workplace", ", ".join("%s %s (%d runs)" % (NAME[m].lower(), mmss(f["late_place"][m]["median"]), f["late_place"][m]["n"]) for m in W3), "lift log, FLS", "median since the swap, runs to or from the place (04)"],
    ["First late run", "TA-%s, planned %s, started %s, %s h before the FLS update" % (f["first_id"], hm(f["first_plan"]), hm(f["first_start"]), mmss(f["first_to_update"])[:4]), "lift log, FLS, FLS changes", "first run after the swap (04)"],
    ["Late start before and after the FLS update", "%s (%d runs) and %s (%d runs)" % (mmss(f["upd_before"]["median"]), f["upd_before"]["n"], mmss(f["upd_after"]["median"]), f["upd_after"]["n"]), "lift log, FLS", "medians, only runs on the new PC (04)"],
    ["Length of a trip, before and since the swap", "%s and %s; %d identical routes: %d s difference" % (mmss(f["trip_old"]["median"]), mmss(f["trip_new"]["median"]), f["routes_n"], f["routes_diff"]), "lift log", "FAHRT_START to LHM_AB, medians (04)"],
    ["Lift notices a tray", "after 0 to %d s, %d trays" % (f["sig"]["max"], f["sig"]["n"]), "lift log, machine exports", "since the swap, clock error taken out (04)"],
    ["Order accepted", "after 0 to %d s before the swap, 0 to %d s since" % (f["acc_old"]["max"], f["acc_new"]["max"]), "FLS", "“Angenommen” minus “Gesendet” (04)"],
    ["Trays fetched from the right shelf place", "%d of %d since the swap" % (f["shelf_ok"], f["shelf_ok"] + f["shelf_bad"]), "lift log", "place of LHM_AUF against the last LHM_AB of the tray (07)"],
    ["Tray change, usual and now", "; ".join("%s %s and %s" % (NAME[m].lower(), mmss(wp[m]["old"]["median"]), mmss(wp[m]["new"]["median"])) for m in W3), "3 machine exports", "tray out until next tray in, medians, without changes that hold a 30 minute break (06)"],
    ["Extra waiting since 23 Nov, 17:04", "%s, %s and %s; together %s in %d tray changes, %s per change" % (dur(wp["LASER1"]["extra"]), dur(wp["KANT2"]["extra"]), dur(wp["SCHWEISS1"]["extra"]), dur(f["extra_total"]), f["changes_total"], mmss(f["extra_total"] / f["changes_total"])), "3 machine exports", "changes since the swap minus the usual median (06)"],
    ["Trays finished 06:00 to 13:25", "; ".join("%s %d today, %d to %d before" % (NAME[m].lower(), wp[m]["today"], wp[m]["usual"][0], wp[m]["usual"][1]) for m in W3), "3 machine exports", "lines “Fertig FA-…” on 24 Nov against 16 to 20 and 23 Nov (06)"],
    ["Order finished after planned start", "median %s before the swap, %s since" % (mmss(f["done_old"]["median"]), mmss(f["done_new"]["median"])), "FLS", "“Fertig gemeldet” minus “Start ab” (04)"],
    ["Mark “ueberfaellig” in FLS", "%d orders, all on 18 Nov; shortest with the mark %s, longest without it %s" % (f["mark_n"], mmss(f["mark_min"]), mmss(f["nomark_max"])), "FLS", "same difference (04)"],
    ["Orders over a limit of 4:00", "%d of %s before the swap, %d of them in the fault of 18 Nov; %d of %d since" % (f["lim_old"], n(f["lim_old_n"]), f["lim_old_fault"], f["lim_new"], f["lim_new_n"]), "FLS", "same difference (06)"],
    ["Forecast for TA-49637", "done at %s; range %s to %s; as last week %s" % (hm(p["now"]), hm(p["lo"]), hm(p["hi"]), hm(p["usual"])), "FLS", "planned start plus the usual time of orders from shelf to laser, %d since the swap (08)" % p["n"]],
    ["Maintenance list", "%d entries for %d machine, %d different texts, %d with a remark" % (f["mn"], f["mn_assets"], f["mn_texts"], f["mn_remark"]), "maintenance list", "no text appears twice, so none is a template; no second lift to compare with (07)"],
    ["Clock or time server in the maintenance list", "%d entries: not found by search" % f["mn_timeserver"], "maintenance list", "search for “Uhr”, “Systemzeit”, “Zeitserver” (07)"],
    ["Faults in the lift log since the swap", "%d. E-109 and E-131 never occur in the 7 files" % f["faults_new"], "lift log", "lines with STOERUNG (04, 07)"],
    ["Service or manual mode on 24 Nov", "%d entries; runs at %s FLS time" % (sum(x[2] in ("Service", "Hand") for x in f["today_modes"]), " and ".join(hm(t) for t in RUNS0841)), "lift log", "lines with BETRIEBSART: only “Automatik”, 07:13:03 on the lift's clock (08)"],
    ["Jobs that ran across the swap", "; ".join("%s %s %s (all its jobs: %s to %s, median %s)" % x for x in ACROSS), "2 machine exports", "“Start FA” to “Fertig FA” (04)"]],
    "figs", ["21%", "36%", "15%", "28%"])
assert sum("E-109" in (r["info"] or "") or "E-131" in (r["info"] or "") for r in log) == 0

CSS = """
:root{--ink:#1A1D21;--paper:#F2F3F5;--paper-raised:#FFFFFF;--line:#D6D9DD;--accent:#1F5C8B;--accent-soft:#E4EDF4;--good:#2E7248;--good-soft:#E3EFE7;--warn:#A8641A;--warn-soft:#F7EBDA;--critical:#A93226;--critical-soft:#F9E9E7;--muted:#565E67;
--font-display:'IBM Plex Sans Condensed','Arial Narrow',sans-serif;--font-body:'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;--font-mono:'IBM Plex Mono','SF Mono',Consolas,monospace;
--text-xs:.75rem;--text-sm:.875rem;--text-base:1rem;--text-lg:1.125rem;--text-xl:1.375rem;--text-2xl:1.75rem}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;--muted:#A3ABB3;color-scheme:dark}}
:root[data-theme="dark"]{--ink:#E8EAEC;--paper:#15181B;--paper-raised:#1D2126;--line:#2E343A;--accent:#6BA8D4;--accent-soft:#1B2C39;--good:#6FBF88;--good-soft:#1B2E22;--warn:#D9A15C;--warn-soft:#33271A;--critical:#DE8378;--critical-soft:#35201E;--muted:#A3ABB3;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:400 var(--text-base)/1.55 var(--font-body)}
.page{display:flex;flex-direction:column;gap:1.25rem;max-width:900px;margin:0 auto;padding:2rem 1.5rem}
h1,h2{font-family:var(--font-display);font-weight:600;margin:0;text-wrap:balance}h1{font-size:var(--text-2xl);line-height:1.2}h2{font-size:var(--text-xl);margin-bottom:.6rem}h3{font-size:var(--text-base);font-weight:600;margin:0 0 .4rem}
.meta{color:var(--muted);font-size:var(--text-sm);margin:.3rem 0 0}p{margin:0 0 .7rem;max-width:72ch}p:last-child,ul:last-child,ol:last-child{margin-bottom:0}ul,ol{margin:0 0 .7rem;padding-left:1.3rem;max-width:72ch}li{margin:.25rem 0}
.panel{background:var(--paper-raised);border:1px solid var(--line);border-radius:4px;padding:1.5rem;min-width:0}.panel.safety{border-color:var(--critical)}
.table-scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:var(--text-sm)}th{text-align:left;font-weight:600;color:var(--muted);font-size:var(--text-xs);padding:.35rem .6rem .35rem 0;border-bottom:1px solid var(--line);vertical-align:bottom}
td{padding:.45rem .6rem .45rem 0;border-bottom:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}tr:last-child td{border-bottom:0}
.num{font-family:var(--font-mono);font-variant-numeric:tabular-nums}
.status{display:inline-block;padding:.15rem .55rem;border-radius:2px;font:600 var(--text-xs)/1.4 var(--font-body);text-transform:uppercase;letter-spacing:.04em}.status--good{background:var(--good-soft);color:var(--good)}.status--warn{background:var(--warn-soft);color:var(--warn)}.status--critical{background:var(--critical-soft);color:var(--critical)}
.rank{font-weight:400;color:var(--muted);font-size:var(--text-sm)}a{color:var(--accent)}.small table{font-size:var(--text-xs);margin-top:.6rem}summary{cursor:pointer;color:var(--accent)}
.cand{border-top:1px solid var(--line);padding:.9rem 0}.cand h3{display:flex;flex-wrap:wrap;gap:.3rem .6rem;align-items:baseline}dl{display:grid;grid-template-columns:9.5rem 1fr;gap:.35rem .9rem;margin:0;font-size:var(--text-sm)}dt{font-weight:600;color:var(--muted)}dd{margin:0}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:400 var(--text-sm)/1.5 var(--font-body);background:var(--paper);border:1px solid var(--line);border-radius:4px;padding:.9rem 1rem;margin:0 0 1rem}
svg{display:block;width:100%;height:auto;min-width:640px}svg text{font-family:var(--font-body);fill:var(--ink)}svg .tick{font-size:11px;fill:var(--muted)}svg .day{font-size:12px;fill:var(--muted)}svg .ev{font-size:12px;font-weight:600}svg .lab{font-size:12.5px}svg .grid{stroke:var(--line);stroke-width:1}svg .base{stroke:var(--muted)}svg .band{fill:var(--warn-soft)}svg .evline{stroke:var(--muted);stroke-width:1}
svg .old{fill:var(--accent);stroke:var(--paper-raised);stroke-width:1}svg .new{fill:var(--critical);stroke:var(--paper-raised);stroke-width:1}
.legend{display:flex;gap:1.2rem;font-size:var(--text-sm);color:var(--muted);margin:0 0 .4rem}.legend i{display:inline-block;width:.6rem;height:.6rem;border-radius:50%;margin-right:.4rem}
.page-footer{color:var(--muted);font-size:var(--text-xs)}
@media (max-width:620px){dl{grid-template-columns:1fr}dd{margin-bottom:.5rem}.panel{padding:1rem}}
@media print{:root{--text-sm:8.6pt;--text-xs:7.6pt;--text-xl:13pt;--text-2xl:17pt}body{background:#fff;font-size:9.6pt;line-height:1.42}.page{max-width:none;padding:0;gap:.55rem}.panel{padding:.6rem .85rem}p,ul,ol{max-width:none}td{padding:.25rem .5rem .25rem 0}.cand{padding:.5rem 0}.cand,tr,svg,pre,.keep{break-inside:avoid}h2,h3{break-after:avoid}@page{size:A4;margin:13mm}}
"""

page = """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Lift standstill, root cause report, 24 November 2026</title><style>%(css)s</style></head>
<body><main class="page">
<header><h1>Why the lift in the sheet metal hall stands still</h1>
<p class="meta">ExtruRhein GmbH, lift “Pufferlager Blech”, PLB-21-0447. Written on 24 November 2026, 13:40. Data until 13:29 today, from files, not live.</p>
<p class="meta">Draft. Nobody has confirmed it at the lift yet.</p></header>

<section class="panel safety"><h2>Safety first</h2>
<p><strong>Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.</strong></p>
<p>%(flag)s</p>
<ul><li>When the lift stands with a green lamp, it is in automatic mode and starts by itself.</li>
<li>The log shows automatic mode all day today, and no service mode. The lift made runs at 08:38 and 08:41. At 08:41 the shift chat says that a light barrier was cleaned again. The maintenance list says that motor, chain, limit switches and light barriers were looked at today.</li>
<li>Maintenance switched the lift off and on this morning. That repaired nothing, and the fault came back.</li></ul></section>

<section class="panel"><h2>Sources, and how fresh they are</h2>%(sources)s
<p class="meta" style="margin-top:.6rem">“FLS time” in this report is the clock of the order system. The PCs of laser, press and welding place agree with it.</p></section>

<section class="panel"><h2>The short answer</h2>
<p>The lift's clock is 4 minutes 10 seconds behind the order system (FLS). FLS gives each order a start time, and the lift starts only when <em>its own</em> clock has reached that time. So it starts every order at least 4:10 late. For the lift this is normal waiting: green lamp, no alarm.</p>
<p>The clock has been wrong since Ohlwein replaced the control PC on 23 November. The technician set the time by the hall clock. Most likely the time sync with srv-fls was not switched on again.</p>
<p>The FLS update on the same evening is not the cause. The first late run was five hours earlier.</p></section>

<section class="panel"><h2>What to do today</h2>%(today)s</section>

<section class="panel"><h2>What these files cannot show, and who has it</h2>%(gaps)s</section>

<section class="panel keep"><h2>Since the PC swap, every run starts at least 4:10 late</h2>
<p class="legend"><span><i style="background:var(--accent)"></i>run with the old control PC</span><span><i style="background:var(--critical)"></i>run with the new control PC</span></p>
<div class="table-scroll">%(svg)s</div>
<p class="meta">Each dot is one run of the lift (%(dots)d runs): how long after its planned start (“Start ab”) it began, in FLS time. Point at a dot to see the order. The night is cut out.</p></section>

<section class="panel"><h2>One order on both clocks</h2>%(one)s
<p class="meta" style="margin-top:.6rem">You can check this by hand. Search for 49640 in LiftControl_20261124.log and in Transportauftraege_KW48.csv.</p></section>

<section class="panel"><h2>How it came about</h2>%(chain)s</section>

<section class="panel"><h2>Why is the clock wrong? Three causes, ranked</h2>
<p>That the clock is behind is measured. Why it is behind is not, and the repair depends on it.</p>%(cands)s
<p><strong>Cheapest test:</strong> first a phone next to the FLS screen (rules out cause 3), then the look at srv-fls (separates causes 1 and 2). You can do both without Ohlwein and without touching the lift.</p></section>

<section class="panel"><h2>Checked and ruled out</h2>%(ruled)s</section>

<section class="panel"><h2>What it costs in time</h2>%(cost)s
<p class="meta" style="margin-top:.6rem">Medians, in minutes and seconds, from “Kassette ausgeschoben” to the next “Kassette eingezogen”. Changes with a 30 minute break in them are left out. There is no amount in euros, because the folder holds no cost rate.</p></section>

<section class="panel"><h2>So that it does not come back</h2>%(again)s</section>

<section class="panel"><h2>Texts to copy (in German)</h2><h3 id="chat">For the shift chat</h3><pre lang="de">%(de2)s</pre><h3 id="ohlwein">For Ohlwein</h3><pre lang="de">%(de1)s</pre></section>

<section class="panel small"><h2>The figures, and where they come from</h2>
<details><summary>Open the list: every number in this report, its files and how it was counted</summary>%(figs)s</details></section>

<footer class="page-footer">Generated by <strong>breakdown-diagnosis</strong>, Claude for Manufacturing. Saved in this folder only, not published. The programs and their output are in the folder scratch, files 01 to 09 and figures.py.</footer>
</main></body></html>
""" % dict(css=CSS, flag=pill("critical", "Safety flag: yes"), sources=sources, svg=svg, dots=dots, one=one, chain=chain,
           cands=cands, ruled=ruled, cost=cost, gaps=gaps, today=today, de1=e(de_ohlwein), de2=e(de_shift), again=again, figs=figs)

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(page)
print("written:", OUT, len(page), "bytes; dots in the chart:", dots)
