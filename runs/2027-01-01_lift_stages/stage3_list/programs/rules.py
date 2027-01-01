#!/usr/bin/env python3
"""The six reading rules that wait for the person's yes. Used by the list and the report."""
from figures import FIG, J, R

n_all, n_new = len(R), sum(r["new"] for r in R)
RULES = [
    (1, "Order number (format drift, class 2)", "TA-47011 in the server list, ID=47011 in the lift log", "the digits are the same order", "%d transports" % n_all,
     "Each number occurs once on each side. Tray, places and start time agree for every pair.", "The lift log does not carry the letters TA.",
     "Lines of server and lift count as joined. Both spellings stay in the list.", "Both stay side by side, marked as proposed."),
    (2, "Tray, letter K (format drift, class 2)", "K109 in the server list, 109 in the workplace files", "the same tray", "%d transports, %d trays" % (n_all, len({r["k"] for r in R})),
     "All 24 trays (101 to 124) occur in every source, and no transport contradicts it.", "None found in these files.", "As above.", "As above."),
    (3, "Tray, leading zero (class 3)", "LHM=0109 in the lift log, 109 elsewhere", "the same tray, four digits in the lift log", "%d transports, %d trays" % (n_all, len({r["k"] for r in R})),
     "0101 to 0124 have exactly one partner each.", "Works as long as no tray has a four-digit number of its own.", "As above.", "As above."),
    (4, "Names of the places", "LASER1, KANT2, SCHWEISS1, PUFFER in the server list; ST01, ST02, ST03, 1-01 to 4-12 in the lift log", "LASER1 = ST01, KANT2 = ST02, SCHWEISS1 = ST03, PUFFER = shelf places 1-01 to 4-12", "%d transports" % n_all,
     "No exception in any transport.", "No file states this. The list of places in LiftControl is missing.", "As above.", "As above."),
    (5, "Workplace lines and the lift lines PLATZ_BELEGT, PLATZ_FREI", "no transport number in these lines", "the n-th visit of a tray at a place belongs to the n-th transport of this tray to or from this place", "%d workplace lines, %d lift lines" % (len(J["wp"]), sum(1 for r in J["lift"] if r["ev"] in ("PLATZ_BELEGT", "PLATZ_FREI"))),
     "The same tray is back at the same place after %d minutes at the earliest, so there is no second candidate. Every workplace line finds its transport." % FIG["revisit"][1], "The production order (FA) of a transport comes only from this rule. No file states it.", "The production order counts as joined to the transport.", "It stays as a proposal."),
    (6, "Lift clock after the PC change", "lift log times from 23.11.2026 16:48:10", "time in the lift log + 250 s = server time", "%d transports" % n_new,
     "Server and workplace files, compared line by line with the lift log, give 249 to 252 s everywhere after the change and -1 to 2 s before it.", "This changes only the list. It does not set the clock of the lift.", "One more column with lift time + 250 s is added. The original times stay.", "The lift times stay as they are. Differences stay visible in the comparison columns."),
]
