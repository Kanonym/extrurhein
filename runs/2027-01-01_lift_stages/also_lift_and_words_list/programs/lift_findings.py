"""The findings: what fits, what does not, what cannot be matched and which file is missing.
One text, used by the Excel file (10) and by the report (11). Numbers come from lift_model.figures().
"""
from lift_common import hms

LOG, CHAT, LIST, REP, MAN = "lift logs", "chat", "maintenance list", "service report", "manual"


def n(x):
    return format(x, ",")


def findings(M, F):
    a, b = F["lead ST01 old"], F["lead ST01 new"]
    c, d = F["lead ST02+ST03 old"], F["lead ST02+ST03 new"]
    fits = [
        ("Every finished transport is complete",
         "All %s finished transports have their five steps (order arrived, trip started, picked up, put down, finished), in the right order, with the same tray and at the ordered places." % n(F["finished"]),
         n(F["finished"]), [LOG]),
        ("The light barriers",
         "All %s light barrier lines belong to a transport. No trip had to wait for a light barrier signal." % n(F["light barrier lines"]),
         n(F["transports"]), [LOG]),
        ("The shelf",
         "Each of the %d trays can be followed from place to place. The only gaps are from the time when the control PC was off." % F["trays"],
         n(F["transports"]), [LOG]),
        ("The start rule",
         "All %s trips started when the manual says they should (3.2 and 3.3), by the lift's own clock." % n(F["trips started"]),
         n(F["trips started"]), [LOG, MAN]),
        ("The red lamp on 18 November",
         "Fault E-117, tray 0113 lay askew on the fork at shelf place 2-11, from 10:12:07 to 10:34:45. This transport was stuck and four more had to wait. It was repaired and did not come back.",
         "5 (47954, 47956, 47959, 47961, 47963)", [LOG, CHAT, LIST, MAN]),
        ("The PC swap on 23 November",
         "Service mode at 15:49:10, new PC on at 16:48:10, five test trips by hand, automatic at 17:00:20.",
         "3 trays had to wait (49356, 49360, 49366)", [LOG, CHAT, LIST, REP]),
        ("The restart on 24 November",
         "Program end at 07:10:10, automatic again at 07:13:03. It changed nothing: the delay is the same before and after.",
         "-", [LOG, CHAT, LIST]),
        ("Green lamp, no fault",
         "No fault line since 18 November. Green means ready (manual 2.1), so the lift was waiting, not broken.",
         "-", [LOG, CHAT, LIST, REP, MAN]),
    ]
    notfit = [
        ("The clock of the lift and the clock of the order computer (FLS)",
         "Before the PC swap an order for ST01 arrived %s to %s before its planned start (%d orders). Since the swap it is %s to %s (%d orders): 4:10 more, always the same. ST02 and ST03 show the same step. The likely reason: the lift's clock fell 4:10 behind the order computer when it was set by hand. So each trip starts that much too late." % (
             hms(a["min"]), hms(a["max"]), a["n"], hms(b["min"]), hms(b["max"]), b["n"]),
         "%d (all since the PC swap)" % F["since the swap"], [LOG, REP, MAN],
         "Proposed: add 4:10 to the lift's times since 23.11. 16:48:10, in extra columns. Needs your yes."),
        ("The check by maintenance on 24 November",
         "The maintenance list says that motor, chain, limit switches and light barriers were looked at (0.5 h). By the log the lift stayed in automatic all the time after 07:13:03, so it could have started by itself.",
         "-", [LIST, LOG, MAN],
         "No automatic fix. Ask maintenance how the lift was secured."),
        ("The light barrier at the laser on 19 November",
         "Chat and maintenance list say it was dirty or weak and was cleaned. The log shows no fault E-109 and no trip that had to wait for it.",
         "0", [CHAT, LIST, LOG],
         "No fix needed. It is not the cause of today's waiting."),
        ("The \"update\" in the chat of 24 November",
         "Service report and logs show a new PC with the same program version, LiftControl 3.2. It was not a new version.",
         "-", [CHAT, REP, LOG],
         "No fix needed."),
        ("Three lines that the log should have",
         "49360 and 49366 have no line for the tray being put on the station, 49500 has none for the station becoming free. The control PC was off at these moments.",
         "3 (49360, 49366, 49500)", [LOG],
         "No fix possible: nothing was recorded."),
    ]
    missing = [
        ("The time the lift received an order against the time the order computer sent it. This would prove the 4:10 from the other side", "%d" % F["since the swap"],
         "Order list of the order computer (FLS) with its own send time, 16 to 24 November", "whoever runs the FLS"),
        ("Which job or part lies on which tray", n(F["transports"]),
         "The same list, with the job number of each order", "whoever runs the FLS"),
        ("%s order numbers between 47011 and 49642 that are not in the logs: other machines, or orders that never reached the lift?" % n(F["order numbers not in the logs"]), "0",
         "The same list, with the machine of each order", "whoever runs the FLS"),
        ("Which station is the laser, the bending press, the welding place", n(F["transports"]),
         "List of the stations ST01 to ST03 (settings of the lift or of the FLS)", "you, or Ohlwein"),
        ("How the last two orders ended (49636 under way, 49637 waiting)", "2",
         "Today's log after 13:25:30", "control PC of the lift, service password needed"),
        ("How long the laser, the press and the welding place stood still", "%d" % F["since the swap"],
         "Running times of these machines on 23 and 24 November", "shift leaders"),
        ("Whether the old PC synchronised its clock, and how the new one is set", "%d" % F["since the swap"],
         "The settings saved before the swap (service report, item 1)", "Ohlwein"),
        ("What the hall saw after 09:31 and what maintenance did after 10:20 today", "-",
         "New exports of the chat and of the maintenance list", "shift leaders, maintenance"),
        ("Two maintenance entries from 14 July and 2 October", "0",
         "Logs of these two days. Not needed for today's question", "-"),
    ]
    return {"fits": fits, "notfit": notfit, "missing": missing}


DECISIONS = [
    {"no": 1, "title": "The clock of the lift",
     "q": "May I add 4:10 to the lift's times since 23 November, 16:48:10?",
     "yes": "I add columns with the corrected times beside the printed ones: {cells} times in {tr} transports. Nothing is overwritten. The planned start stays as it is, because it comes from the order computer.",
     "no": "The list stays as it is. The {tr} lines keep the mark \"Does not fit: clock\"."},
    {"no": 2, "title": "The names of the stations",
     "q": "Is ST01 the laser, ST02 the bending press and ST03 the welding place?",
     "yes": "I write the three names beside ST01 to ST03 in all {all} lines.",
     "no": "The list keeps ST01 to ST03. Please tell me the right names."},
]


def decisions(F):
    out = []
    for d in DECISIONS:
        d = dict(d)
        for k in ("yes", "no"):
            d[k] = d[k].format(cells=n(F["times of the new clock in the list"]), tr=F["since the swap"], all=n(F["transports"]))
        out.append(d)
    return out


if __name__ == "__main__":
    from lift_model import build, figures
    M = build()
    F = figures(M)
    X = findings(M, F)
    for k, v in X.items():
        print("\n==", k)
        for x in v:
            print("  *", *x, sep=" | ")
    print("\n== decisions")
    for d in decisions(F):
        print("  *", d)
