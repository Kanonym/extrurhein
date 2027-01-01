# Eight orders to a station without a "Kassette eingezogen" of the same tray. What did the station log instead?
# Plus a full cross check: every station event against the orders, tray by tray; order numbers; trays in two places at once.
import sys; sys.path.insert(0, "/srv/desk/q/scratch")
from common import *
O = load_orders(); LOG = {st: load_station(st) for st in STATIONS}
odd = ["TA-47168", "TA-47559", "TA-47969", "TA-48148", "TA-48248", "TA-48400", "TA-49271", "TA-49589"]
for ta in odd:
    i = next(k for k, o in enumerate(O) if o["ta"] == ta); o = O[i]; st = o["nach"]
    print("\n" + ta, o["kas"], o["von"], "->", o["nach"], "| start ab", o["ab"], "| done", o["done"], "| +", s(o["done"] - o["ab"]), "s |", o["file"].split("/")[-1], "line", o["line"])
    print("   station log around it:")
    for r in LOG[st]:
        if -1500 <= s(r["t"] - o["done"]) <= 1900: print("     ", r["t"].strftime("%d.%m. %H:%M:%S"), r["kas"], r["msg"])
    print("   orders with this station around it:")
    for q in O:
        if st in (q["von"], q["nach"]) and abs(s(q["ab"] - o["ab"])) < 2400: print("     ", q["ta"], q["kas"], q["von"], "->", q["nach"], "ab", q["ab"].strftime("%H:%M:%S"), "done", q["done"].strftime("%H:%M:%S") if q["done"] else "-")
    print("   other orders for the same tray that day:")
    for q in O:
        if q["kas"] == o["kas"] and q["ab"].date() == o["ab"].date() and abs(s(q["ab"] - o["ab"])) < 3 * 3600: print("     ", q["ta"], q["von"], "->", q["nach"], "ab", q["ab"].strftime("%H:%M:%S"), "done", q["done"].strftime("%H:%M:%S") if q["done"] else "-")
