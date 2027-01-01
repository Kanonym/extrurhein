#!/usr/bin/env python3
"""What people wrote, line by line, and what the machine files show at that time.
The German text is read from the files; the English and the comparison are mine.
Keys of CHAT: line time 'dd.mm.yyyy hh:mm' plus running number for equal minutes.
about_lift = the line says something about how the lift runs (used to place it
beside transports by time).
"""

# (time, n-th line with this time) -> (English, what the machine files show, verdict, about the lift)
CHAT = {
    ("16.11.2026 13:46", 1): ("Laser is running, sheets for tomorrow are ready.", "Nothing to compare.", "not about the lift", False),
    ("17.11.2026 21:51", 1): ("Bending press 2 has a new tool, fits.", "Nothing to compare.", "not about the lift", False),
    ("18.11.2026 10:14", 1): ("Lift is red, a tray hangs crooked, maintenance is coming.", "Lift log 10:12:07: fault E-117, tray 0113, order 47954, picked from shelf place 2-11.", "fits", True),
    ("18.11.2026 10:35", 1): ("It runs again.", "Lift log: fault acknowledged 10:34:24, automatic 10:34:45, tray put down 10:35:22. Server marked five orders as 'ueberfaellig'.", "fits", True),
    ("19.11.2026 13:44", 1): ("The light barrier at the laser was dirty, it is cleaned.", "The maintenance list says the same. The lift log has no fault E-109 and no stop on that day.", "cannot be checked", True),
    ("20.11.2026 13:50", 1): ("New colleague at the laser from Monday, still being trained.", "Not a reason for the delay: all three places wait the same 4 minutes longer, not only the laser.", "not about the lift", False),
    ("23.11.2026 13:48", 1): ("The maker of the lift comes this afternoon, new computer.", "Service report 15:42 to 17:20. Lift log: program ends 15:50:25, starts on the new PC 16:48:10.", "fits", False),
    ("23.11.2026 15:47", 1): ("Lift is blocked until about 17:00, trays stay where they are.", "Lift log: service mode 15:49:10. Three trays lay waiting: 105 (bending press), 117 (welding place), 124 (laser).", "fits", True),
    ("23.11.2026 17:22", 1): ("Lift runs again, the technician has left.", "Server: first order accepted again at 17:05:42. Service report ends at 17:20.", "fits", True),
    ("23.11.2026 19:42", 1): ("The lift is somehow slow today, the bending press waits all the time.", "Every trip since 17:05 is late by the clock difference. At that minute TA-49412 was on its way to the bending press, due 19:37:00, finished 19:42:51.", "fits", True),
    ("23.11.2026 19:44", 1): ("Maintenance asks: red lamp?", "No fault in the lift log.", "fits", True),
    ("23.11.2026 19:44", 2): ("No, green.", "No fault in the lift log. Handbook 2.1: green means ready, automatic.", "fits", True),
    ("23.11.2026 21:49", 1): ("Backlog at the welding place, the laser did not keep up either. Please look tomorrow.", "A tray change takes about 4 minutes longer at all three places since the PC change.", "fits", True),
    ("24.11.2026 06:38", 1): ("Lift stands and the tray lies at the laser. Lamp is green. After a few minutes it drives after all.", "TA-49484: tray 118 pushed out 06:31:23, due 06:32:00, taken away 06:36:37 (laser file). On the lift's clock it was 06:32:27 then.", "fits", True),
    ("24.11.2026 07:10", 1): ("Called the maker, nobody there. They call back.", "No file says whether they called back.", "cannot be checked", True),
    ("24.11.2026 07:19", 1): ("Maintenance: switched the lift off and on.", "Lift log: program ends 07:10:10, starts 07:12:55 (lift clock). The clock difference is 250 s before and after.", "fits", True),
    ("24.11.2026 07:52", 1): ("Did not help, it happens again.", "All trips after the restart are still late by the same time.", "fits", True),
    ("24.11.2026 08:41", 1): ("Maintenance finds nothing. Light barrier cleaned once more.", "No fault in the lift log on 24 Nov. The log also shows no switch to hand or service mode on that day: the lift stayed in automatic. Please ask how it was secured.", "fits, open question", True),
    ("24.11.2026 08:43", 1): ("Is it maybe the update from last night?", "No. 54 trips were already late before the server was restarted at 22:31.", "does not fit", True),
    ("24.11.2026 09:31", 1): ("Lift stands again, everybody waits. IT called, Jens is coming.", "TA-49560: tray 101 at the welding place, due 09:30:30, finished 09:35:44. The chat ends with this line.", "fits", True),
}

# row in Wartungsliste_2026_Lift.xlsx -> (English, what the machine files show, verdict)
MAINT = {
    2: ("Chain tightened, guides greased.", "Before 16 Nov, no machine files.", "cannot be checked"),
    3: ("Switch cabinet: new filter mat.", "Before 16 Nov, no machine files.", "cannot be checked"),
    4: ("Red lamp, E-117: tray lay crooked on the fork, straightened. Stop at shelf place 2-11 straightened.", "Lift log 10:12:07: E-117 on order 47954, tray 0113, picked from 2-11.", "fits"),
    5: ("Light barrier at the laser weak, reflector cleaned. Signal good again.", "The chat says the same. The lift log has no fault E-109 on that day.", "cannot be checked"),
    6: ("Control PC replaced by Ohlwein. Test run good.", "Lift log: PC off 15:50:25, new PC on 16:48:10, five hand trips, automatic 17:00:20.", "fits"),
    7: ("Stands at times, no fault. Switched off and on. No change.", "Lift log: 07:10:10 to 07:12:55 (lift clock). The clock difference stayed at 250 s.", "fits"),
    8: ("Motor, chain, limit switches, light barriers looked at: in order. Cause not found.", "A trip takes as long as before the PC change, so the files show no mechanical fault. The log shows automatic mode the whole day.", "fits, open question"),
}

# service report: (German as written, English, what the files show, verdict)
SERVICE = [
    ("Zeit 15:42 bis 17:20", "On site 15:42 to 17:20.", "Lift log: service mode 15:49:10, automatic again 17:00:20 on the new clock.", "fits"),
    ("1. Einstellungen und Protokolle gesichert.", "Settings and logs saved.", "This backup is not in the folder. It would show where the old PC got its time.", "file missing"),
    ("2. PC getauscht, LiftControl 3.2 aufgespielt, Fächer, Fahrwege und Protokolle zurückgeladen.", "PC replaced, LiftControl 3.2 installed, shelf places, travel paths and logs loaded back.", "The time setting is not named among the things loaded back.", "open question"),
    ("3. Datum und Uhrzeit nach Hallenuhr eingestellt.", "Date and time set by the hall clock.", "From this moment the lift log is 250 s behind the server and all three workplace PCs.", "does not fit"),
    ("4. Verbindung zum Auftragsrechner (FLS) geprüft: steht.", "Connection to the server checked: works.", "Server: every order is accepted within 3 s, before and after.", "fits"),
    ("6. Probelauf mit fünf Fahrten im Handbetrieb, ohne Befund.", "Test run with five trips in hand mode, no finding.", "Lift log: five lines FAHRT_HAND, 16:51:47 to 16:56:27. These lines carry no order and no start time, so the test could not show the delay.", "fits"),
    ("Anlage läuft, Lampe grün, keine Störung im Protokoll.", "Lift runs, lamp green, no fault in the log.", "No fault in the lift log on that day.", "fits"),
    ("Netzwerk des Kunden: nur die Verbindung zum FLS ist freigegeben.", "Your network: only the connection to the FLS is open.", "Your computer list says the lift took its time from srv-fls. Whether the new PC may ask srv-fls for the time is not in the files.", "open question"),
]

# change list of the server: row -> (English, what the files show, verdict)
FLSCHG = {
    2: ("FLS 4.18.0, feedback from the paint shop. Restart.", "Before 16 Nov, no machine files.", "cannot be checked"),
    3: ("Labels for incoming goods, new format. No restart.", "Before 16 Nov, no machine files.", "cannot be checked"),
    4: ("FLS 4.18.2, transport module: tray number shown with three digits. Restart 22:31. Tested before.", "No effect in the files: same spelling of the trays, same lead time of the orders, same delay before and after.", "fits"),
}

# computer list: (German, English, what the files show, verdict)
COMPUTERS = ("LIFT | PC des Herstellers | LiftControl | 2021 | srv-fls | nur Hersteller (Stand: 02.11.2026)",
             "Lift: PC of the maker, set up 2021, time from srv-fls, access only for the maker. List as of 2 Nov 2026.",
             "Out of date: the PC was replaced on 23 Nov and its clock was set by hand.", "does not fit")
