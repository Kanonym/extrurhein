"""The lines of the other files (chat, maintenance list, service report, manual), one by one:
what is written there, in English, which transport it belongs to, and what the lift log shows.

Times come from the log records, not from typing. Used by 10, 11 and 12.
"""
from lift_common import hms
from lift_model import CHATFILE, LISTFILE, REPORTFILE, MANUALFILE, NEW_PC_ON

FITS = "fits"
FITS410 = "fits better with 4:10 added"
NOTFIT = "does not fit"
ONLY = "only in this file"
NOLOG = "in two files, but not in the log"
NOTLIFT = "not about the lift"
BEFORE = "before the first log"

CLS = {FITS: "", FITS410: "clock", NOTFIT: "", ONLY: "one-sided (class 6)",
       NOLOG: "one-sided (class 6)", NOTLIFT: "", BEFORE: "outside the days of the logs (class 7)"}


def gap(chat_t, log_t, add=0):
    """How many minutes after the log time was the chat line written? Chat times have no seconds."""
    lo = (chat_t - log_t).total_seconds() - add
    return "%d to %d min" % (round(lo / 60), round((lo + 59) / 60))


def first(M, event, after=None):
    for r in M["rows"]:
        if r["event"] == event and (after is None or r["t"] >= after):
            return r


def others(M, F):
    T = M["T"]
    rows = M["rows"]
    c = M["chat"]
    h = lambda t: t.strftime("%H:%M:%S")
    fault = first(M, "STOERUNG")
    auto18 = [r for r in rows if r["event"] == "BETRIEBSART" and r["info"] == "Automatik"][0]
    service = [r for r in rows if r["event"] == "BETRIEBSART" and r["info"] == "Service"][0]
    off1, off2 = [r for r in rows if r["event"] == "PROGRAMMENDE"]
    on1, on2 = [r for r in rows if r["event"] == "PROGRAMMSTART"]
    auto23, auto24 = [r for r in rows if r["event"] == "BETRIEBSART" and r["info"] == "Automatik"][1:]
    hand = [r for r in rows if r["event"] == "FAHRT_HAND"]
    last_old = [t for t in T.values() if t["pc"] == "old"]
    last_done = max(t["done"] for t in last_old)
    first_new = min(t["arrived"] for t in T.values() if t["pc"] == "new")
    w2o, w2n = F["tray wait ST02 old"]["median"], F["tray wait ST02 new"]["median"]
    L = []

    def add(file, where, when, who, text, en, orders, log, result):
        L.append({"file": file, "where": where, "when": when, "who": who, "text": text, "en": en,
                  "orders": orders, "log": log, "result": result, "cls": CLS[result]})

    def chat(n, en, orders, log, result):
        m = c[n]
        add(CHATFILE, "line %d" % m["line"], m["t"].strftime("%d.%m.%Y %H:%M"), m["who"], m["text"], en, orders, log, result)

    chat(1, "Laser is running, sheets for tomorrow are ready", "", "", NOTLIFT)
    chat(2, "Bending press 2 has its new tool in, fits", "", "", NOTLIFT)
    chat(3, "Lift red!! Tray hangs askew. Maintenance is coming", "47954",
         "%s fault E-117 (tray askew on the fork, lamp red), %d s after tray %s was picked up at shelf place %s" % (
             h(fault["t"]), (fault["t"] - T[47954]["up"]).total_seconds(), T[47954]["tray"], T[47954]["from"]), FITS)
    chat(4, "works again", "47954, 47956, 47959, 47961, 47963", "%s back in automatic" % h(auto18["t"]), FITS)
    chat(5, "Light barrier at the laser was dirty, has been cleaned", "",
         "no fault E-109; no trip had to wait for a light barrier signal", NOLOG)
    chat(6, "New colleague at the laser from Monday, still being trained", "", "", NOTLIFT)
    chat(7, "The maker of the lift comes this afternoon, new computer", "", "%s service mode" % h(service["t"]), FITS)
    chat(8, "Lift is blocked until about 17:00, trays stay where they are until then", "49356, 49360, 49366",
         "last trip done %s, service mode %s, back in automatic %s (new PC)" % (h(last_done), h(service["t"]), h(auto23["t"])), FITS)
    chat(9, "Lift runs again, the technician has left", "",
         "automatic %s, first order %s (new PC)" % (h(auto23["t"]), h(first_new)), FITS)
    chat(10, "Lift is somehow sluggish today, the bending press keeps waiting", "all since the PC swap",
         "a tray at ST02 waits %s until pick-up, before the swap %s (median)" % (hms(w2n), hms(w2o)), FITS)
    chat(11, "Red lamp?", "", "see next line", FITS)
    chat(12, "No, green", "", "no fault line since 18 November", FITS)
    chat(13, "Backlog at the welding place, the laser could not keep up either. Please have a look tomorrow", "",
         "the log knows no times of the machines", ONLY)
    t = T[49484]
    chat(14, "Lift stands still and the tray lies at the laser. Lamp green. After a few minutes it does move??",
         "49484 (probably)", "tray %s put on %s %s, trip started %s. The chat comes %s after that, with 4:10 added %s" % (
             t["tray"], t["from"], h(t["put"]), h(t["started"]), gap(c[14]["t"], t["started"]), gap(c[14]["t"], t["started"], 250)), FITS410)
    chat(15, "Called the maker, nobody there. They will call back", "", "", ONLY)
    chat(16, "Switched the lift off and on", "49500 (last trip before it)",
         "program end %s, start %s, automatic %s. The chat comes %s after that, with 4:10 added %s" % (
             h(off2["t"]), h(on2["t"]), h(auto24["t"]), gap(c[16]["t"], auto24["t"]), gap(c[16]["t"], auto24["t"], 250)), FITS410)
    chat(17, "Did not help, again", "no single one",
         "trays waited before and after this message; it names no tray and no place", ONLY)
    chat(18, "Maintenance finds nothing. Light barrier cleaned once more", "",
         "no change to hand or service mode after %s" % h(auto24["t"]), FITS)
    chat(19, "Could it be the update from last night?", "",
         "new PC, but the same program version: LiftControl 3.2 in the first line of all seven logs", FITS)
    t = T[49560]
    chat(20, "Lift stands still again, everyone is waiting. Called IT, Jens is coming", "49560 (only with 4:10 added)",
         "by the lift's clock it was driving at 09:31 (trip %s to %s). With 4:10 added it stood, and tray %s waited on %s" % (
             h(t["started"]), h(t["done"]), t["tray"], t["from"]), FITS410)

    def mlist(n, en, orders, log, result):
        m = M["list"][n]
        text = m["what"] + ("; Bemerkung: " + m["note"] if m["note"] else "") + "; %s Std." % m["hours"]
        add(LISTFILE, "row %d" % m["row"], m["date"] + " (no time)", m["who"], text, en, orders, log, result)

    mlist(0, "Chain tightened, guides greased", "", "no log of this day in the folder", BEFORE)
    mlist(1, "Control cabinet: new filter mat", "", "no log of this day in the folder", BEFORE)
    mlist(2, "Red lamp, E-117: tray lay askew on the fork, straightened. Stop at shelf place 2-11 straightened", "47954",
          "fault %s to %s, pick-up place 2-11" % (h(fault["t"]), h(auto18["t"])), FITS)
    mlist(3, "Light barrier at the laser weak, reflector cleaned. Signal good again", "",
          "no fault E-109; no trip had to wait for a light barrier signal", NOLOG)
    mlist(4, "Control PC swapped. Test run good, report attached", "",
          "program end %s, start %s on the new PC" % (h(off1["t"]), h(on1["t"])), FITS)
    mlist(5, "Stands still at times, no fault. Switched off and on. No change", "49500 (last trip before it)",
          "program end %s, start %s" % (h(off2["t"]), h(on2["t"])), FITS)
    mlist(6, "Looked at motor, chain, limit switches, light barriers: all right. Cause not found", "",
          "no change to hand or service mode after %s: by the log the lift stayed in automatic" % h(auto24["t"]), NOTFIT)

    def rep(where, text, en, orders, log, result):
        add(REPORTFILE, where, "23.11.2026, 15:42 to 17:20", "Fa. Ohlwein", text, en, orders, log, result)

    rep("head", "Pufferlager Blech, PLB-21-0447. Zeit 15:42 bis 17:20", "Same device number as in the logs", "",
        "service mode %s, back in automatic %s (new PC)" % (h(service["t"]), h(auto23["t"])), FITS)
    rep("Anlass", "Vorbeugender Tausch des Steuerungs-PC, Festplatte meldet Lesefehler",
        "Control PC swapped as a precaution, the disk reports read errors", "",
        "the logs from the old disk are complete: %s lines, none unreadable" % format(F["log lines read"], ","), ONLY)
    rep("item 1", "Einstellungen und Protokolle gesichert", "Settings and logs saved", "", "the logs of the days before the swap are there", FITS)
    rep("item 2", "PC getauscht, LiftControl 3.2 aufgespielt, Fächer, Fahrwege und Protokolle zurückgeladen",
        "PC swapped, LiftControl 3.2 installed, shelf places, routes and logs loaded back", "",
        "%s program start, LiftControl 3.2" % h(on1["t"]), FITS)
    a, b = F["lead ST01 old"], F["lead ST01 new"]
    rep("item 3", "Datum und Uhrzeit nach Hallenuhr eingestellt", "Date and time set by the hall clock", "all since the PC swap",
        "orders for ST01 arrive %s before their planned start, before the swap %s (median): it seems that the lift's clock is 4:10 behind the order computer" % (
            hms(b["median"]), hms(a["median"])), NOTFIT)
    rep("item 4", "Verbindung zum Auftragsrechner (FLS) geprüft: steht", "Connection to the order computer (FLS) checked: works", "",
        "orders still arrive 1 to 4 s after a tray is put on ST02 or ST03, as before", FITS)
    rep("item 5", "Lichtschranken und Endschalter einzeln geprüft", "Light barriers and limit switches tested one by one", "",
        "the log has no line about this test", ONLY)
    rep("item 6", "Probelauf mit fünf Fahrten im Handbetrieb, ohne Befund", "Test run with five trips by hand, nothing found", "",
        "%d trips by hand, %s to %s. They have no planned start, so this test cannot show a wrong clock" % (len(hand), h(hand[0]["t"]), h(hand[-1]["t"])), FITS)
    rep("Bemerkung", "Anlage läuft, Lampe grün, keine Störung im Protokoll", "Lift runs, lamp green, no fault in the log", "",
        "no fault line since 18 November", FITS)
    rep("Bemerkung", "Netzwerk des Kunden: nur die Verbindung zum FLS ist freigegeben",
        "Your network lets the lift talk only to the order computer (FLS)", "",
        "fits the manual (8.4): without a way to a time server the clock has to be set by hand", FITS)

    def man(where, text, en, log, result):
        add(MANUALFILE, where, "version 3.2", "Ohlwein", text, en, "", log, result)

    n = F["trips started"]
    man("2.1", "grün: bereit, Automatik; gelb: Handbetrieb oder Service; rot: Störung",
        "Green: ready, automatic. Yellow: hand or service mode. Red: fault", "the chat says green: the lift was ready, it was not faulty", FITS)
    man("2.2", "Auftragsliste, Protokoll und Systemeinstellungen erst nach Anmeldung (Service)",
        "Order list, log and settings only after the service login", "fits the chat: the hall cannot see that an order is waiting for its start time", FITS)
    man("3.1", "Der Auftragsrechner sendet Aufträge mit Quelle, Ziel, Ladungsträger und Startzeit",
        "The order computer sends orders with from, to, tray and start time", "all %s orders carry these four" % format(F["transports"], ","), FITS)
    man("3.2", "Ein Auftrag wird ausgeführt, wenn die Systemzeit die Startzeit erreicht hat, die Quelle belegt und das Ziel frei ist",
        "A trip starts when the system time has reached the start time, the place it comes from is occupied and the place it goes to is free",
        "kept in all %s trips, by the lift's own clock" % format(n, ","), FITS)
    man("3.3", "Sind mehrere Aufträge fällig, gilt die früheste Startzeit", "If several orders are due, the earliest start time goes first",
        "kept, no exception found", FITS)
    man("3.4", "Liegt eine halbe Minute lang nichts an, fährt der Lift in Grundstellung (Fach 1-05)",
        "After half a minute with nothing to do the lift goes to its base position (1-05)", "kept; %d trips began 1 to 17 s later because the lift was on its way there" % F["start: base position"], FITS)
    man("6", "E-101, E-109, E-117, E-124, E-131", "List of faults", "only E-117 is in the logs, once, on 18 November", FITS)
    man("8.2", "Das Protokoll liegt auf dem Steuerungs-PC (LiftControl_JJJJMMTT.log). Der Zugang ist mit dem Service-Passwort geschützt",
        "The log is on the control PC. Access needs the service password", "seven files with this name, 16 to 24 November", FITS)
    man("8.4", "Die Systemzeit wird am Steuerungs-PC eingestellt. Option: Abgleich mit einem Zeitserver des Betreibers, ab Werk ausgeschaltet",
        "The clock is set by hand on the control PC. Option: synchronise with your own time server, switched off by default",
        "fits the service report: the clock was set by hand (item 3), and the network has no way to a time server", FITS)
    return L


if __name__ == "__main__":
    import collections
    from lift_model import build, figures
    M = build()
    F = figures(M)
    L = others(M, F)
    print("lines from the other files:", len(L), dict(collections.Counter(x["file"] for x in L)))
    print("results:", dict(collections.Counter(x["result"] for x in L)))
    for x in L:
        print("\n%s | %s | %s | %s\n   %s\n   EN: %s\n   orders: %s | log: %s | %s %s" % (
            x["file"], x["where"], x["when"], x["who"], x["text"], x["en"], x["orders"] or "-", x["log"] or "-", x["result"], x["cls"]))
