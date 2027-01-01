# The two pick-up orders that did not leave the FLS within 5 s after the cassette was out.
from lib import *
O = fls(); S = stations()
for o in O:
    if o["von"] in ("KANT2", "SCHWEISS1"):
        c = [s for s in S if s["platz"] == o["von"] and s["kas"] == o["kas"] and s["msg"] == "Kassette ausgeschoben"]
        if not any(-30 <= sec(s["t"] - o["sent"]) <= 5 for s in c):
            p = max((s for s in c if s["t"] <= o["sent"]), key=lambda s: s["t"])
            print("TA-%d %s K%d: cassette out %s, order sent %s, start %s (%s line %d)" % (o["id"], o["von"], o["kas"], p["t"], o["sent"], o["start"], o["file"], o["line"]))
